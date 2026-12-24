#!/bin/sh
# Rebuild military buildings (or given ids), two at a time.
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- ussr_bld_08 ger_bld_08 ussr_bld_01 ger_bld_01 ussr_bld_03 ger_bld_03 ussr_bld_04 ger_bld_04 ussr_bld_05 ger_bld_05
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 buildings.py {} $SHOT > "${LOGS:-/tmp}/b_{}.log" 2>&1'
