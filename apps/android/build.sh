#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
# Baut die Android-App „Beekeeper Monitor“ OHNE Gradle/Android Studio – nur mit freien Debian/Ubuntu-Paketen:
#   sudo apt install default-jdk-headless aapt apksigner zipalign dalvik-exchange android-sdk-platform-23
# Aufruf (aus dem Ordner apps/android):
#   ./build.sh --payload ../desktop/payload --out ../dist [--keystore Datei.keystore --pass-file Passwort.txt]
# Ohne --keystore wird ein neuer Schlüssel erzeugt und neben die APK in <out>/signatur-beekeeper-monitor/ gelegt.
# WICHTIG: Schlüssel und Passwort nie in Git, nie in Quell-Archive. Spätere Updates der App müssen mit demselben Schlüssel
# signiert werden, sonst verlangt Android das Deinstallieren (dabei gehen die lokalen Beobachtungen verloren).
#
# Umgebungsvariablen: ANDROID_JAR (Vorgabe /usr/lib/android-sdk/platforms/android-23/android.jar)
set -euo pipefail
cd "$(dirname "$0")"
export JAVA_TOOL_OPTIONS=

PAYLOAD="../desktop/payload"; OUT_DIR="../dist"; KS=""; PW=""
while [ $# -gt 0 ]; do
  case "$1" in
    --payload) PAYLOAD="$2"; shift 2 ;;
    --out) OUT_DIR="$2"; shift 2 ;;
    --keystore) KS="$2"; shift 2 ;;
    --pass-file) PW="$2"; shift 2 ;;
    *) echo "Unbekannte Option: $1"; exit 2 ;;
  esac
done
ANDROID_JAR="${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}"
MIN_SDK=21
TARGET_SDK=28
VERSION="$(python3 -c 'import json;print(json.load(open("../desktop/package.json"))["version"])')"
IFS=. read -r MA MI PA <<< "$VERSION"
VERSIONCODE=$(( MA * 10000 + MI * 100 + ${PA:-0} ))
MODE="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]+"/payload-manifest.json"))["mode"])' "$PAYLOAD")"
LABEL=""; [ "$MODE" = "release" ] || LABEL="ENTWURF-"
OUT="build"
APK_NAME="Beekeeper-Monitor-${LABEL}${VERSION}-android.apk"

for t in javac aapt zipalign apksigner dalvik-exchange keytool python3; do
  command -v "$t" >/dev/null || { echo "Werkzeug fehlt: $t (siehe Kopf dieser Datei)"; exit 1; }
done
[ -f "$ANDROID_JAR" ] || { echo "android.jar nicht gefunden: $ANDROID_JAR"; exit 1; }
[ -f "$PAYLOAD/payload-manifest.json" ] || { echo "Nutzlast fehlt: $PAYLOAD (erst: python3 -I apps/tools/stage_web.py --src . --out apps/desktop/payload)"; exit 1; }

rm -rf "$OUT"; mkdir -p "$OUT/classes" "$OUT/assets/bridge" "$OUT/res" "$OUT/lib-test"
mkdir -p "$OUT/assets/payload"
cp -r "$PAYLOAD"/. "$OUT/assets/payload/"
cp bridge/android-bridge.js "$OUT/assets/bridge/android-bridge.js"
# Ressourcen: eigene + Symbole aus der gemeinsamen Vorlage
cp -r res/. "$OUT/res/"
for d in mdpi hdpi xhdpi xxhdpi xxxhdpi; do
  mkdir -p "$OUT/res/drawable-$d"
  cp "../assets/android/drawable-$d/ic_launcher.png" "$OUT/res/drawable-$d/ic_launcher.png"
  cp "../assets/android/drawable-$d/ic_stat.png" "$OUT/res/drawable-$d/ic_stat.png"
done
sed -e "s/@VERSIONCODE@/$VERSIONCODE/" -e "s/@VERSION@/$VERSION/" AndroidManifest.xml > "$OUT/AndroidManifest.xml"

# 1) Quelltext übersetzen (Java 8, ohne Lambdas; Klassenbibliothek = Android 6 / API 23; alles Neuere per Reflexion)
javac -source 8 -target 8 -Xlint:all -Xlint:-options -Xlint:-deprecation -Werror -encoding UTF-8 \
      -bootclasspath "$ANDROID_JAR" -d "$OUT/classes" $(find src -name '*.java')

# 2) Dex-Datei
dalvik-exchange --dex --min-sdk-version="$MIN_SDK" --output="$OUT/classes.dex" "$OUT/classes"

# 3) Ressourcen + Manifest + Assets zu einer APK ohne Code (aapt lässt mit --ignore-assets nichts aus: auch Dateien mit „_“/„.“ am Anfang)
aapt package -f -M "$OUT/AndroidManifest.xml" -S "$OUT/res" -A "$OUT/assets" -I "$ANDROID_JAR" \
     --ignore-assets '!.svn:!.git:!.ds_store:!*.scc:.*:<dir>_*:!CVS:!thumbs.db:!picasa.ini:!*~' \
     --min-sdk-version "$MIN_SDK" --target-sdk-version "$TARGET_SDK" --version-code "$VERSIONCODE" --version-name "$VERSION" -F "$OUT/unsigned.apk"
( cd "$OUT" && aapt add -f unsigned.apk classes.dex >/dev/null )

# 4) ausrichten und signieren (v1 für Android 5–6, v2 ab Android 7)
zipalign -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
mkdir -p "$OUT_DIR"
if [ -z "$KS" ]; then
  KEYDIR="$OUT_DIR/signatur-beekeeper-monitor"; mkdir -p "$KEYDIR"; chmod 700 "$KEYDIR"
  KS="$KEYDIR/beekeeper-monitor.keystore"; PW="$KEYDIR/passwort.txt"
  if [ ! -f "$KS" ]; then
    echo "HINWEIS: neuer Signaturschlüssel in $KEYDIR – sicher aufbewahren, nie veröffentlichen, nie in Git."
    ( umask 077; head -c 24 /dev/urandom | base64 | tr -d '/+=\n' > "$PW" )
    keytool -genkeypair -keystore "$KS" -storepass:file "$PW" -keypass:file "$PW" -alias beekeeper-monitor -keyalg RSA -keysize 4096 \
            -validity 10000 -dname "CN=Beekeeper Monitor, O=Beekeeper3000-Mitwirkende" >/dev/null 2>&1
    chmod 600 "$KS"
  fi
fi
BM_KS_PASS="$(head -n1 "$PW")"; export BM_KS_PASS   # über die Umgebung statt Befehlszeile: nicht in der Prozessliste sichtbar
APK="$OUT_DIR/$APK_NAME"
apksigner sign --ks "$KS" --ks-key-alias beekeeper-monitor --ks-pass env:BM_KS_PASS --key-pass env:BM_KS_PASS \
         --min-sdk-version "$MIN_SDK" --v1-signing-enabled true --v2-signing-enabled true --out "$APK" "$OUT/aligned.apk"
rm -f "$APK.idsig"

# 5) prüfen
apksigner verify --verbose --min-sdk-version "$MIN_SDK" "$APK" | head -8
aapt dump badging "$APK" | grep -E "^(package|sdkVersion|targetSdkVersion|uses-permission|application-label:|launchable)" || true
echo "FERTIG: $APK ($(stat -c %s "$APK") Bytes, Modus $MODE)"
