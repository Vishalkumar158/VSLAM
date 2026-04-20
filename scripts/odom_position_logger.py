#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from tf_transformations import euler_from_quaternion
import math

class OdomPositionLogger(Node):
    def __init__(self):
        super().__init__('odom_position_logger')
        self.subscription = self.create_subscription(
            Odometry,
            '/robot1/odometry/filtered',  # change to '/rtabmap/odom' if you prefer corrected poses
            self.odom_callback,
            10)
        self.timer = self.create_timer(5.0, self.timer_callback)  # every 5 seconds
        self.last_pose = None
        self.get_logger().info('Position logger started - printing robot pose every 5 seconds')

    def odom_callback(self, msg):
        self.last_pose = msg

    def timer_callback(self):
        if self.last_pose is None:
            self.get_logger().info('No odometry received yet...')
            return

        pose = self.last_pose.pose.pose
        x = pose.position.x
        y = pose.position.y
        q = pose.orientation
        (_, _, yaw) = euler_from_quaternion([q.x, q.y, q.z, q.w])
        yaw_deg = math.degrees(yaw)

        self.get_logger().info(
            f'Robot position: x={x:.3f} m, y={y:.3f} m, yaw={yaw_deg:.1f} deg '
            f'(seq={self.last_pose.header.seq}, time={self.last_pose.header.stamp.sec}.{self.last_pose.header.stamp.nanosec})'
        )

def main(args=None):
    rclpy.init(args=args)
    node = OdomPositionLogger()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()