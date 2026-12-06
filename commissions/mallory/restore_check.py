"""Restore check (SHARED_RULES.md rule 7): rebuild from an export folder and compare every embedded data value
with a published page. Usage: python3 commissions/mallory/restore_check.py <export folder> <snapshot> [published page]
Prints each difference by event and field. Row order is compared as a set: same-date ties in the published page
came from a non-stable sort and are not reproducible; they change no figure."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract  # noqa: E402

FIELDS = ['NAME', 'VEN', 'DATE', 'GT', 'TAX', 'CF', 'BEV', 'PF', 'ST', 'DUE', 'TYPE', 'DEP', 'SRC', 'NOTE']


def const(h, name):
    i = h.index(f'const {name}=') + len(f'const {name}=')
    return json.loads(h[i:h.index(';\n', i)])


def main():
    folder, snap = sys.argv[1:3]
    pub_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'site', 'index.html')
    h = open(pub_path, encoding='utf-8').read()
    payload, rep, _ = extract.build(folder, snap)
    diffs = 0
    for k in ('VENUES', 'DROPPED', 'CANCELLED', 'LOSTN'):
        if payload[k] != const(h, k):
            diffs += 1
            print(f'{k}: published {const(h, k)} rebuilt {payload[k]}')
    key = lambda e: (e[0], e[2], e[12], e[1])
    A = {key(e): e for e in payload['EV']}
    B = {key(e): e for e in const(h, 'EV')}
    assert len(A) == len(payload['EV']) and len(B) == len(const(h, 'EV')), 'duplicate name+date+source keys'
    for k in sorted(set(A) | set(B), key=lambda t: (t[1], t[0])):
        a, b = A.get(k), B.get(k)
        if a is None or b is None:
            diffs += 1
            print(f'{k[1]} {k[0]} [{k[2]}, venue {k[3]}]: only in {"published" if a is None else "rebuild"}')
            continue
        for i in range(max(len(a), len(b))):
            va = a[i] if i < len(a) else None
            vb = b[i] if i < len(b) else None
            if va != vb:
                diffs += 1
                print(f'{k[1]} {k[0]} [{k[2]}, venue {k[3]}]: {FIELDS[i]} published {vb} rebuilt {va}')
    print(f'{len(A)} rebuilt rows, {len(B)} published rows, {diffs} differences')


if __name__ == '__main__':
    main()
