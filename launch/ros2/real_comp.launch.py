#!/usr/bin/env python3
# -*- coding:utf-8 -*-
################################################################
# Copyright 2026 Dong Zhaorui. All rights reserved.
# Author: Dong Zhaorui 847235539@qq.com
# Date  : 2026-10-16
################################################################

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.substitutions import PathJoinSubstitution
from launch.substitutions import PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    arm_pkg_path = FindPackageShare('hex_ros_robot_arm')
    keyboard_pkg_path = FindPackageShare('hex_ros_teleop_keyboard')
    comp_pkg_path = FindPackageShare('hex_ros_demo_arm_comp')
    # the arm model selects the URDF package: hex_ros_urdf_<robot_type>
    urdf_pkg_path = FindPackageShare(
        PythonExpression([
            "'hex_ros_urdf_' + '",
            LaunchConfiguration('robot_type'), "'"
        ]))

    # args
    robot_host_arg = DeclareLaunchArgument(
        name='robot_host',
        default_value='192.168.1.100',
        description='Robot controller IP address')
    robot_port_arg = DeclareLaunchArgument(
        name='robot_port',
        default_value='8439',
        description='Robot controller WebSocket port')
    robot_grip_type_arg = DeclareLaunchArgument(
        name='robot_grip_type',
        default_value='empty',
        choices=['gp100', 'gp80', 'gr100', 'empty'],
        description='Grip type: gp100/gp80/gr100 (1-DoF) or empty (0-DoF)')
    model_urdf_arg = DeclareLaunchArgument(
        name='model_urdf',
        default_value='',
        description='Dynamics URDF path; empty selects hex_ros_urdf_<robot_type>')
    robot_type_arg = DeclareLaunchArgument(
        name='robot_type',
        default_value='firefly_y6_h2_40',
        choices=['archer_y6', 'firefly_y6', 'firefly_y6_h2_40'],
        description='Robot arm type: archer or firefly')
    rviz_arg = DeclareLaunchArgument(
        name='rviz',
        default_value='true',
        choices=['true', 'false'],
        description='Flag to turn on rviz (URDF visualization)')

    # robot launch file name: "archer.launch.py" / "firefly.launch.py"
    robot_launch_file = PythonExpression(
        ['"', LaunchConfiguration('robot_type'), '.launch.py"'])

    # real arm driver (single arm)
    arm_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([arm_pkg_path, robot_launch_file])),
        launch_arguments={
            'robot_host': LaunchConfiguration('robot_host'),
            'robot_port': LaunchConfiguration('robot_port'),
            'robot_grip_type': LaunchConfiguration('robot_grip_type'),
            'test': 'false',
            'rviz': LaunchConfiguration('rviz'),
        }.items(),
    )

    # keyboard teleop
    keyboard_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [keyboard_pkg_path, "teleop_keyboard.launch.py"])), )

    # gravity compensation node (real: no use_sim_time)
    comp_param_path = PathJoinSubstitution(
        [comp_pkg_path, "config", "ros2", "params.yaml"])
    comp_urdf_path = PathJoinSubstitution(
        [urdf_pkg_path, "urdf", "gr100_comp.urdf"])
    comp_node = Node(
        package='hex_ros_demo_arm_comp',
        executable='arm_comp',
        name='arm_comp',
        output="screen",
        emulate_tty=True,
        parameters=[
            comp_param_path,
            {
                "model_urdf": ParameterValue(
                    PythonExpression([
                        "'", LaunchConfiguration('model_urdf'),
                        "' if '", LaunchConfiguration('model_urdf'),
                        "' != '' else '", comp_urdf_path, "'",
                    ]),
                    value_type=str),
                "use_sim_time": False,
            },
        ],
        remappings=[
            ('manip_state', 'manip_state'),
            ('manip_ctrl', 'manip_ctrl'),
            ('teleop_keyboard_state', 'teleop_keyboard_state'),
        ],
    )

    return LaunchDescription([
        robot_host_arg,
        robot_port_arg,
        robot_grip_type_arg,
        robot_type_arg,
        model_urdf_arg,
        rviz_arg,
        arm_launch,
        keyboard_launch,
        comp_node,
    ])
