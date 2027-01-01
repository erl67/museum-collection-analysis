// Check the same publication filters offline and on intercepted copies of both hosts.
const local = require('./literature-test.cjs');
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

// Work from the loaded register, not from the filtered table. In particular,
// credits with no confirmed specimens still belong in the reviewed works menus.
function checkMenus({department,staff,groups,historical}) {
  const birds = department === 'Birds', rows = slice[mode];
  const values = id => Array.from($(id).options, o => o.value).slice(1);
  function check(id, expected, subset=false) {
    const shown = values(id), want = new Set(expected.filter(Boolean));
    if (shown.length !== new Set(shown).size || (!subset && shown.length !== want.size) ||
        [...want].some(v => !shown.includes(v))) {
      throw Error([department,rangeLabel(),mode,id,'expected',...want,'got',...shown].join(' '));
    }
  }
  // Count each option at most once per row, independently of the menu cache.
  function verifyCounts(id, choices) {
    const totals = new Map([['', rows.length]]);
    for (const row of rows) {
      for (const key of new Set(choices(row))) {
        if (key) totals.set(key, (totals.get(key) || 0) + 1);
      }
    }
    for (const option of $(id).options) {
      const total = totals.get(option.value);
      if (total === undefined || !option.text.endsWith(' (' + total.toLocaleString('en-US') + ')'))
        throw Error([department,rangeLabel(),mode,id,option.text,'expected',total].join(' '));
    }
  }
  if (mode === 0) {
    verifyCounts('classify', p => [birds ? p.attrib : p.credit]);
    const level = p => birds ? (historical ? tags[p.scope] : p.evidenceLevel) : p.scope;
    const levels = p => p.later?.length && p.individual ? [level(p),'Outside snapshot'] : [level(p)];
    verifyCounts('extra', p => historical && !birds ? workLevels(p) : levels(p));
    if (birds && !historical) {
      const type = p => p.status.split(' • ')[0];
      verifyCounts('workType', p => [type(p)]);
      check('workType', rows.map(type));
    }
    if (birds && historical) verifyCounts('staff', p => staff.filter(key => (p.people ?? p.ack).includes(key)));
    check('classify', rows.map(w => birds ? w.attrib : w.credit));
    check('extra', rows.flatMap(levels), historical && !birds);
    if (birds && historical) check('staff', staff.filter(key => rows.some(w => (w.people ?? w.ack).includes(key))));
  } else if (mode === 1) {
    verifyCounts('byStudy', e => [birds ? e.output : e.work]);
    verifyCounts('classify', e => [birds ? e.confidence : e.status]);
    verifyCounts('extra', e => birds ? (e.flag ? ['Flagged only',e.flag] : ['With no flag']) :
      Object.keys(evidenceNotes).filter(k => evidenceNotes[k](e)));
    check('classify', rows.map(e => birds ? e.confidence : e.status));
    check('byStudy', rows.map(e => birds ? e.output : e.work));
  } else if (mode === 2) {
    verifyCounts('classify', q => [q.stage]);
    verifyCounts('extra', q => birds ? [q.geocoded > 0 ? 'Any coordinates' : 'No coordinates'] : leadGroups(q));
    check('classify', rows.map(q => q.stage));
  } else {
    verifyCounts('byStudy', x => birds ? activeIDs(x) : relevant(x[0]));
    verifyCounts('classify', x => [birds ? x.layer : x[6]]);
    verifyCounts('extra', x => birds ? [activeIDs(x).length ? 'With study link' : 'No study link',x.checkStatus] :
      Object.keys(recordFilters).filter(k => recordFilters[k](x)));
    check('classify', rows.map(x => birds ? x.layer : x[6]));
  }
  if ((!birds || !historical) && mode < 2) {
    const aliases = new Map(groups.flatMap(g => g.map(n => [n,g[0]])));
    const work = row => mode === 0 ? row : P[birds ? row.output : row.work];
    const papers = mode === 0 ? rows : [...new Set(rows.map(work))];
    const roles = papers.flatMap(w => w.roles), name = r => aliases.get(r.name) || r.name;
    const cm = r => r.cm && !r.uncertain;
    verifyCounts('role', row => work(row).roles.filter(cm).flatMap(creditView.groups));
    verifyCounts('staff', row => work(row).roles.filter(cm).map(name));
    if (!$('who').hidden) throw Error('Unexpected second name filter');
    check('role', roles.filter(cm).flatMap(creditView.groups));
    check('staff', roles.filter(cm).map(name));
    if (birds) return;
    verifyCounts('use', row => (mode === 0 ? row.evidence.concat(row.later || []) : [row])
      .flatMap(e => e.use.split('|').map(v => v.trim())));
    verifyCounts('section', row => mode === 0 ? [...row.section.split('|').map(v => v.trim()),
      ...row.evidence.map(e => e.section)] : [row.section]);
    check('use', (mode === 0 ? papers.flatMap(w => w.evidence.concat(w.later || [])) : rows)
      .flatMap(e => e.use.split('|').map(v => v.trim())));
    check('section', mode === 0 ? papers.flatMap(w => [
      ...w.section.split('|').map(v=>v.trim()), ...w.evidence.map(e=>e.section)
    ]) : rows.map(e => e.section));
  }
}

