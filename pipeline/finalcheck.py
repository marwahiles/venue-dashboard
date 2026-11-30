import json,re,collections,zipfile,hashlib
from common import *
import config
H=config.WORK_HTML;h=open(H).read();N=json.load(open('new.json'))
print(re.search(r'Data snapshot [^&]+',h).group(0),'AM',N['ACTUAL_MONTHS_2026'],'exclus',N['ROLLING_AVG_EXCLUSIONS'])
for c in ['SALES','TEAM','CATERING','AVREV','LEADS','TULEN','QUOTES']: assert len(re.findall(r'const '+c+r' = \{',h))==1
print('notes',h.count('class="note-bar"'))
rv=lambda r:r['closed_rev']+r['definite_rev']+r['tentative_rev']+r['prospect_rev']
print('Aperitivo cat',sum(rv(r) for y in N['CATERING']['aperitivo'] for r in N['CATERING']['aperitivo'][y]),'Aperitivo AV',sum(rv(r) for y in N['AVREV']['aperitivo'] for r in N['AVREV']['aperitivo'][y]),'AV 24/25',sum(rv(r) for v in N['AVREV'] for y in('2024','2025') for r in N['AVREV'][v][y]))
f,E,L=load_all();g=collections.defaultdict(float);ST={'CLOSED':'closed','DEFINITE':'definite','PROSPECT':'prospect','TENTATIVE':'tentative'}
for e in E:
  if e['status'] in ST and e['ed'] and str(e['ed'].year) in YEARS: g[(e['bucket'],e['ed'].year,e['ed'].month,e['status'])]+=e['gt']
print('GT buckets',len(g),'mismatch',sum(1 for (b,y,m,s),v in g.items() if abs(sum(N[K][b][str(y)][m-1][ST[s]+'_rev'] for K in('SALES','CATERING','AVREV'))-v)>0.05))
for gid in ['s-yr-btns','t-yr-btns','c-yr-btns','a-yr-btns','q-yr-btns']:
  m=re.search(r'id="'+gid+r'"[^>]*>(.*?)</div>',h,re.S); print(gid,re.findall(r'>(\d{4}[^<]*)<',m.group(1)) if m else 'NF')
for v in('astorian','lt'):
  T=N['TULEN'][v];print(v,'tulen',T['summary']['total'],sum(z['paid'] for z in T['monthly']),T['monthly'][-1]['month'],set(len(z) for z in T['monthly']))
print('Oct26',[ (v,round(sum(N['SALES'][v]['2026'][9][k] for k in('closed_rev','definite_rev')))) for v in N['SALES']],'2027 conf',round(sum(r['closed_rev']+r['definite_rev'] for v in N['SALES'] for r in N['SALES'][v]['2027'])))
for s in ['2562605','5887751']: pass
