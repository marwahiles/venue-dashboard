#!/bin/bash
# After Marwah approves: promote the build to the site and roll the baseline forward.
set -e
P="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$P")"; cd "$ROOT"
cp build/venue_executive_dashboard.html site/index.html
cp site/index.html data/baseline/published.html
python3 - "$ROOT" <<'PY'
import sys,glob,shutil,os
sys.path.insert(0, sys.argv[1]+'/pipeline'); from common import identify
f = identify()
shutil.copy(f[('astorian','events')][0], sys.argv[1]+'/data/baseline/astorian_event.csv')
shutil.copy(f[('lt','events')][0], sys.argv[1]+'/data/baseline/lt_event.csv')
print('baseline rolled forward')
PY
cp build/out/events_snapshot_*.json data/snapshots/ 2>/dev/null || true
echo "site/index.html updated; commit and push to publish"
