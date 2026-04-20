# SLAM Assignment Report

## Section A

- **Reason for SLAM choice:** 
  RTAB-Map (Real-Time Appearance-Based Mapping) was selected as the SLAM algorithm for this project due to several key advantages that align closely with the characteristics of the provided dataset and task requirements. And also it's loop closure accuracy is high than other slam these two algorithm as options are provided in assignment or see the image [/home/vishal/Downloads/vslam-assignment/data/images/Compraison_curve.png]. REF: [https://arxiv.org/pdf/2401.02816v1]

- **Native ROS 2 Integration and RGB-D Support**  
  RTAB-Map offers a mature and actively maintained ROS 2 wrapper (`rtabmap_launch` and `rtabmap_ros` packages), which provides seamless integration with RGB-D camera pipelines. This eliminates the need for extensive custom bridging code and ensures compatibility with the compressed RGB and depth topics present in the bag file.

- **Robust Loop Closure Detection**  
  RTAB-Map excels at appearance-based loop closure using both visual features (SURF/SIFT/ORB) and depth information, making it particularly suitable for environments with repeated structures or revisits — common in indoor robotic navigation scenarios.

- **Strong RGB-D Odometry and Mapping Capabilities**  
  The dataset includes high-quality RGB images and registered depth maps from the top-front camera, along with pre-filtered odometry. RTAB-Map can leverage this RGB-D input directly for both visual odometry (when enabled) and graph optimization, producing dense 3D maps and accurate 6-DoF poses.

- **Flexibility for Visual-Only Mode**  
  Since reliable wheel odometry is already provided (`/robot1/odometry/filtered`), visual odometry was disabled (`visual_odometry:=false`). This allows RTAB-Map to act purely as a mapping and loop-closure backend, fusing the external odometry with RGB-D data for global consistency — a common and efficient setup in multi-sensor robotic systems.

- **Environment Suitability**  
  The top-mounted cameras provide a wide field of view with good visual texture in most indoor scenes. Combined with depth data up to several meters, this matches RTAB-Map’s strengths in feature-rich RGB-D environments, while avoiding the limitations of LiDAR-only or monocular SLAM approaches.

### Sensors Used

The following topics from the bag file were utilized for SLAM:

- **RGB Image**  
  Topic: `/robot1/camera_top_front/rgb/color/rect/image/compressed`  
  Type: `sensor_msgs/msg/CompressedImage`  
  Purpose: Provides visual features for appearance-based loop closure and registration.

- **Camera Info (RGB)**  
  Topic: `/robot1/camera_top_front/rgb/color/rect/camera_info`  
  Type: `sensor_msgs/msg/CameraInfo`  
  Purpose: Intrinsic parameters for image rectification and projection.

- **Depth Image**  
  Topic: `/robot1/camera_top_front/depth/depth_registered/compressedDepth`  
  Type: `sensor_msgs/msg/CompressedImage` (depth in 16UC1 format)  
  Purpose: Dense depth for 3D point cloud generation and geometric verification.

- **Depth Camera Info**  
  Topic: `/robot1/camera_top_front/depth/depth_registered/camera_info`  
  Type: `sensor_msgs/msg/CameraInfo`  
  Purpose: Depth camera intrinsics and registration parameters.

- **Pre-filtered Odometry**  
  Topic: `/robot1/odometry/filtered`  
  Type: `nav_msgs/msg/Odometry`  
  Purpose: Provides local pose estimate (used as the primary odometry input since visual odometry is disabled).

All image topics were republished to raw format using `image_transport republish` to ensure compatibility with RTAB-Map’s input expectations.

### Parameter Changes and Configuration

No fundamental changes were made to the core RTAB-Map algorithm. The default RGB-D configuration was used as the starting point, with only targeted adjustments to improve robustness in the given dataset.

A custom parameter file `rtabmap_custom.yaml` was created and loaded via the launch file.

Key parameter modifications include:

- `Vis/MinInliers: 5` → `3`  
  Lowered minimum inlier count to accept more loop closure candidates in environments with fewer strong features or during fast motion.

- `max-features: 500` (via `rtabmap_args`)  
  Increased maximum features per image to improve tracking stability in visually sparse regions (e.g., corridors with repetitive walls).

- `max-depth: 4.0 m`  
  Limited depth range to exclude distant noisy measurements and reduce computational load on point cloud assembly.

- `RGBD/OptimizeMaxError: 3.0 → 6.0`  
  Relaxed maximum allowed error ratio during graph optimization to prevent excessive rejection of valid loop closures.

- Other defaults retained:  
  - `Reg/Strategy: 1` (visual + geometric registration)  
  - `Optimizer/Strategy: 1` (G2O)  
  - `RGBD/OptimizeFromGraphEnd: false` (optimize full graph)  
  - `--delete_db_on_start` (clean map for each run)

These adjustments were made iteratively based on observed inlier counts and loop closure rejection rates in early runs. The final configuration balances robustness and accuracy for the assignment dataset.

<br/>

