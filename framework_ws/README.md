# framework_ws

A ROS 2 workshop for a human and a small local language model working offline. Start by finding an object in a two-line notebook. Finish by teaching the model how to test a proposed improvement, show the evidence to its operator and recover the previous version.

**What runs today** — Sixteen workshop packages including an optional voice assistant, the shared interface bindings, a synthetic catalog, a cancellable lookup action, a terminal client, a pure power-budget function and tests. The demo needs no external model, station, network connection or personal library.

**What the apprentice builds** — The field nodes, local model backend, real media adapters, sensors, journal, isolated test runner and recovery system are recipes. No operating thresholds have been set for a real installation. This repository does not control power equipment or provide a qualified life-safety system.

## Talk to Atlas

Run `tools/setup_voice.sh` then `tools/voice.sh --once "Where is the spare pencil?"` on a ROS 2 Jazzy system. Follow the [voice setup and controls](docs/VOICE.md) for microphone input, spoken replies, the “Hey Atlas” wake phrase and optional local chat.

The four packages handle [capture and transcription](src/fw_ears/COOKBOOK.md), [conversation](src/fw_assistant/COOKBOOK.md), [speech output](src/fw_voice/COOKBOOK.md) and [interaction state](src/fw_presence/COOKBOOK.md).

## Run the first lookup

Use Bash with Ubuntu 24.04, ROS 2 Jazzy, colcon, CMake, Python 3, pytest, ament_cmake, ament_cmake_python, ament_cmake_pytest, rosidl_default_generators/runtime, action_msgs, rclpy, launch_ros and ros2launch provisioned. Use a fresh terminal in this directory.

```bash
source /opt/ros/jazzy/setup.bash
python3 tools/check.py
colcon build --parallel-workers 2
source install/setup.bash
python3 tools/check.py --bindings
colcon test --parallel-workers 2
colcon test-result --verbose
bash tools/smoke.sh
python3 tools/interrupt.py
```

The interruption test runs the coordinator without a catalog in a temporary namespace and checks rejection, cancellation, recovery and timeout. The smoke test launches the servers on localhost, asks for a pencil and a compass, checks the responses and closes the servers. Expect the following lines, with a full edition digest after the line number.

```text
OK The spare pencil is in the blue drawer.
Practice notebook line 1 97b78240…
EMPTY No matching passage.
```

To explore, source the same environment in two terminals. Set `export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=67` in both, choosing an unused domain. Start `ros2 launch fw_bringup demo.launch.py` in one. In the other run `ros2 run fw_console demo_desk folding map --ros-args -r __ns:=/demo`. Use search words, since this first version requires every word to occur in the same line. Stop launch with Ctrl+C. If discovery fails, inspect `log/demo.log`, matching domains and local DDS permissions.

## The implementation path

Read [the apprentice's first session](docs/APPRENTICE.md) before writing code. For each task load one cookbook, the matching [graph rows](docs/GRAPH.md), [type definitions](src/fw_interfaces/TYPES.md) and [shared rules](docs/CONTRACTS.md). Leave the rest on disk until needed.

| Step | Package recipe | Demonstrate before moving on |
|---|---|---|
| 1 | [fw_interfaces](src/fw_interfaces/COOKBOOK.md) | Round-trip the wire types and locate each owner. |
| 2 | [fw_library](src/fw_library/COOKBOOK.md) | Find a passage, verify its exact location, abstain on a miss. |
| 3 | [fw_power](src/fw_power/COOKBOOK.md) | Replay stale station readings and preserve a reserve. |
| 4 | [fw_watch](src/fw_watch/COOKBOOK.md) | Stop heavy work on host stress or missing telemetry. |
| 5 | [fw_field](src/fw_field/COOKBOOK.md) | Balance supplies, observations, reminders and waypoints offline. |
| 6 | [fw_memory](src/fw_memory/COOKBOOK.md) | Retain a corrected trial and retire a lesson. |
| 7 | [fw_console](src/fw_console/COOKBOOK.md) | Keep lookup and human decisions usable with the model down. |
| 8 | [fw_home](src/fw_home/COOKBOOK.md) | Swap the example for bounded local inference with citations. |
| 9 | [fw_vault](src/fw_vault/COOKBOOK.md) | Restore known data on a clean spare drive. |
| 10 | [fw_workshop](src/fw_workshop/COOKBOOK.md) | Test one proposed function in a disposable guest. |
| 11 | [fw_school](src/fw_school/COOKBOOK.md) | Compare a lesson with the baseline on unseen tasks. |
| 12 | [fw_bringup](src/fw_bringup/COOKBOOK.md) | Qualify replay and field profiles one dependency at a time. |

Use fixtures for later dependencies. Keep the demo runnable as you go. The graph below shows the intended flow once implemented.

```mermaid
flowchart LR
  H[Human] <--> D[Desk]
  D --> C[Coordinator]
  C <--> E[Local model]
  C <--> L[Media catalog]
  C --> F[Field ledger]
  D -->|Corrections and decisions| J[Journal]
  C -->|Attempt| J
  J -->|Active guidance| C
  J -->|Assessed failure| T[Tutor]
  T <--> E
  T <--> R[Isolated evaluator]
  T -->|Tested proposal| J
  T -->|Review receipt| D
  P[Station and host readings] --> S[Workload ceiling]
  S --> C
  S --> T
  D --> V[Verified snapshots]
```

## Before leaving network coverage

Use the [printable field guide](docs/FIELD_GUIDE.md). A working demo says nothing about your actual battery, cooling, driver stack or backup media. Keep private data and hardware settings outside this public tree. Package metadata uses a placeholder maintainer and leaves licensing undecided for the owner.
