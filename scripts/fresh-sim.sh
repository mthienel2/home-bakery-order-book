#!/bin/zsh
# Reinstall the last Simulator build with no data and launch it past the paywall, ready for
# maestro/flows. Usage: ./scripts/fresh-sim.sh [simulator UDID] [path to Crumb.app]
# Extra launch arguments go in EXTRA_ARGS, e.g. EXTRA_ARGS="-screenshotData" for App Store screenshots.
set -euo pipefail
UDID=${1:-$(xcrun simctl list devices booted | grep -oE '[0-9A-F-]{36}' | head -1)}
APP=${2:-$(ls -td ~/Library/Developer/XcodeBuildMCP/workspaces/*/DerivedData/Crumb-*/Build/Products/Debug-iphonesimulator/Crumb.app build/sim/Build/Products/Debug-iphonesimulator/Crumb.app 2>/dev/null | head -1 || true)}
BUNDLE=com.mthienel.crumblebake
xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
xcrun simctl uninstall "$UDID" "$BUNDLE" || true
# The keychain outlives an uninstall and holds the sign-in, which would sync the old data back.
xcrun simctl keychain "$UDID" reset
xcrun simctl install "$UDID" "$APP"
xcrun simctl launch "$UDID" "$BUNDLE" -skipPaywall ${=EXTRA_ARGS:-}
echo "Fresh install running on $UDID"
