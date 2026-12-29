#!/usr/bin/env bash
# Run as your normal user. Only optional model setup uses the network.
set -eo pipefail
cd "$(dirname "$0")/.."
case "${1:-build}" in
  build)
    source /opt/ros/jazzy/setup.bash
    colcon build --parallel-workers 2 --packages-up-to fw_bringup
    source install/setup.bash
    python3 tools/check.py --bindings
    ;;
  chat)
    command -v ollama >/dev/null || { echo "Install and start Ollama first. See docs/VOICE.md" >&2; exit 1; }
    OLLAMA_HOST=127.0.0.1:11434 ollama pull qwen3:4b-instruct
    ;;
  audio)
    umask 077
    dir=${FW_AUDIO_HOME:-"$HOME/.local/share/framework-voice"}
    [[ "$dir" = /* ]] || { echo "Use an absolute FW_AUDIO_HOME" >&2; exit 1; }
    for tool in curl sha256sum arecord aplay; do
      command -v "$tool" >/dev/null || { echo "Missing $tool. See docs/VOICE.md" >&2; exit 1; }
    done
    mkdir -p "$dir"
    python3 -m venv "$dir/venv"
    "$dir/venv/bin/python" -I -m pip install --no-cache-dir --only-binary=:all: \
        pywhispercpp==1.5.3 piper-tts==1.4.2
    tmp=$(mktemp "$dir/.download.XXXXXXXX")
    trap 'rm -f -- "$tmp"' EXIT
    fetch() {
      local url=$1 digest=$2 path="$dir/${1##*/}"
      if [[ -f "$path" ]] && echo "$digest  $path" | sha256sum --check --status; then
        return
      fi
      curl --proto '=https' -fLsS --retry 3 --max-time 600 -o "$tmp" "$url"
      echo "$digest  $tmp" | sha256sum --check
      mv "$tmp" "$path"
    }
    voice=https://huggingface.co/rhasspy/piper-voices/resolve/b35e8d70c72a6e090b48d2886a80bce91d8a9593/en/en_US/lessac/medium/en_US-lessac-medium.onnx
    fetch "$voice" 5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f
    fetch "$voice.json" efe19c417bed055f2d69908248c6ba650fa135bc868b0e6abb3da181dab690a0
    fetch https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.en.bin \
      921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f
    echo "Audio ready in $dir"
    ;;
  *) echo "Usage: $0 [build|audio|chat]" >&2; exit 2 ;;
esac
