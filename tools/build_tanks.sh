#!/bin/sh
# Rebuild every tank model, two at a time.
cd "$(dirname "$0")/blender" && printf '%s\n' ussr_tank_04 ger_tank_06 ussr_tank_06 ger_tank_03 | xargs -P 2 -I{} sh -c 'python3 tanks.py {} --shot > "${LOGS:-/tmp}/{}.log" 2>&1'
