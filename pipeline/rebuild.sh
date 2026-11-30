#!/bin/bash
# Weekly refresh. Usage: REFRESH_DATE=YYYY-MM-DD pipeline/rebuild.sh
# Inputs:  data/incoming/ (this week's 4 Triple Seat CSVs), data/baseline/ (last week's events CSVs + published.html)
# Outputs: build/venue_executive_dashboard.html, build/out/* ; site/index.html only via publish.sh after approval
set -e
P="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$P")"; cd "$ROOT/build"
export REFRESH_DATE="${REFRESH_DATE:-$(TZ=America/Chicago date +%F)}"
export DATE_TAG="$REFRESH_DATE" OUT_DIR="$ROOT/build/out" SNAP_LABEL="$(python3 -c "import sys;sys.path.insert(0,'$P');import config;print(config.SNAP_LABEL)")"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
node "$P/dumpjs.js" "$ROOT/data/baseline/published.html" prior.json
python3 "$P/extract.py" && python3 "$P/build_blocks.py" && python3 "$P/apply.py" && python3 "$P/add_notes.py"
sed -n '/<script>/,/<\/script>/p' venue_executive_dashboard.html | sed '1d;$d' > check.js && node --check check.js && echo "node check ok"
node "$P/rendertest.js" venue_executive_dashboard.html
node "$P/dumpjs.js" venue_executive_dashboard.html new.json
python3 "$P/diff.py" > diff.txt && head -3 diff.txt
echo "refresh $REFRESH_DATE built; now run analysis (pace, reconcile, facts, kpis), write highlights, then publish.sh"
