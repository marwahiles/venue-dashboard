"""Build sales_funnel.html by putting this week's funnel_data.json into last week's published page.
The page code is unchanged week to week (mkfunnel.py only swaps in the data), so this matches a full build."""
import json, sys
h = open(sys.argv[1]).read()
i = h.index('const D = ') + len('const D = '); j = h.index(';\nvar venue=')
d = json.load(open('funnel_data.json'))
open(sys.argv[2] if len(sys.argv) > 2 else 'sales_funnel.html', 'w').write(h[:i] + json.dumps(d, separators=(',', ':')) + h[j:])
print('written')
