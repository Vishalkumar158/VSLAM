ARG BASE_IMAGE=ros:humble-perception-jammy

FROM $BASE_IMAGE

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update && apt-get install -y \
    wget \
    nano \
    curl \
    tmux \
    python3-pip \
    ros-humble-rosbag2-storage-mcap \
    ros-humble-rtabmap-ros \
    ros-humble-rtabmap-launch \
    && rm -rf /var/lib/apt/lists/*


RUN python3 -m pip install --upgrade pip setuptools wheel 

COPY requirements.txt /tmp/

RUN python3 -m pip install --no-cache-dir -r /tmp/requirements.txt

ENTRYPOINT ["/bin/bash"]
