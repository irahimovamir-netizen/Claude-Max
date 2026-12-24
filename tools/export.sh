#!/bin/bash
# tools/export.sh [windows|android]
# Builds build/Rubezh45_windows.zip and build/Rubezh45.apk side by side.
# The Android build comes from a copy of the project whose textures are cut to 1024 px.
# Needs: Godot export templates, Android SDK path in the Godot editor settings,
# GODOT_ANDROID_KEYSTORE_RELEASE_PATH / _USER / _PASSWORD in the environment.
set -e
cd "$(dirname "$0")/.."
P=$PWD; W=${WORK:-$(mktemp -d)}; mkdir -p build/win
# Godot's importer sometimes hangs with idle threads: when no file appears for 60 s it is started again.
import_all() {
	local d="$1/.godot/imported" pid n o t k
	for k in 1 2 3 4 5 6 7 8; do
		godot --headless --path "$1" --import & pid=$!
		o=-1; t=0
		while kill -0 $pid 2>/dev/null; do
			sleep 5
			n=$(ls "$d" 2>/dev/null | wc -l)
			if [ "$n" = "$o" ]; then t=$((t + 5)); else t=0; o=$n; fi
			if [ $t -ge 60 ]; then echo "import hangs, again"; kill -9 $pid; break; fi
		done
		if wait $pid; then return 0; fi
	done
	return 1
}
windows() {
	godot --headless --path "$P" --export-release Windows "$P/build/win/Rubezh45.exe"
	(cd "$W" && godot --headless --main-pack "$P/build/win/Rubezh45.pck" -s "$P/tools/check_pack.gd")
	(cd build/win && rm -f ../Rubezh45_windows.zip && zip -q -9 ../Rubezh45_windows.zip Rubezh45.exe Rubezh45.pck)
}
android() {
	rm -rf "$W/android" && mkdir -p "$W/android"
	tar -C "$P" --exclude=./.git --exclude=./build --exclude=./.godot -cf - . | tar -C "$W/android" -xf -
	# 0 (full size) becomes 1024, 1024 becomes 512
	find "$W/android/assets/models" "$W/android/assets/textures" -name '*.import' -exec \
		sed -i -E 's#^process/size_limit=1024$#process/size_limit=512#; s#^process/size_limit=0$#process/size_limit=1024#' {} +
	sed -i 's#^textures/vram_compression/import_s3tc_bptc=true#textures/vram_compression/import_s3tc_bptc=false#' "$W/android/project.godot"
	import_all "$W/android"
	godot --headless --path "$W/android" --export-release Android "$P/build/Rubezh45.apk"
}
case "$1" in
	windows) windows; exit;;
	android) android; exit;;
esac
windows > build/win.log 2>&1 & A=$!
android > build/android.log 2>&1 & B=$!
R=0; wait $A || R=1; wait $B || R=1
ls -la build/*.zip build/*.apk
exit $R
