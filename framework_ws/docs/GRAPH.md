# The ROS 2 graph

All names below are relative to namespace `/fw`. A node name doubles as its installed executable. Each row describes a **target** connection. The [lookup demo](../README.md) and [voice assistant](VOICE.md) run in separate namespaces. Both sides import types from `fw_interfaces`. Open the [schemas](../src/fw_interfaces/TYPES.md) and [operating rules](CONTRACTS.md) beside the owning cookbook.

## Topics

These four streams are replaceable samples. Use reliable, volatile, keep-last 1 for both publisher and subscribers. Check the original boot clock at receipt and again before each work unit. Reject out-of-order stamps. A newly connected process starts at STOP until fresh samples arrive.

| Topic | Message | Writer | Readers | Schedule and purpose |
|---|---|---|---|---|
| `power/energy` | Energy | [station](../src/fw_power/COOKBOOK.md) | governor, desk | Every 2 s, expire after 6 s. Display measured draw and generation, compute reserve. |
| `power/budget` | Budget | [governor](../src/fw_power/COOKBOOK.md) | sentinel, desk | Every 1 s, expire after 3 s. Publish the station ceiling even on sensor loss. |
| `host/health` | Health | [probe](../src/fw_watch/COOKBOOK.md) | sentinel, desk | Every 2 s, expire after 6 s. Report temperature, available memory and storage. |
| `host/mode` | Mode | [sentinel](../src/fw_watch/COOKBOOK.md) | desk, coordinator, engine, catalog, tutor, runner, keeper | Every 1 s and immediately on a downgrade, expire after 3 s. Each reader independently stops expensive work on loss. |

## Atlas demo

Launch under `/atlas`. The [presence](../src/fw_presence/COOKBOOK.md) terminal publishes `voice/state` as `std_msgs/msg/String` on changes with reliable, volatile, keep-last 1. It is for display only. The coordinator and catalog are the same demo executables as under `/demo`. Here the assistant also calls `ask`. All three voice actions use the ROS defaults.

| Action | Type | Server | Client | Outcome |
|---|---|---|---|---|
| `voice/listen` | Listen | [ears](../src/fw_ears/COOKBOOK.md) | presence | One transcript or EMPTY within 1–40 s. |
| `voice/ask` | Ask | [assistant](../src/fw_assistant/COOKBOOK.md) | presence | Cited lookup or optional local chat within 1–35 s. |
| `voice/speak` | Speak | [voice](../src/fw_voice/COOKBOOK.md) | presence | Synthesize and play a reply within 1–90 s. |

## Services

Use these for bounded reads and small durable writes. Only the listed clients should have permission to send requests.

| Service | Type | Server | Clients | Outcome |
|---|---|---|---|---|
| `library/search` | Search | [catalog](../src/fw_library/COOKBOOK.md) | coordinator, desk, tutor | Return exact source locations and short evidence. |
| `memory/record` | Record | [journal](../src/fw_memory/COOKBOOK.md) | coordinator | Make one task attempt durable. |
| `memory/assess` | Assess | [journal](../src/fw_memory/COOKBOOK.md) | desk | Store an operator verdict and correction. |
| `memory/recall` | Recall | [journal](../src/fw_memory/COOKBOOK.md) | coordinator, tutor, desk | Read recent experience and active guidance. |
| `memory/stage` | Stage | [journal](../src/fw_memory/COOKBOOK.md) | tutor | Put a tested candidate into the review queue. |
| `memory/review` | Review | [journal](../src/fw_memory/COOKBOOK.md) | desk | Activate, reject or retire one lesson. |
| `field/log` | LogEntry | [ledger](../src/fw_field/COOKBOOK.md) | desk | Append an operator observation. |
| `field/read` | ReadField | [ledger](../src/fw_field/COOKBOOK.md) | coordinator, desk | Fetch dated evidence and stock totals. |

## Actions

ROS generates the underlying goal, result and cancel services plus feedback and status topics for each action. Use one ActionClient per endpoint per client and one ActionServer per owner. Keep the ROS defaults on both ends. Implement the job, feedback and cancellation rules in [CONTRACTS](CONTRACTS.md).

| Action | Type | Server | Clients | Outcome |
|---|---|---|---|---|
| `ask` | Ask | [coordinator](../src/fw_home/COOKBOOK.md) | desk | One grounded answer or a reason for abstention. |
| `home/infer` | Infer | [engine](../src/fw_home/COOKBOOK.md) | coordinator, tutor | Generate text under one fixed profile. |
| `library/index` | Index | [catalog](../src/fw_library/COOKBOOK.md) | desk | Convert a bounded batch of local sources into searchable passages. |
| `workshop/check` | Check | [runner](../src/fw_workshop/COOKBOOK.md) | tutor, desk | Reproduce an isolated test run and return the evidence digest. |
| `school/study` | Study | [tutor](../src/fw_school/COOKBOOK.md) | desk | Compare a proposed lesson or code change against a frozen baseline. |
| `vault/snapshot` | Snapshot | [keeper](../src/fw_vault/COOKBOOK.md) | desk | Create or independently verify a backup. |

`fw_interfaces` and `fw_bringup` have no runtime nodes of their own. The demo uses `/demo/catalog`, `/demo/coordinator` and `/demo/desk` with only `/demo/library/search` and `/demo/ask`. Their executable names carry a `demo_` prefix. Standard discovery, logging, parameters and generated action transport are middleware facilities. Add no separate publishers for them. Disable remote parameter mutation and private logging in field builds.
