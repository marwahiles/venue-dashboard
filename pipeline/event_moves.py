"""Reconstruct each record's status at the baseline from its stage stamps, list the moves,
and reconcile implied count deltas against the actual change between dashboards."""
import json, sys, collections
from datetime import datetime, timedelta
from common import *

ORDER = {'PROSPECT': 0, 'TENTATIVE': 1, 'DEFINITE': 2, 'CLOSED': 3, 'LOST': 9}
F = {'PROSPECT': 'prospect', 'TENTATIVE': 'tentative', 'DEFINITE': 'definite', 'CLOSED': 'closed', 'LOST': 'lost'}


def status_at(e, B):
    """Status at end of day B, from stamps. None = record did not exist yet."""
    if not e['created'] or e['created'] > B:
        return None
    c = [(d, s) for d, s in ((e['P'], 'PROSPECT'), (e['P2'], 'PROSPECT'), (e['T'], 'TENTATIVE'),
                             (e['D'], 'DEFINITE'), (e['C'], 'CLOSED'), (e['L'], 'LOST')) if d and d <= B]
    if not c:
        return 'PROSPECT'
    m = max(d for d, _ in c)
    # same-day ties: the furthest stage wins, Lost beats everything
    return max((s for d, s in c if d == m), key=lambda s: ORDER[s])


def counts(E, B, cur=False):
    out = collections.Counter()
    for e in E:
        st = e['status'] if cur else status_at(e, B)
        if st in F and e['ed'] and str(e['ed'].year) in YEARS:
            out[(e['bucket'], str(e['ed'].year), e['ed'].month - 1, F[st])] += 1
    return out


def prior_counts(P):
    out = collections.Counter()
    for b in P['SALES']:
        for y in P['SALES'][b]:
            for m, r in enumerate(P['SALES'][b][y]):
                for k in F.values():
                    if r[k]: out[(b, y, m, k)] = r[k]
    return out


def main(B=None):
    f, E, L = load_all()
    P = json.load(open('prior.json'))
    pc = prior_counts(P)
    best = []
    import config
    for b in config.sweep_dates():
        rc = counts(E, b)
        diff = sum(abs(rc[k] - pc[k]) for k in set(rc) | set(pc))
        best.append((diff, b))
    best.sort()
    print('baseline sweep (residual, date):', [(x, b.strftime('%m/%d')) for x, b in best[:5]])
    B = B or best[0][1]
    rc = counts(E, B)
    res = {k: rc[k] - pc[k] for k in set(rc) | set(pc) if rc[k] != pc[k]}
    moves = []
    for e in E:
        s0 = status_at(e, B)
        if s0 != e['status']:
            moves.append(dict(e=e, prior=s0, now=e['status']))
    print('baseline', B.date(), 'moves', len(moves), 'count residuals', len(res))
    return E, B, moves, res, best


if __name__ == '__main__':
    E, B, moves, res, best = main()
    for k, v in sorted(res.items()): print('  residual', k, v)
    c = collections.Counter((m['prior'], m['now']) for m in moves)
    print(c)
