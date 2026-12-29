#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
umask 077
source /opt/ros/jazzy/setup.bash
[[ -f install/setup.bash ]] || { echo "Run tools/setup_voice.sh first" >&2; exit 1; }
source install/setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-68}
export PYTHONUNBUFFERED=1
export ROS_LOG_DIR=${ROS_LOG_DIR:-"$PWD/log/ros"}
audio=false
for opt in "$@"; do
  case "$opt" in
    --audio|--wake) audio=true ;;
  esac
done
if [[ $audio == true ]]; then
  dir=${FW_AUDIO_HOME:-"$HOME/.local/share/framework-voice"}
  for file in venv/bin/python ggml-tiny.en.bin en_US-lessac-medium.onnx{,.json}; do
    [[ -f "$dir/$file" ]] || { echo "Run tools/setup_voice.sh audio first" >&2; exit 1; }
  done
fi
mkdir -p log
env --default-signal=INT ros2 launch fw_bringup voice.launch.py audio:="$audio" >log/atlas.log 2>&1 &
launcher=$!
trap 'kill -INT "$launcher" 2>/dev/null || true; wait "$launcher" || true' EXIT
python3 -m fw_presence.node "$@" --ros-args -r __ns:=/atlas
