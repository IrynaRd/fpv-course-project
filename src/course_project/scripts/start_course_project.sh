#!/bin/bash
source /opt/ros/humble/setup.bash
source ~/ardu_ws/install/setup.bash
source ~/fpv_course_project/install/setup.bash

ros2 launch course_project mission.launch.py \
    experiment:="${1:-smoothing_changes_cease}" \
    route:="${2:-r02}"