#!/bin/bash
# Weekly sales funnel refresh. Usage: sales_funnel/run.sh YYYY-MM-DD <astorian events> <astorian leads> <lt events> <lt leads> [jackson events]
# Calendars: data/cal_base (full tour history from the Nov 29 2026 Google exports) plus data/cal_extra
# (tours pulled each week through the Google Calendar connector, merged by pipeline/cal_from_json.py).
# Builds build/index.html from this week's data inside last week's published page (site/index.html).
set -e
S="$(cd "$(dirname "$0")" && pwd)"; DATE="${1:?date}"; shift
FILES=(); for f in "$@"; do FILES+=("$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"); done
cd "$S/pipeline"; rm -rf cal && mkdir cal
for f in "$S"/data/cal_base/*.ics; do cp "$f" cal/; done
for f in "$S"/data/cal_extra/*.ics; do b=$(basename "$f" .ics); cp "$f" "cal/${b}_extra.ics"; done
export PULL_DATE="$DATE"
[ -f funnel_data.json ] && cp funnel_data.json funnel_data_prev.json || python3 - "$S/site/index.html" <<'PY'
import sys,re,json
h=open(sys.argv[1]).read(); i=h.index('const D = ')+10; j=h.index(';\nvar venue=')
open('funnel_data_prev.json','w').write(h[i:j])
PY
python3 run_with.py "$DATE" "${FILES[@]}"
mkdir -p "$S/build" && python3 build_html.py "$S/site/index.html" "$S/build/index.html"
sed -n '/<script>/,/<\/script>/p' "$S/build/index.html" | sed '1d;$d' > "$S/build/check.js" && node --check "$S/build/check.js" && echo "node check ok"
python3 weekdiff.py funnel_data_prev.json funnel_data.json > "$S/build/weekdiff.txt"; head -60 "$S/build/weekdiff.txt"
