cmake_minimum_required(VERSION 3.8)
project(tapo_camera_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(sensor_msgs REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/GetFrame.srv" "srv/ListRecordings.srv" "srv/SaveFrame.srv"
  "action/Download.action" "action/Record.action" "action/Replay.action" "action/MoveRelative.action"
  DEPENDENCIES sensor_msgs)
ament_export_dependencies(rosidl_default_runtime)
ament_package()
