// Headless check of an Emily tracker page: stub Chart.js, click every tab and button,
// fail on any page error or NaN / undefined / Infinity in the visible text.
// Usage: node commissions/emily/rendertest.js <index.html> [dump.json]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const file = path.resolve(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/chart\.umd/.test(m.text())) errors.push('console: ' + m.text()); });
  await page.route('**/chart.umd.js', r => r.fulfill({ contentType: 'application/javascript',
    body: 'window.Chart = function(){ this.destroy = function(){}; };' }));
  await page.goto('file://' + file);
  const dump = {}, bad = [];
  const check = async label => {
    const t = await page.evaluate(() => document.body.innerText);
    const m = t.match(/.{0,40}\b(NaN|undefined|Infinity)\b.{0,20}/);
    if (m) bad.push(label + ': ' + m[0]);
    return t;
  };
  let clicks = 0;
  for (const yr of ['2026', '2027']) {
    await page.click('.nav-btn:has-text("Commission")'); clicks++;
    await page.click(`#r-yr-btns button:has-text("${yr}")`); clicks++;
    await check('commission ' + yr);
    dump['commission ' + yr] = await page.evaluate(() => ({
      credit: document.getElementById('r-credit').style.display === 'none' ? '' : document.getElementById('r-credit').innerText,
      note: document.getElementById('r-period-note').innerText,
      kpis: [...document.querySelectorAll('#r-kpis .kpi-card')].map(c => c.innerText.replace(/\n+/g, ' | ')),
      rails: [...document.querySelectorAll('#r-rails .rail-head')].map(c => c.innerText.replace(/\n+/g, ' | ')),
      ledger: document.getElementById('r-ledger').innerText.replace(/\s+/g, ' ')
    }));
  }
  await page.click('.nav-btn:has-text("Events")'); clicks++;
  for (const yr of ['2026', '2027']) for (const v of ['All venues', 'Aperitivo', 'Parlor']) for (const s of ['All', 'Qualified', 'Contracted', 'Tentative']) {
    await page.click(`#e-yr-btns button:has-text("${yr}")`);
    await page.click(`#e-venue-btns button:text-is("${v}")`);
    await page.click(`#e-status-btns button:text-is("${s}")`);
    clicks += 3;
    await check(`events ${yr} ${v} ${s}`);
    dump[`events ${yr} ${v} ${s}`] = await page.evaluate(() => {
      const t = document.querySelector('#e-table tr.tot'); return t ? t.innerText.replace(/\s+/g, ' ') : document.querySelector('#e-table tbody').innerText.trim();
    });
  }
  await browser.close();
  if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify(dump, null, 1));
  console.log(JSON.stringify({ clicks, errors, bad }));
  process.exit(errors.length || bad.length ? 1 : 0);
})();
