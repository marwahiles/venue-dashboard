"""Restore check (shared rule 7): compare every embedded data value in a built page against
the published page. Usage: python3 restore_check.py <published.html> <built.html>
Events are paired on name + date; the cancel flag (field 16) exists only in the built page."""
import json, re, sys

FIELDS = ['name', 'date', 'venue', 'type', 'menu', 'bev', 'rentals', 'staff', 'other', 'prodFee', 'convFee',
          'tax', 'status', 'amtDue', 'held', 'grandTotal', 'cancelRetained']


def consts(path):
    h = open(path).read()
    ven = json.loads(re.search(r'const VENUES=(\[.*?\]);\n', h).group(1))
    ev = json.loads(re.search(r'const EV=(\[.*?\]);\n', h, re.S).group(1))
    dr = re.search(r'const DROPPED_TASTINGS=(\d+), DROPPED_CANCELLED=(\d+);', h).groups()
    snap = re.search(r"const SNAPSHOT\s*=\s*new Date\('([\d-]+)T", h).group(1)
    for e in ev:                     # resolve venue index to its name so arrays can be compared by meaning
        e[2] = ven[e[2]]
    return ven, ev, tuple(map(int, dr)), snap


def main(pub, new):
    pv, pe, pd, ps = consts(pub)
    nv, ne, nd, ns = consts(new)
    diffs = 0
    print('snapshot', ps, ns)
    if pv != nv:
        print('VENUES differ:', pv, nv); diffs += 1
    if pd != nd:
        print('DROPPED_TASTINGS/CANCELLED differ:', pd, nd); diffs += 1
    key = lambda e: (e[0], e[1])
    P, N = {}, {}
    for e in pe: P.setdefault(key(e), []).append(e)
    for e in ne: N.setdefault(key(e), []).append(e)
    for k in sorted(set(P) | set(N), key=lambda k: (k[1], k[0])):
        a, b = P.get(k, []), N.get(k, [])
        if len(a) != len(b):
            print('ROW COUNT', k, 'published', len(a), 'built', len(b), (a or b)[0][15]); diffs += 1
            continue
        for x, y in zip(a, b):
            for i in range(16):
                if x[i] != y[i]:
                    print('VALUE', k, FIELDS[i], x[i], '->', y[i]); diffs += 1
            if len(y) > 16 and y[16]:
                print('CANCEL FLAG', k, y[15]); diffs += 1
    order_same = [key(e) for e in pe] == [key(e) for e in ne]
    print('row order identical:', order_same)
    print('differences:', diffs)
    return diffs


if __name__ == '__main__':
    sys.exit(1 if main(*sys.argv[1:3]) else 0)
