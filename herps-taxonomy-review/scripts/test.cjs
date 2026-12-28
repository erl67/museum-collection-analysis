const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict'),{pathToFileURL}=require('url');
const route='research/herps/taxonomy/', dist=path.resolve('../../ericlaslo-website/dist'), output='private/';
const examples=[['3312','785967935','types','Holotype'],['P1772','786176907','syntypes-paratypes','Syntype'],['3283','785967623','syntypes-paratypes','Paratype'],['157606','1143471717','alcohol','No type flag']];
if(require.main===module)(async()=>{
 const b=await chromium.launch({headless:true,channel:'msedge',args:['--host-resolver-rules=MAP * ~NOTFOUND']});
 try{
 const hosts=process.argv[2]==='hosted'?['https://cmbirds.org/','https://ericlaslo.com/birds/']:[null];
 for(const base of hosts){
 const url=base?base+route:pathToFileURL(path.resolve('review/index.html')).href;
 const errors=[],p=await b.newPage({viewport:{width:1400,height:920},serviceWorkers:'block',offline:!base});
 p.on('pageerror',e=>{console.error(e);errors.push(e.message)});
 p.on('console',m=>{if(m.type()==='error')console.error(m.text().slice(0,300))});
 p.setDefaultTimeout(15000);
 await p.route(/^https?:/,r=>{
  const u=new URL(r.request().url()),full=u.origin+u.pathname;
  if(base&&full===url)return r.fulfill({path:path.join(dist,route,'index.html')});
  if(base&&full===base+'assets/analytics.js')return r.fulfill({contentType:'application/javascript',body:''});
  errors.push(full);return r.abort()
 });
 const count=async n=>p.waitForFunction(n=>document.querySelector('#count').textContent.startsWith(n+' record'),n);
 const totals=()=>p.locator('#count').innerText();
 await p.goto(url);await count('170,040');
 console.log(base||'file',await totals());
 assert.deepEqual(await p.locator('.mark').evaluate(i=>[i.width,i.height,i.src===document.querySelector('link[rel="icon"]').href]),[44,44,true]);
 await p.screenshot({path:output+'desktop.png'});
 if(!base){
  const sample=await b.newPage({viewport:{width:145,height:62},offline:true});
  await sample.setContent('<div style="display:flex;align-items:center;gap:12px">'+[16,32,44].map(size=>'<img src="'+fs.readFileSync(path.join(dist,'assets/turtle.svg')).toString('base64').replace(/^/,'data:image/svg+xml;base64,')+'" width="'+size+'" height="'+size+'">').join('')+'</div>');
  await sample.screenshot({path:output+'icons.png'});await sample.close()
 }
 await p.setViewportSize({width:365,height:850});await p.screenshot({path:output+'mobile.png'});
 const width=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile overflow');
 await width();
 if(process.argv[2]==='look')continue;
 await p.locator('#guide-open').focus();await p.keyboard.press('Enter');await p.waitForSelector('#guide[open]');await p.keyboard.press('Escape');
 await p.locator('[data-view="types"]').click();await count('1,996');
 for(const [label,n] of [['Syntype','22'],['Paratype','1,822'],['Holotype','152']]){
  await p.selectOption('#type',label);await count(n);
 }
 await p.click('#clear');await count('170,040');
 await p.click('#unknown');await count('9,726');await p.click('#allTime');await count('170,040');
 await p.focus('#lower');await p.keyboard.press('ArrowRight');await p.waitForFunction(()=>document.getElementById('from').value==='1');
 await p.waitForFunction(()=>!document.getElementById('count').innerText.includes('170,040'));
 await p.click('#clear');await count('170,040');
 await p.click('#more');await p.selectOption('#genus','Graptemys');await count('11,223');
 await p.selectOption('#changeLevel','Species');await count('23');
 await p.selectOption('#changeLevel','Subspecies');await count('6,315');
 await p.click('#group');await p.fill('#groupSearch','sabinensis');await p.locator('#choices button').nth(1).click();await count('23');
 await p.uncheck('#consolidate');assert.equal(await p.locator('.record').count(),23);
 await p.click('#clear');await count('170,040');
 const report=JSON.parse(fs.readFileSync('validation.json')),fmt=n=>n.toLocaleString('en-US');
 for(const [view,n] of [['conflicts',report.conflict_filter],['proposed',report.effective_status['Proposed change']],['unresolved',report.effective_status.Unresolved],['unreviewed',report.effective_status.Unreviewed]]){
  await p.click('[data-view="'+view+'"]');await count(fmt(n))
 }
 await p.click('#clear');
 await p.click('[data-quick="checked"]');await count(fmt(Object.values(report.individual_checks).reduce((a,b)=>a+b,0)));
 await p.click('#clear');
 if(report.exact_companion_links){
  await p.click('[data-quick="literature"]');await count(fmt(report.exact_companion_links));
  await p.click('#clear');
 }
 await p.click('[data-sort="name"]');assert.match(await p.innerText('[data-sort="name"]'),/↑/);
 await p.click('[data-sort="name"]');assert.match(await p.innerText('[data-sort="name"]'),/↓/);
 await p.click('#clear');
 await p.click('#navTop [data-page="1"]');assert.equal(await p.inputValue('#navTop select'),'1');
 await p.click('#clear');
 await p.fill('#search','SCF 529');await count('1');
 await p.locator('.record summary').first().focus();await p.keyboard.press('Enter');await p.locator('.record[open] .globe').waitFor();
 assert.match(await p.locator('.record[open]').innerText(),/Callimedusa atelopoides/);
 await width();
 await p.waitForFunction(()=>location.href.includes('157606'));
 await p.reload();await p.locator('.record[open] .globe').waitFor();
 await p.screenshot({path:output+'detail.png'});
 await p.setViewportSize({width:1300,height:920});
 await p.click('#clear');await count('170,040');
 await p.fill('#search','"Graptemys ouachitensis ouachitensis"');await count('6,266');
 await p.locator('.record summary').first().click();
 const pick=p.locator('.member').first();await pick.waitFor();
 await pick.selectOption({index:1});const chosen=await pick.locator('option:checked').textContent();
 await p.waitForFunction(c=>location.href.includes(c),chosen.slice(3));
 await p.goBack();await p.waitForFunction(c=>!location.href.includes(c),chosen.slice(3));await p.goForward();await p.waitForFunction(c=>location.href.includes(c),chosen.slice(3));
 for(const [cat,id,layer,status] of examples){
  await p.goto(url+'?record='+cat+'&gbif='+id);await p.locator('.record[open] .globe').waitFor();
  const link=p.locator('.record[open] .globe');
  assert.equal(await link.getAttribute('href'),(base||'https://cmbirds.org/')+'atlas/?layer=herps-'+layer+'&record='+cat+'&gbif='+id);
  assert.ok((await p.locator('.record[open]').innerText()).toLowerCase().includes(status.toLowerCase()));
 }
 if(report.exact_companion_links){
  await p.goto(url+'?record=135531&gbif=786467978');await p.locator('.record[open] .review-links a').waitFor();
  assert.match(await p.innerText('.record[open]'),/2010 reidentification/);
  assert.equal(await p.locator('.record[open] .review-links a').getAttribute('href'),(base||'https://cmbirds.org/')+'research/herps/literature/?record=135531&gbif=786467978');
 }
 await p.goto(url+'?record=9511');await p.locator('.record[open] .globe').waitFor();
 assert.match(await p.innerText('.record[open]'),/This record only/);
 assert.match(await p.innerText('.record[open]'),/Pseudobranchus axanthus/);
 await p.goto(url+'?record=3312&gbif=786176907');await p.waitForSelector('.specimen-picker[open]');assert.equal(await p.locator('.record[open]').count(),0);
 await p.keyboard.press('Escape');
 if(!base){
  const f=await b.newPage({offline:true});
  await f.route('**/*',r=>r.fulfill({contentType:'text/html',body:'<body></body>'}));
  await f.goto('https://qa.invalid/');
  await f.setContent('<footer id="about"><a class="projects-home" href="https://cmbirds.org/"></a></footer>');
  const fn=await p.evaluate(()=>specimenLinks.toString());
  await f.addScriptTag({content:"const reviewTarget={matches:['92/P001 A'],path:'research/herps/literature/',label:'Literature review'};"+fn});
  await f.evaluate(()=>{
   const keys=['91','92','93'];location.hash='specimen=P001+A';
   window.chosenKey='';
   window.testlinks=specimenLinks({keys,number:k=>k==='93'?'P1 A':'P001 A',identity:k=>k,show:k=>window.chosenKey=k,describe:k=>k,reset:()=>{}});
   testlinks.read()
  });
  const dup=f.locator('.specimen-picker[open] a');assert.equal(await dup.count(),2);
  await dup.nth(1).click();assert.equal(await f.evaluate(()=>chosenKey),'92');
  assert.match(await f.evaluate(()=>testlinks.related('92')), /herps\/literature\/\?record=P001\+A&amp;gbif=92/);
  assert.equal(await f.evaluate(()=>testlinks.related('91')),'');await f.close()
 }
 assert.deepEqual(errors,[]);console.log('Browser checks passed',url);await p.close();
 }
 if(['offline','hosted'].includes(process.argv[2])){
  const hash=f=>require('crypto').createHash('sha256').update(fs.readFileSync(f)).digest('hex');
  const sha256=hash('review/index.html'),tested=hosts[0]?hash(path.join(dist,route,'index.html')):sha256;
  const version=JSON.parse(fs.readFileSync('validation.json')).version;
  fs.writeFileSync('private/'+version+'/'+process.argv[2]+'.json',JSON.stringify({sha256,tested,hosts}));
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

/** Called by review-style/check-links.cjs using that suite's browser. */
exports.check=async (browser,base)=>{
 const src=path.resolve(__dirname,'../review/index.html'),web=path.resolve(__dirname,'../../../ericlaslo-website/dist');
 const url=base?base+route:pathToFileURL(src).href;
 const page=await browser.newPage({viewport:{width:base?.includes('/birds/')?375:1280,height:850},serviceWorkers:'block'});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 try{
  await page.route(/^https?:/,r=>{
   const u=new URL(r.request().url()),full=u.origin+u.pathname;
   if(base&&full===url)return r.fulfill({path:path.join(web,route,'index.html')});
   if(base&&full===base+'assets/analytics.js')return r.fulfill({contentType:'application/javascript',body:''});
   errors.push(full);return r.abort()
  });
  for(const [cat,id,layer] of examples){
   const query='?record='+cat+'&gbif='+id;
   await page.goto(url+query);const item=page.locator('.record[open]');await item.waitFor();
   assert.equal(await item.locator('.globe').getAttribute('href'),(base||'https://cmbirds.org/')+'atlas/?layer=herps-'+layer+'&record='+cat+'&gbif='+id);
   const links=item.locator('.review-links a');
   if(await page.evaluate(k=>reviewTarget.matches.includes(k),id+'/'+cat)){
    assert.equal(await links.getAttribute('href'),(base||'https://cmbirds.org/')+'research/herps/literature/'+query)
   }else assert.equal(await links.count(),0);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  await page.goto(url+'?record=3312&gbif=786176907');await page.waitForSelector('.specimen-picker[open]');
  assert.equal(await page.locator('.record[open]').count(),0);
  assert.deepEqual(errors,[]);console.log('Passed herps_taxonomy',base||'file')
 }finally{await page.close()}
};
