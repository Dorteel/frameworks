# Offline field guide

Print this and fill in the blanks before leaving. Keep a second copy away from the computer. These steps assume the field recipes have been implemented and qualified. The demo alone offers only a synthetic lookup.

| Record locally | Verified value |
|---|---|
| Last tested release and OS image ID | |
| Recovery medium and boot instructions | |
| Offline location of keys and recovery instructions | |
| Spare storage and last verified snapshot digest | |
| State root and alternate restore root | |
| Station reserve, measured loads and shutdown margin | |
| Host limits, independent monitoring and support manuals | |
| Last full offline restore duration and date | |

## Pack while connected

- Keep an independently bootable recovery system, OS image, hardware and firmware documentation, drivers, working CPU inference fallback, complete model files and tokenizer, runtime binaries and their licenses. Include a known-good copy of this source, build tools, ROS Jazzy packages and their entire dependency closure. Keep exact versions and hashes. An installed package list alone cannot reinstall software offline.
- Save matching Python wheels, test tools and isolated runner images. Include local documentation for Python, ROS, SQLite, the model runtime, supported file formats and all devices. Store OCR language packs, speech models, codecs, fonts, map data, and representative examples with known answers. Test tools with downloads disabled and empty caches.
- Keep originals separate from derived indexes. Maintain more than one verified copy on independent media, with one disconnected between backups. Store recovery credentials separately. Check that the actual operator can read everything on the spare system. Never include a private library, location log, credential or calibration file in a public commit.
- Measure at the station under idle, cold model load, interactive use, indexing and study. Record duration and Wh, other loads and the cost of stopping safely. Establish conservative reserve and host limits with the operator from measured behavior and equipment documentation. Leave unavailable channels unknown. Never rely on forecast generation or a software indicator for physical protection.
- Rehearse a full boot, build, question, canceled job, correction, backup and restoration on a spare drive with networking disconnected. Keep printed or independently accessible equipment manuals and essential information available if the workstation is off. Restore before declaring readiness.

## If compute must stop

1. Read the station's own display and check independent equipment status. Treat missing telemetry as unknown. Follow equipment instructions for physical hazards. Keep the workstation out of the control path for essential systems.
2. Cancel study, decoding and indexing. Stop submitting tasks. Check that writers report a committed or interrupted state. Do not start a large backup on a dwindling reserve.
3. Save essential human notes if resources permit. Use normal host shutdown while power remains available. Do not cut power to test resilience on the only live copy.
4. After an unexpected restart keep compute stopped. Check storage and mounts, clock, latest receipts, unfinished staging and source integrity. Fresh telemetry and human review precede any resumption.

## If the model or disk fails

1. Stop workers and preserve the suspect root. Use the independent recovery medium. Identify disks by recorded identity. Restore to a new empty directory or spare drive, leaving originals intact.
2. Verify a known release and snapshot against the independent manifest. If verification fails, quarantine the copy and try an older verified generation. Never repair the last copy in place.
3. Reinstall the tested package set offline. Restore the databases, configuration and referenced artifacts. Check database integrity and schema versions. Recover private credentials through the operator's separate procedure. Rebuild indexes from originals if necessary.
4. Run the synthetic test in [README](../README.md). Then start data access read-only. Compare a known stock total, trial, lesson state and source page with the recovery record. Confirm the graph begins in STOP and uses current measurements.
5. The operator chooses the new root only after verification. Reintroduce one component at a time. Leave faulty acceleration, extraction or learning disabled until it passes its rehearsal. Record what failed and how long recovery took.
