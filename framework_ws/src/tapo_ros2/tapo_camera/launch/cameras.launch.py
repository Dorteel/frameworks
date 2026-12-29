from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from tapo_camera.config import camera_specs


def nodes(context):
    specs = camera_specs(*(LaunchConfiguration(name).perform(context) for name in ('config', 'credentials')))
    return [Node(package='tapo_camera', executable='camera_node', namespace=namespace,
                 name='camera', parameters=[params], additional_env=env, output='screen')
            for namespace, params, env in specs]


def generate_launch_description():
    local = Path.home() / '.config/tapo_ros2'
    default_config = local / 'cameras.yaml'
    if not default_config.exists():
        default_config = Path(get_package_share_directory('tapo_camera')) / 'config/cameras.yaml'
    return LaunchDescription([
        DeclareLaunchArgument('config', default_value=str(default_config)),
        DeclareLaunchArgument('credentials', default_value=str(local / 'credentials.yaml')),
        OpaqueFunction(function=nodes),
    ])
