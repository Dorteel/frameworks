# fw_power · Decide how much work can wait

**Starting point** — [policy.py](fw_power/policy.py) implements the single-reading ceiling. [Tests](test/test_recipe.py) use fictional measurements. Implement the two nodes below after reading [timing and streams](../../docs/GRAPH.md) and [schemas](../fw_interfaces/TYPES.md). Keep this package independent of the model.

## station → power/energy · Energy

1. Write `station.py` with a reader interface returning one coherent snapshot or a reason for failure. Start with a timestamped CSV playback adapter. Then map a documented **read-only** station interface to it. Keep device paths, register choices, units and calibration in operator-owned configuration. No station protocol is assumed. Never issue inverter, charger, solar or wind control commands.
2. Every 2 s read with a shorter timeout. Stamp capture time, preserving upstream age. Fill source with a short adapter label. Use remaining deliverable Wh at the chosen measurement boundary and simultaneous nonnegative output load, solar and wind W. Document any conversion or derating. Do not count the same input twice. If a combined input cannot be separated, mark the sample invalid for this schema and propose an explicit missing-channel extension.
3. Reject stale device sequences, resets without resynchronization, impossible jumps, out-of-range values and nonfinite numbers. On a missing channel publish `valid=false` with an identifying source and ignored numeric fields. Never refresh an old value by stamping it again. Permit a separate simulated launch only with visibly labeled data and a different namespace.

## governor → power/budget · Budget

Subscribe to Energy. Recompute every second, including when no packet arrives. Use four operator inputs in Wh from the same boundary. Capacity is measured usable capacity, reserve covers non-compute needs and graceful exit, batch is the minimum additional energy for normal interactive work, and study is the larger discretionary threshold. No field defaults. Invalid configuration means STOP and a visible reason.

`headroom_wh = max(0, remaining_wh - reserve_wh)`

Use `ceiling` with the current boot clock. At zero headroom stop. Below batch allow LIGHT. From batch to below study allow NORMAL. At or above study permit SURPLUS. Downgrade immediately. Require three distinct consecutive fresh readings at or above the proposed higher level before upgrading. Reset the streak after invalid data. Set the published reason to explain a hold or fault. Sample freshness follows [GRAPH](../../docs/GRAPH.md).

For a planning estimate, divide headroom Wh by the upper measured total load W during comparable work. Display hours as a conditional estimate only when load is positive. Give future wind and sunlight zero credit. A station with 800 Wh left, 300 Wh reserved and a measured 100 W load would have 5 hours at that load. This is arithmetic for a test fixture. It is not a prediction for the vehicle.

## Prove it

Replay the thresholds in the supplied tests, then freeze the input, repeat the same stamp, advance the clock over suspend, and alternate levels every tick. Verify no premature upgrades or stale permissions. Unplug only the simulated telemetry feed during a mock study job and observe cancellation. Keep physical protection and independent monitoring in place. The budget limits software work and cannot guarantee power continuity.
