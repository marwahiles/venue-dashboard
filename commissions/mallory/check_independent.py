# Independent recompute from the raw CSVs (RULES.md 12.1); shares no code with extract.py/build.py.
# Usage: python3 commissions/mallory/check_independent.py <export folder> <snapshot YYYY-MM-DD>
import csv,re,sys,os
D=sys.argv[1]; SNAP=sys.argv[2]
def m(s):
    s=(s or '').replace('$','').replace(',','').strip()
    return -float(s[1:]) if s.startswith('-') else float(s or 0)
def load(f):
    r=csv.reader(open(f'{D}/{f}',encoding='utf-8-sig')); h=next(r); r=list(r)
    if 'Production Fee' in h and not os.environ.get('JACKSON_NO_EXCLUDE'):   # Jackson records counted at $0 (exclusions.py, Dec 20 2026)
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','jackson','pipeline')); import exclusions; exclusions.apply(h,r,quiet=True)
    for x in r:
        if not x or x[0]=='Grand Total': continue
        g=lambda k,n=0: x[[i for i,c in enumerate(h) if c==k][n]] if k in h else ''
        last=lambda k: x[max(i for i,c in enumerate(h) if c==k)]
        yield g,last
rows=[]
for g,last in load('jackson_events.csv'):
    if g('Owner')!='Mallory McNeill' or not g('Date'): continue
    mo,dd,yy=map(int,g('Date').split('/')); iso=f'{yy:04d}-{mo:02d}-{dd:02d}'
    rows.append(dict(src='C',iso=iso,y=yy,st=g('Status'),name=g('Name'),typ=g('Type'),gt=m(g('Event Grand Total')),tax=m(g('Sales Tax')),
        cf=m(g('Convenience Fee')),bev=m(g('Beverages')),pf=m(g('Production Fee'))+(m(last('Other')) if m(g('Event Actual'))>0 and abs(m(last('Other'))-0.2*m(g('Event Actual')))<=max(1,0.005*m(g('Event Actual'))) else 0),due=m(g('Amount Due'))))
for f in ('astorian_events.csv','lt_events.csv'):
    for g,last in load(f):
        if g('Owner')!='Mallory McNeill' or not g('Date'): continue
        mo,dd,yy=map(int,g('Date').split('/')); iso=f'{yy:04d}-{mo:02d}-{dd:02d}'
        rows.append(dict(src='V',iso=iso,y=yy,st=g('Status'),name=g('Name'),typ=g('Type'),gt=m(g('Event Grand Total')),tax=m(g('Sales Tax')),
            cf=m(last('Other')),bev=m(g('Beverage')),pf=m(g('Service Charge')),due=m(g('Amount Due')),cat=m(g('Catering'))+m(g('Food'))))
canc=re.compile('cancel|postpon|resched|refund|void',re.I)
for Y in (2026,2027,2028):
    pfin=Y>=2027; Q=P=0
    for r in rows:
        if r['y']!=Y or r['st'] not in ('CLOSED','DEFINITE','TENTATIVE','PROSPECT'): continue
        if r['src']=='V' and Y<2027 and not r['cat']>0: continue   # 2026 venue only where she sold venue + catering (no Jackson-match case on the books)
        if r['typ']=='Tasting' and r['gt']<=0: continue
        c=bool(canc.search(r['name']))
        if c and (r['st'] in ('TENTATIVE','PROSPECT') or r['gt']<=0): continue
        v=r['gt'] if c else max(0,r['gt']-r['tax']-r['cf']-0.0536*r['bev']-(0 if pfin or r['src']=='V' else r['pf']))
        if r['st']=='CLOSED' and r['due']<=0 and r['iso']<=SNAP: Q+=v; P+=v
        elif r['st'] in ('CLOSED','DEFINITE'): P+=v
        elif r['st']=='TENTATIVE': P+=v*(0.9 if r['src']=='V' else 1.0)
        else: P+=v*0.125
    th,rt=(1e6,.03) if Y==2026 else (2e6,.02)
    print(Y,'qualified',round(Q),'earned',round(max(0,Q-th)*rt),'projected',round(P),'proj comm',round(max(0,P-th)*rt))
