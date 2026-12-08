# Reading Linux system logs on lab machines

Older lab and test machines write most events to `/var/log/messages` or `/var/log/secure` through syslog. Each line has a timestamp, the host name, the program with its process ID, and the message.

## FTP: "ftpd[pid]: connection from <ip> (<host>) at <time>"

The FTP daemon accepted a new connection. Bursts of these from many unknown hosts usually mean scanners are probing the FTP port. FTP sends passwords in clear text, so on a test machine:

1. Turn the FTP service off if nobody uses it.
2. Use SFTP (over SSH) or SCP to move test artefacts instead.
3. If FTP must stay, allow only the lab's own subnet in the firewall.

## "su(pam_unix): session opened for user news by (uid=0)"

The `su` command opened a session as another user. Sessions opened for system users such as news or cyrus, by uid 0, are usually started by cron jobs or system scripts (for example log rotation or mail indexing), not by people. They come in pairs with "session closed". A session opened for root by an unexpected normal user is worth checking.

## "sshd(pam_unix): authentication failure; logname= uid=0 euid=0 tty=NODEVssh ruser= rhost=<ip>"

A failed SSH password check, logged by PAM on older systems. `tty=NODEVssh` means it came over SSH. Many from one `rhost` is a password-guessing attack; see the SSH authentication guide for counter-measures.

## "check pass; user unknown"

PAM was asked to check a password for a user that does not exist on the machine. Common in attacks that try guessed user names.

## Kernel and hardware messages

Lines from `kernel:` describe drivers and hardware. When a test position behaves erratically, search for:
- `I/O error` or `EXT3-fs error`: a failing disk or file system.
- `Out of memory: Killed process`: the test used more RAM than the machine has.
- `link is not ready` or `NIC Link is Down`: the network cable or switch port.

## Triage tips

- Filter one program at a time: `grep "sshd" /var/log/messages`.
- Count message types to see what dominates before reading line by line.
- Line up the time of the failure in the test report with the log timestamps.
