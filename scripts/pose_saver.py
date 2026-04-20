#!/usr/bin/env python3
import os
import rclpy
from rclpy.node import Node
from tf2_msgs.msg import TFMessage
import pandas as pd
import time

class PoseExporter(Node):
    def __init__(self):
        super().__init__('pose_exporter')
        self.tf_sub = self.create_subscription(TFMessage, '/tf', self.tf_callback, 10)
        self.last_ts = -1  # Used to prevent duplicate timestamps
        self.poses = []
        self.get_logger().info("Pose exporter started - collecting robot1/odom -> robot1/base_link TF")
        self.save_timer = self.create_timer(10.0, self.save_periodically)  # Save every 10 seconds

    def tf_callback(self, msg: TFMessage):
        for t in msg.transforms:
            if (t.header.frame_id == "robot1/odom" and 
                t.child_frame_id == "robot1/base_link"):
                
                ts_sec = t.header.stamp.sec
                ts_nsec = t.header.stamp.nanosec
                ts = ts_sec * 1_000_000_000 + ts_nsec
                
                # Skip if same timestamp (duplicate message)
                if ts == self.last_ts:
                    continue
                
                self.last_ts = ts
                
                x = t.transform.translation.x
                y = t.transform.translation.y
                z = t.transform.translation.z
                qx = t.transform.rotation.x
                qy = t.transform.rotation.y
                qz = t.transform.rotation.z
                qw = t.transform.rotation.w
                
                # Fix invalid quaternion (qw=0 → set identity)
                if qw == 0.0:
                    qw = 1.0
                    qx = qy = qz = 0.0
                
                self.poses.append({
                    "timestamp_ns": ts,
                    "x": x,
                    "y": y,
                    "z": z,
                    "qx": qx,
                    "qy": qy,
                    "qz": qz,
                    "qw": qw
                })
                
                # Log progress every 10th pose (not too spammy)
                if len(self.poses) % 10 == 0:
                    self.get_logger().info(
                        f"Collected pose #{len(self.poses)}: x={x:.3f}, y={y:.3f} (total: {len(self.poses)})"
                    )

    def save_periodically(self):
        if not self.poses:
            return
        
        output_fp = "/work_dir/output/robot_poses.csv"
        os.makedirs(os.path.dirname(output_fp), exist_ok=True)
        
        df = pd.DataFrame(self.poses)
        df = df[["timestamp_ns", "x", "y", "z", "qx", "qy", "qz", "qw"]]
        
        # Append if file exists, write header only the first time
        header = not os.path.exists(output_fp)
        df.to_csv(output_fp, index=False, mode='a', header=header)
        
        self.get_logger().info(
            f"Appended {len(df)} new poses to {output_fp} (total saved so far: {len(self.poses)})"
        )

if __name__ == "__main__":
    rclpy.init()
    node = PoseExporter()
    try:
        rclpy.spin(node)
    finally:
        node.save_periodically()  # Final save on shutdown
        node.destroy_node()
        rclpy.shutdown()