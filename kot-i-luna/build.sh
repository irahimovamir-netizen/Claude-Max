#!/bin/sh
# Rebuild the film: LIB=<Lemo-Opuscar library folder> sh build.sh   (Node 20+, ffmpeg 7+, Python .venv of the library)
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$HOME/lemo-opuscar}; export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
cd "$LIB"; PY="$LIB/.venv/bin/python"; "$PY" core/audio/sampler.py --need "$HERE/mix.py"
node core/render/events.mjs "$HERE"; "$PY" -I "$HERE/mix.py"
node core/render/video.mjs "$HERE" --fps 30 --workers "${WORKERS:-3}" --out "$HERE/out/video.mp4"
LEMO_COLOR=bt709 sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/out/master.mp4" 30 0
# delivery copy: same sound, lighter picture (the master is over 100 MB)
ffmpeg -v error -y -i "$HERE/out/master.mp4" -c:v libx264 -preset medium -crf 24 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$HERE/kot-i-luna.mp4"
