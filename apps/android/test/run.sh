#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
# Führt alle Android-Tests aus, die ohne Gerät möglich sind:
#   1) Java-Kerntests (AssetServer, ExportBuffer, PhotoPaths, BuildInfo)
#   2) Browser-Test der Brücke gegen den echten AssetServer + die echte Nutzlast (benötigt Playwright, z. B. aus apps/desktop/node_modules)
# Aufruf (aus apps/android):  ./test/run.sh [Nutzlast-Ordner]
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_TOOL_OPTIONS=
PAYLOAD="$(cd "${1:-../desktop/payload}" && pwd)"
CLASSES="$(mktemp -d)"
trap 'rm -rf "$CLASSES"' EXIT
javac -source 8 -target 8 -Xlint:all -Xlint:-options -Werror -encoding UTF-8 -d "$CLASSES" \
  src/app/beekeeper3000/monitor/{AssetServer,ExportBuffer,BuildInfo,PhotoPaths}.java test/app/beekeeper3000/monitor/*.java
java -Dstdout.encoding=UTF-8 -cp "$CLASSES" app.beekeeper3000.monitor.CoreTest
NODE_PATH="${NODE_PATH:-$(cd ../desktop && pwd)/node_modules}" PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-/opt/pw-browsers}" NODE_OPTIONS= \
  BM_ANDROID_CLASSES="$CLASSES" BM_PAYLOAD="$PAYLOAD" node test/bridge.e2e.cjs
