// Offline and origin-intercepted checks. The independent SQL oracle is optional in shared link tests.
const { chromium }=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),
 fs=require('node:fs'),{pathToFileURL}=require('node:url'),{spawnSync}=require('node:child_process'),
 hash=f=>require('node:crypto').createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const home=path.resolve(__dirname,'..'),local=f=>path.join(home,'private',f);
const src=path.join(home,'deliverables/Carnegie_Herps_Audit_2005-2026.html');
const dist=path.resolve(home,'../../ericlaslo-website/dist'),route='research/herps/literature/';
const root='https://cmbirds.org/',parent='https://ericlaslo.com/birds/';
const examples=[['3312','785967935','types','Holotype'],['P1772','786176907','syntypes-paratypes','Syntype'],
 ['3283','785967623','syntypes-paratypes','Paratype'],['157606','1143471717','alcohol','No type designation']];
async function check(browser,base,full=false){
 const file=base?path.join(dist,route,'index.html'):src;
 const sourceHash=hash(file),site=base||root,url=base?base+route:pathToFileURL(src).href;
 const page=await browser.newPage({viewport:{width:base===parent?375:1280,height:875},serviceWorkers:'block',acceptDownloads:true});
 const loc=s=>page.locator(s), click=s=>loc(s).first().click(), text=s=>loc(s).first().innerText(),
 go=async(q='')=>{await page.goto(url+q);await loc('body.active').waitFor();assert.deepEqual(errors,[])},
 action=k=>click('[data-do="'+k+'"]'),fit=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'page overflow'),
 empty=async()=>assert.match(await text('#summary'),/^0 results/),
 share=async query=>{
   await page.evaluate(()=>{window.failcopy=true});
   await click('[data-copy-review]');const input=loc('.review-share input');
   await input.waitFor();assert.equal(await input.inputValue(),site+route+query);
   assert(await input.evaluate(x=>x.readOnly&&x.selectionEnd===x.value.length));
   await page.evaluate(()=>{window.failcopy=false});
   await click('[data-copy-review]');assert.equal(await page.evaluate(()=>window.copied),site+route+query);
 };
 const errors=[];
 page.setDefaultTimeout(10000);
 page.on('pageerror',e=>errors.push(e.message));
 await page.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{async writeText(t){if(window.failcopy)throw Error('disabled');window.copied=t}}}));
 await page.route(/^https?:/,r=>{
   const u=new URL(r.request().url()),key=u.origin+u.pathname;
   if(base&&key===url)return r.fulfill({path:file});
   if(base&&key===base+'assets/contact.js')return r.fulfill({path:path.join(dist,'assets/contact.js')});
   if(base&&key===base+'assets/analytics.js')return r.fulfill({contentType:'application/javascript',body:''});
   errors.push('unexpected '+key);return r.abort();
 });
 try{
  await go();await fit();
  if(full){
   const expected=JSON.parse(fs.readFileSync(local('expected.json'),'utf8'));
   assert.equal(expected.sha256,hash(src));
   const desktop=base!==parent;
   await page.screenshot({path:local(base?(desktop?'root.png':'parent.png'):'Herps.png')});
   assert.equal((await loc('.mast h1 .mark').boundingBox()).width,desktop?44:32);
   const icon='data:image/svg+xml;base64,'+fs.readFileSync(path.join(dist,'assets/snake.svg')).toString('base64');
   assert.equal(await loc('link[rel=icon]').getAttribute('href'),icon);
   assert.equal(await loc('.mast h1 .mark').getAttribute('src'),icon);
   await page.evaluate(url=>{const s=document.createElement('div');s.id='icon-test';s.style='position:fixed;top:0;left:0;z-index:9999;display:flex;gap:6px;background:white;padding:4px;align-items:center';
     for(let px of [16,32,44]){const img=new Image(px,px);img.src=url;s.append(img)}document.body.append(s)},icon);
   await loc('#icon-test').screenshot({path:local('icons.png')});await loc('#icon-test').evaluate(x=>x.remove());
   await loc('#guide-open').press('Enter');assert.equal(await text('#dkey'),'Review guide');await page.keyboard.press('Escape');
   assert.equal(await page.evaluate(()=>document.activeElement.id),'guide-open');
   assert.equal(await loc('#series').inputValue(),'works');assert.equal(await loc('#hist button').count(),22);
   const totals=async key=>{
     const out=await page.evaluate(()=>[...document.querySelectorAll('.metrics strong')].map(x=>Number(x.textContent.replaceAll(',',''))));
     assert.deepEqual(out,expected.ranges[key].metrics,key);
   };
   await totals('2005-2026');
   for(const [label,b] of [['exact','#creditExact'],['all','#creditAll']]){
     await click(b);
     for (const [grade,num] of Object.entries(expected.credit[label]))
       assert.equal(Number(await text('#gradeBar [data-do="credit:'+grade+'"]')),num);
   }
   await click('#gradeBar [data-do="credit:Partial"]');assert((await text('#summary')).endsWith('of '+expected.credit.all.Partial));await click('#creditClear');
   assert.equal(await loc('#classify').inputValue(),'');
   assert.match(await text('#pairsLabel'),new RegExp('^'+expected.ranges['2005-2026'].repeats+' '));
   await click('#pairsLabel');assert.equal(await loc('#repeat [data-specimen]').count(),expected.ranges['2005-2026'].repeats);await click('#pairsLabel');
   await click('#topNav [data-do=next]');assert.match(await text('#summary'),/^21/);await click('#topNav [data-do=prev]');
   await loc('#order').selectOption('old');assert.match(await text('#table tbody tr'),/2005/);
   await loc('#lower').press('ArrowRight');await totals('2006-2026');
   await loc('#upper').press('ArrowLeft');await totals('2006-2025');
   await action('yr:2005-2009');await totals('2005-2009');
   for(let y=2005;y<=2026;y++){
     await loc('#hist button').nth(y-2005).click();await totals(y+'-'+y);
     assert.equal(await loc('#ys').inputValue(),String(y));assert.equal(await loc('#ye').inputValue(),String(y));
   }
   await loc('#series').selectOption('combined');await click('#all');await totals('2005-2026');
   const download=async(mode,period)=>{
     const [dl]=await Promise.all([page.waitForEvent('download',{timeout:40000}),click('#download')]);
     const csv=fs.readFileSync(await dl.path());
     const run=spawnSync('python',['-B','scripts/verify.py',mode,period],{cwd:home,input:csv,windowsHide:true,encoding:'utf8'});
     assert.equal(run.status,0,run.stderr||run.error?.message);console.log(run.stdout.trim());
   };
   await click('#clear');await action('t:0');await download('works','2005-2026');
   if(!base)await compareRanges(page,expected.ranges);
   for(const s of ['#staff','#who','#role','#use','#section']){
      await loc(s).selectOption({index:1});assert(!await loc('#download').isDisabled(),s);await loc(s).selectOption('');
   }
   await action('t:1');await download('evidence','2005-2026');
   await loc('#classify').selectOption('Strong candidate');assert.match(await text('#summary'),/0 distinct confirmed/);
   await click('#clear');await loc('#byStudy').selectOption('R11');assert.match(await text('#summary'),/1 distinct confirmed/);
   await action('t:2');await download('leads','2005-2026');await click('#table [data-do^="q:"]');await loc('#info[open]').waitFor();await click('#close');
   await action('t:3');await download('index','2005-2026');
   await loc('#term').fill('WCAB 38032');await loc('#table [data-specimen="786088924"]').waitFor();await click('#clear');
   await loc('#extra').selectOption('Syntype');assert.match(await text('#summary'),/of 22$/);await click('#clear');
   await loc('#ys').selectOption('2021');await loc('#ye').selectOption('2021');await totals('2021-2021');
   await download('index','2021-2021');await action('t:1');await download('evidence','2021-2021');
   await loc('#term').fill('no-such-identifier');await empty();assert(await loc('#download').isDisabled());
   await click('#clear');await action('t:3');assert.match(await text('#summary'),/of 170,040$/);
   for(const term of ['CM 157606','1143471717','urn:catalog:CM:Herps:157606']){
     await loc('#term').fill(term);await loc('#table [data-specimen="1143471717"]').first().waitFor();
   }
   await click('#clear');await fit();
   await page.setViewportSize({width:360,height:780});await fit();
   await page.evaluate(()=>scrollTo(0,0));await page.screenshot({path:local('narrow.png')});
   await page.setViewportSize({width:desktop?1280:375,height:875});
  }
  for(const [cat,g,layer,status] of examples){
   const query='?record='+cat+'&gbif='+g;
   await go(query);
   const line=loc('#info[open] h2');assert.equal(await line.locator('[data-specimen]').getAttribute('data-specimen'),g);
   assert.equal(await line.locator('[data-atlas]').evaluate(a=>a.href),site+'atlas/?layer=herps-'+layer+'&record='+cat+'&gbif='+g);
   assert.equal(await loc('#details a[href*="gbif.org/occurrence/"]').getAttribute('href'),'https://www.gbif.org/occurrence/'+g);
   assert((await text('#details')).includes(status));await fit();
   if(cat==='157606')await share(query);
   const other=loc('#info .review-links a');
   if(full&&fs.existsSync(path.join(dist,'research/herps/taxonomy/index.html')))assert.equal(await other.count(),1);
   if(await other.count())assert.equal(await other.getAttribute('href'),site+'research/herps/taxonomy/'+query);
  }
  for(const query of ['?record=P1772&gbif=785967623','?record=3312&gbif=785967935&gbif=785967623','?record=3312&record=3283']){
    await go(query);assert.equal(await text('#specimen-picker-title'),'Specimen not found');assert.equal(await loc('#info[open]').count(),0);
  }
  await go('?from=2021&to=2021&study=R11');await share('?study=R11');
  if(base)assert.equal(await loc('link[rel=canonical]').getAttribute('href'),root+route+'?study=R11');
  await click('#details [data-specimen="786165927"]');assert.equal(await loc('#details [data-do^="e:"]').count(),2);
  if(base)assert.equal(await loc('link[rel=canonical]').getAttribute('href'),root+route);
  await click('#details [data-do^="e:E12-"]');const q='?record=49012&gbif=786165927&work=R12';await share(q);
  await page.goBack();await loc('#details [data-do^="e:E11-"]').waitFor();assert.equal(await text('#dkey'),'Specimen review');
  await page.goForward();await loc('#details [data-copy-review*="work=R12"]').waitFor();
  await go(q);await share(q);await click('#close');
  await click('#examples a[href="?study=R03"]');assert.equal(await loc('#details h2').getAttribute('data-study-id'),'R03');
  await page.keyboard.press('Escape');assert.deepEqual(errors,[]);assert.equal(sourceHash,hash(file));
  if(full)fs.writeFileSync(local((base?(base===parent?'parent':'root'):'portable')+'-qa.json'),JSON.stringify({sha256:sourceHash,at:new Date().toISOString()}));
  console.log('Passed Herps literature',base||'file',sourceHash);
 }catch(e){console.error(page.url(),errors.slice(0,3));throw e}finally{await page.close()}
}
async function compareRanges(page,oracle){
 const actual=await page.evaluate(()=>{
   const byRange={};
   for(let a=2005;a<=2026;a++)for(let b=a;b<=2026;b++){
     periods(a,b);
     const counts=[...document.querySelectorAll('.metrics strong')].map(x=>Number(x.textContent.replaceAll(',','')));
     const tabs=[...document.querySelectorAll('#tabs button')].map(x=>Number(x.textContent.match(/[\d,]+$/)[0].replaceAll(',','')));
     byRange[a+'-'+b]={metrics:counts,repeats:document.querySelectorAll('#repeat [data-specimen]').length,index:tabs[3],evidence:tabs[1]};
   }
   periods(2005,2026);
   return byRange;
 });
 for(const key of Object.keys(oracle))assert.deepEqual(actual[key],oracle[key],key);
 console.log('All '+Object.keys(oracle).length+' date ranges matched the SQL register');
}
module.exports={check};
if(require.main===module)(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{for (const base of process.argv.includes('--hosted')?[root,parent]:[null])await check(b,base,true)}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
