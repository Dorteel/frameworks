# fw_voice

The `voice` node serves [Speak](../fw_interfaces/action/Speak.action) on `voice/speak`. Each goal takes one nonempty string up to 4,096 UTF-8 bytes and a deadline of 1–90 seconds. Audio is optional. See the [voice guide](../../docs/VOICE.md) for the Piper model and output device.

The isolated worker loads the Lessac voice with four CPU threads and writes a WAV into memory. The node sends the bytes to `aplay` on `FW_SPEAKER`. Text goes through standard input. No command interpreter sees it. The action reports synthesis and playback phases and returns OK only after the player exits successfully. Cancellation kills and reaps the current child. Sound already buffered on a device can finish.

Try the silent test with `FW_SPEAKER=null tools/voice.sh --audio --once "find pencil"`. Then test actual hardware at a comfortable volume. A printed answer followed by UNAVAILABLE points to the synthesis or output stage.
