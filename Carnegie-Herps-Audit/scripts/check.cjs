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
  const highlights=loc('#examples > section > article');
  assert.equal(await highlights.count(),3);
  assert.deepEqual(await highlights.locator('h3').allTextContents(),['How long was the snake?','The fifteenth salamander','Inside an alligator lizard’s skull']);
  const more=loc('#moreExamples > summary'),rest=loc('#moreExamples article');
  assert.equal(await text('#moreExamples > summary'),'Explore '+await rest.count()+' more examples from the collections');
  assert.equal(await rest.count(),30);assert(!await rest.first().isVisible());
  if(full)await loc('#examples').screenshot({path:local('highlights-'+(base===parent?'mobile':'desktop')+'.png')});
  await more.press('Enter');assert(await rest.last().isVisible());await fit();
  await more.press('Space');assert(!await rest.first().isVisible());
  await loc('#personLabel').press('Enter');
  const roster=await loc('#roster > div > b').allTextContents();
  assert.deepEqual(roster,['Stephen D. Busack','Ellen J. Censky','Amy Henrici','Stevie Kennedy-Gold','Mariana P. Marques','Kaylin Martin','C. J. McCoy','Chase D. Mendenhall','David J. Morafka','M. Moya','M. Graham Netting','José M. Padial','Stephen P. Rogers','Jennifer A. Sheridan','John J. Wiens']);
  const staff=(await loc('#staff option').allTextContents()).slice(1);
  assert.deepEqual(staff,roster.filter(name=>!['David J. Morafka','M. Moya'].includes(name)));
  const names=await loc('#who option').allTextContents();
  assert.deepEqual(names.filter(n=>roster.includes(n)),roster);
  assert.equal(new Set(names).size,names.length);
  assert(!names.some(x=>/Rodgers|Warhol/.test(x)));
  assert(!await page.evaluate(()=>document.documentElement.textContent.includes('Valerie Warhol')));
  for(const name of ['Stephen P. Rogers','Mariana P. Marques','Jennifer A. Sheridan']){
    const card=loc('#roster > div').filter({hasText:name});
    assert.equal(await card.count(),1);
    assert.equal(await card.locator('small a').count(),name==='Stephen P. Rogers'?3:2);
    if(name==='Stephen P. Rogers')assert.equal(await card.locator('small a[href*="web.archive.org/web/20081010135726/"]').count(),1);
  }
  await fit();
  if(full&&base!==parent)await loc('#personGuide').screenshot({path:local('roster.png')});
  await loc('#roster > div').filter({hasText:'Chase D. Mendenhall'}).locator('button').click();
  assert.equal(await loc('#who').inputValue(),'Chase D. Mendenhall');
  assert.equal(await loc('#table tbody tr').count(),1);
  assert.equal(await loc('#table a[data-do="p:R21"]').count(),1);
  await click('#clear');await click('#personLabel');
  for(const [name,study] of [['Amy Henrici','R07'],['Chase D. Mendenhall','R21']]){
    await loc('#staff').selectOption(name);
    assert.equal(await loc('#table a[data-do="p:'+study+'"]').count(),1);
  }
  await click('#clear');await page.evaluate(()=>window.scrollTo(0,0));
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
   assert.doesNotMatch(await loc('.citationBar,footer').evaluateAll(els=>els.map(el=>el.outerHTML).join(' ')),/Mariana|Marques|GBIF|10\.15468|in progress|working edition/i);
   await loc('#guide-open').press('Enter');assert.equal(await text('#dkey'),'Review guide');
   for(const doi of ['lxe6h4','dl.rdcpx2'])assert.ok(await loc('#details a[href="https://doi.org/10.15468/'+doi+'"]').isVisible());
   await page.keyboard.press('Escape');
   assert.equal(await page.evaluate(()=>document.activeElement.id),'guide-open');
   assert.equal(await loc('#series,.citationBar').count(),0);assert.equal(await text('.data-date'),'(as of 28 Dec 2026)');assert.equal(await loc('#hist button').count(),22);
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
   await click('#gradeBar [data-do="credit:Partial"]');assert.equal(await page.evaluate(()=>filtered.length),expected.credit.all.Partial);await click('#creditClear');
   assert.equal(await loc('#classify').inputValue(),'');
   const thesisCount=await page.evaluate(()=>A.filter(p=>p.individual&&!p.exact).length);
   if(thesisCount){
    await loc('#extra').selectOption('Other specimen works');
    assert.equal(await text('#summary'),thesisCount+' of 100 reviewed works');
    await click('#clear');
   }
   assert.equal(await text('#ylive'),'2005–2026 · 100 reviewed works · 73 articles with confirmed specimen use');
   assert.match(await text('#pairsLabel'),new RegExp('^'+expected.ranges['2005-2026'].repeats+' '));
   await click('#pairsLabel');assert.equal(await loc('#repeat [data-specimen]').count(),expected.ranges['2005-2026'].repeats);await click('#pairsLabel');
   await click('#topNav [data-do=next]');assert.match(await text('#summary'),/^21/);await click('#topNav [data-do=prev]');
   await loc('#order').selectOption('old');assert.match(await text('#table tbody tr'),/2005/);
   await loc('#lower').press('ArrowRight');await totals('2006-2026');
   await loc('#upper').press('ArrowLeft');await totals('2006-2025');
   await action('yr:2005-2009');await totals('2005-2009');
   for(let y=2005;y<=2026;y++){
     await loc('#hist button').nth(y-2005).click();await totals(y+'-'+y);
     const works=expected.ranges[y+'-'+y].metrics[2];
     assert.equal(await page.evaluate(()=>filtered.length),works);
     assert.equal(await loc('#hist button').nth(y-2005).getAttribute('title'),y+' · '+works+' reviewed work'+(works===1?'':'s'));
     assert.equal(await loc('#ys').inputValue(),String(y));assert.equal(await loc('#ye').inputValue(),String(y));
   }
   await click('#all');await totals('2005-2026');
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
   await loc('#term').fill('UF Herp 167776');await loc('#table [data-specimen="786025244"]').first().waitFor();await click('#clear');
   for(const [alias,id] of [['USNM 121191','786207105'],['REE 150','786492571'],['MVZ 31842','785979109']]){
    await loc('#term').fill(alias);await loc('#table [data-specimen="'+id+'"]').first().waitFor();await click('#clear');
   }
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
  if(full){
   for(const [cat,id,study,proof] of [
     ['14276','786025244','R28','UF Herp 167776'],
     ['5985','785979109','R28','MVZ 31842'],
     ['72360','786309041','R18','H29'],
     ['127720','786533880','R18','1277720'],
     ['59651','786258920','R23','S. clarkii boulengeri'],
     ['52753','786229084','R95','3 of the 5'],
     ['13118','786018145','R95','Archive listing only'],
     ['72360','786309041','R95','G5'],
     ['127684','786534446','R95','F198'],
     ['127720','786533880','R95','M198'],
     ['37480','786117575','R02','Makowsky'],
     ['37480','786117575','R96','all 25 animals'],
     ['4181','785968221','R02','UMMZ 66688'],
     ['4181','785968221','R51','Q, R and S'],
     ['4181','785968221','R98','single catalogue lot'],
     ['34314','786108423','R97','59.060 mm'],
     ['135531','786467978','R51','Pfingsten'],
     ['135532','786467980','R02','135578'],
     ['135757','786468706','R02','two runs of 33'],
     ['135787','786468831','R99','6.58'],
     ['38809','786122703','R99','7.840 mm'],
     ['135325','786468236','R02','Ohio State'],
     ['143110','786480662','R51','P. jordani metcalfi'],
     ['25129','786075052','R51','tenth animal'],
     ['135732','786468540','R02','topotype'],
     ['24129','786069042','R51','1999 split'],
     ['23496','786067737','R51','24396'],
     ['14136','786021644','R28','original Plethodon richmondi'],
     ['38978','786123193','R02','28978'],
     ['53198','786231592','R38','63198-53199'],
     ['114331','786433647','R51','11431'],
     ['45224','786150087','R51','Field Museum'],
     ['68241','786293825','R51','Appendix 3'],
     ['53884','786235080','R01','53884a–d'],
     ['20131','786052116','R01','20131b'],
     ['53178','786232446','R94','brevis'],
     ['54270','786237106','R94','female'],
     ['S7268','786207105','R87','USNM 121191'],
     ['R117','786178535','R82','152'],
     ['92607','786369012','R88','Rogers'],
     ['R32','786178183','R74','Fig. 33'],
     ['147859','786492571','R91','AY046461'],
     ['14101','786021473','R28','Citation only'],
     ['S6565','786204449','R37','Netting'],
     ['R3093','786191137','R67','newt'],
     ['71989','786306993','R58','R34'],
     ['62162','786268730','R36','Photograph']
   ]){
     const address='?record='+cat+'&gbif='+id+'&work='+study;
     await go(address);
     assert.equal(await loc('#info[open] h2 [data-specimen]').getAttribute('data-specimen'),id);
     assert((await text('#details')).includes(proof),cat);
     if(cat==='14276')assert(await loc('#details a[href="https://www.gbif.org/occurrence/1324149060"]').isVisible());
     await fit();await share(address);await click('#close');
   }
   await go('?study=R34');assert.equal(await loc('#details [data-do^="e:E34-"]').count(),341);
   await fit();await click('#close');
   await go('?study=R94');assert.equal(await loc('#details [data-do^="e:E94-"]').count(),260);
   await fit();await click('#close');
   for(const work of ['18','95']){
     await go('?study=R'+work);
     assert.equal(await loc('#details [data-do^="e:E'+work+'-"]').count(),176);
     await fit();await click('#close');
   }
   for(const [work,size,term] of [['97',299,'Appendix S3'],['98',481,'1,258'],['99',704,'Table S9'],['100',0,'Earlier datasets only']]){
     await go('?study=R'+work);assert.equal(await loc('#details [data-do^="e:E'+work+'-"]').count(),size);
     assert((await text('#details')).includes(term));await fit();await click('#close');
   }
   await go('?study=R51');assert.equal(await loc('#details [data-do^="e:E51-"]').count(),511);
   assert((await text('#details')).includes('1,262'));
   await fit();await click('#close');
  }
  for(const [id,person,term] of [['R14','Mariana P. Marques','Collection manager'],['R21','Chase D. Mendenhall','visualization'],['R22','Stevie Kennedy-Gold','Author'],['R25','Jennifer A. Sheridan','Author'],['R74','Stephen P. Rogers','Type photographs']]){
    await go('?study='+id);
    const rows=loc('#details .study-person');
    const shown=await rows.locator('b').allTextContents();
    assert.equal(shown.length,new Set(shown).size);
    const credit=rows.filter({hasText:person});assert.equal(await credit.count(),1);
    assert((await credit.innerText()).includes(term));
    if(id==='R74')assert((await credit.innerText()).includes('Morphometric analysis'));
    await fit();await click('#close');
  }
  await more.press('Enter');
  await click('#moreExamples a[href="?study=R03"]');assert.equal(await loc('#details h2').getAttribute('data-study-id'),'R03');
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
