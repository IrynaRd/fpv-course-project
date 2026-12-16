#!/bin/bash
WORLD="${GZ_WORLD:-maze}"
NAME="${1:-obstacle_1}"
gz service -s "/world/$WORLD/remove" --reqtype gz.msgs.Entity --reptype gz.msgs.Boolean \
    --timeout 2000 --req "name: \"$NAME\" type: MODEL"