from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="fw_library", executable="demo_catalog", namespace="demo"),
        Node(package="fw_home", executable="demo_coordinator", namespace="demo"),
    ])
