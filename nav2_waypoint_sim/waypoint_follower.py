#!/usr/bin/env python3
"""
waypoint_follower.py
--------------------
Sends the robot on a tour through a list of waypoints using the Nav2
Simple Commander API. Run it AFTER the stack is up:

    ros2 run ... (not needed) -- just:
    python3 ~/nav2_waypoint_sim/waypoint_follower.py

Nav2 plans a path to each waypoint in turn, the controller drives the robot,
and the costmaps (fed by the LiDAR) keep it clear of the walls and obstacles.
"""

import math
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

# (x, y, yaw[rad]) goals in the map frame.
# The map origin is wherever the robot started, i.e. the centre of the arena.
WAYPOINTS = [
    ( 2.5,  0.0,  0.0),    # east
    ( 2.5,  2.5,  1.57),   # north-east corner
    (-2.5,  2.5,  3.14),   # north-west corner
    (-2.5, -2.5, -1.57),   # south-west corner
    ( 0.0,  0.0,  0.0),    # back to the middle
]


def to_pose(nav, x, y, yaw):
    """Build a PoseStamped in the map frame from (x, y, yaw)."""
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x = float(x)
    p.pose.position.y = float(y)
    # Yaw -> quaternion (planar, so only z and w are non-zero)
    p.pose.orientation.z = math.sin(yaw / 2.0)
    p.pose.orientation.w = math.cos(yaw / 2.0)
    return p


def main():
    rclpy.init()
    nav = BasicNavigator()

    # The launch already brought everything up, so just give the Nav2 lifecycle
    # nodes a moment to finish activating, then send goals. We deliberately do
    # NOT call waitUntilNav2Active(): its default waits on AMCL (which we don't
    # run with SLAM), and the slam_toolbox variant can hang. followWaypoints()
    # waits for its own action server anyway, so this is safe.
    nav.get_logger().info('Letting Nav2 finish starting up...')
    time.sleep(8.0)

    goals = [to_pose(nav, x, y, yaw) for (x, y, yaw) in WAYPOINTS]
    nav.get_logger().info(f'Following {len(goals)} waypoints.')
    nav.followWaypoints(goals)

    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        if feedback is not None:
            nav.get_logger().info(
                f'Heading to waypoint {feedback.current_waypoint + 1}/{len(goals)}')
        time.sleep(1.0)

    result = nav.getResult()
    if result == TaskResult.SUCCEEDED:
        nav.get_logger().info('Completed the full waypoint tour!')
    elif result == TaskResult.CANCELED:
        nav.get_logger().info('Waypoint tour was canceled.')
    else:
        nav.get_logger().info('Waypoint tour failed (robot may be stuck).')

    rclpy.shutdown()


if __name__ == '__main__':
    main()
