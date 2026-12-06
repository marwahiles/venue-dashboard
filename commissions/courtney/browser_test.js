// Headless check of the built tracker: every tab, every button, no page errors, no NaN/undefined/Infinity.
// Usage: node commissions/courtney/browser_test.js <page.html>
// Chart.js is stubbed because the CDN is unreachable from the build machine (it loads fine in a browser).
const { chromium } = require('playwright');
const path = require('path');
const STUB = 'window.Chart = function(){ this.destroy = function(){}; };';

(async () => {
  const file = path.resolve(process.argv[2]);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errors.push('console: ' + m.text()); });
  await page.route('**/*', r => r.request().url().startsWith('file:') ? r.continue()
    : /chart/i.test(r.request().url()) ? r.fulfill({ contentType: 'application/javascript', body: STUB }) : r.abort());
  await page.goto('file://' + file);
  const bad = [], seen = {};
  const scan = async label => {
    const t = await page.evaluate(() => document.body.innerText);
    const m = t.match(/.{0,40}\b(NaN|undefined|Infinity)\b.{0,20}/);
    if (m) bad.push(label + ': ' + m[0]);
  };
  let clicks = 0;
  const navs = await page.$$('.nav-btn');
  for (let n = 0; n < navs.length; n++) {
    await (await page.$$('.nav-btn'))[n].click(); clicks++;
    const sec = await page.evaluate(() => document.querySelector('.section.active').id);
    await scan(sec);
    const groups = await page.$$eval('#' + sec + ' .btn-group', gs => gs.map(g => g.id));
    // every button of every group, and every year against every other group's buttons
    const yr = groups.find(g => /yr/.test(g));
    const nYr = await page.$$eval('#' + yr + ' button', b => b.length);
    for (let y = 0; y < nYr; y++) {
      await (await page.$$('#' + yr + ' button'))[y].click(); clicks++;
      await scan(sec + ' year ' + y);
      const label = await page.$eval('#' + yr + ' button.active', b => b.textContent);
      if (sec === 'sec-rep') seen[label] = await page.$$eval('#r-kpis .kpi-value', v => v.map(x => x.textContent));
      if (sec === 'sec-company') seen['company ' + label] = await page.$$eval('#c-kpis .kpi-value', v => v.map(x => x.textContent));
      for (const g of groups.filter(g => g !== yr)) {
        const nb = await page.$$eval('#' + g + ' button', b => b.length);
        for (let b = 0; b < nb; b++) {
          await (await page.$$('#' + g + ' button'))[b].click(); clicks++;
          await scan(sec + ' year ' + y + ' ' + g + ' ' + b);
        }
        await (await page.$$('#' + g + ' button'))[0].click(); clicks++;
      }
    }
  }
  await browser.close();
  console.log(JSON.stringify(seen, null, 1));
  console.log(`clicks ${clicks}, page errors ${errors.length}, NaN/undefined/Infinity ${bad.length}`);
  errors.slice(0, 5).forEach(e => console.log('  ' + e));
  bad.slice(0, 5).forEach(e => console.log('  ' + e));
  process.exit(errors.length || bad.length ? 1 : 0);
})();
