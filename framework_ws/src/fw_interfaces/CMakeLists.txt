cmake_minimum_required(VERSION 3.16)
project(fw_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Energy.msg"
  "msg/Budget.msg"
  "msg/Health.msg"
  "msg/Mode.msg"
  "msg/Hit.msg"
  "msg/Trial.msg"
  "msg/Lesson.msg"
  "msg/Entry.msg"
  "srv/Search.srv"
  "srv/Record.srv"
  "srv/Assess.srv"
  "srv/Recall.srv"
  "srv/Stage.srv"
  "srv/Review.srv"
  "srv/LogEntry.srv"
  "srv/ReadField.srv"
  "action/Ask.action"
  "action/Listen.action"
  "action/Speak.action"
  "action/Infer.action"
  "action/Index.action"
  "action/Check.action"
  "action/Study.action"
  "action/Snapshot.action"
)
ament_export_dependencies(rosidl_default_runtime)
install(FILES TYPES.md DESTINATION share/${PROJECT_NAME})
install(FILES COOKBOOK.md DESTINATION share/${PROJECT_NAME})
ament_package()
