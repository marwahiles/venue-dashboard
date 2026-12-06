"""Private commission hub (commissions/SHARED_RULES.md rule 6): the five trackers on one password-protected site with
a switcher bar, for Seb, Joe, Romain, Hamza and Marwah only. Never linked from the leadership site.
Reads each person's published tracker (commissions/<person>/site/index.html). Netlify: base directory `commissions`,
build command `python3 build_hub.py`, publish `hub`. Must have Netlify visitor password protection on before it is linked."""
import os, re, html
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'hub')
P = [('addie', 'Addie'), ('courtney', 'Courtney'), ('mallory', 'Mallory'), ('emily', 'Emily'), ('rebekah', 'Rebekah')]
def bar(active):
    links = ''.join(f'<a href="{k}.html" style="display:inline-block;padding:7px 12px;border-radius:6px;text-decoration:none;font-size:13px;'
                    + ('background:#fff;color:#1a1a18;font-weight:600;' if k == active else 'color:#d6d4ce;') + f'">{n}</a>' for k, n in [('index', 'Home')] + P)
    return ('<div id="lu-comm-bar" style="background:#3b1f1f;padding:8px max(3vw,12px);display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;'
            "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;position:relative;z-index:9999;\">"
            '<span style="color:#fff;font-size:14px;font-weight:600;margin-right:auto">Commission trackers &middot; leadership only</span>'
            f'<nav style="display:flex;flex-wrap:wrap;gap:4px">{links}</nav></div>')
os.makedirs(OUT, exist_ok=True)
for k, n in P:
    h = open(os.path.join(HERE, k, 'site', 'index.html'), encoding='utf-8').read()
    h = re.sub(r'<div id="lu-comm-bar".*?</nav></div>', '', h, flags=re.S)
    m = re.search(r'<body[^>]*>', h); h = h[:m.end()] + bar(k) + h[m.end():] if m else bar(k) + h
    if '<meta name="robots"' not in h: h = h.replace('<head>', '<head><meta name="robots" content="noindex">', 1)
    open(os.path.join(OUT, f'{k}.html'), 'w', encoding='utf-8').write(h)
cards = ''.join(f'<a href="{k}.html" style="display:block;background:#fff;border:1px solid #e2e0da;border-radius:10px;padding:18px 20px;text-decoration:none;color:#1a1a18;font-size:18px;font-weight:600">{n}</a>' for k, n in P)
open(os.path.join(OUT, 'index.html'), 'w').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Commission Trackers</title></head>
<body style="margin:0;background:#f5f4f0;font:16px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:#1a1a18">{bar("index")}
<div style="max-width:900px;margin:0 auto;padding:32px 16px"><h1 style="margin:0 0 6px">Commission trackers</h1><p style="color:#5f5e5a;margin:0 0 24px">Leadership only: Seb, Joe, Romain, Hamza and Marwah. Each salesperson sees only their own tracker on its own link.</p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px">{cards}</div></div></body></html>''')
print('hub built:', [k for k, _ in P])
