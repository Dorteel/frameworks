"""Do not start microphone or speaker servers unless audio is enabled."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    nodes = [('fw_library', 'demo_catalog'), ('fw_home', 'demo_coordinator'),
             ('fw_assistant', 'assistant'), ('fw_ears', 'ears'), ('fw_voice', 'voice')]
    actions = [DeclareLaunchArgument('audio', default_value='false')]
    for package, executable in nodes:
        options = {}
        if package in ('fw_ears', 'fw_voice'):
            options['condition'] = IfCondition(LaunchConfiguration('audio'))
        actions.append(Node(package=package, executable=executable, namespace='atlas',
                            on_exit=Shutdown(), **options))
    return LaunchDescription(actions)
