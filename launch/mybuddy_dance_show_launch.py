from launch.actions import DeclareLaunchArgument, GroupAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, PushRosNamespace

from launch import LaunchDescription

launch_args = [
    DeclareLaunchArgument(
        name="namespace",
        description="Robot namespace",
        default_value="",
    ),
    DeclareLaunchArgument(
        name="serial_port",
        description="Serial device path for MyBuddy",
        default_value="/dev/ttyAMA0",
    ),
    DeclareLaunchArgument(
        name="baud_rate",
        description="Serial baud rate for MyBuddy",
        default_value="115200",
    ),
    DeclareLaunchArgument(
        name="dance_pause_seconds",
        description="Pause between dance cycles",
        default_value="30",
    ),
]


def generate_launch_description():
    ld = LaunchDescription(launch_args)

    mybuddy_dance_show_node = Node(
        package="mybuddy-dance-show",
        executable="mybuddy_dance_show",
        emulate_tty=True,
        parameters=[
            {
                "serial_port": LaunchConfiguration("serial_port"),
                "baud_rate": LaunchConfiguration("baud_rate"),
                "dance_pause_seconds": LaunchConfiguration(
                    "dance_pause_seconds"
                ),
            }
        ],
    )

    namespace_launch_action = GroupAction(
        actions=[
            PushRosNamespace(LaunchConfiguration("namespace")),
            mybuddy_dance_show_node,
        ]
    )

    ld.add_action(namespace_launch_action)

    return ld
