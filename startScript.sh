#!/bin/bash

# Configuration
IMAGE_NAME="peerrobotics/vslam-experiment"
CONTAINER_NAME="vslam-experiment-container"
WORK_DIR=$(pwd)

function print_usage {
    echo "Options:"
    echo "  1. Build the docker image"
    echo "  2. Run the docker container"
    echo "  3. Run the vslam experiment"
}

print_usage
read -p "Select an option (1 or 2): " COMMAND

if [ "$COMMAND" = "1" ]; then
    echo "Building docker image: $IMAGE_NAME..."
    docker build -t "$IMAGE_NAME" "$WORK_DIR"

elif [ "$COMMAND" = "2" ]; then
    echo "Checking for existing container named $CONTAINER_NAME..."
    if [ "$(docker ps -aq -f name=^/${CONTAINER_NAME}$)" ]; then
        echo "Removing existing container..."
        docker rm -f "$CONTAINER_NAME"
    fi

    echo "Allowing local X11 connections..."
    xhost +local:root || true

    echo "Running docker container: $CONTAINER_NAME..."
    docker run -it --rm \
        --name "$CONTAINER_NAME" \
        --network host \
        --env "DISPLAY=$DISPLAY" \
        --env "QT_X11_NO_MITSHM=1" \
        --volume "/tmp/.X11-unix:/tmp/.X11-unix:rw" \
        --volume "$WORK_DIR:/work_dir" \
        --workdir "/work_dir" \
        "$IMAGE_NAME"

elif [ "$COMMAND" = "3" ]; then
    echo "Checking for existing container named $CONTAINER_NAME..."
    if [ "$(docker ps -aq -f name=^/${CONTAINER_NAME}$)" ]; then
        echo "Removing existing container..."
        docker rm -f "$CONTAINER_NAME"
    fi

    script_path="/work_dir/run_vslam.sh"

    echo "Running vslam experiment using script: $script_path in container: $CONTAINER_NAME..."
    docker run --rm \
        --name "$CONTAINER_NAME" \
        --network host \
        --volume "$WORK_DIR:/work_dir" \
        --workdir "/work_dir" \
        "$IMAGE_NAME" "$script_path"
else
    echo "Invalid option: $COMMAND"
    print_usage
    exit 1
fi
