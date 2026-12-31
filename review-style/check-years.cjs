// Check the same publication filters offline and on intercepted copies of both hosts.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '..');
const dist = path.resolve(root, '../ericlaslo-website/dist');
const pages = [
  ['Birds', 'research/literature/'],
  ['Paleo', 'research/vp/literature/'],
  ['Herps', 'research/herps/literature/']
];

async function check(browser, [department, route], base, width) {
  const reader = path.join(root, 'Carnegie-' + department + '-Audit', 'deliverables',
    'Carnegie_' + department + '_Audit_2005-2026.html');
  const url = base ? base + route : pathToFileURL(reader).href;
  const page = await browser.newPage({viewport:{width, height:880}, serviceWorkers:'block'});
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  page.setDefaultTimeout(10000);
  await page.route(/^https?:/, request => {
    const u = new URL(request.request().url());
    const key = u.origin + u.pathname;
    if (base && key === url) return request.fulfill({path:path.join(dist, route, 'index.html')});
    if (base && key === base + 'assets/contact.js') return request.fulfill({path:path.join(dist, 'assets/contact.js')});
    if (base && key === base + 'assets/analytics.js') return request.fulfill({contentType:'application/javascript',body:''});
    errors.push(key);
    return request.abort();
  });
  try {
    await page.goto(url);
    await page.locator('body.active').waitFor();
    const stamp = page.locator('.subtitle .data-date');
    assert.match(await stamp.innerText(), /^\(as of \d{1,2} [A-Z][a-z]{2} \d{4}\)$/);
    assert(await stamp.evaluate(el => parseFloat(getComputedStyle(el).fontSize) < parseFloat(getComputedStyle(el.parentElement).fontSize)));
    assert.equal(await page.locator('#series,.citationBar').count(), 0);
    const bars = page.locator('#hist button');
    const count = await bars.count();
    const first = Number(await page.locator('#lower').getAttribute('min'));
    const last = Number(await page.locator('#upper').getAttribute('max'));
    assert.equal(count, last - first + 1);
    for (let year=first; year<=last; year++) {
      const bar = bars.nth(year-first);
      await bar.press('Enter');
      await page.evaluate(({year, department}) => {
        const text = id => document.getElementById(id).textContent.trim();
        const expected = D.papers.filter(w => +w.year === year && w.scope !== 'Queue' && w.reviewed !== false);
        const articles = expected.filter(w => department === 'Birds' ? w.scope === 'Exact' : w.exact);
        const label = year + ' · ' + expected.length + ' reviewed work' + (expected.length===1?'':'s');
        const summary = label + ' · ' + articles.length + ' article' + (articles.length===1?'':'s') + ' with confirmed specimen use';
        const bar = document.querySelector('#hist [aria-pressed="true"]');
        if (bar?.title !== label || bar !== document.activeElement || text('ylive') !== summary ||
            text('ma') !== String(expected.length) || filtered.length !== expected.length ||
            !expected.every(w => filtered.includes(w)) || parseInt(text('gradeTotal')) !== articles.length ||
            document.documentElement.scrollWidth > innerWidth+1)
          throw Error(department + ' ' + year + ' mismatch in totals, focus or layout. ' + text('ylive'));
      }, {year,department});
    }
    await page.reload();
    await page.locator('body.active').waitFor();
    const totals = await page.innerText('#ylive');
    assert(totals.startsWith(last + ' · '));
    await page.locator('#creditAll').click();
    const all = await page.evaluate(() => [
      A.filter(w => +w.year === hi && w.credit !== 'Ungraded' && !w.contributor_only).length,
      parseInt($('gradeTotal').textContent)
    ]);
    assert.equal(all[0], all[1]);
    if (last === 2026 && department === 'Birds' && await stamp.locator('time').getAttribute('data-edition') === '48') {
      await page.locator('#gradeKey [data-do="credit:Complete"]').click();
      assert.equal(await page.innerText('#summary'), '17 of 24 reviewed works');
      assert.equal(await page.innerText('#ylive'), totals);
      await page.locator('#creditClear').click();
    }
    if (last === 2026 && department === 'Paleo' && await stamp.locator('time').getAttribute('data-edition') === '0.17') {
      await page.locator('#guide-open').press('Enter');
      assert.match(await page.innerText('#details .record-breakdown'), /455 distinct records.*132 .*64 .*259 .*18 records.*0 reviewed works/);
      await page.keyboard.press('Escape');
    }
    await page.locator('#extra').selectOption({label:'Articles with specimens'});
    const matches = await page.evaluate(() => filtered.length);
    assert(totals.includes(' · '+matches+' article'));
    assert.deepEqual(errors, []);
    console.log(department, base || 'offline', width, count, 'years checked.', totals);
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({channel:'msedge',args:['--host-resolver-rules=MAP * ~NOTFOUND']});
  try {
    for (const project of pages)
      for (const [base,width] of [['',1024],['https://cmbirds.org/',1360],['https://ericlaslo.com/birds/',375]])
        await check(browser,project,base,width);
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode=1;});
