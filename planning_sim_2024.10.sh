#!/bin/bash
# Autoware 2024.10 (image universe-20241021) Planning Simulator (Ctrl+C to stop)
docker run -it --rm --name autoware-planning-sim --hostname "$(hostname)" --shm-size=2g \
 -e __GLX_VENDOR_LIBRARY_NAME=mesa -e LIBGL_ALWAYS_SOFTWARE=1 -e RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \
 -e DISPLAY=$DISPLAY -e XAUTHORITY=/tmp/.xauth -v "$XAUTHORITY":/tmp/.xauth:ro -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
 -v ~/autoware_map:/autoware_map:ro -v ~/autoware_data:/root/autoware_data:ro \
 ghcr.io/autowarefoundation/autoware:universe-20241021-amd64 \
 ros2 launch autoware_launch planning_simulator.launch.xml \
 map_path:=/autoware_map/sample-map-planning vehicle_model:=sample_vehicle sensor_model:=sample_sensor_kit
echo SIM_EXIT=$?
