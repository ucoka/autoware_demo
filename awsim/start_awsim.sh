#!/bin/bash
# Start AWSIM, the 3D simulator (Ctrl+C to stop)
# Usage: ./start_awsim.sh [lightweight|full] [AWSIM arguments...]
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=awsim
AW_MEMORY=8g
AW_IMAGE=universe-cuda-jazzy-2.1.1

edition=${1:-lightweight}; shift
case $edition in
    lightweight) name=AWSIM-Demo-Lightweight ;;
    full) name=AWSIM-Demo ;;
    *) echo "Usage: $0 [lightweight|full] [AWSIM arguments...]" >&2; exit 1 ;;
esac
if [ ! -d "$HOME/awsim/$edition/$name" ]; then
    echo "AWSIM not found. Run ./download.sh first." >&2
    exit 1
fi
AW_DOCKER_ARGS=(-v "$HOME/awsim/$edition/$name":/awsim:ro)

# AWSIM brings its own ROS 2 libraries, so hide the ones of the container
aw_run env -u LD_LIBRARY_PATH -u AMENT_PREFIX_PATH -u PYTHONPATH -u ROS_DISTRO \
    bash "/autoware_demo/awsim/run_player.sh" "$name" \
    -screen-fullscreen 0 -screen-width 1280 -screen-height 720 "$@"
