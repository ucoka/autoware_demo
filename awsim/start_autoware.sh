#!/bin/bash
# Start Autoware for AWSIM, which must be running already (Ctrl+C to stop)
# Usage: ./start_autoware.sh [launch arguments...]
#        ./start_autoware.sh prepare   once, without AWSIM: convert the models for this GPU.
#                                      6 GB of GPU memory is not enough to do it beside AWSIM.
#                                      Stop it with Ctrl+C when no new *.engine files appear.
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-awsim
AW_IMAGE=universe-cuda-jazzy-2.1.1
AW_JOIN=awsim

MODELS=$HOME/autoware_data/ml_models
if [ ! -f "$MODELS/lidar_centerpoint/base/pts_backbone_neck_head.onnx" ]; then
    echo "Models not found. Run ./download.sh first." >&2
    exit 1
fi
if [ "$1" = prepare ]; then
    AW_JOIN=
    set -- rviz:=false planning:=false control:=false localization:=false system:=false
elif [ -z "$(docker ps -q --filter name='^awsim$')" ]; then
    echo "AWSIM is not running. Run ./start_awsim.sh first." >&2
    exit 1
fi

# Writable: TensorRT stores the engines it builds on the first start next to the models
AW_DOCKER_ARGS=(-v "$MODELS":/autoware_models)
# Draw RViz on the CPU: AWSIM and the recognition models nearly fill 6 GB of GPU memory
AW_DOCKER_ARGS+=(-e LIBGL_ALWAYS_SOFTWARE=1 -e __GLX_VENDOR_LIBRARY_NAME=mesa)

aw_run ros2 launch autoware_launch e2e_simulator.launch.xml \
    data_path:=/autoware_models rviz_config:=/autoware.rviz \
    map_path:=/autoware_map/shinjuku-split \
    vehicle_model:=sample_vehicle sensor_model:=awsim_sensor_kit "$@"
