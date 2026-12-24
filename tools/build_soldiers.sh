#!/bin/sh
# Rebuild soldiers, faces and weapons, two at a time. Optional args: ids
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- ussr_inf_01 ussr_inf_02 ussr_inf_03 ussr_inf_05 ger_inf_01 ger_inf_02 ger_inf_03 ger_inf_05 heads
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 soldiers.py {} --shot > "${LOGS:-/tmp}/{}.log" 2>&1'
