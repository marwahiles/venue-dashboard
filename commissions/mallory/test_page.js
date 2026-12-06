// Headless check: node commissions/mallory/test_page.js <page.html>. Clicks every year, grain, tab, stage and year filter;
// prints JSON with every rendered table, page errors and a count of NaN/undefined/Infinity (both must be empty/0).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const file = path.resolve(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/chart\.umd|ERR_|Failed to load/.test(m.text())) errors.push('console: ' + m.text()); });
  // Chart.js CDN may be unreachable: stub it before page scripts run
  await page.route('**/chart.umd.js', r => r.fulfill({ contentType: 'application/javascript',
    body: 'window.Chart=function(){this.destroy=function(){}};' }));
  await page.goto('file://' + file);
  const out = { years: {}, events: {}, errors };
  const yrs = await page.$$eval('#r-yr-btns button', bs => bs.map(b => b.textContent));
  for (const y of yrs) {
    await page.click(`#r-yr-btns button:text-is("${y}")`);
    const rec = {};
    for (const g of ['p', 'm']) {
      const gb = await page.$$('#r-grain-btns button');
      await gb[g === 'p' ? 0 : 1].click();
      rec['ledger_' + g] = await page.$eval('#r-ledger', e => e.innerText);
    }
    await (await page.$$('#r-grain-btns button'))[0].click();
    rec.note = await page.$eval('#r-note', e => e.innerText);
    rec.kpis = await page.$eval('#r-kpis', e => e.innerText);
    rec.stage = await page.$eval('#r-stage', e => e.innerText);
    const opt = async sel => (await page.$(sel)) ? page.$eval(sel, e => e.innerText) : '';
    rec.team = await opt('#r-team');
    rec.ledgernote = await opt('#r-ledger-note');
    out.years[y] = rec;
  }
  await page.click('.nav-btn:text-is("Events")');
  const eyrs = await page.$$eval('#e-filters .yr-btn', bs => bs.map(b => b.textContent));
  for (const y of eyrs) {
    await page.click(`#e-filters .yr-btn:text-is("${y}")`);
    const stages = await page.$$eval('#e-filters .venue-btn', bs => bs.map(b => b.textContent));
    for (const s of stages) {
      await page.click(`#e-filters .venue-btn:text-is("${s}")`);
      out.events[y + '/' + s] = { note: await page.$eval('#e-note', e => e.innerText),
                                  table: await page.$eval('#e-table', e => e.innerText) };
    }
    await page.click(`#e-filters .venue-btn:text-is("All")`);
  }
  await page.click('.nav-btn:text-is("Commission")');
  const body = await page.evaluate(() => document.body.innerText);
  out.bad = (body.match(/NaN|undefined|Infinity/g) || []).length;
  for (const k in out.events) if (/NaN|undefined/.test(out.events[k].table)) out.bad++;
  console.log(JSON.stringify(out));
  await browser.close();
})();
