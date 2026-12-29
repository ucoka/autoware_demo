#!/bin/bash
# Drive straight on through Shinjuku. AWSIM and Autoware must be running.
# Usage: ./drive.sh [distance in metres]   default: 200
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-awsim
aw_python awsim/drive.py "$@"
