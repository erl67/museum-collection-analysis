/** Check the local Museum Atlas build against addresses emitted by this reader.
 * Local files only. Both deployment paths are intercepted, including scripts.
 */
const { chromium } = require('playwright');
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const dist = path.resolve(__dirname, '../../../museum-atlas/dist');
const hosted = process.argv.includes('--hosted');
const review = path.resolve(__dirname, hosted ? '../../../ericlaslo-website/dist/research/herps/taxonomy/index.html' : '../review/index.html');
const sha=file=>require('node:crypto').createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const manifest=path.join(dist,'data/records.json');
const original=sha(review),atlas=sha(manifest);
const hosts=['https://cmbirds.org/','https://ericlaslo.com/birds/'];
const reopen=['1727','P1772','157098','11607','9510','S7454'];
const samples = [
 ['1727','785960482','alcohol'],
 ['3312','785967935','types'], ['P1772','786176907','syntypes-paratypes'],
 ['3283','785967623','syntypes-paratypes'], ['157606','1143471717','alcohol'],
 ['157098','1143472177','skeleton'], // unmapped
 ['158061','1143472904','formalin'], ['30132','786092330','shell'],
 ['158189','1143472988','partial'], ['6256','785980463','cleared'],
 ['16515','786032735','skull'], ['157696','1143471722','dry'],
 ['5014','785974571','mount'], ['P2504','786181778','other'],
 ['R198','786178940','types'], ['S5724','786201004','alcohol'],
 ['39612','786125653','syntypes-paratypes'], ['21462','786058180','alcohol'],
 ['P2039','786180167','other'], ['39664','786125803','skull'],
 // Harvard's later type documentation does not change the original category.
 ['11607','786003733','other'],
 ['9510','785997724','other'], ['S7454','786207933','other'],
 ['7822','785986599','alcohol'], ['145770','786488053','dry'],
 ['92651','786368926','syntypes-paratypes'], ['S7865','786209387','other']
];
async function verify(browser,base) {
 const context=await browser.newContext({serviceWorkers:'block',viewport:{width:base.includes('/birds/')?375:1280,height:840}});
 context.setDefaultTimeout(25000);
 const p=await context.newPage();
 const errors=[],misses=new Set();
 p.on('pageerror',e=>errors.push(e.message));
 const tax = base+'research/herps/taxonomy/';
 await context.route(/^https?:/,async r=>{
  const u=new URL(r.request().url()), resource=u.origin+u.pathname;
  if (resource===tax) return r.fulfill({path:review});
  if ([base+'assets/analytics.js',base+'assets/contact.js'].includes(resource))
   return r.fulfill({body:'',contentType:'application/javascript'});
  if (resource.startsWith(base+'atlas/')) {
   const name=decodeURIComponent(resource.slice((base+'atlas/').length));
   const file=path.resolve(dist,name==='herps'?'index.html':name);
   if (file.startsWith(dist+path.sep) && fs.existsSync(file) && fs.statSync(file).isFile())
    return r.fulfill({path:file});
   misses.add(name);
  }
  return r.abort();
 });
 try {
  // The standalone sets the canonical home. Hosted mode reads the prepared file verbatim.
  await p.goto(tax,{waitUntil:'domcontentloaded'});
  for (const [cat,id,layer] of samples) {
   await p.fill('#search','CM '+cat);
   await p.press('#search','Enter');
   await p.locator('.record summary').click();
   const globe=p.locator('.record[open] .rowfoot a.globe');
   const target=new URL(await globe.getAttribute('href'));
   const route='atlas/herps?layer=herps-'+layer+'&record='+cat;
   assert.equal(target.href,(hosted?base:'https://cmbirds.org/')+route);
   let card;
   if (hosted) {
    [card]=await Promise.all([context.waitForEvent('page'),globe.click()]);
   }else{
    card=await context.newPage();
    await card.goto(base+route,{waitUntil:'domcontentloaded'});
   }
   card.on('pageerror',e=>errors.push(e.message));
   const occurrence=card.locator('.record-links a.occurrence-link:visible');
   await occurrence.waitFor();
   assert.equal(await occurrence.getAttribute('href'),'https://www.gbif.org/occurrence/'+id);
   if(hosted){
    assert.equal(new URL(card.url()).pathname,new URL(base+route).pathname);
    // Check the raw card address first. The reader also accepts some old
    // bookmarks and normalizes them, which could conceal a stale Atlas link.
    const back=card.locator('#details .review-link').filter({hasText:/^Taxonomy Review$/});
    await back.waitFor({state:'attached'});
    assert.equal(await back.count(),1);
    assert.equal(await back.getAttribute('href'),'../research/herps/taxonomy/?record='+cat);
    if(reopen.includes(cat)){
     const [again]=await Promise.all([context.waitForEvent('page'),back.click()]);
     const result=again.locator('.record[open]');
     await result.locator('a.globe').waitFor();
     assert.equal(again.url(),tax+'?record='+cat);
     if(cat==='9510'){
      assert.match(await result.innerText(),/Unflagged paratype/);
      assert.match(await result.innerText(),/No type flag/);
      assert.match(await result.innerText(),/FMNH 25007/);
     }
     if(cat==='S7454'){
      assert.match(await result.innerText(),/USNM 121208/);
      assert.equal(await result.locator('.see-also a').innerText(),'CM 7822');
     }
     if(cat==='11607'){
      assert.match(await result.innerText(),/Unflagged holotype/);
      assert.match(await result.innerText(),/No type flag/);
     }
     assert.equal(await result.locator('.museum .occurrence').getAttribute('href'),'https://www.gbif.org/occurrence/'+id);
     assert.equal(await result.locator('a.globe').getAttribute('href'),target.href);
     await again.close();
    }
   }
   await card.close();
   console.log(base,cat,layer,'OK');
  }
  assert.equal(new Set(samples.map(s=>s[2])).size,12);
  assert.deepEqual(errors,[]);
 } catch(err) {
  console.error(errors.slice(0,3),Array.from(misses).slice(0,5),(await p.locator('body').innerText()).slice(0,310));
  throw err;
 } finally {await context.close()}
}
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--host-resolver-rules=MAP * ~NOTFOUND','--enable-unsafe-swiftshader']});
 try {for (const base of hosts) await verify(browser,base)}
 finally {await browser.close()}
 assert.equal(sha(review),original);
 assert.equal(sha(manifest),atlas);
 {
  const v=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../validation.json')));
  assert.equal(v.atlas_manifest,atlas);
  assert.deepEqual(new Set(samples.map(s=>s[2])),new Set(Object.keys(v.layers)));
  const receipt={tested:original,atlas,hosts,samples,verified:hosts.length*samples.length,returnLinks:hosted?hosts.length*samples.length:0,reopened:hosted?hosts.length*reopen.length:0};
  fs.writeFileSync(path.resolve(__dirname,'../private',v.version,hosted?'atlas-links.json':'atlas-offline.json'),JSON.stringify(receipt,null,2)+'\n');
 }
})().catch(err=>{console.error(err);process.exitCode=1});

