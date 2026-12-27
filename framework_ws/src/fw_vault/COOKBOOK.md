# fw_vault · Recover when the model cannot help

Implement `keeper` as the only writer to registered backup targets. Give it read access to approved data and consistent database exports. Store credentials separately from both checkout and backups. Keep a printed copy of [the recovery card](../../docs/FIELD_GUIDE.md). Operator recovery must work without the model, ROS graph, internet or the original disk.

## Decide what is irreplaceable

- Essential state includes operator configuration, calibration history, original field logs, corrections, lessons and decisions, test reports, candidate blobs, approved code and the version manifest. Keep referenced blobs together.
- Retain separate offline copies of original library media, model weights, runtime, operating system installer, packages and source. An edition hash is useful only if the matching bytes can be recovered.
- Rebuild disposable full-text and embedding indexes, temporary decode data, build products and scratch VMs. Never back up live mode samples, active approvals for future work or unexpired compute leases.

## vault/snapshot · Snapshot action

1. Desk supplies operation `create` with empty snapshot_id or `verify` with a known digest, plus an operator-registered target_id. Check the actual mounted volume identity, expected encryption access, writable capacity for create and separation from the state volume. Refuse an ordinary directory left by an unmounted disk. Require SURPLUS and the shared background slot. Cap jobs at 3600 s and plan smaller sets when necessary.
2. For create, suspend new state changes at an operator maintenance window. Use an exclusive host maintenance file lock with writers taking shared locks around transactions. Drain pending operations. Export each database using the [SQLite online backup API](https://www.sqlite.org/backup.html), e.g. Python `source.backup(destination)`. Run integrity and foreign-key checks. Record the last sequence per store, immutable blob closure and schema versions. Release locks once a consistent local staging copy exists. Abort if any required writer cannot cooperate.
3. Copy staged files in bounded chunks to a fresh temporary generation on the target. Build a sorted manifest of safe relative names, sizes, hashes, store sequences, release identity and parent snapshot. Reject links and path escapes on both copy and restore. Sync files, verify by reading the target back and compare every hash and essential reference. Digest the canonical manifest for result_id. Sync and rename the generation, then atomically update the last-verified pointer. Keep an independent operator copy of the expected digest.
4. For verify, read the selected generation only. Compare manifest with the trusted digest, verify all files and perform database checks on a scratch copy. Never repair in place. Return verified_bytes, result_id and bounded detail. A mismatch is ERROR. Never promote partial results.
5. Report prepare, export, copy, verify and commit progress in files. Poll mode, timeout and cancel per chunk. Stop before final commit on interruption. Leave the prior verified set accessible. Label incomplete staging for later cleanup and release locks in a finally block. Never prune the only good generation automatically.

## Prove recovery

Create generations A and B on test media. Corrupt a copy of B, simulate removal during a new snapshot, and fill the scratch volume. Verify that A is still selectable and no incomplete generation appears current. Restore A to a clean alternate root with workers stopped. Check all hashes, schema support and cross-store links. Start read-only, inspect a known trial, a stock total and a citation. Rebuild indexes and run a test query. Only the operator can switch the active data root after rehearsal. Preserve the old root for rollback.
