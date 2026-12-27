"""Build sales_funnel.html by putting this week's funnel_data.json into last week's published page.
The page code is unchanged week to week (mkfunnel.py only swaps in the data), so this matches a full build."""
import json, sys

# Dec 27 2026 (Marwah): the pace marker reads against the goal, not "historical pace". Idempotent text patches.
PATCHES = [
    ("Historical pace by now: ${M(x.should_be)}.", "On pace for the goal by now: ${M(x.should_be)}."),
    ('<th class="r">Historical pace<br>by now</th>', '<th class="r">On pace for<br>goal by now</th>'),
    ("<b>Historical pace by now</b> is where each venue would be today if ${Y} signs at the same pace ${Y-2} and ${Y-1} did. By this date the year before, about ${Math.round(A.share_now*100)}% of a year's venue revenue was already signed at the Astorian and ${Math.round(L.share_now*100)}% at Le Tesserae. The black line on each bar marks it.",
     "<b>On pace for goal by now</b> is where each venue needs to be today to reach its ${Y} goal, based on how a year usually fills: by this date in ${Y-2} and ${Y-1}, about ${Math.round(A.share_now*100)}% of a year's venue revenue was already signed at the Astorian and ${Math.round(L.share_now*100)}% at Le Tesserae. The black line on each bar marks it, so a bar short of the line is behind the goal's pace."),
]
h = open(sys.argv[1]).read()
i = h.index('const D = ') + len('const D = '); j = h.index(';\nvar venue=')
d = json.load(open('funnel_data.json'))
out = h[:i] + json.dumps(d, separators=(',', ':')) + h[j:]
for a, b in PATCHES:
    out = out.replace(a, b)
assert 'Historical pace' not in out, 'pace label patch did not apply'
open(sys.argv[2] if len(sys.argv) > 2 else 'sales_funnel.html', 'w').write(out)
print('written')
