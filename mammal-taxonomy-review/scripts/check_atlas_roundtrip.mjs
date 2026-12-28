// Exercise the actual prepared files under both site layouts. No public requests.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';

const root=fileURLToPath(new URL('../',import.meta.url));
const dist=path.resolve(root,'../../ericlaslo-website/dist');
const atlas=path.resolve(root,'../../museum-atlas/dist');
const route='research/vp/mammals/';
const review=fs.readFileSync(path.join(dist,route,'index.html'),'utf8');
const blob=review.match(/<script id="payload" type="application\/octet-stream">([^<]+)/)[1];
const data=JSON.parse(gunzipSync(Buffer.from(blob,'base64')));
const cases=new Set(fs.readFileSync(path.join(root,'atlas_exceptions.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(',')[0]));
assert.equal(cases.size,18);
for(const id of ['1271968507','1271928695','1271928605'])cases.add('CMVP-'+id);
const conflicts=process.argv.includes('--conflicts');
const sample=data.rows.filter(r=>conflicts?(Object.hasOwn(data.conflictReview,r[0])||Object.hasOwn(data.traceReview,r[0])):cases.has(r[0]));
assert.equal(sample.length,conflicts?11:21);
const cols=Object.fromEntries(data.keys.map((k,i)=>[k,i]));
const quick=!conflicts && process.argv.includes('--quick');
const browser=await chromium.launch({headless:true,...(fs.existsSync(chromium.executablePath())?{}:{channel:'msedge'}),
  args:['--host-resolver-rules=MAP * ~NOTFOUND','--enable-unsafe-swiftshader']});
try {
 for(const [base,width] of [['https://cmbirds.org/',1366],['https://ericlaslo.com/birds/',375],
                          ['https://cmbirds.org/',375],['https://ericlaslo.com/birds/',1366]]) {
  const mobile=width<500,errors=[];
  const ctx=await browser.newContext({serviceWorkers:'block',viewport:{width,height:850},isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'});
  ctx.setDefaultTimeout(25000);
  ctx.on('weberror',e=>errors.push(e.error().message));
  await ctx.route('**/*',async r=>{
    const u=new URL(r.request().url());
    if(!u.href.startsWith(base)){errors.push('Unexpected outside request '+u.hostname);return r.abort()}
    let file=decodeURIComponent(u.href.slice(base.length).split('?')[0].split('#')[0]);
    if(file==='assets/analytics.js')return r.fulfill({contentType:'text/javascript',body:''});
    const map=file.startsWith('atlas/'),dir=map?atlas:dist;
    if(map)file=file.slice(6);
    if(map && file==='paleo')file='index.html'; // Atlas .htaccess
    if(file.endsWith('/'))file+='index.html';
    const target=path.resolve(dir,file);
    if(!target.startsWith(dir+path.sep)||!fs.existsSync(target)){
      errors.push('Missing local file '+file);return r.abort();
    }
    return r.fulfill({path:target});
  });
  const page=await ctx.newPage();
  const card=async (p,cat,gbif)=>{
    const title=p.locator('#detail-title');
    await p.waitForFunction(n=>document.querySelector('#detail-title')?.innerText===n,cat);
    assert.equal(await title.innerText(),cat);
    assert.equal(await p.getByRole('link',{name:'GBIF occurrence',exact:true}).getAttribute('href'),'https://www.gbif.org/occurrence/'+gbif);
    return p.locator('#details .review-links').getByRole('link',{name:'Taxonomy review',exact:true});
  };
  const checkPrivacy=async p=>assert.ok(await p.evaluate(()=>!window.opener&&!document.referrer));
  let checked=0;
  for(const row of sample){
    const sid=row[0],cat=row[cols.cat],gbif=sid.slice(5),url=row[cols.url];
    if(quick&&!['1159','136 A','37','723'].includes(cat))continue;
    const link=base+url.slice('https://cmbirds.org/'.length);
    const shared=cases.has(sid) && cat!=='136 A' && cat!=='37';
    if(shared)assert.equal(new URL(link).searchParams.get('gbif'),gbif);
    assert.equal(new URL(link).searchParams.get('record'),cat);
    try{
      await page.goto(link);
      const forward=await card(page,cat,gbif);
      const dest=new URL(await forward.evaluate(a=>a.href));
      assert.equal(dest.origin+dest.pathname,base+route);
      assert.equal(dest.searchParams.get('record'),cat.replaceAll(' ',''));
      if(dest.searchParams.has('gbif'))assert.equal(dest.searchParams.get('gbif'),gbif);
      const [rev]=await Promise.all([page.waitForEvent('popup'),forward.click()]);
      const opened=rev.locator('.record[open]');
      await opened.waitFor();
      assert.equal(await opened.getAttribute('data-specimen'),sid);
      assert.equal(await rev.locator('.specimen-picker[open]').count(),0);
      await checkPrivacy(rev);
      if(data.traceReview[sid]){
        assert.equal(await opened.locator('.trace-study h3').innerText(),data.traceReview[sid].title);
        assert.equal(await opened.locator('.trace-study ol a').count(),data.traceReview[sid].refs.length);
      }
      if(conflicts&&data.conflictReview[sid]){
        const evidence=data.conflictReview[sid];
        assert.equal(await opened.locator('.conflict-study h3').innerText(),evidence.title);
        assert.match(await opened.locator('.conflict-study .proposal').innerText(),/Pending approval/);
        assert.equal(await opened.locator('.conflict-study ol a').count(),evidence.refs.length);
      }
      const globe=opened.locator('.rowfoot .globe');
      assert.equal(await globe.getAttribute('rel'),'noopener noreferrer');
      assert.equal(await globe.evaluate(a=>a.href),link);
      assert.equal(await globe.innerText(),'');
      assert.ok(await rev.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      if(['37','1159'].includes(cat)){
        const other=opened.locator('.review-links a');
        assert.deepEqual(await other.evaluateAll(aa=>aa.map(a=>a.href)),gbif==='1271968507'?[base+'research/vp/literature/?record=1159&gbif=1271968507']:[]);
      }
      const [back]=await Promise.all([rev.waitForEvent('popup'),globe.click()]);
      await card(back,cat,gbif);
      await checkPrivacy(back);
      await back.close();await rev.close();
      checked++;
      assert.deepEqual(errors,[]);
    }catch(e){console.error(base,width,cat,gbif,errors.slice(0,3));throw e}
  }
  console.log(base,width,checked,'Atlas → review → Atlas cards verified');
  await ctx.close();
  if(quick)break;
 }
}finally{await browser.close()}