// Compare the choices with the original rows. Changing an option in one
// menu must leave the other valid alternatives in that same menu available.
function checkLinked({department,groups,historical}) {
  const birds = department === 'Birds', rows = slice[mode];
  const values = id => Array.from($(id).options, o => o.value).slice(1);
  const hist = $('hist').innerHTML, totals = $('ylive').textContent;
  const aliases = new Map(groups.flatMap(g => g.map(n => [n,g[0]])));
  const name = r => aliases.get(r.name) || r.name;
  function expect(id, list) {
    const want = new Set(list.filter(Boolean)), shown = values(id);
    if (want.size !== shown.length || shown.some(v => !want.has(v)))
      throw Error([department,mode,id,'wrong choices',shown.slice(0,6),[...want].slice(0,6)].join(' '));
  }
  function choose(id, value, expected) {
    const select = $(id), before = values(id);
    select.value = value;
    const label = select.selectedOptions[0].text;
    select.dispatchEvent(new Event('change',{bubbles:true}));
    if (!label.endsWith(' (' + filtered.length.toLocaleString('en-US') + ')'))
      throw Error([department,mode,id,label,'returned',filtered.length].join(' '));
    expect(id,before);
    if ($(id).value !== value || $('hist').innerHTML !== hist || $('ylive').textContent !== totals ||
        !filtered.length || (expected && (filtered.length !== expected.length || filtered.some((w,i) => w !== expected[i]))))
      throw Error([department,mode,id,value,'wrong selection, rows or histogram'].join(' '));
  }
  if (!rows.length) return;
  if (mode === 0) {
    const staff = values('staff');
    const matches = (p, key) => birds && historical ? (p.people ?? p.ack).includes(key) :
      p.roles.some(r => r.cm && name(r) === key);
    const grade = p => birds ? p.attrib : p.credit;
    const levels = p => historical ? (birds ? [tags[p.scope]] : workLevels(p)) :
      p.later?.length && p.individual ? [p.scope,'Outside snapshot'] : [birds ? p.evidenceLevel : p.scope];
    const person = birds ? (historical ? 'Brady' : 'Serina Brady') : staff[0];
    const papers = rows.filter(w => matches(w,person));
    choose('staff',person,papers);
    expect('classify',papers.map(grade));
    expect('extra',papers.flatMap(levels));
    for (const id of ['classify','extra']) {
      for (const option of $(id).options) {
        const count = papers.filter(p => !option.value ||
          (id === 'classify' ? grade(p) === option.value : levels(p).includes(option.value))).length;
        if (!option.text.endsWith(' (' + count.toLocaleString('en-US') + ')'))
          throw Error([department,person,id,option.text,'expected',count].join(' '));
      }
    }
    if (!birds || !historical) {
      const roles = papers.flatMap(p => p.roles).filter(r => r.cm && name(r) === person);
      expect('role',roles.flatMap(creditView.groups));
      if (!birds) expect('use',papers.flatMap(p => (p.evidence.concat(p.later || [])).flatMap(e => e.use.split('|').map(s => s.trim()))));
      const role = values('role')[0];
      choose('role',role,papers.filter(p => p.roles.some(r => r.cm && name(r) === person && creditView.groups(r).includes(role))));
      expect('staff',staff.filter(key => rows.some(p => p.roles.some(r => r.cm && name(r) === key && creditView.groups(r).includes(role)))));
      choose('role','',papers);
    }
    if (birds) {
      const rogers = historical ? 'Rogers' : 'Stephen P. Rogers';
      if (!staff.includes(rogers)) throw Error('Staff switch unavailable');
      choose('staff',rogers,rows.filter(w => matches(w,rogers)));
      choose('staff',person,papers);
    }
    const selected = grade(papers[0]), graded = rows.filter(p => grade(p) === selected);
    choose('classify',selected,graded.filter(p => matches(p,person)));
    expect('staff',staff.filter(key => graded.some(p => matches(p,key))));
    expect('extra',graded.filter(p => matches(p,person)).flatMap(levels));
    choose('staff','',graded);
    expect('extra',graded.flatMap(levels));
    const level = values('extra')[0], subset = rows.filter(p => levels(p).includes(level));
    choose('extra',level,subset.filter(p => grade(p) === selected));
    expect('classify',subset.map(grade));
    choose('classify','',subset);
    expect('staff',staff.filter(key => subset.some(p => matches(p,key))));
    choose('extra','',rows);
    if (birds && !historical) {
      const type = p => p.status.split(' • ')[0], selectedType = values('workType')[0];
      const typed = rows.filter(p => type(p) === selectedType);
      choose('workType',selectedType,typed);
      expect('extra',typed.flatMap(levels));
      const choice = values('extra')[0];
      choose('extra',choice,typed.filter(p => p.evidenceLevel === choice));
      expect('workType',rows.filter(p => p.evidenceLevel === choice).map(type));
      choose('extra','',typed);
      choose('workType','',rows);
    }
  } else if (mode === 1) {
    const work = e => birds ? e.output : e.work, status = e => birds ? e.confidence : e.status;
    const study = values('byStudy')[0], evidence = rows.filter(e => work(e) === study);
    choose('byStudy',study,evidence);
    expect('classify',evidence.map(status));
    if (birds) expect('extra',evidence.flatMap(e => e.flag ? ['Flagged only',e.flag] : ['With no flag']));
    else {
      expect('section',evidence.map(e => e.section));
      expect('role',P[study].roles.filter(r=>r.cm&&!r.uncertain).flatMap(creditView.groups));
      expect('use',evidence.flatMap(e => e.use.split('|').map(v => v.trim())));
    }
    const confidence = status(evidence[0]);
    choose('classify',confidence,evidence.filter(e => status(e) === confidence));
    expect('byStudy',rows.filter(e => status(e) === confidence).map(work));
    choose('classify','',evidence);
    choose('byStudy','',rows);
  } else {
    const key = mode === 2 ? x => x.stage : birds ? x => x.layer : x => x[6];
    const choice = values('extra')[0];
    if (!choice) return;
    choose('extra',choice);
    expect('classify',filtered.map(key));
    if (mode === 3) expect('byStudy',filtered.flatMap(x => birds ? activeIDs(x) : relevant(x[0])));
    choose('extra','',rows);
  }
}

