#!/bin/sh
# tests/run_matches.sh [processes] [matches each] [first seed] [pair: 0 USSR-Germany, 1 USA-Germany, 2 USSR-USA]  - bot against bot, in parallel
cd "$(dirname "$0")/.."
i=0
while [ $i -lt ${1:-3} ]; do
	timeout 280 godot --headless --path . -s tests/run_tests.gd -- rules=0 matches=${2:-2} seed=$((${3:-1} + i * 20)) pair=${4:-0} 2>&1 | grep -E 'match|SCRIPT|FAIL|res://' &
	i=$((i + 1))
done
wait
