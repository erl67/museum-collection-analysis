// Intercept both host layouts. No network or analytics.
const local = require('./literature-test.cjs');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const map = require('./role-categories.json');
const routes = {Birds:'research/literature/', Paleo:'research/vp/literature/', Herps:'research/herps/literature/'};
const root = path.resolve(__dirname, '..');

async function check(browser, department, base, width) {
  const paleo = department === 'Paleo', birds = department === 'Birds';
  const page = await browser.newPage({serviceWorkers:'block', viewport:{width,height:880}});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.setDefaultTimeout(8500);
  const route = routes[department];
  const dist = path.resolve(root,'../ericlaslo-website/dist');
  const file = path.resolve(root,'Carnegie-'+department+'-Audit','deliverables','Carnegie_'+department+'_Audit_2005-2026.html');
  const url = base ? base+route : pathToFileURL(file).href;
  const q = id => page.locator('#'+id);
  const press = id => q(id).press('Enter');
  const csv = async () => {
    const [download] = await Promise.all([page.waitForEvent('download'),press('download')]);
    const text = fs.readFileSync(await download.path(),'utf8');
    assert(text.split('\n')[0].includes('role_categories'));
    return text;
  };
  await page.route(/^https?:/, r => {
    const u = new URL(r.request().url()), key = u.origin+u.pathname;
    if (base && key === url) return r.fulfill({path:path.join(local.folder(dist,route),'index.html')});
    const reply = base && local.asset(r,url,dist,route);
    if (reply) return reply;
    if (base && key === base+'assets/contact.js') return r.fulfill({path:path.join(dist,'assets/contact.js')});
    if (base && key === base+'assets/analytics.js') return r.fulfill({contentType:'application/javascript',body:''});
    errors.push(key);
    return r.abort();
  });
  try {
    const study = birds ? 'R159' : paleo ? 'coombs2009metaschizotherium' : 'R21';
    await page.goto(url+'?study='+study);
    await q('studyCredits').waitFor();
    const card = page.locator('[data-credit-work]');
    const before = page.url();
    if (birds) {
      assert.equal(await page.locator('.study-person').count(),1);
      assert.match(await q('studyCredits').innerText(),/Stephen P\. Rogers\s+Specimen access · CMNH/);
      assert.doesNotMatch(await q('studyCredits').innerText(),/Raposo/);
    } else if (paleo) {
      assert.equal(await page.locator('.study-person').count(),0);
      assert.match(await q('studyCredits').innerText(),/No CMNH/);
      for (const id of ['1701','1424']) assert((await q('details').innerText()).includes(id));
    } else {
      assert.equal(await page.locator('.study-person').count(),2);
      assert.match(await q('studyCredits').innerText(),/visualization and writing/);
    }
    await card.press('Enter');
    if (birds) {
      assert.match(await q('studyCredits').innerText(),/Marcos A\. Raposo\s+Author · Other credit · Listed as Marcos André Raposo\s+Published byline\s+Photography · Other credit/);
    }
    else if (paleo) assert.match(await q('studyCredits').innerText(),/Josef Egger\s+Hospitality · Other credit/);
    else assert.match(await q('studyCredits').innerText(),/Other credit/);
    await card.press('Space');
    assert.equal(page.url(),before);
    assert.equal(await q('cmnhOnly').getAttribute('aria-pressed'),'true');
    await page.keyboard.press('Escape');
    const totals = await q('ylive').innerText();
    await page.locator('#tabs button').nth(1).click();
    await local.settled(page);
    const stats = await page.evaluate(({map,paleo,birds}) => {
      const visible = r => r.cm && !r.uncertain;
      const all = A.flatMap(w=>w.roles);
      const active = (el) => !el.hidden && !el.closest('[hidden]');
      const labels = new Set(all.map(r=>r.role));
      if (labels.size !== (birds ? 46 : paleo ? 913 : 148)) throw Error('Check new labels');
      for (const r of all) if (!map[r.role]?.length || String(map[r.role])!==String(creditView.groups(r)))
        throw Error('Incorrect group for '+r.role);
      const checks = [];
      for (const tab of [0,1]) {
        change(tab);
        for (const everyone of [false,true]) {
          $(everyone?'allContributors':'cmnhOnly').click();
          const name = everyone?'who':'staff', inactive = everyone?'staff':'who';
          if (!active($(name)) || active($(inactive))) throw Error('Wrong contributor picker');
          const want = new Map();
          // Build a separate set of row references for each category. This checks
          // the actual results as well as totals, including multi-category rows.
          for (const row of slice[tab]) {
            const w = tab ? P[birds ? row.output : row.work] : row;
            const roles = w.roles.filter(r=>everyone||visible(r));
            for (const group of roles.flatMap(r=>map[r.role])) {
              if (!want.has(group)) want.set(group,new Set());
              want.get(group).add(row);
            }
          }
          if (filtered.length!==slice[mode].length || $('role').options.length!==want.size+1)
            throw Error('Scope dropped works or groups');
          for (const o of [...$('role').options].slice(1)) {
            const expected = want.get(o.value);
            if (!expected || !o.text.endsWith(' ('+expected.size.toLocaleString('en-US')+')')) throw Error(o.text);
            $('role').value=o.value;
            $('role').dispatchEvent(new Event('change'));
            if (new Set(filtered).size!==expected.size || filtered.length!==expected.size ||
                !filtered.every(row=>expected.has(row))) throw Error('Wrong rows for '+o.text);
          }
          $('role').value='';
          $('role').dispatchEvent(new Event('change'));
          checks.push([$(name).options.length-1,want.size]);
          if (document.documentElement.scrollWidth>innerWidth+1) throw Error('Overflow');
        }
        $('cmnhOnly').click();
      }
      change(0);
      return checks;
    },{map,paleo,birds});
    assert.equal(await q('ylive').innerText(),totals);
    const person = birds ? 'Stephen P. Rogers' : paleo ? 'Matthew C. Lamanna':'Chase D. Mendenhall';
    const group = birds ? 'Access & loans' : paleo ? 'Advice & discussion':'Analysis & methods';
    await q('staff').selectOption(person);
    await q('role').selectOption(group);
    const selected = await page.evaluate(()=>filtered.map(w=>w.id));
    assert(selected.includes(birds?'R159':paleo?'harris2007appendicular':'R21'));
    await press('allContributors');
    assert.equal(await q('who').inputValue(),person);
    assert.equal(await q('role').inputValue(),group);
    await press('cmnhOnly');
    assert.deepEqual(await page.evaluate(()=>filtered.map(w=>w.id)),selected);
    await press('clear');
    if (birds) {
      assert.deepEqual(stats.slice(0,2),base ? [[30,15],[774,15]] : [[27,13],[771,14]]);
      const results = () => page.evaluate(()=>filtered.map(x=>x.id || x.output));
      const choose = (id,value)=>q(id).selectOption(value);
      if (base) {
        for (const name of ['Stevie Kennedy-Gold','John Wible']) {
          await choose('staff',name);
          assert.deepEqual(await results(),['R28']);
        }
        await choose('staff','Suzanne McLaren');
        assert.deepEqual((await results()).sort(),['R28','R96']);
        await choose('staff','Stephen P. Rogers');
        for (const id of ['R13','R28','R33','R37','R255','R263']) assert((await results()).includes(id));
        await choose('staff','A. Henrici');
        assert.deepEqual(await results(),['R263']);
      }
      await choose('staff','Andrew Rogers');
      assert.deepEqual(await results(),['R77']);
      await choose('staff','Robert S. Mulvihill');
      assert(!(await results()).includes('R211'));
      await press('allContributors');
      assert((await results()).includes('R211'));
      await choose('who',person);
      await choose('role','Photos & illustrations');
      assert(!(await results()).includes('R159'),'Cannot combine Rogers access with Raposo photography');
      await choose('who','Marcos A. Raposo');
      assert.deepEqual(await results(),['R159']);
      assert.match(await csv(),/Marcos A\. Raposo – Photography/);
      await press('clear');
      await q('term').fill('Russell Duncan');
      await local.settled(page);
      assert.deepEqual(await results(),[]);
      await press('allContributors');
      assert.deepEqual(await results(),['R268']);
      await press('clear');
      await page.locator('#tabs button').nth(1).click();
      await local.settled(page);
      await choose('byStudy','R159');
      await choose('staff',person);
      assert.equal(await q('role').locator('option').count(),2);
      assert.equal(await q('role').locator('option').last().getAttribute('value'),'Access & loans');
      assert(!(await csv()).includes('Marcos A. Raposo – Photography'));
      await press('allContributors');
      await choose('who','Marcos A. Raposo');
      await choose('role','Photos & illustrations');
      assert.deepEqual(await results(),Array(4).fill('R159'));
      assert.match(await csv(),/Marcos A\. Raposo – Photography/);
      await press('cmnhOnly');
      assert.equal(await q('staff').inputValue(),'');
      assert.equal(await q('role').inputValue(),'');
      assert.equal(await q('byStudy').inputValue(),'R159');
      for (const tab of [2,3,0]) {
        await page.locator('#tabs button').nth(tab).click();
        await local.settled(page);
        assert.equal(await q('contributionFilters').isVisible(),tab===0);
      }
    } else if (paleo) {
      await q('term').fill('Josef Egger');
      assert(await q('download').isDisabled());
      await q('term').fill('Metaschizotherium');
      assert(!(await csv()).includes('Josef Egger'));
      await press('allContributors');
      await q('term').fill('Josef Egger');
      assert.deepEqual(await page.evaluate(()=>filtered.map(w=>w.id)),[study]);
      const text = await csv();
      assert(text.includes('Josef Egger') && text.includes('Hosting & logistics'));
      await q('term').fill('');
      await q('who').selectOption('Josef Egger');
      await q('role').selectOption('Hosting & logistics');
      await press('cmnhOnly');
      assert.equal(await q('staff').inputValue(),'');
      assert.equal(await q('role').inputValue(),'Hosting & logistics');
      assert(!await page.evaluate(()=>filtered.some(w=>w.id==='coombs2009metaschizotherium')));
    } else {
      await q('staff').selectOption('Chase D. Mendenhall');
      assert((await csv()).includes('Data & software'));
      await press('allContributors');
      await q('who').selectOption('Will Selman');
      assert(!await q('download').isDisabled());
      await press('cmnhOnly');
      assert.equal(await q('staff').inputValue(),'');
    }
    await press('allContributors');
    await press('clear');
    assert.equal(await q('cmnhOnly').getAttribute('aria-pressed'),'true');
    assert.equal(await q('ylive').innerText(),totals);
    assert.deepEqual(errors,[]);
    console.log(department,base||'offline',width,'people/groups (works, evidence)',stats);
  } finally { await page.close(); }
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge',args:['--host-resolver-rules=MAP * ~NOTFOUND']});
  try {
    for (const department of Object.keys(routes)) {
      if (process.argv.includes('--offline') && department!=='Birds') await check(browser,department,'',1024);
      if (!process.argv.includes('--offline')) {
        await check(browser,department,'https://cmbirds.org/',1360);
        await check(browser,department,'https://ericlaslo.com/birds/',375);
      }
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
