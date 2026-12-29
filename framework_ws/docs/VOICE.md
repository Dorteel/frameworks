# Atlas voice assistant

Atlas is an English, turn-based ROS 2 assistant for Ubuntu 24.04. Start with the two-line practice notebook, add speech, then connect a local language model for conversation. The keyboard path works without a microphone, model downloads or a chat server.

## First answer

Start in a fresh Bash shell with [ROS 2 Jazzy](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) installed. Run all commands from `framework_ws`. Use the system Python 3.12 environment. Install any missing prerequisites once.

```bash
sudo apt install build-essential cmake python3-colcon-common-extensions python3-pytest \
  ros-jazzy-ament-cmake-python ros-jazzy-ament-cmake-pytest ros-jazzy-rosidl-default-generators \
  ros-jazzy-ros-base ros-jazzy-launch-ros ros-jazzy-ros2launch ros-jazzy-std-msgs
./tools/setup_voice.sh
./tools/voice.sh --once "Where is the spare pencil?"
```

Expect “The spare pencil is in the blue drawer.” and a citation to Practice notebook line 1. For an interactive terminal, run `./tools/voice.sh`. Try `find map` and `find compass`. A missing item returns “No matching passage.” Only the two synthetic entries are searchable. The setup builds the dependencies of `fw_bringup` and checks the workspace. It skips unrelated camera hardware and training environments.

## Enable speech

```bash
sudo apt install alsa-utils python3-venv curl
./tools/setup_voice.sh audio
./tools/voice.sh --audio
```

Press Enter at the prompt, then say “Where is the spare pencil?” Wait for the reply. A typed question in this mode also gets a spoken answer. Use `./tools/voice.sh --wake` for hands-free operation.

| Control | Effect |
|---|---|
| Enter at idle in audio mode | Capture one question and stop on silence. |
| `/wake` at idle in audio mode | Start repeated microphone capture. |
| “Hey Atlas, find map” | Ask in one utterance while hands-free. |
| “Hey Atlas” alone | Wait for the listening indicator, then ask once. |
| Enter during a turn | Interrupt, discard that line and pause automatic capture. |
| `/quit` or Ctrl+C | Exit the launcher and its ROS processes. |

Hands-free mode transcribes audible speech locally **before** checking the phrase. It uses Whisper for phrase recognition, so there are pauses during transcription and playback. It cannot hear a spoken interruption over its own reply. Enter works during playback. Models load per turn. Prefer Enter-to-talk in noisy areas or when others are nearby.

The audio installer creates a separate virtual environment under `~/.local/share/framework-voice`, installs [pywhispercpp](https://github.com/absadiki/pywhispercpp) and [Piper](https://github.com/OHF-Voice/piper1-gpl), then verifies pinned [Whisper tiny.en](https://huggingface.co/ggerganov/whisper.cpp) and [Lessac medium](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) files by SHA-256. The three model files total about 141 MB, plus the Python environment. Check model and software terms before redistributing. Run the installer while online, as your normal user. Once prepared, keyboard and speech modes work offline.

## Add open-ended conversation

Optional. Install [Ollama](https://docs.ollama.com/linux) separately and start its service locally. For offline use, configure [local-only operation](https://docs.ollama.com/faq) with `OLLAMA_NO_CLOUD=1` on the **server**. While connected, download the [Qwen3 4B instruct model](https://ollama.com/library/qwen3:4b-instruct). Allow several GB of additional disk space.

```bash
./tools/setup_voice.sh chat
FW_CHAT_MODEL=qwen3:4b-instruct ./tools/voice.sh --audio
```

Ask “Explain a ROS action in two sentences.” Then ask “Give me an example.” Atlas keeps up to four chat pairs in memory for the running session. Restart to clear them. For text-only chat omit `--audio`. For hands-free chat replace it with `--wake`. With no `FW_CHAT_MODEL`, Atlas offers greetings and notebook lookups only.

The chat client uses the [chat-completions API](https://docs.ollama.com/api/openai-compatibility) on `127.0.0.1:11434`. Use `FW_CHAT_PORT` and `FW_CHAT_MODEL` together for another compatible local server. Explicit phrases like “find”, “look up” and “where is” always search the notebook. Chat answers have no notebook citations. Atlas does not run shell commands, train adapters, control cameras or persist a personal profile.

## Devices and troubleshooting

| Setting or symptom | What to do |
|---|---|
| Wrong audio device | List inputs with `arecord -L` and outputs with `aplay -L`. Try `FW_MIC=default FW_SPEAKER=default ./tools/voice.sh --audio` with your own ALSA names. |
| Missed words or noise triggers | Try `FW_MIC_THRESHOLD=250` for quiet speech, or raise it above the default 450 for noise. Valid range is 1–32767. |
| Different model directory | Export an absolute `FW_AUDIO_HOME` before both installation and launch. |
| UNAVAILABLE | Check `log/atlas.log`, the device names and the audio files. If only chat fails, verify the server and model with `ollama list`. |
| BUSY or TIMEOUT | Run one desk per domain. Check for an existing launcher or a slow model. Change `ROS_DOMAIN_ID` from 68 to an unused local domain. |
| INVALID | Use 1–1,024 UTF-8 bytes for questions and up to 256 bytes for lookup terms. |

## Data and access

Use a trusted single-user demo host with synthetic content. The launcher limits automatic discovery to localhost. Local ROS peers can still request capture or playback, read transcripts including non-matching wake attempts, and access replies. Actions retain results for 30 seconds in the voice workers. The desk prints accepted questions, answers and citations to the terminal. The assistant makes no recording files and stores no chat database. Check separate model server logging and terminal history. Follow the [workspace isolation rules](CONTRACTS.md) before private use. This demo has no field power governor or authenticated operator checks.

## Verify the installation

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
colcon test --packages-select fw_ears fw_assistant fw_voice fw_presence --return-code-on-test-failure
colcon test-result --verbose
python3 tools/voice_smoke.py
# Optional after audio setup, with ffmpeg installed
python3 tools/voice_smoke.py --audio
```

The keyboard test uses a loopback stub to check multi-turn chat without a model server. The audio test synthesizes a question, feeds a temporary simulated recorder, runs real transcription, checks the cited answer, plays through ALSA's null output, interrupts the next listen and checks recovery on a miss. It needs no physical audio device. A live microphone and speaker check is still needed on the target machine.

See the [graph](GRAPH.md) for action names. To run components separately, source the same environment in two shells, export `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=68` in both and launch `ros2 launch fw_bringup voice.launch.py audio:=true` in one. In the other run `ros2 run fw_presence presence --audio --ros-args -r __ns:=/atlas`. Stop both processes when finished.
