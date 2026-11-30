"""Substitute the 7 data blocks and the header date into a copy of the pristine upload."""
import json, re, sys
import config, os
SNAP = sys.argv[1] if len(sys.argv) > 1 else config.SNAP_LABEL
h = open(config.PRIOR_HTML).read()
B = json.load(open('blocks.json'))
for name, text in B.items():
    pat = re.compile(r'const ' + name + r' = \{.*?\n\};', re.DOTALL)
    assert len(pat.findall(h)) == 1, name
    h = pat.sub(lambda m: text, h)
n = len(re.findall(r'Data snapshot [A-Z][a-z]+ \d+, \d{4}', h)); assert n == 1
h = re.sub(r'Data snapshot [A-Z][a-z]+ \d+, \d{4}', 'Data snapshot ' + SNAP, h)
am_pat = re.compile(r'const ACTUAL_MONTHS_2026 = \d+;[^\n]*')
assert len(am_pat.findall(h)) == 1
h = am_pat.sub('const ACTUAL_MONTHS_2026 = %d; // set from the refresh date by config.py' % config.ACTUAL_MONTHS_2026, h)
open(config.WORK_HTML, 'w').write(h)
print('applied', list(B), SNAP)
