"""Note-bar text guards. Catering must say August (project instructions)."""
import config
p = config.WORK_HTML
h = open(p).read()
h = h.replace('Since September 2026 the venue writes one proposal', 'Since August 2026 the venue writes one proposal')
h = h.replace('Catering quoted before September 2026', 'Catering quoted before August 2026')
assert 'Since August 2026 the venue writes one proposal' in h and 'Catering quoted before August 2026' in h
import re
M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
am = config.ACTUAL_MONTHS_2026
if am >= 12:
    note = 'Jan &ndash; Nov 2026 goals are actuals; Dec is in progress.'
else:
    note = 'Jan &ndash; %s 2026 goals are actuals; %s &ndash; Dec are forecasted goals.' % (M[am-2], M[am-1])
pat = re.compile(r'Jan &ndash; [A-Z][a-z]{2} 2026 goals are actuals; [^.<]*\.')
assert len(pat.findall(h)) == 1, 'forecast note not found'
h = pat.sub(note, h)
open(p, 'w').write(h); print('notes ok')
