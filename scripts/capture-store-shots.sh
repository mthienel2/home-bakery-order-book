#!/bin/zsh
# Captures the raw App Store screens on one Simulator into design/app-store/raw/<name>/.
# Build the app for that Simulator first (Xcode or XcodeBuildMCP), then:
#   ./scripts/capture-store-shots.sh <simulator UDID> <name, e.g. iphone-6.9 or ipad-13>
set -uo pipefail
UDID=${1:?simulator UDID}; NAME=${2:?name}
ROOT=${0:A:h:h}; OUT="$ROOT/design/app-store/raw/$NAME"; TMP=$(mktemp -d)
export JAVA_HOME=${JAVA_HOME:-/opt/homebrew/opt/openjdk@17}
export PATH="$JAVA_HOME/bin:$HOME/.maestro/bin:$PATH" MAESTRO_DRIVER_STARTUP_TIMEOUT=240000
mkdir -p "$OUT"
"$ROOT/scripts/screenshot-sim.sh" "$UDID" >/dev/null; sleep 4
maestro --device "$UDID" test --test-output-dir "$TMP/a" "$ROOT/maestro/screenshots/capture.yaml" | grep -E "FAILED" || true
"$ROOT/scripts/fresh-sim.sh" "$UDID" >/dev/null; sleep 4
maestro --device "$UDID" test --test-output-dir "$TMP/b" "$ROOT/maestro/screenshots/capture-reveal.yaml" | grep -E "FAILED" || true
find "$TMP" -path "*takeScreenshot*" -name "*.png" -exec cp {} "$OUT/" \;
ls "$OUT"
