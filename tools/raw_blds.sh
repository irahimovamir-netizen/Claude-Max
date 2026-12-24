#!/bin/sh
# Quick unbaked looks of buildings on one sheet: tools/raw_blds.sh id id ... -> build/raw_blds.png
cd "$(dirname "$0")/blender"
L=${LOGS:-/tmp}
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 buildings.py {} --raw --shot > "'"$L"'/raw_{}.log" 2>&1 || grep -B2 -A2 Error "'"$L"'/raw_{}.log" | tail -5'
python3 - "$@" <<'P'
import sys, math
from PIL import Image
ids = sys.argv[1:]
c = 4
im = Image.new('RGB', (c * 480, math.ceil(len(ids) / c) * 320), (60, 60, 60))
for i, k in enumerate(ids):
    try: im.paste(Image.open(f'../../build/{k}.png').convert('RGB').resize((480, 320)), (i % c * 480, i // c * 320))
    except Exception as e: print(k, e)
im.save('../../build/raw_blds.png')
P
