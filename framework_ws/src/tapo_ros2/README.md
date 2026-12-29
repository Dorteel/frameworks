# Tapo Camera ROS 2 (Jazzy)

Two packages: `tapo_camera_interfaces` (typed ROS interfaces) and `tapo_camera` (Python node and launch). One independent process per camera. No credentials in source or ROS parameters. This is a prototype, not a hardware-verified release.

## Install on Ubuntu 24.04

Run from the repository's `framework_ws` directory. Colcon discovers both packages under `src/tapo_ros2/`. Use system Python for ROS; the existing pytapo venv is only used for historical API subprocesses.

```bash
source /opt/ros/jazzy/setup.bash
sudo apt install python3-opencv ros-jazzy-cv-bridge ffmpeg python3-yaml
rosdep install --from-paths src/tapo_ros2 --ignore-src -r -y
colcon build --packages-select tapo_camera_interfaces tapo_camera
source install/setup.bash
```

Ensure the tested pytapo installation remains in `~/ros2_ws/.venvs/tapo`. Override the YAML field `history_python` if using another path. If needed, create the venv with `python3 -m venv ~/ros2_ws/.venvs/tapo` and install with `~/ros2_ws/.venvs/tapo/bin/pip install pytapo`.

## Configuration and launch

Both cameras are enabled in `tapo_camera/config/cameras.yaml` with their known IP addresses and usernames. Stream2/TCP is the default for both; change the YAML if needed.

From `framework_ws`, run once:

```bash
python3 src/tapo_ros2/setup_credentials.py
```

This prompts for the shared TP-Link cloud password and both local passwords, then saves them in `~/.config/tapo_ros2/credentials.yaml` with mode 0600. No secrets are included in source. For a different cloud account per camera, add `cloud_password` inside its entry in that private file. Existing TAPO1_* and TAPO2_* environment variables override the file when set.

Then, in a sourced ROS terminal:

```bash
ros2 launch tapo_camera cameras.launch.py
```

The launch file prefers `~/.config/tapo_ros2/cameras.yaml` if present; otherwise it loads the installed package configuration. Copy the packaged YAML to that location for edits without rebuilding. Optional `config:=/path/to/cameras.yaml` and `credentials:=/path/to/credentials.yaml` override the defaults. Add a camera entry and corresponding credentials to expand the system; `enabled: false` skips a camera. Each enabled camera gets its own process, namespace and output directory. Stop other RTSP clients when testing. Only one capture connection per node. The previous gscam node is not needed. Rotate previously exposed passwords before long-term use.

## API (prefix /room/camera1 or /room/camera2)

| Relative endpoint | Type | Function |
|---|---|---|
| image_raw | sensor_msgs/msg/Image | live BGR images, best-effort sensor QoS |
| replay/image_raw | sensor_msgs/msg/Image | replay frames, separate from live |
| get_frame | GetFrame service | latest fresh image |
| save_frame | SaveFrame service | JPEG to camera-specific directory |
| set_stream | std_srvs/srv/SetBool | enable/disable local RTSP capture; does not change SD recording |
| status | std_srvs/srv/Trigger | live capture health |
| history/list | ListRecordings service | raw JSON recording index by date |
| history/download | Download action | timestamp interval to local MP4, cancellation and status |
| motor/move_relative | MoveRelative action | relative pan/tilt command acknowledgement |
| record | Record action | save live decoded frames to local MP4, cancellation and elapsed feedback |
| replay | Replay action | publish saved video frames, speed control and cancellation |

Custom types are in `tapo_camera_interfaces`. Subscribe normally using ROS subscriptions, no subscription service needed. Use `rqt_image_view` to view either topic. Example commands in a second sourced terminal:

```bash
ros2 topic hz /room/camera1/image_raw
ros2 topic hz /room/camera2/image_raw
ros2 service call /room/camera1/status std_srvs/srv/Trigger '{}'
ros2 service call /room/camera1/get_frame tapo_camera_interfaces/srv/GetFrame '{max_age_seconds: 2.0}'
ros2 service call /room/camera1/save_frame tapo_camera_interfaces/srv/SaveFrame '{filename: snapshot.jpg, max_age_seconds: 2.0}'
ros2 service call /room/camera1/history/list tapo_camera_interfaces/srv/ListRecordings "{date: '$(date +%Y%m%d)'}"
ros2 action send_goal /room/camera1/record tapo_camera_interfaces/action/Record '{duration_seconds: 10.0, filename: live.mp4}' --feedback
ros2 action send_goal /room/camera1/replay tapo_camera_interfaces/action/Replay '{filename: live.mp4, speed: 1.0}' --feedback
```

For download, use actual Unix start/end timestamps from history/list (replace the shell variables with values from the index):

```bash
ros2 action send_goal /room/camera1/history/download tapo_camera_interfaces/action/Download "{start_time: $START, end_time: $END, filename: history.mp4}" --feedback
```

Files are under `~/tapo_recordings/camera1/` or `camera2/`. Existing filenames are not overwritten. Replay is local file playback onto a ROS topic, not a GUI player. `ffplay` can play the downloaded MP4 independently. History download uses the pytapo constructor/downloader pattern that worked on the first C220; maximum request interval one hour, default timeout five minutes. Download feedback is a heartbeat, not a percentage. Recording uses sampled frames at nominal 10 Hz, may duplicate frames, and does not include audio. Downloaded footage may contain audio. Live and replay stamps are ROS receipt/playback times, not camera capture timestamps. SD recording schedule, SD deletion, absolute PTZ positioning, historical frame-at-time and synchronized cross-camera replay are not implemented. Raw recording index is intentionally preserved for firmware compatibility. No direct SD filesystem browsing. Camera privacy and retention are managed by the owner; avoid exposing ROS image topics to untrusted networks.

## Tests

Run `bash src/tapo_ros2/test.sh` from `framework_ws`. Pure Python tests exercise validation and path safety; syntax compilation checks all nodes and launch files. ROS build, DDS behavior, decoding, historical downloads and simultaneous operation need on-device verification. Suggested smoke test: status + live frame for each device, query each index, download 30 seconds from each, replay both, verify cancellation, then record live from both.

## Relative motor control

```bash
ros2 action send_goal /room/camera1/motor/move_relative tapo_camera_interfaces/action/MoveRelative '{pan: 10, tilt: 0}' --feedback
ros2 action send_goal /room/camera2/motor/move_relative tapo_camera_interfaces/action/MoveRelative '{pan: 0, tilt: 10}' --feedback
```

Both axes use native pytapo relative movement units, with a conservative software limit of ±30 per command. Signs follow the camera API. Success means the API returned without error, not verified physical completion. Cancellation cannot stop a dispatched motor command. Management operations on the same camera are mutually exclusive; the two cameras run independently.
