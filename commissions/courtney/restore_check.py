"""Restore check (SHARED_RULES.md rule 7) for Courtney's tracker.

Usage: python3 commissions/courtney/restore_check.py <export_dir> <snapshot YYYY-MM-DD> <published page> <rebuilt page>

1. Parser proof: the export read under the LEGACY rules (RULES.md as published) must reproduce the published
   page's EV array exactly, every booker's row, every field.
2. Rebuilt page vs published page: every embedded data value compared. Each difference is attributed to a
   shared rule; anything unattributed is printed as UNEXPLAINED and the script exits non-zero.
"""
import json, re, sys, os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tracker_data as TD  # noqa: E402
from build import page_ev, rv_row, st_row, usd  # noqa: E402

FIELDS = ['id', 'name', 'contact', 'owner', 'venue', 'date', 'beverage', 'grand total', 'sales tax', 'card fee',
          'discount', 'status flags', 'source', 'note', 'catering']


def consts(h):
    """Every top-level const in the script other than EV/TEAM, as text."""
    s = h[h.index('<script>\n'):]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'^const (\w+)\s*=\s*(.*?);\s*(?://.*)?$', s, re.M)
            if m.group(1) not in ('EV', 'TEAM')}


def main():
    folder, snap, pub_path, new_path = sys.argv[1:5]
    snap = date.fromisoformat(snap)
    pub_h, new_h = open(pub_path).read(), open(new_path).read()
    pub, new = page_ev(pub_h), page_ev(new_h)
    bad = 0

    legacy, _ = TD.load(folder, snap, 'legacy')
    leg = [TD.to_row(e) for e in legacy]
    same = json.dumps(leg, separators=(',', ':')) == json.dumps(pub, separators=(',', ':'))
    print(f'1. Parser proof, legacy rules vs published EV: {len(leg)} rows vs {len(pub)} rows, '
          f'{"IDENTICAL (every field of every row)" if same else "DIFFERENT"}')
    bad += not same

    shared, checks = TD.load(folder, snap, 'shared')
    held = {(h[1], h[2]) for h in checks['holds']}
    P = {r[0]: r for r in pub}
    N = {r[0]: r for r in new}
    others = [r for r in pub if r[3] != 0]
    print(f'\n2. Rebuilt page vs published page')
    print(f'   Shared rule 1 (privacy): {len(others)} other-booker rows removed from the page data '
          f'({sum(1 for r in others if r[5] < "2027")} for 2026, {sum(1 for r in others if "2027" <= r[5] < "2028")} for 2027, '
          f'{sum(1 for r in others if r[5] >= "2028")} for 2028). Rows left with owner != 0: {sum(1 for r in new if r[3] != 0)}')
    bad += any(r[3] != 0 for r in new)
    mine_pub = {k: r for k, r in P.items() if r[3] == 0}
    for k in mine_pub:
        if k not in N:
            print(f'   UNEXPLAINED: her event missing from rebuild: {mine_pub[k][1]} {mine_pub[k][5]}'); bad += 1
    for k in N:
        if k not in mine_pub:
            print(f'   UNEXPLAINED: event in rebuild not on published page: {N[k][1]} {N[k][5]}'); bad += 1
    for k, b in N.items():
        a = mine_pub.get(k)
        if not a or a == b:
            continue
        diff = [(FIELDS[i], a[i], b[i]) for i in range(15) if a[i] != b[i]]
        if (b[1], b[5]) in held:
            why = 'Shared rule 2 (stacked-proposal hold, PENDING_EDITS)'
        elif b[13] == TD.CANCEL_NOTE_SHARED:
            why = 'Shared rule 3 (cancelled CLOSED/DEFINITE: grand total is retained, counted with no deductions)'
        elif set(d[0] for d in diff) == {'status flags'} and b[5] == snap.isoformat():
            why = 'Shared rule 4 (event date on or before the snapshot counts as executed)'
        else:
            why = 'UNEXPLAINED'; bad += 1
        print(f'   {why}: {b[1]} ({b[5]}), qualified-basis value {usd(rv_row(a))} -> {usd(rv_row(b))} '
              f'({usd(rv_row(b) - rv_row(a))}), stage {st_row(a)} -> {st_row(b)}')
        for f, x, y in diff:
            print(f'       {f}: {x!r} -> {y!r}')

    pc, nc = consts(pub_h), consts(new_h)
    for k in sorted(set(pc) | set(nc)):
        if pc.get(k) != nc.get(k):
            print(f'   UNEXPLAINED constant change: {k}: {pc.get(k)!r} -> {nc.get(k)!r}'); bad += 1

    print('\n   Her totals, published page vs rebuild (page arithmetic mirrored in Python):')
    for y in ('2026', '2027', '2028'):
        def tot(rows):
            b = [0.0, 0.0, 0.0]
            for r in rows:
                if r[3] == 0 and r[5][:4] == y:
                    b[st_row(r)] += rv_row(r)
            return b
        a, b = tot(pub), tot(new)
        pa, pb = a[2] + a[1] + a[0] * .9, b[2] + b[1] + b[0] * .9
        print(f'   {y}: qualified {usd(a[2])} -> {usd(b[2])}; contracted {usd(a[1])} -> {usd(b[1])}; tentative {usd(a[0])} -> {usd(b[0])}; '
              f'projected individual commission {usd(max(0, pa - 2e6) * .02)} -> {usd(max(0, pb - 2e6) * .02)}')
    print('\nRESULT:', 'PASS, every difference is explained by a shared rule' if not bad else f'FAIL, {bad} unexplained')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
