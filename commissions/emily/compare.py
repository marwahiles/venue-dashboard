"""Restore check (SHARED_RULES 7): compare every embedded data value of two Emily tracker pages.

Usage: python3 commissions/emily/compare.py <published index.html> <rebuilt index.html>
Prints each difference by event and field, and the constants that differ. Exit 0 when the EV rows match.
"""
import json, re, sys

FIELDS = ['id', 'name', 'contact', 'venue', 'event date', 'beverage', 'grand total', 'sales tax', 'card fee',
          'discount', 'flags', 'source', 'amount due', 'booked', 'closed', 'guests', 'note']


def consts(path):
    h = open(path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^const ([A-Z_0-9]+) = (.*?);\s*(?://.*)?$', h, re.M):
        out[m.group(1)] = m.group(2)
    out['EV'] = json.loads(out['EV'].replace('<\\/', '</'))
    out['_snapshot_text'] = re.findall(r'Triple ?[Ss]eat (?:snapshot|export of) ([A-Z][a-z]+ \d+, \d{4})', h)
    return out


def main(a, b):
    A, B = consts(a), consts(b)
    # the id is the record's row position in the export, so it shifts between pulls; pair on the id
    # first, then on name + event date for anything left over
    ea = {r[0]: r for r in A['EV']}
    eb = {r[0]: r for r in B['EV']}
    la = {(r[1], r[4]): k for k, r in ea.items() if k not in eb}
    for k, r in list(eb.items()):
        if k not in ea and (r[1], r[4]) in la:
            ka = la[(r[1], r[4])]
            print(f'{r[1]} ({r[4]}): row id {ka} -> {k} (row moved in the export)')
            eb[ka] = eb.pop(k)
    diffs = 0
    for k in ea.keys() - eb.keys():
        print('only in published:', ea[k][1], ea[k][4], ea[k][6]); diffs += 1
    for k in eb.keys() - ea.keys():
        print('only in rebuilt:  ', eb[k][1], eb[k][4], eb[k][6]); diffs += 1
    for k in sorted(ea.keys() & eb.keys(), key=int):
        ra, rb = ea[k] + [''] * (17 - len(ea[k])), eb[k] + [''] * (17 - len(eb[k]))
        for i, f in enumerate(FIELDS):
            if i and ra[i] != rb[i]:
                print(f'{ra[1]} ({ra[4]}): {f} {ra[i]!r} -> {rb[i]!r}'); diffs += 1
    print(f'EV rows: published {len(ea)}, rebuilt {len(eb)}, field differences {diffs}')
    for k in sorted((A.keys() | B.keys()) - {'EV'}):
        if A.get(k) != B.get(k):
            print(f'constant {k}: {A.get(k)!r} -> {B.get(k)!r}')
    return diffs


if __name__ == '__main__':
    sys.exit(1 if main(*sys.argv[1:3]) else 0)
