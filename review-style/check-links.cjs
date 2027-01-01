// Run against local HTML only. Fulfil the two public URL layouts from dist
const local = require('./literature-test.cjs');
// without contacting those sites, loading a tracker or sending a page view.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const repo = path.resolve(__dirname,'..');
const dist = path.resolve(repo,'../ericlaslo-website/dist');
const projects = {
  herps_taxonomy:['research/herps/taxonomy/', 'herps-taxonomy-review/review/index.html','157606'],
  herps_literature:['research/herps/literature/', 'Carnegie-Herps-Audit/deliverables/Carnegie_Herps_Audit_2005-2026.html','157606'],
  mammals:['research/vp/mammals/', 'mammal-taxonomy-review/review/index.html','37'],
  avilist:['research/avilist/', 'AviList Taxonomy Review/review/index.html','S11606'],
  birds:['research/literature/', 'Carnegie-Birds-Audit/deliverables/Carnegie_Birds_Audit_2005-2026.html','S11606'],
  paleo:['research/vp/literature/',
    process.argv[2] && process.argv[2] !== 'unused' ? process.argv[2] :
      'Carnegie-Paleo-Audit/deliverables/Carnegie_Paleo_Audit_2005-2026.html', '37']
};
const bases = {file:null,root:'https://cmbirds.org/',parent:'https://ericlaslo.com/birds/'};
async function check(browser, project, base) {
  if(project==='herps_taxonomy') return require('../herps-taxonomy-review/scripts/test.cjs').check(browser,base);
  if(project==='herps_literature') return require('../Carnegie-Herps-Audit/scripts/check.cjs').check(browser,base);
  const [route, source, cat]=projects[project];
  const tax=project==='mammals'||project==='avilist';
  const vp=project==='paleo'||project==='mammals';
  const url=base?base+route:pathToFileURL(path.resolve(repo,source)).href;
  const width=base===bases.parent?390:1280, errors=[];
  const p=await browser.newPage({viewport:{width,height:820},serviceWorkers:'block'});
  const pageError=e=>errors.push(String(e));
  p.on('pageerror',pageError);
  p.setDefaultTimeout(8500);
  await p.route(/^https?:/,r=>{
    const u=new URL(r.request().url());
    const full=u.origin+u.pathname;
    if(base && full===url)return r.fulfill({path:path.join(local.folder(dist,route),'index.html')});
    const reply = base && local.asset(r,url,dist,route);
    if (reply) return reply;
    if(base && full===base+'assets/contact.js')return r.fulfill({path:path.join(dist,'assets/contact.js')});
    if(base && full===base+'assets/analytics.js')return r.fulfill({contentType:'application/javascript',body:''});
    errors.push('Unexpected request '+full);
    return r.abort();
  });
  const query=k=>new URL(p.url()).searchParams.get(k);
  const go=async q=>{
    await p.goto(url+q);
    await p.locator(tax?(vp?'#reader':'#browser'):'body.active').waitFor();
    assert.deepEqual(errors,[]);
  };
  const open=tax?'.record[open]':'#info[open]';
  const companion=async(number,gbif)=>{
    await p.locator(open).first().waitFor();
    const row=p.locator(open+' .review-links');
    if(!number) return assert.equal(await row.count(),0,'Unexpected review link for '+p.url());
    const link=row.locator('a');
    assert.equal(await row.count(),1);
    assert.equal(await link.count(),1);
    assert.equal(await link.innerText(),tax?'Literature review':'Taxonomy review');
    const other=vp?(tax?'paleo':'mammals'):(tax?'birds':'avilist');
    const dest=new URL(projects[other][0],base||bases.root);
    dest.searchParams.set('record',number);
    if(gbif) dest.searchParams.set('gbif',gbif);
    assert.equal(await link.getAttribute('href'),dest.href);
    assert.equal(await link.getAttribute('target'),'_blank');
    assert.match(await link.getAttribute('rel'),/noopener/);
    assert.ok(await link.isVisible());
  };
  const opened=async()=>{
    await p.locator(open).first().waitFor();
    const t=await p.locator(tax?open+' .cat':'#details').first().innerText();
    assert.ok(t.replace(/\s/g,'').includes(cat),t.slice(0,100));
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
  };
  const choose=async()=>{
    const picker=p.locator('.specimen-picker[open]');
    await picker.waitFor();
    assert.ok(await picker.locator('a').count()>=2);
    const option=vp?picker.locator('a[href*="gbif=1271968507"]'):picker.locator('a').first();
    const expected=new URL(await option.getAttribute('href'),url);
    await option.click();
    await p.locator(open).first().waitFor();
    if(base)assert.equal(p.url(),expected.href);
    if(vp){
      if(tax)assert.equal(await p.locator(open).getAttribute('data-specimen'),'CMVP-1271968507');
      else assert.match(await p.locator('#details').innerText(),/1271968507/);
    }
  };
  try {
    await go('?CM'+cat);
    await opened();
    if(vp) await companion(tax?null:'37','1271928605');
    else await companion('S11606');
    if(base)assert.equal(query('record'),cat);
    await go('?'+cat);
    await opened();
    if(vp||tax){await go(vp?'?1159':'?37');await choose()}
    if(vp){
      await companion('1159','1271968507');
      if(!tax){
        await p.locator('#details [data-do^="e:"]').first().click();
        await companion('1159','1271968507');
      }
      await go('?record=1159&gbif=1271929670');
      await companion(tax?null:'1159','1271929670');
      if(!tax){
        const outside=await p.evaluate(()=>Object.entries(D.outside)[0]);
        if(outside){
          await go('?'+new URLSearchParams({record:outside[1][1],id:outside[0]}));
          await companion(null);
        }
      }
    }else if(tax){
      await go('?record=A1');
      await companion(null);
    }
    if(vp && base===bases.root){
      await go('?record=CM+136+A');
      await p.locator(open).waitFor();
      assert.equal(query('record'),'136A');
      if(tax)assert.equal(await p.locator(open).getAttribute('data-specimen'),'CMVP-1271928695');
      else assert.match(await p.locator('#details').innerText(),/1271928695/);
      await go('?record=37&gbif=1271968507');
      await p.locator('.specimen-picker[open]').waitFor();
      assert.equal(await p.locator('.specimen-picker[open] a').count(),0);
      assert.equal(await p.locator(open).count(),0);
    }
    await go('?record=999999999999');
    await p.locator('.specimen-picker[open] button').click();
    await p.locator('.specimen-picker').waitFor({state:'detached'});
    assert.equal(await p.locator(open).count(),0);
    if(base)assert.equal(query('record'),null);
    if(tax){
      await go(vp?'#CMVP-1271928605':'#record=S11606');
      await opened();
      await go('');
      const row=p.locator('.record').first();
      await row.locator(':scope > summary').click();
      await p.waitForFunction(()=>/[?#](?:specimen|record)=/.test(location.href));
      const first=p.url();
      assert.ok(first.startsWith(url));
      if(base){
        await p.goBack();
        await p.waitForFunction(()=>!document.querySelector('.record[open]'));
        await p.goForward();
        await p.locator(open).waitFor();
        assert.equal(p.url(),first);
      }
      await p.locator('.record[open] > summary').first().click();
      await p.waitForFunction(()=>!/[?#](?:specimen|record)=/.test(location.href));
      await go('');
      await p.locator('#expand').click();
      assert.equal(query('record'),null);
    }else{
      await go(vp?'?record=84':'?from=2005&to=2009&record=S11606');
      await companion(vp?null:'S11606');
      await p.locator('#details [data-do^="e:"]').first().click();
      await companion(vp?null:'S11606');
      const comparison=p.url();
      if(base)assert.ok(query('work'));
      if(!vp)assert.equal(query('from'),'2005');
      const heading=await p.locator('#dkey').innerText();
      await p.reload();
      await p.locator('#info[open]').waitFor();
      assert.equal(await p.locator('#dkey').innerText(),heading);
      await companion(vp?null:'S11606');
      assert.equal(p.url(),comparison);
      await p.keyboard.press('Escape');
      await p.waitForFunction(()=>!document.querySelector('dialog[open]'));
      if(base)await p.waitForFunction(()=>!new URLSearchParams(location.search).has('record'));
      if(!vp){
        await go('?study=R89');
        assert.match(await p.locator('#dkey').innerText(),/R89/);
      }
      await go('');
      await p.locator('#table a[data-specimen]').first().click();
      await p.locator('#info[open]').waitFor();
      if(base){
        assert.ok(query('record'));
        await p.goBack();
        await p.waitForFunction(()=>!document.querySelector('#info[open]'));
        await p.goForward();
        await p.locator('#info[open]').waitFor();
      }
    }
    assert.deepEqual(errors,[]);
    console.log('Passed',project,base||'file');
  } catch(e) {
    console.error(project,p.url(),errors.slice(0,2),e.message.slice(0,450),e.stack.split('\n').find(l=>l.includes('check-links.cjs')));
    process.exitCode=1;
  } finally { await p.close() }
}
(async()=>{
  const browser=await chromium.launch({channel:process.env.REVIEW_BROWSER||'msedge',headless:true});
  try {
    for(const name of process.argv[4]?[process.argv[4]]:Object.keys(bases)) {
      for(const k of process.argv[3]?process.argv[3].split(','):Object.keys(projects)) {
        if (name==='file' && local.routes[projects[k][0]] && !process.argv[4]) continue;
        await check(browser,k,bases[name]);
      }
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
