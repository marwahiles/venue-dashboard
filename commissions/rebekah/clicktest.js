// Usage: node clicktest.js <page.html>. Stubs Chart, clicks every button on every tab, reports errors and NaN/undefined.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const file = 'file://' + path.resolve(process.argv[2]);
  const b = await chromium.launch(); const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push('console: ' + m.text()); });
  // the Chart.js CDN request is aborted on purpose (Chart is stubbed); any other failed load is an error
  p.on('requestfailed', r => { if (!r.url().startsWith('https://cdnjs.cloudflare.com/')) errs.push('requestfailed: ' + r.url()); });
  await p.route('**/*', r => r.request().url().startsWith('file:') ? r.continue() : r.abort());
  await p.addInitScript(() => { window.Chart = class { constructor(){ } destroy(){ } update(){ } }; });
  await p.goto(file);
  const bad = [];
  const check = async (label) => {
    const t = await p.evaluate(() => document.body.innerText);
    for (const w of ['NaN', 'undefined', 'Infinity', '[object']) if (t.includes(w)) bad.push(label + ': ' + w);
  };
  let clicks = 0;
  const visit = async (label) => {
    // click every visible button in the active section and the nav, re-querying after each render
    for (let pass = 0; pass < 2; pass++) {
      const n = await p.locator('.section.active button:visible').count();
      for (let i = 0; i < n; i++) {
        const btn = p.locator('.section.active button:visible').nth(i);
        if (!(await btn.count())) continue;
        const txt = (await btn.innerText()).trim();
        await btn.click(); clicks++; await check(label + ' > ' + txt);
        // when a year button is clicked, also cycle every grain/stage button under it
        const m = await p.locator('.section.active button:visible').count();
        for (let j = 0; j < m; j++) { const b2 = p.locator('.section.active button:visible').nth(j); if (await b2.count()) { await b2.click(); clicks++; await check(label + ' > ' + txt + ' > ' + j); } }
        await btn.count() && await p.locator('.section.active button:visible').nth(i).click().catch(()=>{});
      }
    }
  };
  const tabs = await p.locator('.nav-btn').count();
  for (let t = 0; t < tabs; t++) { const nb = p.locator('.nav-btn').nth(t); const name = await nb.innerText(); await nb.click(); clicks++; await check(name); await visit(name); }
  await p.reload();
  const kpis = await p.evaluate(() => { return [...document.querySelectorAll('.kpi-card')].map(k => k.innerText.replace(/\n/g, ' | ')); });
  console.log(JSON.stringify({ clicks, errors: errs, bad: [...new Set(bad)], kpis }, null, 1));
  await b.close();
  process.exit(errs.length || bad.length ? 1 : 0);
})();
