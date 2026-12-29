#!/usr/bin/env bash
# Builds android/out/DoorsClosing.apk without Android Studio.
# Needs: a JDK (11+), curl, and on Ubuntu: apt-get install aapt apksigner zipalign
set -euo pipefail
cd "$(dirname "$0")"
VERSION=19
TOOLS=${TOOLS:-.tools} OUT=out
KEY=${KEYSTORE:-.keys/doors-closing.p12}
mkdir -p "$TOOLS" "$OUT"
rm -rf "$OUT/work" && mkdir -p "$OUT/work"/{classes,dex,assets/www}

get() { [ -s "$TOOLS/$1" ] || { curl -fsSL "$2" -o "$TOOLS/$1.part" && mv "$TOOLS/$1.part" "$TOOLS/$1"; }; }
get r8.jar https://storage.googleapis.com/r8-releases/raw/8.5.35/r8lib.jar
get android-34.jar https://repo1.maven.org/maven2/org/robolectric/android-all/14-robolectric-10818077/android-all-14-robolectric-10818077.jar

# the game itself, minus the web fonts link: the letters are in css/fonts.css
cp -r ../index.html ../css ../js ../vendor "$OUT/work/assets/www/"
sed -i '/fonts\.googleapis\.com\|fonts\.gstatic\.com/d' "$OUT/work/assets/www/index.html"

javac -Xlint:-options -nowarn --release 8 -classpath "$TOOLS/android-34.jar" -d "$OUT/work/classes" $(find src -name '*.java')
java -cp "$TOOLS/r8.jar" com.android.tools.r8.D8 --release --min-api 24 --lib "$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")" --lib "$TOOLS/android-34.jar" --output "$OUT/work/dex" $(find "$OUT/work/classes" -name '*.class')
aapt package -f -M AndroidManifest.xml -S res -A "$OUT/work/assets" -I "$TOOLS/android-34.jar" \
  --min-sdk-version 24 --target-sdk-version 34 --version-code $VERSION --version-name "$VERSION" -F "$OUT/work/raw.apk" "$OUT/work/dex"
zipalign -f -p 4 "$OUT/work/raw.apk" "$OUT/work/aligned.apk"

# The signing key stays on this machine (git ignores it). Keep it: updates must be signed with the same key.
if [ ! -s "$KEY" ]; then
  mkdir -p "$(dirname "$KEY")"; (umask 077; head -c 24 /dev/urandom | base64 | tr -d '/+=' > "$KEY.pass")
  keytool -genkeypair -storetype PKCS12 -keystore "$KEY" -alias game -keyalg RSA -keysize 3072 -validity 12000 -dname "CN=Doors Closing" -storepass:file "$KEY.pass"
fi
apksigner sign --ks "$KEY" --ks-key-alias game --ks-pass "file:$KEY.pass" --v1-signing-enabled true --v2-signing-enabled true --out "$OUT/DoorsClosing.apk" "$OUT/work/aligned.apk"
rm -rf "$OUT/work"; ls -l "$OUT/DoorsClosing.apk"
