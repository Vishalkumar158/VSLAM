#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped

class AllStaticTFPeriodic(Node):
    def __init__(self):
        super().__init__('all_static_tf_periodic')
        self.broadcaster = TransformBroadcaster(self)
        self.timer = self.create_timer(0.1, self.broadcast)  # 10 Hz

        self.transforms = []

        # Known from your /tf_static echo
        # 1. base_link → front_base_link
        t = TransformStamped()
        t.header.frame_id = 'robot1/base_link'
        t.child_frame_id = 'robot1/front_base_link'
        t.transform.translation.x = 1.7975
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0
        t.transform.rotation.w = 1.0
        self.transforms.append(t)

        # 2. front_base_link → chassis   (placeholder - update with real value)
        t = TransformStamped()
        t.header.frame_id = 'robot1/front_base_link'
        t.child_frame_id = 'robot1/chassis'
        t.transform.translation.x = 0.0     # ← REPLACE WITH REAL
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0
        t.transform.rotation.w = 1.0
        self.transforms.append(t)

        # 3. chassis → top_camera_tray   (placeholder - update)
        t = TransformStamped()
        t.header.frame_id = 'robot1/chassis'
        t.child_frame_id = 'robot1/top_camera_tray'
        t.transform.translation.x = 0.0     # ← REPLACE
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.5     # example height
        t.transform.rotation.w = 1.0
        self.transforms.append(t)

        # 4-7. top_camera_tray → camera_top_xxx_link (known 0 offsets)
        for link in ['back_link', 'front_link', 'left_link', 'right_link']:
            t = TransformStamped()
            t.header.frame_id = 'robot1/top_camera_tray'
            t.child_frame_id = f'robot1/camera_top_{link}'
            t.transform.translation.x = 0.0
            t.transform.translation.y = 0.0
            t.transform.translation.z = 0.0
            t.transform.rotation.w = 1.0
            self.transforms.append(t)

        self.get_logger().info(f'Started broadcasting {len(self.transforms)} static transforms @ 10 Hz')

    def broadcast(self):
        now = self.get_clock().now().to_msg()
        for t in self.transforms:
            t.header.stamp = now
            self.broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = AllStaticTFPeriodic()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()