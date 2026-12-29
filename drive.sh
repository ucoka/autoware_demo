#!/bin/bash
# Drive the simulated car about 100 m along a fixed route of sample-map-planning
D=$(dirname "$(readlink -f "$0")")
docker exec -i autoware-planning-sim bash -c 'source /opt/autoware/setup.bash; python3 -' < "$D/drive.py" 2>&1
RC=$?
echo DRIVE_EXIT=$RC
exit $RC
