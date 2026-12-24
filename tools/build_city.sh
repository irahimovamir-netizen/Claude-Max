#!/bin/sh
# Rebuild city pieces (or given names), two at a time.
cd "$(dirname "$0")/blender"
[ $# -eq 0 ] && set -- hedgehog sandbags crates barrels wire pole lamp_post house_b house_a house_c house_d factory chimney rubble_a rubble_b fountain tram truck birch_1 birch_2 birch_3 snag_1 snag_2
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 city.py {} $SHOT > "${LOGS:-/tmp}/c_{}.log" 2>&1'
