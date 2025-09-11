from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    return LaunchDescription([
        # Declare launch arguments
        DeclareLaunchArgument(
            'connection_string',
            default_value='udp:0.0.0.0:14550',
            description='MAVLink connection string (e.g., udp:0.0.0.0:14550, serial:/dev/ttyUSB0:57600)'
        ),
        DeclareLaunchArgument(
            'connection_timeout',
            default_value='10.0',
            description='Connection timeout in seconds'
        ),
        DeclareLaunchArgument(
            'publish_rate',
            default_value='10.0',
            description='GPS publish rate in Hz'
        ),
        DeclareLaunchArgument(
            'frame_id',
            default_value='gps',
            description='Frame ID for GPS messages'
        ),
        
        # MAVLink GPS Node
        Node(
            package='mavlink_gps_bridge',
            executable='mavlink_gps_node',
            name='mavlink_gps_node',
            output='screen',
            parameters=[{
                'connection_string': LaunchConfiguration('connection_string'),
                'connection_timeout': LaunchConfiguration('connection_timeout'),
                'publish_rate': LaunchConfiguration('publish_rate'),
                'frame_id': LaunchConfiguration('frame_id'),
            }],
            respawn=True,
            respawn_delay=2,
        )
    ])