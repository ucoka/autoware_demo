#!/bin/bash
# Planning Simulator with the Diffusion Planner, an AI planner (Ctrl+C to stop)
# Usage: ./start.sh [launch arguments...]   e.g. ./start.sh rviz:=false
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-diffusion-planner
AW_IMAGE=autoware-demo:diffusion-planner-2.1.1

MODELS=$HOME/autoware_data/ml_models
if [ ! -f "$MODELS/diffusion_planner/v5.0/diffusion_planner_decoder.onnx" ]; then
    echo "Model not found. Run ./download_model.sh first." >&2
    exit 1
fi
docker build -t "$AW_IMAGE" - <"$(dirname "$(readlink -f "$0")")/Dockerfile" || exit 1

# Writable: TensorRT stores the engine it builds on the first start next to the model
AW_DOCKER_ARGS=(-v "$MODELS":/autoware_models)

aw_run ros2 launch autoware_launch planning_simulator.launch.xml \
    planning_setting:=diffusion_planner data_path:=/autoware_models \
    rviz_config:=/autoware.rviz map_path:=/autoware_map/sample-map-planning \
    vehicle_model:=sample_vehicle sensor_model:=sample_sensor_kit "$@"
