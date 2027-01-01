// Local files at intercepted public origins. Optional pre-migration HTML for exact CSV parity.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {folder, asset, routes, settled} = require('./literature-test.cjs');
const dist = path.resolve(__dirname,'../../ericlaslo-website/dist');
const baseline = process.argv[2];

// Reconcile the work categories with the individual links, independent of the
// menu builder. Run on the opening lookup and again after all details arrive.
async function evidenceFilters(page,project) {
  await page.evaluate(project => {
    const birds = project === 'birds', confirmed = new Map();
    for (const e of E) {
      if ((birds ? e.confidence : e.status) !== 'Confirmed') continue;
      if (!birds && /^(mention|mention only|download)$/i.test(e.use))
        throw Error('Non-use shown as confirmed: '+e.id);
      const key = birds ? e.output : e.work;
      confirmed.set(key,(confirmed.get(key)||0)+1);
    }
    const buckets = new Map();
    for (const p of A) {
      const count = confirmed.get(p.id)||0;
      if ((birds ? p.exact : p.howMany) !== count) throw Error('Wrong confirmed count: '+p.id);
      const article = birds ? p.scope==='Exact' : p.exact;
      if (article && !count) throw Error('Article without a confirmed link: '+p.id);
      let level;
      if (count) level = article ? 'Articles with specimens' : 'Other specimen works';
      else if (birds) {
        level = p.confidence === 'Strong candidate' ? 'Unconfirmed use' :
          ({Collection:'Collection use',Illustrated:'Collection use',Reuse:'Data and monitoring',
            Data:'Data and monitoring',Index:'Public data release'})[p.scope];
      } else {
        level = p.expedition ? 'Expedition fieldwork' : p.later?.length ? 'Outside snapshot' : p.contributor_only ? 'Contributor only' :
          p.collection ? 'Collection use' : p.evidence.some(e=>e.status==='Mention') ? 'Mention only' :
          'Unconfirmed use';
      }
      if (!level || level !== (birds ? p.evidenceLevel : p.scope)) throw Error('Wrong evidence: '+p.id);
      if (!buckets.has(level)) buckets.set(level,[]);
      buckets.get(level).push(p.id);
      if (p.later?.length && count) {
        if (!buckets.has('Outside snapshot')) buckets.set('Outside snapshot',[]);
        buckets.get('Outside snapshot').push(p.id);
      }
    }
    if ($('extra').options.length !== buckets.size+1) throw Error('Unexpected evidence categories');
    for (const [choice,ids] of buckets) {
      $('extra').value=choice;
      $('extra').dispatchEvent(new Event('change'));
      if (filtered.length!==ids.length || filtered.some((p,i)=>p.id!==ids[i]))
        throw Error('Wrong work selection: '+choice);
    }
    $('extra').value='';
    $('extra').dispatchEvent(new Event('change'));
  },project);
  if (project==='paleo') {
    await page.selectOption('#staff','Sarah Davis');
    const menu = page.locator('#extra option');
    const levels = await menu.evaluateAll(options=>options.map(o=>o.value));
    assert.deepEqual(levels,await page.evaluate(()=>['',...new Set(filtered.map(p=>p.scope).sort())]));
    if (['0.19','0.19.1','0.19.2','0.19.3'].includes(await page.locator('.data-date time').getAttribute('data-edition'))) {
      assert.deepEqual(await menu.allTextContents(),[
        'All evidence levels (9)','Articles with specimens (8)','Collection use (1)']);
      await page.selectOption('#extra','Collection use');
      assert.deepEqual(await page.evaluate(()=>filtered.map(p=>p.id)),['bishop2026stance']);
      await page.selectOption('#extra','Articles with specimens');
      assert.equal(await page.evaluate(()=>filtered.length),8);
    }
    await page.selectOption('#extra','');
    await page.selectOption('#staff','');
  }
}

