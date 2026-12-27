# fw_interfaces · Teach the system one vocabulary

**Starting point** — All 8 messages, 8 services and 6 actions are supplied. This package generates bindings and has no node. Read [TYPES](TYPES.md) for all field definitions, [GRAPH](../../docs/GRAPH.md) for publishers, consumers and purposes, and [CONTRACTS](../../docs/CONTRACTS.md) for validation.

## First experiment

1. Build `colcon build --packages-select fw_interfaces` at workspace root. Source `install/setup.bash`. Run `ros2 interface show fw_interfaces/action/Ask`. Identify the question, returned evidence and progress fields. Compare with [Ask.action](action/Ask.action).
2. In Python, import `Hit` from `fw_interfaces.msg`, `Search` from `fw_interfaces.srv` and `Ask` from `fw_interfaces.action`. Make a `Search.Request(query="map", limit=1)`. A response contains a list of Hit objects even with one match. A generated type checks shape. The server still needs to reject zero as a limit.
3. Trace an Energy reading through Budget to Mode. Budget declares the four integer levels. For Mode reuse the Budget constants. Health and Energy have explicit validity flags. Never infer validity from a plausible number.
4. Trace a failed Trial through Assess and Recall to a pending Lesson. Keep trial IDs separate from evidence hashes. In Entry keep the physical unit beside the quantity. Teach the difference by writing two invalid requests and predicting which server will reject each.

## Changing a contract

First add a client test showing the missing behavior. Prefer a new versioned type and coordinated migration for breaking changes. Write one field per line with a bound on every string and sequence. A service has one `---` separator and an action has two. Register the relative filename in `rosidl_generate_interfaces`. For external types add the dependency to package.xml, find_package and the generator DEPENDENCIES. Keep node code in the consuming packages.

Update TYPES, GRAPH and affected recipes together. Rebuild consumers in a clean overlay. Round-trip a boundary example with `rclpy.serialization.serialize_message` and `deserialize_message`, verify the nested Hit survives, then run the offline checker and the demo. Avoid editing generated output in build or install.

The [Jazzy custom interface tutorial](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.rst) and [action tutorial](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Intermediate/Creating-an-Action.rst) are optional background.
