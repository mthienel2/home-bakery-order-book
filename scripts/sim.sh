#!/bin/zsh
# Build the latest code and run it in the iOS Simulator:
#   ./scripts/sim.sh                 # newest iPhone simulator
#   ./scripts/sim.sh "iPad Air 13-inch (M3)"
#   ./scripts/sim.sh --fresh         # erase the app's data first (onboarding again)
#   ./scripts/sim.sh --no-paywall    # skip the paywall (Debug builds only)
# Prices on the paywall only load when run from Xcode (⌘R), which uses Crumb.storekit.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"

FRESH=0; DEVICE=""; LAUNCH_ARGS=()
for arg in "$@"; do
  case "$arg" in
    --fresh) FRESH=1 ;;
    --no-paywall) LAUNCH_ARGS+=(-skipPaywall) ;;
    *) DEVICE="$arg" ;;
  esac
done
BUNDLE=com.mthienel.crumblebake

step() { print -P "\n%F{magenta}▸ $1%f" }

step "Pulling the latest code"
git pull --ff-only

step "Generating the Xcode project"
xcodegen generate --quiet

if [ -z "$DEVICE" ]; then
  DEVICE=$(xcrun simctl list devices available | grep -E '^\s+iPhone' | grep -v -i 'se\b' | tail -1 | sed -E 's/^ +//; s/ \([0-9A-F-]{36}\).*//')
fi
UDID=$(xcrun simctl list devices available | grep -F "    $DEVICE (" | head -1 | grep -oE '[0-9A-F-]{36}')
[ -n "$UDID" ] || { echo "No simulator named \"$DEVICE\". See: xcrun simctl list devices available"; exit 1; }

step "Starting $DEVICE"
xcrun simctl boot "$UDID" 2>/dev/null || true
open -a Simulator --args -CurrentDeviceUDID "$UDID"

step "Building (Debug)"
xcodebuild -quiet \
  -project Crumb.xcodeproj -scheme Crumb -configuration Debug \
  -destination "id=$UDID" \
  -derivedDataPath build/sim \
  build

if [ "$FRESH" = 1 ]; then
  step "Removing the old copy and its data"
  xcrun simctl uninstall "$UDID" "$BUNDLE" || true
fi

step "Installing and launching"
xcrun simctl install "$UDID" build/sim/Build/Products/Debug-iphonesimulator/Crumb.app
xcrun simctl terminate "$UDID" "$BUNDLE" 2>/dev/null || true
xcrun simctl launch "$UDID" "$BUNDLE" "${LAUNCH_ARGS[@]}"

step "Running on $DEVICE"