async function test(browser,route,project,base,width,old=false) {
  const source = old ? path.join(baseline,project+'.html') : path.join(folder(dist,route),'index.html');
  const here = base+route;
  const page = await browser.newPage({viewport:{width,height:860},serviceWorkers:'block',acceptDownloads:true});
  const seen = [], errors = [];
  let fail = false;
  page.on('pageerror',err=>errors.push(err.message));
  page.setDefaultTimeout(15000);
  await page.route('**/*', async r => {
    const u = new URL(r.request().url()), key = u.origin+u.pathname;
    if (key === here) return r.fulfill({path:source});
    if (key === base+'assets/analytics.js' || key === base+'assets/contact.js')
      return r.fulfill({body:'',contentType:'application/javascript'});
    if (!old && key.startsWith(here+'reader/')) {
      const file=key.slice(here.length);
      seen.push(file);
      if (fail && file.endsWith('records.json.gz')) {
        fail=false;
        return r.fulfill({status:503,body:'unavailable'});
      }
      const response=asset(r,here,dist,route);
      if (response) return response;
    }
    errors.push(key);
    return r.abort();
  });
  const press = async tab => {
    await page.locator('#tabs button').nth(tab).press('Enter');
    await settled(page);
    assert.equal(await page.evaluate(()=>mode),tab);
  };
  const csv = async () => {
    const [download] = await Promise.all([page.waitForEvent('download'),page.locator('#download').click()]);
    const raw = fs.readFileSync(await download.path());
    assert(raw.length>100);
    if (!old) assert.doesNotMatch(raw.subarray(0,raw.indexOf(10)).toString(), /added_in_\d|prior_grade_\d|follow_up/);
    await download.delete();
    return createHash('sha256').update(raw).digest('hex');
  };
  try {
    await page.goto(here);
    await settled(page);
    if (!old) await evidenceFilters(page,project);
    const initial = [...new Set(seen)];
    const bytes = fs.statSync(source).size + initial.reduce((n,k)=>n+fs.statSync(path.join(path.dirname(source),k)).size,0);
    if (!old) {
      assert.deepEqual(initial.sort(),['app.js','load.js','lookup.json.gz','review.css','works.json.gz'].map(x=>'reader/'+x));
      assert.equal(seen.length,5);
      assert(bytes < 2*1024*1024);
    }
    const values = [await page.locator('section.metrics strong').allTextContents(),await page.locator('#tabs button').allTextContents()];
    const coldExport = width>900 ? await csv() : null;
    const first = page.locator('#table [data-do^="p:"]').first();
    await first.press('Enter');
    await page.locator('#info[open] h2[data-study-id]').waitFor();
    values.push(await page.locator('#details').innerText());
    if (!old) {
      assert(!seen.some(file=>/records|occurrences/.test(file)));
      assert(seen.filter(file=>file.includes('evidence-')).length<=1);
    }
    await page.keyboard.press('Escape');
    if (!old && width>900) {
      fail = true;
      await page.locator('#tabs button').nth(1).press('Enter');
      await page.locator('#reader-status button').waitFor();
      assert.equal(await page.evaluate(()=>mode),0);
      await page.locator('#reader-status button').click();
      await settled(page);
      assert.equal(await page.evaluate(()=>mode),1);
      await press(0);
    }
    for (const tab of [0,1,2,3]) {
      if (tab) await press(tab);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      values.push(await page.locator('#summary').innerText());
      if (width>900) {
        const hash = await csv();
        if (tab===0) assert.equal(hash,coldExport,'Opening details changed the works CSV');
        values.push(hash);
      }
      if (tab<3) assert(!seen.some(file=>file.includes('occurrences-')));
      if (tab===0 || tab===3) {
        await page.fill('#term',tab===0?'museum':({birds:'S11606',paleo:'1159',herps_literature:'157606'})[project]);
        await settled(page);
        values.push(await page.evaluate(()=>filtered.map(row=>row.id||row[0]||row.catalog)));
        await page.fill('#term','');
      }
    }
    if (!old) {
      assert(seen.some(file=>file.includes('occurrences-')));
      const n = seen.length;
      await press(0);
      await evidenceFilters(page,project);
      await press(3);
      assert.equal(seen.length,n,'Redundant fetch');
    }
    assert.deepEqual(errors,[]);
    console.log(project,width,old?'before':'split',bytes,'initial bytes',width>900?'four exports':'narrow view');
    return values;
  } finally {await page.close()}
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge',args:['--host-resolver-rules=MAP * ~NOTFOUND']});
  try {
    for (const [route,project] of Object.entries(routes)) {
      if (process.env.REVIEW_PREVIEW && !['all',project].includes(process.env.REVIEW_PREVIEW)) continue;
      for (const [base,width] of [['https://cmbirds.org/',1360],['https://ericlaslo.com/birds/',375]]) {
        const after=await test(browser,route,project,base,width);
        if (baseline) {
          const before=await test(browser,route,project,base,width,true);
          after.forEach((item,i)=>assert.deepEqual(item,before[i],project+' result '+i+' changed'));
        }
      }
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e.stack.slice(0,850));process.exitCode=1});
