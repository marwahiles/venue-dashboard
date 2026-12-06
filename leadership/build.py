"""Leadership dashboards site (decided Dec 6 2026, mockup: claude.ai artifact "Leadership Dashboards").
One link for the three dashboards: a home page plus a dark switcher bar added to the top of each dashboard,
which otherwise stays exactly as published. Rebuilt from the three published pages on every deploy
(Netlify base directory `leadership`, build command `python3 build.py`, publish `site`).
Commission trackers never go on this site (commissions/SHARED_RULES.md rule 6)."""
import os, re, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, 'site')
PAGES = [('index.html', 'Home', None), ('venue.html', 'Venue', 'site/index.html'),
         ('jackson.html', 'Jackson & Company', 'jackson/site/index.html'), ('pipeline.html', 'Sales Pipeline', 'sales_funnel/site/index.html')]

def bar(active):
    links = ''.join(
        f'<a href="{f}" style="display:inline-block;padding:7px 12px;border-radius:6px;text-decoration:none;font-size:13px;white-space:nowrap;'
        + ('background:#fff;color:#1a1a18;font-weight:600;' if f == active else 'color:#d6d4ce;') + f'">{html.escape(n)}</a>'
        for f, n, _ in PAGES)
    return ('<div id="lu-hub-bar" style="background:#1a1a18;padding:8px max(3vw,12px);display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;'
            "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;position:relative;z-index:9999;\">"
            '<span style="color:#fff;font-size:14px;font-weight:600;margin-right:auto;white-space:nowrap">Lexington Union sales dashboards</span>'
            f'<nav style="display:flex;flex-wrap:wrap;gap:4px">{links}</nav></div>')

def snap(h):
    m = re.search(r'Data snapshot ([A-Z][a-z]+ \d{1,2}, \d{4})', h) or re.search(r'"pull":\s*"([A-Z][a-z]+ \d{1,2}, \d{4})"', h)
    return m.group(1) if m else None

os.makedirs(OUT, exist_ok=True); dates = []
for f, name, src in PAGES[1:]:
    h = open(os.path.join(ROOT, src), encoding='utf-8').read()
    d = snap(h); dates.append(d)
    h = re.sub(r'<div id="lu-hub-bar".*?</nav></div>', '', h, flags=re.S)   # never stack two bars
    m = re.search(r'<body[^>]*>', h)
    h = h[:m.end()] + bar(f) + h[m.end():] if m else bar(f) + h
    open(os.path.join(OUT, f), 'w', encoding='utf-8').write(h)
    print(f, 'data', d)
asof = dates[0] if len(set(dates)) == 1 else ', '.join(f'{n} {d}' for (_, n, _), d in zip(PAGES[1:], dates))
home = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sales Dashboards</title><meta name="robots" content="noindex">
<style>:root{{color-scheme:light;--bg:#f5f4f0;--ink:#1a1a18;--mut:#5f5e5a;--line:#e2e0da;--acc:#185FA5}}
*{{box-sizing:border-box;min-width:0}}body{{background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:0}}
.wrap{{max-width:1100px;margin:0 auto;padding:36px max(4vw,16px) 56px}}h1{{font-size:clamp(28px,4vw,40px);line-height:1.08;letter-spacing:-.02em;margin:0 0 8px}}
.sub{{color:var(--mut);margin:0 0 28px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
a.card{{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:10px;padding:22px;text-decoration:none;color:inherit}}
a.card:hover{{border-color:var(--acc)}}.card h2{{font-size:20px;margin:0 0 6px}}.card p{{margin:0 0 14px;color:var(--mut);font-size:15px}}
.card ul{{margin:0 0 18px;padding-left:18px;font-size:14px}}.go{{margin-top:auto;color:var(--acc);font-weight:600;font-size:14px}}</style></head><body>
{bar("index.html")}
<div class="wrap"><h1>Sales dashboards</h1>
<p class="sub">One link for all three. Each dashboard opens on its own, exactly as it looks on its own site. Data as of {html.escape(asof or "")}.</p>
<div class="grid">
<a class="card" href="venue.html"><h2>Venue</h2><p>The Astorian, Le Tesserae and Aperitivo.</p><ul><li>Revenue this year against last</li><li>2026 forecast and 2027 pace</li><li>Closing ratios, catering, AV, leads</li></ul><span class="go">Open venue dashboard</span></a>
<a class="card" href="jackson.html"><h2>Jackson &amp; Company</h2><p>Catering sales, on its own books.</p><ul><li>Revenue by month and year</li><li>Event mix and team performance</li><li>Venue catering on combined proposals</li></ul><span class="go">Open Jackson dashboard</span></a>
<a class="card" href="pipeline.html"><h2>Sales Pipeline</h2><p>Where every lead and proposal sits right now.</p><ul><li>Follow-up list by salesperson</li><li>Goals and pace</li><li>Tours to signed</li></ul><span class="go">Open sales pipeline</span></a>
</div></div></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(home)
print('home as of', asof)
