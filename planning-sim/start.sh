#!/bin/bash
# Planning Simulator (Ctrl+C to stop)
# Usage: ./start.sh [launch arguments...]   e.g. ./start.sh rviz:=false
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-planning-sim

aw_run ros2 launch autoware_launch planning_simulator.launch.xml \
    rviz_config:=/autoware.rviz map_path:=/autoware_map/sample-map-planning \
    vehicle_model:=sample_vehicle sensor_model:=sample_sensor_kit "$@"
