#!/bin/bash
# Drive the same route and scenarios as the planning-sim demo
# Usage: ./drive.sh [clear|pedestrian|parked-car|blocking-car]
source "$(dirname "$(readlink -f "$0")")/../common/autoware.sh"
AW_NAME=autoware-diffusion-planner
aw_python planning-sim/drive.py "$@"
