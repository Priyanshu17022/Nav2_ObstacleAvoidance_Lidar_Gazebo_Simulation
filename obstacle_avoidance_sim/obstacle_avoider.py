#!/usr/bin/env python3
"""
obstacle_avoider.py
-------------------
A reactive obstacle-avoidance node for ROS 2 Humble.

Idea (pure perception -> control loop):
  * Subscribe to the LiDAR (/scan, sensor_msgs/LaserScan).
  * Look only at a narrow cone straight ahead of the robot.
  * If the closest thing in that cone is farther than SAFE_DISTANCE,
    drive forward.
  * If something is too close, stop driving forward and rotate toward
    whichever side (left vs right) has more open space, until the path
    ahead is clear again.
  * Publish velocity commands to /cmd_vel (geometry_msgs/Twist), which
    the Gazebo DiffDrive plugin turns into wheel motion.
"""

import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class ObstacleAvoider(Node):
    def __init__(self):
        super().__init__('obstacle_avoider')

        # ---- Tunable behaviour parameters ----
        self.SAFE_DISTANCE = 0.8     # [m] turn if an obstacle is closer than this ahead
        self.FORWARD_SPEED = 0.4     # [m/s] cruise speed
        self.TURN_SPEED    = 0.8     # [rad/s] rotation speed while avoiding
        self.FRONT_ARC_DEG = 30.0    # [deg] half-width of the "straight ahead" cone

        # ---- State updated by the laser callback ----
        self.front_distance = float('inf')   # nearest obstacle in the forward cone
        self.turn_direction = 1.0            # +1 = turn left, -1 = turn right

        # ---- ROS interfaces ----
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Fixed-rate control loop (10 Hz), decoupled from sensor rate
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info('Obstacle avoider running. Waiting for /scan...')

    def scan_callback(self, msg: LaserScan):
        """Turn one LaserScan into: how close is the obstacle ahead, and
        which side is more open."""
        arc = math.radians(self.FRONT_ARC_DEG)

        front_min = float('inf')
        left_min = float('inf')    # open space on the left  (angles 0 .. +90 deg)
        right_min = float('inf')   # open space on the right (angles -90 .. 0 deg)

        for i, r in enumerate(msg.ranges):
            # Ignore invalid / out-of-range readings (inf, nan, 0.0)
            if not math.isfinite(r) or r <= msg.range_min or r >= msg.range_max:
                continue

            # Convert this ray's index into an actual bearing, normalised to [-pi, pi].
            # Doing it from angle_min/angle_increment makes the code work no matter
            # how the LiDAR is configured or mounted.
            angle = msg.angle_min + i * msg.angle_increment
            angle = math.atan2(math.sin(angle), math.cos(angle))

            if -arc <= angle <= arc:
                front_min = min(front_min, r)
            if 0.0 < angle <= math.pi / 2.0:
                left_min = min(left_min, r)
            if -math.pi / 2.0 <= angle < 0.0:
                right_min = min(right_min, r)

        self.front_distance = front_min
        # Steer toward the side with more clearance
        self.turn_direction = 1.0 if left_min >= right_min else -1.0

    def control_loop(self):
        """Decide the velocity command from the latest perception state."""
        cmd = Twist()

        if self.front_distance < self.SAFE_DISTANCE:
            # Obstacle ahead -> stop and rotate toward open space
            cmd.linear.x = 0.0
            cmd.angular.z = self.TURN_SPEED * self.turn_direction
        else:
            # Path clear -> cruise forward
            cmd.linear.x = self.FORWARD_SPEED
            cmd.angular.z = 0.0

        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Make sure the robot stops when the node is killed
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
