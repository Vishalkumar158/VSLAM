# Visual Odometry / SLAM Assignment

# Summary
This assignment evaluates your ability to:
- Run an open-source VO/SLAM system on a provided ROS2 bag
- Work in a reproducible Docker environment (ROS2 Humble)
- Tune parameters and explain failure modes
- Export pose outputs in a standard CSV format for automated evaluation

**Timebox:** max 2 days <br/>
**Expected effort:** ~6–10 hours <br/>
**Primary outputs:** Dockerized run + pose CSV + failure analysis <br/>
<br/>

# What we provide

1. **Project source and ROS2 bag for data:**
    - **Link**: https://drive.google.com/drive/folders/1xnYeyR59IEEq1W_JY_1y68120xKfvU7c?usp=drive_link
    - Download and extract the vslam-assignment.zip first to setup the repository in your working directory.
    - Then download the bag (mcap) file and place it inside the `data` folder
    - The expected path for the bag is `vslam-assignment/data/assignment_data/assignment_data.mcap`
2. **Topics + sensor notes:**
    - The sensor and their corresponding topics are provided in `data/topic_data.txt`
    - The sensors are mounted on a top-camera tray and include
        - 4x RGB-D cameras with their depth-aligned to the left camera.
        - 1x Wheel-Encoder
        - 1x IMU
    - The RGB-D camera data for all sides (front, back, left, right) is published on topics:
    ```text
        - /robot1/camera_top_<side>/rgb/color/rect/image/compressed
        - /robot1/camera_top_<side>/rgb/color/rect/camera_info
        - /robot1/camera_top_<side>/depth/depth_registered/compressedDepth
        - /robot1/camera_top_<side>/depth/depth_registered/camera_info
    ```
    - The Wheel-Encoder and IMU are fused to provide a odometry estimate and only the fused odometry is published as a topic : `/robot1/odometry/filtered`
3. **TF/frames notes:**
    - The TF/frames notes are provided in `data/tf_frames.pdf`
    - **Note:** There is no TF available from wheel-IMU fused odometry to baselink. This helps avoid tf-tree issues when you want to directly have the `map->base_link` transform instead of the `map->odom->base_link` transform.
4. **Dummy files (for reference):**
    - An output file `output/robot_poses.csv` is provided in the repository for robot pose CSV format.
    - A report file `output/report.md` is provided in the repository for report format.
    - A launch file `scripts/run_vslam.sh` is provided in the repository for slam system run script. Ensure this is always executable (chmod +x).
    - A docker file `Dockerfile` is provided in the repository for docker image.
    - A requirements file `requirements.txt` is provided in the repository for python dependencies.
    **Note:** The dummy files are provided for reference only. You can modify them as needed. 
5. **Start script:**
    - A script `startScript.sh` is provided in the repository for doing the following:
        - Building the docker image
        - Launching the docker container to develop and test the slam system
        - Running the slam system in the docker container on the bag and generating the output pose CSV
    - **Note:** Do NOT modify the start script. It will be replaced with our copy before we run your code.

<br/>

# Your Task

## Part A — Run 1 SLAM System (core filter)

**Pick ONE SLAM system:**
- RTAB-Map (ROS wrapper)
- ORB-SLAM3 
- VINS-Fusion

**Requirements:**
- Use the provided Dockerfile as reference to build your custom docker image
- Base image suggestion: `ros:humble-perception-jammy` (we will accept equivalent Humble images)
- Ensure that the `startScript.sh` script can build the docker image and run the slam system on the provided bag and generate the pose CSV
- Setup the SLAM system and run it on the provided bag to get map->base_link transform and save them as a CSV file.

**Outputs (mandatory):**
- a) Robot Pose CSV (`output/robot_poses.csv`)
- b) A single launch file (`run_vslam.sh`) to run the SLAM system on the bag and generate the pose CSV in required format provided below
- c) A section in the report catering to this task as indicated below


