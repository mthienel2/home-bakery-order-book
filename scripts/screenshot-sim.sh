#!/bin/zsh
# Fresh install with the App Store screenshot bakery and a clean 9:41 status bar.
# Usage: ./scripts/screenshot-sim.sh <simulator UDID>
set -euo pipefail
UDID=${1:?simulator UDID}
xcrun simctl status_bar "$UDID" override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState charged --batteryLevel 100
EXTRA_ARGS="-screenshotData" "${0:A:h}/fresh-sim.sh" "$UDID"
