# Test environment triage runbook

Use this runbook when a test run fails and it is not yet clear whether the product, the test case or the test environment is to blame.

## Step 1: Classify the failure

- **Product fault:** the same test fails the same way on several healthy test positions.
- **Test case fault:** the test fails right after the test code changed, and the logs show the product behaving as designed.
- **Environment fault:** the failure moves between positions, or appears together with infrastructure warnings (disk, network, authentication, power or cooling alarms).

Environment faults are the most common cause of flaky tests. Rule them out first.

## Step 2: Check the infrastructure signals

1. Storage: look for HDFS DataNode warnings such as "Got exception while serving" and for disk I/O errors.
2. Access: look for SSH authentication failures or locked accounts on the test machine.
3. Resources: out-of-memory kills, full disks, high CPU temperature.
4. Network: link down messages, timeouts, DNS failures.
5. Power and cooling: data center alarms for the rack. A test position that overheats throttles its CPU and makes timing-sensitive tests fail.

## Step 3: Collect evidence before re-running

Save the test log, the system logs from the same time window, and the position ID. A re-run that passes without evidence hides the real cause and the flaky test comes back.

## Step 4: Route the fault

- Product fault: file a bug for the development team with logs attached.
- Test case fault: send it to the test case owner.
- Environment fault: open a ticket for the lab or infrastructure team, and mark the test position as unhealthy so the scheduler skips it.

## Step 5: Measure

Track for each week: number of failed runs, share caused by the environment, and mean time to identify the cause. Reducing troubleshooting time is the main goal of automation in this area.
