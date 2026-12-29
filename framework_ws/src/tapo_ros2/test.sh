#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/tapo_camera:${PYTHONPATH:-}"
python3 -m unittest discover -s tapo_camera/test -v
python3 -m compileall -q tapo_camera/tapo_camera tapo_camera/launch
