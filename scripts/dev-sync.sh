#!/bin/zsh
# Leave this running in a Terminal tab while Claude tests in the Simulator:
#   ./scripts/dev-sync.sh
# Every few seconds it checks GitHub. When Claude pushes, it pulls the new code and regenerates
# the Xcode project, so Claude can build and test without you typing anything. Ctrl-C to stop.
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
INTERVAL=${1:-5}

sync_now() {
  git pull --ff-only --quiet || { print -P "%F{red}git pull failed (local changes?). Fix it, then this keeps going.%f"; return 1; }
  xcodegen generate --quiet && print -P "%F{green}$(date +%H:%M:%S)  up to date at $(git log -1 --format='%h %s')%f"
}

print -P "%F{magenta}▸ Watching GitHub for new commits every ${INTERVAL}s (Ctrl-C to stop)%f"
sync_now
while true; do
  sleep "$INTERVAL"
  git fetch --quiet origin main 2>/dev/null || continue
  if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
    sync_now
  fi
done
