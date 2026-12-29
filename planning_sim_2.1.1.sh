#!/bin/bash
# Autoware 2.1.1 Planning Simulator (Ctrl+C to stop)
D=$(dirname "$(readlink -f "$0")")
docker run -it --rm --name autoware-planning-sim --hostname "$(hostname)" --cap-add=NET_ADMIN --shm-size=2g \
 -e LIBGL_ALWAYS_SOFTWARE=1 -e QT_X11_NO_MITSHM=1 -e HOST_UID=$(id -u) -e HOST_GID=$(id -g) \
 -e DISPLAY=$DISPLAY -e XAUTHORITY=/tmp/.xauth -v "$XAUTHORITY":/tmp/.xauth:ro -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
 -v "$D/cyclonedds.xml":/home/aw/cyclonedds.xml:ro -v "$D/autoware211.rviz":/autoware211.rviz:ro \
 -v ~/autoware_map:/autoware_map:ro \
 ghcr.io/autowarefoundation/autoware:universe-jazzy-2.1.1 \
 ros2 launch autoware_launch planning_simulator.launch.xml rviz_config:=/autoware211.rviz \
 map_path:=/autoware_map/sample-map-planning vehicle_model:=sample_vehicle sensor_model:=sample_sensor_kit
echo SIM_EXIT=$?
