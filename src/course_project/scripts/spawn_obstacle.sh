#!/bin/bash

set -e
if [ "$#" -lt 2 ]; then
    echo "usage: $0 X Y [NAME]" >&2
    exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
MODEL="$HERE/../models/obstacle_box/model.sdf"
WORLD="${GZ_WORLD:-maze}"
NAME="${3:-obstacle_1}"
X=$(python3 -c "print($1 + ${START_X:-0})")
Y=$(python3 -c "print($2 + ${START_Y:-0})")

source /opt/ros/humble/setup.bash
echo "world=$WORLD name=$NAME map=($1, $2) -> world=($X, $Y)"
ros2 run ros_gz_sim create --world "$WORLD" --file "$MODEL" --name "$NAME" -x "$X" -y "$Y" -z 0