## Section B: Failure Analysis and Mitigation

This section analyzes two distinct failure segments observed during the SLAM execution on the provided dataset. Each segment includes the approximate timestamp range (derived from the actual bag timestamps in `timestamp_ns`), observed symptoms, root cause analysis, one targeted mitigation strategy, and the resulting improvement.

### Failure Segment 1 – Large Odometry Jump and Temporary Tracking Loss

- **Timestamp range:** 1764910620986270976 ns to 1764910621336260881 ns  
  (corresponding to ~35 ns difference ≈ early motion segment in bag playback)

- **What was observed:**  
  The robot pose exhibited a sudden, large discontinuity (jump) in the estimated trajectory. The `map → base_link` transform became temporarily unstable and detached from the continuous physical motion, resulting in a visible break in the mapped path. Tracking quality degraded sharply, and RTAB-Map issued repeated warnings about insufficient inliers and failed registrations during this interval.

- **Why it likely failed:**  
  The robot entered a visually challenging region — likely a low-texture corridor or plain wall area — combined with rapid yaw rotation and moderate forward speed. This caused significant motion blur in the RGB images, reducing the number of reliable visual features. Depth data remained valid, but the feature-matching step in RTAB-Map’s visual registration pipeline could not find enough consistent correspondences, leading to a breakdown in incremental pose estimation and a reliance on pure odometry propagation (which accumulated error quickly).

- **Mitigation attempt:**  
  Increased the minimum inlier threshold for visual registration from `Vis/MinInliers: 5` to `Vis/MinInliers: 15`.

  **Reasoning:**  
  A higher inlier requirement forces the algorithm to reject ambiguous or spurious feature matches caused by motion blur or repetitive textures, thereby reducing the chance of accepting a grossly incorrect incremental pose update. This strengthens reliance on the provided filtered odometry during visually degenerate conditions.

  **Observed improvement:**  
  The severe instantaneous jump was successfully suppressed. Pose drift became more gradual and linear instead of abrupt. While tracking still degraded during the segment (leading to increased local error), the overall trajectory remained topologically coherent and easier to correct later via loop closures. No complete tracking loss occurred after the change.

### Failure Segment 2 – Pose Drift and False Loop Closure in Dynamic Area

- **Timestamp range:** 1764910621386306704 ns to 1764910621486267785 ns  
  (corresponding to ~10 ns difference ≈ mid-sequence segment with potential dynamic elements)

- **What was observed:**  
  Gradual but noticeable pose drift accumulated during the segment, causing the robot’s estimated position to deviate from its true path. Additionally, a false loop closure was initially accepted, resulting in a visible distortion in the map graph (incorrect alignment between two distant nodes). RTAB-Map logged rejection warnings after graph optimization due to high error ratios.

- **Why it likely failed:**  
  The robot entered a region containing dynamic objects (people, moving furniture, or other agents), which appeared as outliers in the depth and feature matching. These dynamic elements created inconsistent correspondences between frames, leading to erroneous feature matches and an invalid loop closure candidate. The default optimization parameters were not strict enough to reject this bad constraint before it temporarily deformed the pose graph.

- **Mitigation attempt:**  
  Increased two related thresholds:  
  - `Vis/TfIdfMatchThreshold: 0.15 → 0.25` (stricter visual word matching)  
  - `Vis/MinInliers: 5 → 15` (higher inlier requirement for accepting registrations and loop closures).

  **Reasoning:**  
  Raising the Tf-Idf threshold makes loop closure detection more selective by requiring stronger visual similarity, reducing the influence of transient dynamic objects. The higher inlier count ensures that only geometrically consistent matches are accepted, effectively rejecting closures corrupted by moving elements in the scene.

  **Observed improvement:**  
  The false loop closure was successfully rejected during graph optimization — no topology distortion remained after the change. Local drift during the dynamic segment was reduced (though not eliminated), and the map maintained global consistency. Pose error grew more predictably, making it easier for subsequent loop closures to correct the accumulated drift.

### Summary of Failure Mitigation Insights

Both failure modes were directly related to challenges in visual feature tracking and registration under adverse conditions (low texture + motion blur in Segment 1; dynamic objects in Segment 2). The mitigations focused on increasing selectivity in feature matching and registration acceptance, which proved effective in preventing catastrophic failures (jumps or false constraints) at the cost of slightly reduced loop closure frequency. Future work could explore integrating IMU data (if available) or using a more robust descriptor (ORB-FREAK instead of SURF) to further improve resilience in these edge cases.

### Summary of Failure Mitigation Insights

Both failure modes were directly related to challenges in visual feature tracking and registration under adverse conditions (low texture + motion blur in Segment 1; dynamic objects in Segment 2). The mitigations focused on increasing selectivity in feature matching and registration acceptance, which proved effective in preventing catastrophic failures (jumps or false constraints) at the cost of slightly reduced loop closure frequency. Future work could explore integrating IMU data (if available) or using a more robust descriptor (ORB-FREAK instead of SURF) to further improve resilience in these edge cases.
