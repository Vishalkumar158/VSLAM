# !/usr/bin/env python3
import os
import rclpy
from rclpy.node import Node
import pandas as pd
from sensor_msgs.msg import Image, CameraInfo, CompressedImage
from nav_msgs.msg import Odometry
from tf2_msgs.msg import TFMessage

class DummySLAMNode(Node):
    def __init__(self):
        super().__init__("dummy_slam_node")
        self.create_subscriptions()
        self.camera_data = []
        self.camera_info_data = []
        self.depth_data = []
        self.depth_info_data = []
        self.tf_data = []
        self.odometry_data = []
        self.create_timer(0.1, self.timer_callback)
        self.get_logger().info("Dummy SLAM node started")

    def create_subscriptions(self):
        self.create_subscription(CompressedImage, "/robot1/camera_top_left/rgb/color/rect/image/compressed", self.camera_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_left/rgb/color/rect/camera_info", self.camera_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_left/depth/depth_registered/compressedDepth", self.depth_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_left/depth/depth_registered/camera_info", self.depth_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_right/rgb/color/rect/image/compressed", self.camera_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_right/rgb/color/rect/camera_info", self.camera_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_right/depth/depth_registered/compressedDepth", self.depth_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_right/depth/depth_registered/camera_info", self.depth_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_front/rgb/color/rect/image/compressed", self.camera_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_front/rgb/color/rect/camera_info", self.camera_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_front/depth/depth_registered/compressedDepth", self.depth_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_front/depth/depth_registered/camera_info", self.depth_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_back/rgb/color/rect/image/compressed", self.camera_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_back/rgb/color/rect/camera_info", self.camera_info_callback, 10)
        self.create_subscription(CompressedImage, "/robot1/camera_top_back/depth/depth_registered/compressedDepth", self.depth_callback, 10)
        self.create_subscription(CameraInfo, "/robot1/camera_top_back/depth/depth_registered/camera_info", self.depth_info_callback, 10)
        self.create_subscription(TFMessage, "/tf_static", self.tf_callback, 10)
        self.create_subscription(Odometry, "/robot1/odometry/filtered", self.odometry_callback, 10)
        
    def camera_callback(self, msg):
        self.camera_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.camera_data)} camera messages")
    
    def camera_info_callback(self, msg):
        self.camera_info_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.camera_info_data)} camera info messages")
    
    def depth_callback(self, msg):
        self.depth_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.depth_data)} depth messages")
    
    def depth_info_callback(self, msg):
        self.depth_info_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.depth_info_data)} depth info messages")
    
    def tf_callback(self, msg):
        self.tf_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.tf_data)} tf messages")
    
    def odometry_callback(self, msg):
        self.odometry_data.append(msg)
        self.get_logger().info(f"Recieved {len(self.odometry_data)} odometry messages")
            
    def timer_callback(self):
        # Ensure all topics are subscribed and have received at least one message
        if len(self.camera_data) == 0 or len(self.camera_info_data) == 0:
            return
        if len(self.depth_data) == 0 or len(self.depth_info_data) == 0:
            return
        if len(self.tf_data) == 0 or len(self.odometry_data) == 0:
            return

        self.get_logger().info("All topics have received at least one message")
        
        self.save_dummy_output()

        self.get_logger().info("Dummy output saved. Exiting node...")
        raise SystemExit
    
    def save_dummy_output(self):

        self.get_logger().info("Saving dummy output")

        output_fp = "/work_dir/output/robot_poses.csv"

        assert os.path.exists(os.path.dirname(output_fp))

        if os.path.exists(output_fp):
            os.remove(output_fp)

        import random
        columns = ["timestamp_ns", "px", "py", "pz", "qw", "qx", "qy", "qz"]
        df = pd.DataFrame(columns=columns)
        for i in range(100):
            df.loc[i] = [random.randint(0, 1000000000000), random.random(), random.random(), \
                random.random(), random.random(), random.random(), random.random(), random.random()]
        
        df.to_csv(output_fp, index=False)



if __name__ == "__main__":
    rclpy.init()
    node = DummySLAMNode()
    try:
        rclpy.spin(node) # Blocks until a shutdown request (e.g., Ctrl+C)
    except KeyboardInterrupt:
        pass # Catches the Ctrl+C event
    finally:
        node.destroy_node()
        rclpy.shutdown() # Shuts down the ROS2 Python client library


