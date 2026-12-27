#!/usr/bin/env bash
# Run from the workspace after sourcing install/setup.bash.
set -eo pipefail
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-67}"
export PYTHONUNBUFFERED=1
mkdir -p log
env --default-signal=INT ros2 launch fw_bringup demo.launch.py > log/demo.log 2>&1 &
launcher=$!
trap 'kill -INT "$launcher" 2>/dev/null || true; wait "$launcher" || true' EXIT
lookup() {
    ros2 run fw_console demo_desk "$@" --ros-args -r __ns:=/demo
}
# Allow server discovery before exercising the service through the action.
hit=$(lookup pencil)
echo "$hit"
grep -Fq 'OK The spare pencil is in the blue drawer.' <<<"$hit"
grep -Fq 'Practice notebook line 1' <<<"$hit"
miss=$(lookup compass)
echo "$miss"
grep -Fq 'EMPTY No matching passage.' <<<"$miss"
