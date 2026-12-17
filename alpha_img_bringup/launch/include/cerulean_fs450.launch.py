import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    robot_name = 'alpha_img'
    robot_bringup = robot_name + '_bringup'

    param_config = os.path.join(
        get_package_share_directory(robot_bringup),
        'config',
        'sensors',
        'cerulean_fs450.yaml'
    )

    def fs450(unit):
        # Topics are private to the node: /alpha_img/<unit>/profile, range, detection
        # and scan, so two units do not collide.
        return Node(
            package='cerulean_omniscan450fs_driver',
            executable='omniscan450fs_driver',
            name=unit,
            namespace=robot_name,
            output='screen',
            parameters=[param_config],
        )

    return LaunchDescription([
        fs450('fs450_port'),
        # fs450('fs450_stbd'),
    ])
