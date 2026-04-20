import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction

def generate_launch_description():
    bag_path = '/work_dir/data/assignment_data/assignment_data.mcap'
    
    rosbag_play = ExecuteProcess(
        cmd=['ros2', 'bag', 'play', bag_path, '--rate', '1.0', '--clock', '--loop'],
        output='screen',
        name='rosbag_play'
    )
    
    republish_rgb = ExecuteProcess(
        cmd=['ros2', 'run', 'image_transport', 'republish', 'compressed', 'raw',
             '--ros-args',
             '-r', 'in/compressed:=/robot1/camera_top_front/rgb/color/rect/image/compressed',
             '-r', 'out:=/front_rgb_raw',
             '-p', 'use_sim_time:=true'],
        output='screen',
        name='republish_rgb'
    )
    
    republish_depth = ExecuteProcess(
        cmd=['ros2', 'run', 'image_transport', 'republish', 'compressedDepth', 'raw',
             '--ros-args',
             '-r', 'in/compressedDepth:=/robot1/camera_top_front/depth/depth_registered/compressedDepth',
             '-r', 'out:=/front_depth_raw',
             '-p', 'use_sim_time:=true'],
        output='screen',
        name='republish_depth'
    )
    
    rgbd_sync = ExecuteProcess(
        cmd=['ros2', 'run', 'rtabmap_sync', 'rgbd_sync',
             'rgb/image:=/front_rgb_raw',
             'depth/image:=/front_depth_raw',
             'rgb/camera_info:=/robot1/camera_top_front/rgb/color/rect/camera_info',
             'rgbd_image:=/front_rgbd_synced',
             'approx_sync:=true',
             'approx_sync_max_interval:=0.15',  # 150 ms to handle jitter
             'queue_size:=3000',
             'topic_queue_size:=3000',
             'sync_queue_size:=6000',
             '-p', 'use_sim_time:=true'],
        output='screen',
        name='rgbd_sync'
    )
    
    odom_tf_broadcaster = ExecuteProcess(
        cmd=['python3', '/work_dir/scripts/odom_tf_broadcaster.py'],
        output='screen',
        name='odom_tf_broadcaster'
    )
    
    static_tf_all = ExecuteProcess(
        cmd=['python3', '/work_dir/scripts/all_static_tf_periodic.py'],
        output='screen',
        name='static_tf_all'
    )
    
    rtabmap = ExecuteProcess(
        cmd=[
            'ros2', 'launch', 'rtabmap_launch', 'rtabmap.launch.py',
            'visual_odometry:=false',
            'subscribe_rgbd:=true',
            'rgbd_topic:=/front_rgbd_synced',
            'odom_topic:=/robot1/odometry/filtered',
            'frame_id:=robot1/base_link',
            'map_frame_id:=map',
            'publish_tf:=true',
            'approx_sync:=true',
            'qos:=2',
            'queue_size:=2000',
            'topic_queue_size:=2000',
            'sync_queue_size:=4000',
            'odom_frame_id:=robot1/odom',
            'wait_for_transform:=10.0',
            'use_sim_time:=true',
            'rgb/optical_frame_id:=robot1/camera_top_front_left_camera_frame_optical',
            'depth/optical_frame_id:=robot1/camera_top_front_left_camera_frame_optical',
            'RGBD/OptimizeFromGraphEnd:=false',
            'Reg/Strategy:=1',
            'Vis/MinInliers:=3',  # lowered for more matches
            'rtabmap_args:=--delete_db_on_start --Mem/IncrementalMemory true --Rtabmap/TimeThr 0.0 --Optimizer/Strategy 1 --queue_size 2000 --RGBD/SavedLocalizationIgnored true --Rtabmap/Verbose true --Rtabmap/PublishStats true --Rtabmap/PublishPdf true --RGBD/OptimizeMaxError 5.0 --Vis/MaxDepth 0 --Vis/CorNNDR 0.8',
            'rviz:=true',          # re-enable to see map
            'rtabmapviz:=true'     # re-enable
        ],
        output='screen',
        name='rtabmap'
    )
    
    position_logger = ExecuteProcess(
        cmd=['python3', '/work_dir/scripts/odom_position_logger.py'],
        output='screen',
        name='position_logger'
    )
    
    pose_exporter = ExecuteProcess(
        cmd=['python3', '/work_dir/scripts/pose_saver.py'],
        output='screen',
        name='pose_exporter'
    )
    
    return LaunchDescription([
        rosbag_play,
        republish_rgb,
        republish_depth,
        rgbd_sync,
        odom_tf_broadcaster,
        static_tf_all,
        position_logger,
        TimerAction(period=15.0, actions=[rtabmap]),
        TimerAction(period=80.0, actions=[pose_exporter]),
    ])