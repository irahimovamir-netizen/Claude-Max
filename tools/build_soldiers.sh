#!/bin/sh
# Rebuild all 30 soldiers and faces, two at a time (weapons: python3 weapons.py, python3 arsenal.py). Optional args: ids
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- heads $(for a in ussr usa ger; do for i in 01 02 03 04 05 06 07 08 09 10; do echo ${a}_inf_$i; done; done)
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 soldiers.py {} --shot > "${LOGS:-/tmp}/{}.log" 2>&1'
