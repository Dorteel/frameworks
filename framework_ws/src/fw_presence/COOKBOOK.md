# fw_presence

The `presence` terminal runs in the foreground to own keyboard interrupts. It is the only component that starts a turn in the [voice launcher](../../tools/voice.sh). Run the [voice smoke tests](../../docs/VOICE.md) to check a successful answer, interruption and recovery.

The desk calls Listen, Ask and Speak in order. It publishes only short labels on `voice/state`. The microphone is closed during a reply. In wake mode, a leading “Hey Atlas” admits the text that follows. A bare wake phrase opens one follow-up capture. An empty capture resumes waiting. Enter during a turn requests cancellation and pauses hands-free mode. The terminal reserves slash commands for typed input.

The shared runtime admits one goal per server, polls monotonic deadlines, propagates child cancellation and bounds result retention to 30 seconds. Node executors keep servicing ROS callbacks while a worker waits. An interrupted client waits up to one second for completion. If a node goes away, a local interrupt cannot prove remote cancellation.