#### Required Pose CSV Format (mandatory):
- **Output file path:** `./output/robot_poses.csv`
- **CSV columns (exact header required):**
  - `timestamp_ns`
  - `x`
  - `y`
  - `z`
  - `qx`
  - `qy`
  - `qz`
  - `qw`

**Notes:**
- `timestamp_ns`: pose timestamp in nanoseconds (ROS time)
- Pose must be in a consistent frame (state in README): e.g., `map->base_link`
- Coordinate units: meters; quaternion must be normalized
- If your SLAM system publishes the pose on a topic, export from that topic.
- If it publishes TF, export from TF (and specify which transform).


### Required Report Section (`output/report.md`):

**Section A**
- **Reason for SLAM choice:** Why this system fits the available sensors and data conditions.
- **Sensors used:** Topic names used (explicit).
- **Parameter changes:** List parameters you changed from default and why. Include config files committed to the repo.

<br/>

## Part B — Failure Mode Demonstration (important)

Find 2 failure segments (each 5-20 seconds) from the bag.

**Examples:**
- Motion blur / fast yaw
- Low texture corridor
- Lighting changes
- Dynamic obstacles
- Sensor sync problems
- Inconsistent depth issues

### Required Report Section (`output/report.md`):

**Section B**

For each failure segment, provide:
- **Timestamp range:**
  - Segment 1: `{{T_START_1}}` to `{{T_END_1}}`
  - Segment 2: `{{T_START_2}}` to `{{T_END_2}}`
- **What you observe:** e.g., tracking lost, large jump, drift spike, false loop closure, etc.
- **Why it likely failed:** point to likely subsystem: tracking / features / motion model / exposure / sync / etc.
- **One mitigation attempt:**
  - Parameter tweak or sensor data filtering
  - Reasoning behind the change
  - Qualitative improvement notes (BONUS): screenshots or plots

> **Important:** It’s okay if mitigation doesn’t fully fix it. We care about your diagnosis + systematic attempt.

<br/>

# Reproducibility Requirements
Your submission must allow us to run the code using the provided `./startScript.sh` script.
This includes:
1. building the docker image
2. running the slam system on the provided bag inside the container and generating the pose CSV.

## Repo Structure:
```text
repo/
├── data/
│   ├── assignment_data/
│   │   ├── assignment_data.mcap
│   │   └── metadata.yaml
│   ├── tf_frames.pdf
│   └── topic_data.txt
├── output/
│   ├── robot_poses.csv
│   ├── report.md
│   └── images/ (for your figures in report.md)
├── scripts/
│   ├── download_data.py
│   ├── <dummy_slam_node.py> (Can be replaced with your custom slam node)
│   └── <run_exp.launch.py>  (Can be replaced with your custom launch file)
├── .gitignore
├── Dockerfile
├── README.md
├── requirements.txt (add your python dependencies here)
├── startScript.sh (NOTE: Do NOT modify this file. We will replace it with our own script before testing)
└── run_vslam.sh (Modify this file to run your slam system on the bag and generate the pose CSV)
```

**Note:** 
- The dummy files are provided for reference only. You can modify/delete them as needed.
- The `run_vslam.sh` script should be executable (chmod +x).
- You can add additional directories and files as needed. Do NOT commit large files (e.g., bag files, large models) to the repository.
- Do NOT modify the `startScript.sh` script. It will be replaced with our own script before testing.
- Do NOT change the directory for data and output. They should always be `data/` and `output/` respectively.


<br/>

# Deliverables Checklist
- [ ] Zip with all source
- [ ] Dockerfile based on ROS2 Humble
- [ ] One ROS2 launch file to run SLAM and the bag
- [ ] Updated `run_vslam.sh` to run your ROS2 launch file and generate `/output/robot_poses.csv`
- [ ] Report for 2 segments + mitigation attempts

### Submission Instructions
**Submit as**: Zipped archive
<br/>

# Evaluation (how we score)
- **Reproducibility (pass/fail):** Docker build works + single run command generates CSV
- **Trajectory quality (scored):** evaluated against ground truth on our side
- **Clarity (scored):** Report quality + parameter justification
