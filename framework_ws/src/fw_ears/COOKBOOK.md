# fw_ears

The `ears` node serves one [Listen](../fw_interfaces/action/Listen.action) goal at a time on `voice/listen`. The [voice guide](../../docs/VOICE.md) covers installation and the audio test. The server opens ALSA only during a goal. Keep it off an untrusted graph. A ROS client with access can request microphone capture.

The capture loop reads 20 ms frames, retains up to 300 ms of leading audio and waits up to five seconds for activity. Set `FW_MIC_THRESHOLD` in signed 16-bit RMS units. After 800 ms of quiet or 12 seconds of buffered audio it closes the recorder. Fewer than six active frames return EMPTY. One isolated Python child converts the PCM to floating point and runs Whisper. It never needs a Hub model ID. The terminal checks the wake phrase after transcription.

To debug, exercise the fixture first. If the fixture works and live input stays empty, inspect `arecord -L`, select `FW_MIC` and lower the threshold. Continuous noise may need a higher threshold. Recheck cancellation while waiting for speech.
