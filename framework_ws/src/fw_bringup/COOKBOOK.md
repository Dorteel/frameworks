# fw_bringup · Assemble the system gradually

This is a launch package. It owns no ROS node or custom endpoint. The supplied [demo launch](launch/demo.launch.py) starts two synthetic servers. Start desk separately or use [the smoke test](../../tools/smoke.sh). The remaining profiles are implementation exercises.

## Compose without surprises

1. Keep `demo.launch.py` permanently offline and synthetic. For each new profile create a separate launch file. Use `launch_ros.actions.Node` with package, executable and namespace. Names in the [graph](../../docs/GRAPH.md) are relative. Install scripts through the package's CMakeLists and add each launched package as an exec_depend here. Never place private launch values in the repository.
2. Build `replay.launch.py` under `/replay`. Start station with a fake clock and CSV adapter, governor, probe with mock readings, sentinel and desk. Add catalog, ledger and journal with disposable stores. Start coordinator and a fake engine only after testing STOP. Use test doubles for runner and keeper. No devices, production mounts or field credentials in replay.
3. Build `field.launch.py` under `/fw`. Validate a private configuration manifest before spawning. Require an explicit selection of field mode. Map each process to an isolated identity with [enforced permissions](../../docs/CONTRACTS.md). Provision keys offline and test certificate dates at the actual host clock. A missing required setting must disable the affected capability and display the reason. Never fall back from real telemetry to simulated permission.
4. Launch by dependency groups using readiness checks with bounded deadlines. First station, governor, probe, sentinel and desk. Then ledger, journal and catalog. Then coordinator and engine. Finally keeper, runner and tutor only when provisioned. Check live sample age and actual service availability before dispatch. The order of process creation does not guarantee readiness.
5. Let a host supervisor bound worker resources and restart attempts. After three failures in ten minutes leave that component down and show its last safe diagnostic. Keep recovery and the console independent. On shutdown stop admitting work, cancel children, flush writers, verify receipts, stop compute, then stop monitoring last. Never restart an interrupted task automatically.

## Private configuration inventory

| Owner | Required configuration |
|---|---|
| power, watch | adapter and source identities, units, station limits in Wh, sensor labels, disk mount, warning and stop bands |
| library, field, memory | read-only collection roots, limits, supported extractors, unit registry, data roots, retention and privacy |
| home, school, workshop | runtime and model digests, enabled profiles, registered skills and suites, immutable evaluator, isolation settings, background and maintenance lock paths |
| console, vault | operator identity, protected receipt roots, trusted volume IDs, backup sets and known-good release manifests |

Validate units and identities before launch. Resolve registry aliases locally. Do not pass keys or personal records in command arguments. Keep package names and the executable inventory aligned with the [cookbooks](../../README.md).

## Commissioning matrix

| Stimulus | Observable pass condition |
|---|---|
| Cold boot, no link, no weights | Desk and direct search available when mode permits. Engine clearly unavailable. |
| Frozen station or probe, delayed mode | No new heavy work. Existing workers release compute within expiry plus one check. |
| Cancel during indexing or study | Only committed files remain. No automatic lesson activation. |
| Untrusted ROS client or changed candidate | Protected endpoint or report rejected. |
| Database full, old schema or wrong target | Explicit failure and prior state retained. |
| Prior release on replacement disk | Known question, record and evidence digest reproducible without the network. |

Keep a dated offline record of actual results, limits and recovery time. Passing the demo qualifies only the wiring.
