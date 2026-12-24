#!/bin/sh
# Quick unbaked look at vehicles: tools/raw_sheet.sh id id ... -> build/raw_sheet.png
cd "$(dirname "$0")/blender"
L=${LOGS:-/tmp}
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "timeout 100 python3 ${SCRIPT:-tanks.py} {} --raw > $L/r_{}.log 2>&1"
for i in "$@"; do echo "$i: $(grep -E 'RAW|Error|line [0-9]+' $L/r_$i.log | tail -3 | tr '\n' ' ')"; done
python3 - "$@" <<'P'
import sys, os
from PIL import Image
ids = sys.argv[1:]
W = Image.new('RGB', (1280, 360 * len(ids)))
for i, n in enumerate(ids):
    for j, k in enumerate('ab'):
        f = f'../../build/raw_{n}_{k}.png'
        if os.path.exists(f): W.paste(Image.open(f).convert('RGB'), (j * 640, i * 360))
W.save('../../build/raw_sheet.png')
P
