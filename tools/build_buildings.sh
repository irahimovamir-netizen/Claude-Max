#!/bin/sh
# Rebuild all 30 military buildings and the recon plane (or given ids), two at a time.
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- plane attacker bomber $(for a in ussr usa ger; do for i in 01 02 03 04 05 06 07 08 09 10; do echo ${a}_bld_$i; done; done)
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 buildings.py {} $SHOT > "${LOGS:-/tmp}/b_{}.log" 2>&1'
