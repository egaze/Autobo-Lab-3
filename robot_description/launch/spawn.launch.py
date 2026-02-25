"""
File: spawn.launch.py
Project: Lab 3 : Locomotion & Sensing
File Created: Friday, 20th February 2026 10:04:32 PM
Author: Eyiram Gaze
Email: eyiram.gaze@ashesi.edu.gh
Version: 1.0.0
Brief: <<brief>>
-----
Last Modified: Friday, 20th February 2026 10:04:59 PM
Modified By: Eyiram Gaze
-----
Copyright ©2026 Eyiram Gaze
"""

import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, ExecuteProcess, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ros_gz_bridge.actions import RosGzBridge

def generate_launch_description():
    
    description_pkg_share = get_package_share_directory("robot_description")
    world_pkg_share = get_package_share_directory("robot_world_pkg")
    
    
    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            description_pkg_share, 'launch', 'rsp.launch.py'
        )]),
        launch_arguments={'use_sim_time' : 'true', 'sim_mode': 'true'}.items()
    )
    
    world_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            world_pkg_share, 'launch', 'world.launch.py'
        )]),
    )
    
    spawn_entity = Node(
        package='ros_gz_sim', 
        executable='create',
        arguments=[
            '-topic','robot_description',
            '-name', 'mybot',
            ],
            
            output='screen')
    
    vision_system = "camera"

    if vision_system != "none":
        bridge_params = os.path.join(
            description_pkg_share, "config", f"{vision_system}_gz_bridge.yaml"
        )
    else:
        bridge_params = os.path.join(description_pkg_share, "config", "gz_bridge.yaml")
    

    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "--ros-args",
            "-p",
            f"config_file:={bridge_params}",
        ],
    )

    ros_gz_image_bridge = Node(
        package="ros_gz_image",
        executable="image_bridge",
        arguments=[
            f"/{'' if vision_system == 'camera' else 'depth_'}camera/image_raw",
        ],
    )
    
    return LaunchDescription([
        rsp,
        # set_gz_resource,
        # gazebo,
        world_launch,
        spawn_entity,
        ros_gz_bridge,
        ros_gz_image_bridge,
    ]  
    )
    