async function checkSelection(page, inputs, first, last) {
  const menu = id => page.locator('#'+id);
  const current = () => page.evaluate(() => filtered.map(w => w.id));
  const menus = () => page.evaluate(() => ['staff','classify','extra','hist'].map(id => $(id).innerHTML));
  const original = await current(), choices = await menus();
  await menu('order').selectOption('old');
  const oldest = await current();
  assert(await menu('sortNote').isVisible());
  await menu('order').selectOption('new');
  const newest = await current();
  assert.notDeepEqual(oldest,newest);
  assert.deepEqual([...oldest].sort(), [...original].sort());
  assert.deepEqual([...newest].sort(), [...original].sort());
  if (inputs.department === 'Birds' && last === 2026) {
    assert(oldest.indexOf('R120') < oldest.indexOf('R54') && oldest.indexOf('R54') < oldest.indexOf('R30'));
    assert(newest.indexOf('R30') < newest.indexOf('R54') && newest.indexOf('R54') < newest.indexOf('R120'));
  }
  await menu('order').selectOption('');
  assert.deepEqual(await current(), original);
  assert(await menu('sortNote').isHidden());
  await menu('classify').selectOption({index:1});
  assert((await current()).length > 0);
  const narrowed = await menus();
  assert.equal(narrowed[3],choices[3]);
  await menu('term').fill('no-matches-in-this-review');
  await local.settled(page);
  assert.equal((await current()).length,0);
  assert.deepEqual(await menus(), narrowed);
  await menu('term').fill('');
  await menu('classify').selectOption('');
  assert.deepEqual(await menus(), choices);
  await page.evaluate(checkLinked,inputs);
  const person = await menu('staff').selectOption({index:1});
  assert((await current()).length > 0);
  await menu('ys').selectOption(String(last-3));
  assert.equal(await menu('staff').inputValue(),person[0]);
  await menu('staff').selectOption('');
  await page.evaluate(checkMenus,inputs);
  await menu('staff').selectOption(person[0]);
  await menu('upper').press('ArrowLeft');
  await menu('hist').locator('button').first().press('Enter');
  if (!await menu('staff').locator('option').evaluateAll((opts,v) => opts.some(o => o.value===v),person[0]))
    assert.equal(await menu('staff').inputValue(),'');
  await menu('staff').selectOption('');
  await page.evaluate(checkMenus,inputs);
  await menu('clear').click();
  assert.deepEqual(await page.evaluate(() => [lo,hi]),[first,last]);
  await page.evaluate(checkMenus,inputs);
  // Both choices exist separately in 2026, but the combination only
  // occurs in earlier years. Keep the name and drop the incompatible grade.
  const conflict = {
    Birds:inputs.historical ? ['Rogers','Dataset-only'] : ['Stephen P. Rogers','Partial'],
    Paleo:['Albert D. Kollar',inputs.historical?'Ungraded':'Contributor only'],
    Herps:['Jennifer A. Sheridan',inputs.historical?'Ungraded':'Contributor only']
  }[inputs.department];
  await menu('staff').selectOption(conflict[0]);
  await menu('classify').selectOption(conflict[1]);
  assert((await current()).length > 0);
  await menu('hist').locator('[data-do="yr:2026-2026"]').press('Enter');
  assert.equal(await menu('staff').inputValue(),conflict[0]);
  assert.equal(await menu('classify').inputValue(),'');
  assert.equal(await menu('classify').locator('option[value="'+conflict[1]+'"]').count(),0);
  assert((await current()).length > 0);
  await menu('clear').click();
  for (const tab of [1,2,3,0]) {
    await menu('tabs').locator('button').nth(tab).press('Enter');
    await local.settled(page);
    await menu('hist').locator('button').last().press('Enter');
    await page.evaluate(checkMenus,inputs);
    if (tab === 2) await menu('ys').selectOption(String(first));
    else await menu('ys').selectOption(String(last-3));
    await page.evaluate(checkMenus,inputs);
    if (tab !== 0) await page.evaluate(checkLinked,inputs);
  }
  await menu('hist').locator('button').last().press('Enter');
}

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
    if (base && key === url) return request.fulfill({path:path.join(local.folder(dist,route), 'index.html')});
    const reply = base && local.asset(request,url,dist,route);
    if (reply) return reply;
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
    const inputs = {department,historical:!base,
      staff:await page.locator('#staff option').evaluateAll(opts => opts.slice(1).map(o => o.value)),
      groups:department==='Paleo' ? require('../Carnegie-Paleo-Audit/scripts/contributor_names.json') : []};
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
      await page.evaluate(checkMenus,inputs);
    }
    await checkSelection(page,inputs,first,last);
    await page.reload();
    await page.locator('body.active').waitFor();
    await page.evaluate(checkMenus,inputs);
    const totals = await page.innerText('#ylive');
    assert(totals.startsWith(last + ' · '));
    await page.locator('#creditAll').click();
    const all = await page.evaluate(() => [
      A.filter(w => +w.year === hi && !['Ungraded','Contributor only'].includes(w.credit) && !w.contributor_only).length,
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
    await page.locator('#extra').selectOption('Articles with specimens');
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
    for (const project of pages.filter(([name]) => !process.argv.includes('--collections') || name !== 'Birds'))
      for (const [base,width] of [['',1024],['https://cmbirds.org/',1360],['https://ericlaslo.com/birds/',375]])
        if (!!base !== process.argv.includes('--offline')) await check(browser,project,base,width);
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode=1;});
