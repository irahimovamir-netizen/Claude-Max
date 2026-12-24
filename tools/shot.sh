#!/bin/bash
# Screenshot without a video card: tools/shot.sh <WxH> key=value ...   (see scripts/main.gd)
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
R=$1; shift
M=${METHOD:-forward_plus}
xvfb-run -a -s "-screen 0 ${R}x24" godot --path "$(dirname "$0")/.." --audio-driver Dummy --rendering-driver vulkan --rendering-method $M --resolution $R --position 0,0 --fixed-fps ${FPS:-4} -- "$@"
