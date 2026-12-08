# HDFS DataNode troubleshooting guide

This guide covers the most common DataNode and NameNode messages seen in HDFS test clusters, what they mean, and what to check first.

## "Got exception while serving blk_... to /<ip>"

Logged as a WARN by `dfs.DataNode$DataXceiver`. The DataNode started sending a block to a client or another DataNode, and the transfer broke before it finished.

Likely causes:
- The reading client closed the connection early, for example a task was killed or timed out.
- Network problems between the two hosts: packet loss, a flapping switch port, or a firewall dropping long connections.
- The DataNode disk is slow or failing, so reads stall until the socket times out.

What to check:
1. Count how often the warning appears per DataNode. One noisy node points to that node's disk or network card.
2. Check the client side (the IP after "to /") for killed tasks at the same timestamp.
3. Run a disk health check (SMART) on the DataNode and look for I/O errors in the kernel log.
4. If many nodes show it at once, look at the network first.

A few of these warnings during heavy load are normal. A steady stream from one node is not.

## "PacketResponder N for block blk_... terminating"

INFO from `dfs.DataNode$PacketResponder`. In a write pipeline every DataNode runs a PacketResponder that sends acknowledgements back upstream. "Terminating" means the block write finished and the responder shut down. This is normal and is not an error. The number (0, 1, 2) is the node's position in the replication pipeline.

## "Receiving block blk_... src: ... dest: ..."

INFO from `dfs.DataNode$DataXceiver`. A DataNode is receiving a block, either from a client write or from replication. Normal.

## "BLOCK* NameSystem.addStoredBlock: blockMap updated: <ip>:50010 is added to blk_... size ..."

INFO from `dfs.FSNamesystem` on the NameNode. A DataNode reported that it now stores a replica of the block, and the NameNode updated its block map. Normal. The size 67108864 bytes is the default 64 MB block size.

## "BLOCK* NameSystem.allocateBlock"

The NameNode assigned a new block ID to a file that a client is writing. Normal.

## "BLOCK* NameSystem.delete: blk_... is added to invalidSet"

The NameNode marked a replica for deletion, usually because the file was deleted or the block is over-replicated. The DataNode removes it later ("Deleting block ... file ..." from `dfs.FSDataset`). Normal unless it happens to data that should still exist.

## Block replication problems

Symptoms: under-replicated blocks in `hdfs fsck /`, or a block that never reaches its target replica count.

What to check:
1. `hdfs dfsadmin -report` shows dead or decommissioning DataNodes.
2. Free disk space on the DataNodes; replication stops when disks are full.
3. Repeated "Got exception while serving" for the same block ID suggests a corrupt replica. Run `hdfs fsck /path -files -blocks -locations`.

## DataBlockScanner "Verification succeeded for blk_..."

INFO from `dfs.DataBlockScanner`. The background scanner re-read the block and its checksum matched. Normal. A "Verification failed" message instead means a corrupt replica on that node.
