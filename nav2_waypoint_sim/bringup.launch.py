#!/usr/bin/env python3
"""
bringup.launch.py
-----------------
Brings up the whole Nav2 + SLAM stack with one command:

    ros2 launch ~/nav2_waypoint_sim/bringup.launch.py

What it starts:
  1. Gazebo Fortress with our world (robot + arena).
  2. ros_gz bridges: /clock, /cmd_vel, /odom, and the odom->base_link /tf.
  3. A SECOND bridge just for /scan, forcing its frame_id to 'lidar_link'.
  4. A static transform base_link -> lidar_link.
  5. slam_toolbox  (builds the map live, provides map->odom).
  6. Nav2 navigation servers (planner / controller / behaviors / costmaps / BT).
  7. RViz with the standard Nav2 view.

Then, in a second terminal, run waypoint_follower.py to send the robot on a tour.

All files (this launch file, obstacle_world.sdf, nav2_params.yaml,
waypoint_follower.py) must live in the SAME folder.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

HERE = os.path.dirname(os.path.realpath(__file__))
WORLD_PATH = os.path.join(HERE, 'obstacle_world.sdf')
PARAMS_PATH = os.path.join(HERE, 'nav2_params.yaml')
SLAM_PARAMS_PATH = os.path.join(HERE, 'slam_params.yaml')
ODOM_TF_PATH = os.path.join(HERE, 'odom_tf_publisher.py')


def generate_launch_description():

    # 1) Gazebo Fortress, running, with our world.
    gazebo = ExecuteProcess(
        cmd=['ign', 'gazebo', '-r', '-v', '4', WORLD_PATH],
        output='screen',
    )

    # 2) Main bridge: clock (so ROS uses sim time), velocity command, odometry.
    #    NOTE: we no longer bridge Gazebo's /tf here — odom_tf_publisher.py
    #    publishes odom->base_link instead, with clean timestamps.
    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge', output='screen',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock',
            '/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
        ],
        parameters=[{'use_sim_time': True}],
    )

    # 3) Separate bridge for the laser. Fortress stamps the scan with a scoped
    #    frame name that TF can't resolve, so we override it to 'lidar_link'.
    scan_bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge', output='screen',
        arguments=['/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan'],
        parameters=[{'use_sim_time': True, 'override_frame_id': 'lidar_link'}],
    )

    # 4) Static transform base_link -> lidar_link (matches the SDF mount point).
    static_tf = Node(
        package='tf2_ros', executable='static_transform_publisher', output='screen',
        arguments=['--x', '0.15', '--y', '0', '--z', '0.15',
                   '--roll', '0', '--pitch', '0', '--yaw', '0',
                   '--frame-id', 'base_link', '--child-frame-id', 'lidar_link'],
        parameters=[{'use_sim_time': True}],
    )

    # 4b) Publish odom -> base_link from /odom (replaces the bridged Gazebo /tf).
    odom_tf = ExecuteProcess(
        cmd=['python3', ODOM_TF_PATH],
        output='screen',
    )

    # 5) SLAM: builds the map online and provides the map -> odom transform.
    #    Uses our params (base_frame: base_link) so it can find the robot.
    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('slam_toolbox'),
            'launch', 'online_async_launch.py')),
        launch_arguments={
            'use_sim_time': 'true',
            'slam_params_file': SLAM_PARAMS_PATH,
        }.items(),
    )

    # 6) Nav2 navigation servers, using our tuned params.
    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('nav2_bringup'),
            'launch', 'navigation_launch.py')),
        launch_arguments={'use_sim_time': 'True', 'params_file': PARAMS_PATH}.items(),
    )

    # 7) RViz with the standard Nav2 view (map, costmaps, path, robot).
    # RViz is intentionally NOT launched here — it's the biggest CPU hog and was
    # likely overloading the machine, which makes the sim clock stutter ("jump
    # back in time"). You still see the robot navigate in the Gazebo window.
    # To add the map/costmap view later (ideally on a second run), run separately:
    #   ros2 run rviz2 rviz2 -d /opt/ros/humble/share/nav2_bringup/rviz/nav2_default_view.rviz --ros-args -p use_sim_time:=true

    # Stagger startup so Gazebo is publishing /clock, /scan and /tf before
    # SLAM and Nav2 come up.
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=[
            '-d',
            '/opt/ros/humble/share/nav2_bringup/rviz/nav2_default_view.rviz'
        ],
        parameters=[{'use_sim_time': True}],
    )
    return LaunchDescription([
        gazebo,
        bridge,
        scan_bridge,
        static_tf,
        odom_tf,
        TimerAction(period=6.0, actions=[slam]),
        TimerAction(period=9.0, actions=[nav2]),
        TimerAction(period=12.0, actions=[rviz]), 
    ])
