#!/bin/bash
# Drive about 100 m along a fixed route of sample-map-planning
# Usage: ./drive.sh [clear|pedestrian|parked-car|blocking-car]
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-planning-sim
aw_python planning-sim/drive.py "$@"
