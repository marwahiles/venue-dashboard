"""Compare SALES/MIX/TEAM json in a dir against the constants in a published Jackson dashboard."""
import json, sys
h = open(sys.argv[1]).read()
def get(n):
    i = h.index(f'const {n} = ') + len(f'const {n} = '); j = h.index(';\n', i); return json.loads(h[i:j])
bad = 0
for n in ('SALES', 'MIX', 'TEAM'):
    A = get(n); B = json.load(open(f'{sys.argv[2]}/{n}.json'))
    if n == 'TEAM':
        for y in A:
            a = {t['name']: t for t in A[y]}; b = {t['name']: t for t in B.get(y, [])}
            for k in set(a) | set(b):
                if a.get(k) != b.get(k): bad += 1; print(n, y, k, a.get(k), b.get(k)) if bad < 40 else None
            if [t['name'] for t in A[y]] != [t['name'] for t in B.get(y, [])]: print('order', y, [t['name'] for t in A[y]][:6], [t['name'] for t in B.get(y, [])][:6])
        continue
    for l in A:
        for y in A[l]:
            a, b = A[l][y], B[l].get(y)
            if n == 'SALES':
                for m in range(12):
                    for k in a[m]:
                        if abs(a[m][k] - b[m][k]) > 0.01: bad += 1; print(n, l, y, m + 1, k, a[m][k], b[m][k]) if bad < 60 else None
            else:
                for k in a:
                    if abs(a[k] - b[k]) > 0.01: bad += 1; print(n, l, y, k, a[k], b[k]) if bad < 60 else None
print('mismatches', bad)
