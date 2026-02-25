"""
File: sim.launch.py
Project: Lab 3 : Locomotion & Sensing
File Created: Saturday, 21st February 2026 6:42:18 PM
Author: Eyiram Gaze
Email: eyiram.gaze@ashesi.edu.gh
Version: 1.0.0
Brief: <<brief>>
-----
Last Modified: Tuesday, 24th February 2026 8:56:28 PM
Modified By: Eyiram Gaze
-----
Copyright ©2026 Eyiram Gaze
"""

from os.path import join

from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

from launch import LaunchContext, LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, IncludeLaunchDescription

from launch.substitutions import Command, LaunchConfiguration
import os
import xacro

def generate_launch_description():
    world_pkg = FindPackageShare('ashbot_world').find('ashbot_world')
    description_pkg = FindPackageShare('robot_description').find('robot_description')
    bringup_pkg = FindPackageShare('bringup_pkg').find('bringup_pkg')

    bridge_params = join(bringup_pkg, "config", "gz_bridge.yaml")
    description_xacro = os.path.join(description_pkg, 'urdf', 'autobot.urdf.xacro')
    robot_description = xacro.process_file(description_xacro).toxml()

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}],
        output='screen'
    )

    ## adding controller
    controller_type = LaunchConfiguration('controller_type')
    declare_control_arg = DeclareLaunchArgument(
        'controller_type',
        default_value = 'pid_wall_follower',
        description = 'Choose which wall following controller to run'
    )

    controller = Node(
        package= 'wall_follower',
        executable = controller_type,
        name = 'wall_follower',
        output = 'screen',
        emulate_tty = True
    )

    world = 'wall_arena.world'
    # world = 'empty.world'
    # world = 'guided_maze.world'
    
    world_file = os.path.join(world_pkg, 'worlds', world)

    gazebo = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory('ros_gz_sim'), 
                    'launch', 
                    'gz_sim.launch.py')]),
                    
                    launch_arguments={'gz_args': f'-r -v4 {world_file}', 'on_exit_shutdown': 'true'}.items()
             )

    spawn = Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', 'robot_description',
                '-name', 'autobot'
            ],
            output='screen'
        )

    # TODO:Should be removed after testing
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen'
    )

    gz_ros_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "--ros-args",
            "-p",
            f"config_file:={bridge_params}",
        ],
    )

    joint_broadcaster_spawn = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_broad"],
        output="screen",
    )

    dif_drive_spawn = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_cont"],
        output="screen",
    )
    
    return LaunchDescription([
        declare_control_arg,
        gazebo,
        robot_state_publisher,
        spawn,
        gz_ros_bridge,
        # controller,
        joint_broadcaster_spawn,
        dif_drive_spawn,
        # rviz,
    ])
    
    
    
    