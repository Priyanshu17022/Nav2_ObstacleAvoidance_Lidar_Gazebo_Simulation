#!/usr/bin/env python3
"""
odom_tf_publisher.py
--------------------
Publishes the odom -> base_link transform from the /odom message, stamped with
the message's OWN (Gazebo sim-time) timestamp.

Why this exists: the bridged Gazebo /tf can carry timestamps that don't line up
with the rest of the system, which makes tf2 complain "jump back in time" and
clears the buffer. Reading /odom (which has a clean header) and broadcasting the
transform ourselves gives us full control of the timestamp, so the TF tree stays
consistent.
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class OdomToTF(Node):
    def __init__(self):
        super().__init__('odom_tf_publisher')
        self.br = TransformBroadcaster(self)
        self.create_subscription(Odometry, '/odom', self.cb, 10)
        self.get_logger().info('Publishing odom -> base_link from /odom')

    def cb(self, msg: Odometry):
        t = TransformStamped()
        t.header.stamp = msg.header.stamp          # use the message's sim-time stamp
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = msg.pose.pose.position.z
        t.transform.rotation = msg.pose.pose.orientation
        self.br.sendTransform(t)


def main():
    rclpy.init()
    node = OdomToTF()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
