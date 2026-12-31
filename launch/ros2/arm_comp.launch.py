#!/usr/bin/env python3
# -*- coding:utf-8 -*-
################################################################
# Copyright 2026 Dong Zhaorui. All rights reserved.
# Author: Dong Zhaorui 847235539@qq.com
# Date  : 2026-06-30
################################################################

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.substitutions import PathJoinSubstitution
from launch.substitutions import PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    comp_pkg_path = FindPackageShare('hex_ros_demo_arm_comp')
    # the arm model selects the URDF package: hex_ros_urdf_<robot_type>
    urdf_pkg_path = FindPackageShare(
        PythonExpression([
            "'hex_ros_urdf_' + '",
            LaunchConfiguration('robot_type'), "'"
        ]))

    # args
    model_urdf_arg = DeclareLaunchArgument(
        name='model_urdf',
        default_value='',
        description='Dynamics URDF path; empty selects hex_ros_urdf_<robot_type>')
    robot_type_arg = DeclareLaunchArgument(
        name='robot_type',
        default_value='archer_y6',
        choices=['archer_y6', 'firefly_y6', 'firefly_y6_h2_40'],
        description='Robot arm type: archer or firefly')


    # arm_comp node
    comp_param_path = PathJoinSubstitution(
        [comp_pkg_path, "config", "ros2", "params.yaml"])
    urdf_file_path = PathJoinSubstitution(
        [urdf_pkg_path, "urdf", "gr100_comp.urdf"])


    arm_comp_node = Node(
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
                        "' != '' else '", urdf_file_path, "'",
                    ]),
                    value_type=str),
                "use_sim_time": True,
            },
        ],
        remappings=[
            ('manip_state', 'manip_state'),
            ('manip_ctrl', 'manip_ctrl'),
            ('teleop_keyboard_state', 'teleop_keyboard_state'),
        ],
    )

    return LaunchDescription([
        robot_type_arg,
        model_urdf_arg,
        arm_comp_node,
    ])
