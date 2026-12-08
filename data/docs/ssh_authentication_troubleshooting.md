# SSH authentication failures on test machines

Test positions and lab servers are often reachable over SSH, so `sshd` messages in the auth log are a common place to start when a machine behaves strangely or someone cannot log in.

## "Failed password for root from <ip> port <port> ssh2"

Someone tried to log in as root with a wrong password. Many of these from the same IP within minutes is a brute-force attack, not a forgotten password.

What to do:
1. Disable password login for root: set `PermitRootLogin prohibit-password` (or `no`) in `/etc/ssh/sshd_config` and restart sshd.
2. Use SSH keys for all engineers and set `PasswordAuthentication no`.
3. Block repeat offenders automatically with fail2ban or firewall rate limits.
4. Count failures per source IP to see who is attacking: `grep "Failed password" auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn`.

## "Invalid user <name> from <ip>" and "Failed password for invalid user admin"

The login name does not exist on the machine. Attackers try common names such as admin, test, oracle or webmaster. A real engineer seeing this has a typo in their user name or is on the wrong host.

## "pam_unix(sshd:auth): authentication failure; ... rhost=<ip>"

The PAM module rejected the password. It is logged next to the sshd "Failed password" line for the same attempt. "check pass; user unknown" means PAM could not find the user at all.

## "reverse mapping checking getaddrinfo for <host> [<ip>] failed - POSSIBLE BREAK-IN ATTEMPT!"

The client's IP address does not resolve back to the host name it claims. This alone does not mean a break-in: many home and cloud IPs have broken reverse DNS. Treat it as a hint when it appears together with many failed passwords from the same IP. Setting `UseDNS no` in sshd_config removes the lookup and also speeds up logins.

## "Received disconnect from <ip>: 11: Bye Bye [preauth]"

The client disconnected before authenticating. Typical for scanners that give up after a few attempts. "[preauth]" means it happened before login.

## "error: Received disconnect from <ip>: 3: No more user authentication methods"

The client ran out of methods to try, for example all keys and passwords were rejected. A real user seeing this should check that their public key is in `~/.ssh/authorized_keys` on the server, with permissions 600, and that the home directory is not group-writable.

## "Did not receive identification string from <ip>"

Something opened a TCP connection to port 22 and closed it without speaking SSH. Usually a port scanner or a load balancer health check.

## When an engineer cannot log in

1. Check that the account exists and is not locked (`passwd -S <user>`).
2. Run the client with `ssh -vvv` and read which authentication methods the server offers.
3. Look in the server's auth log at the exact time of the attempt.
4. Confirm the engineer is connecting to the right host and port.
