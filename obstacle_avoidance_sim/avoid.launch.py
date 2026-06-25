#!/usr/bin/env python3
"""
avoid.launch.py
---------------
One command to start the whole demo:
  1. Gazebo Fortress with our world (robot + arena).
  2. The ros_gz parameter bridge (translates topics between Gazebo and ROS 2).
  3. The obstacle-avoidance node.

Run it directly by path (no colcon build needed):
    ros2 launch ~/obstacle_avoidance_sim/avoid.launch.py

All three files (this launch file, obstacle_world.sdf, obstacle_avoider.py)
must live in the SAME folder, because the paths below are resolved relative
to this file.
"""

import os

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node

# Folder that contains THIS launch file (and the sdf + node next to it)
HERE = os.path.dirname(os.path.realpath(__file__))
WORLD_PATH = os.path.join(HERE, 'obstacle_world.sdf')
AVOIDER_PATH = os.path.join(HERE, 'obstacle_avoider.py')


def generate_launch_description():

    # 1) Gazebo Fortress, running (-r) and verbose (-v 4) with our world.
    gazebo = ExecuteProcess(
        cmd=['ign', 'gazebo', '-r', '-v', '4', WORLD_PATH],
        output='screen',
    )

    # 2) The bridge. Syntax:  /topic@ROS_TYPE{@,[,]}GZ_TYPE
    #      @  = bidirectional   [ = Gazebo->ROS   ] = ROS->Gazebo
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # ROS publishes velocity, Gazebo receives it:
            '/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            # Gazebo publishes LiDAR, ROS receives it:
            '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
            # Gazebo publishes odometry, ROS receives it:
            '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
        ],
        output='screen',
    )

    # 3) Our control node. Started as a plain script so no package build
    #    is required. Delayed a few seconds so Gazebo is publishing /scan first.
    avoider = ExecuteProcess(
        cmd=['python3', AVOIDER_PATH],
        output='screen',
    )
    delayed_avoider = TimerAction(period=5.0, actions=[avoider])

    return LaunchDescription([gazebo, bridge, delayed_avoider])
