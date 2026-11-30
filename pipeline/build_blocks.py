"""Turn data.json into the 7 JS const blocks (blocks.json: name -> JS text)."""
import json

YEARS = ['2024', '2025', '2026', '2027', '2028']


def num(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, int): return str(v)
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def obj(d):
    return '{' + ','.join(f'{k}:{js(v)}' for k, v in d.items()) + '}'


def js(v):
    if isinstance(v, dict): return obj(v)
    if isinstance(v, list): return '[' + ','.join(js(x) for x in v) + ']'
    if isinstance(v, str): return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"
    return num(v)


def monthly_block(name, D, venues=('astorian', 'lt', 'aperitivo')):
    parts = []
    for v in venues:
        ys = ',\n'.join(f'      "{y}":' + js(D[v][y]) for y in YEARS)
        parts.append(f'  {v}: {{\n{ys}\n  }}')
    return f'const {name} = {{\n' + ',\n'.join(parts) + '\n};'


def main():
    d = json.load(open('data.json'))
    B = {}
    B['SALES'] = monthly_block('SALES', d['SALES'])
    B['CATERING'] = monthly_block('CATERING', d['CATERING'])
    B['AVREV'] = monthly_block('AVREV', d['AVREV'])
    L = d['LEADS']
    B['LEADS'] = ('const LEADS = {\n  astorian:{' + ','.join(f'{y}:{js(L["astorian"][y])}' for y in L['astorian']) + '},\n'
                  '  lt:      {' + ','.join(f'{y}:{js(L["lt"][y])}' for y in L['lt']) + '}\n};')
    T = d['TEAM']
    tparts = []
    for v in ('astorian', 'lt'):
        ys = ',\n'.join(f'    {y}:' + js(T[v][y]) for y in YEARS)
        tparts.append(f'  {v}:{{\n{ys}\n  }}')
    B['TEAM'] = 'const TEAM = {\n' + ',\n'.join(tparts) + '\n};'
    Q = d['QUOTES']
    qparts = []
    for v in ('astorian', 'lt'):
        ys = ',\n'.join(f'      "{y}":' + js(Q[v][y]) for y in Q[v])
        qparts.append(f'  {v}: {{\n{ys}\n  }}')
    B['QUOTES'] = 'const QUOTES = {\n' + ',\n'.join(qparts) + '\n};'
    U = d['TULEN']
    uparts = []
    for v in ('astorian', 'lt'):
        t = U[v]
        uparts.append(f'  {v}: {{\n    summary: {js(t["summary"])},\n    organic: {js(t["organic"])},\n'
                      f'    unknown: {js(t["unknown"])},\n    other:   {js(t["other"])},\n    monthly: {js(t["monthly"])}\n  }}')
    B['TULEN'] = 'const TULEN = {\n' + ',\n'.join(uparts) + '\n};'
    json.dump(B, open('blocks.json', 'w'))
    print('blocks', list(B))


if __name__ == '__main__':
    main()
