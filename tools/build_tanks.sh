#!/bin/sh
# Rebuild every vehicle (or the given ids), two at a time.
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- $(for s in ussr usa ger; do for i in 01 02 03 04 05 06 07 08 09 10; do echo ${s}_tank_$i; done; done)
printf '%s\n' "$@" | xargs -P ${JOBS:-2} -I{} sh -c 'nice -n 5 python3 tanks.py {} > "${LOGS:-/tmp}/{}.log" 2>&1'
