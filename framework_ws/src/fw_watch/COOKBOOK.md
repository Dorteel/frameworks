# fw_watch · Keep the host responsive

Build two small processes with no model or library dependencies. Follow [shared contracts](../../docs/CONTRACTS.md) and [stream rates](../../docs/GRAPH.md). Begin with deterministic fake files and a fake clock.

## probe → host/health · Health

Read `MemAvailable` from /proc/meminfo and multiply KiB by 1024. Measure available bytes with `shutil.disk_usage(state_root).free` after confirming the correct volume is mounted. Read the operator-selected CPU temperature sensor from a documented driver, verify its label and convert its documented units to °C. Select by identity on every boot. Do not assume a particular hwmon index. Stamp the oldest contributing reading. Missing sensor, mount mismatch, impossible temperature or a parse error gives `valid=false` and a terse reason. Publish every 2 s. Bound collection time and avoid polling a sleeping external drive.

## sentinel → host/mode · Mode

1. Subscribe to Health and `power/budget`. Cache only newer samples. Check age every second and on arrival. Publish STOP before receiving both. Apply the same rule to a stale or invalid input, unknown level, missing configuration or failed watchdog.
2. Load an operator-reviewed table for stop and warning thresholds for disk, RAM and temperature. Set these from measured workloads and platform limits. Reject reversed thresholds. For disk and memory, at or below stop yields 0 and at or below warning yields 1. For temperature reverse the comparisons. Otherwise the resource permits 3. Publish the minimum of all ceilings and Budget.level, including the limiting reason. Never let a model update thresholds.
3. Immediately publish a lower level. Require 30 continuous seconds of fresh, healthy evidence to raise the mode. Reset the timer on any drop in the proposed ceiling. Enforce expiry locally at each subscriber. The console displays both energy and host reasons.
4. Keep probes and desk in a separate service group from inference, decoding and study. Configure the OS supervisor to cap worker memory, CPU and task count and stop unresponsive workers after a bounded grace period. See [resource controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html). Keep shutdown under operator or existing host power management. Never depend on an LLM to protect hardware.

## Failure rehearsal

With a fake 3 from power, force a low-memory warning. Expect 1 immediately. Follow with a missing temperature. Expect 0. Restore only Health and leave Budget stale. Expect 0. Restore both and test recovery just before and after the hold. Kill sentinel in the simulator. Within 3 s of its last mode sample plus one worker check interval every consumer must stop admitting expensive work. Test disk exhaustion in a small disposable volume.
