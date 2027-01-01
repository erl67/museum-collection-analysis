// Offline and origin-intercepted checks. The independent SQL oracle is optional in shared link tests.
const { chromium }=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),
 fs=require('node:fs'),{pathToFileURL}=require('node:url'),{spawnSync}=require('node:child_process'),
 hash=f=>require('node:crypto').createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const literature = require('../../review-style/literature-test.cjs');
const home=path.resolve(__dirname,'..'),local=f=>path.join(home,'private',f);
const src=path.join(home,'deliverables/Carnegie_Herps_Audit_2005-2026.html');
const dist=path.resolve(home,'../../ericlaslo-website/dist'),route='research/herps/literature/';
const root='https://cmbirds.org/',parent='https://ericlaslo.com/birds/';
const examples=[['3312','785967935','types','Holotype'],['P1772','786176907','syntypes-paratypes','Syntype'],
 ['3283','785967623','syntypes-paratypes','Paratype'],['157606','1143471717','alcohol','No type designation']];
async function check(browser,base,full=false){
 const file=base?path.join(literature.folder(dist,route),'index.html'):src;
 const sourceHash=hash(file),site=base||root,url=base?base+route:pathToFileURL(src).href;
 const page=await browser.newPage({viewport:{width:base===parent?375:1280,height:875},serviceWorkers:'block',acceptDownloads:true});
 const loc=s=>page.locator(s), click=async s=>{await loc(s).first().click();if(base)await literature.settled(page)}, text=s=>loc(s).first().innerText(),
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
   const asset=base&&literature.asset(r,url,dist,route);if(asset)return asset;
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
  assert.equal(await rest.count(),45);assert(!await rest.first().isVisible());
  if(full)await loc('#examples').screenshot({path:local('highlights-'+(base===parent?'mobile':'desktop')+'.png')});
  await more.press('Enter');assert(await rest.last().isVisible());await fit();
  await more.press('Space');assert(!await rest.first().isVisible());
  await loc('#personLabel').press('Enter');
  const initialRoster=await loc('#roster > div > b').allTextContents();
  const initialStaff=await loc('#staff option').evaluateAll(opts=>opts.slice(1).map(o=>o.value));
  assert.deepEqual(initialRoster,initialStaff);
  await loc('#allContributors').press('Enter');
  const roster=await loc('#roster > div > b').allTextContents();
  assert.deepEqual(roster,['Stephen D. Busack','Ellen J. Censky','Michael A. Ewert','Ian Fisher','Amy Henrici','Daniel F. Hughes','Bonnie Isaac','Stevie Kennedy-Gold','Robert C. Leberman','Mariana P. Marques','Kaylin Martin','C. J. McCoy','Chase D. Mendenhall','David J. Morafka','M. Moya','M. Graham Netting','José M. Padial','John E. Rawlins','Neil D. Richmond','Stephen P. Rogers','Jennifer A. Sheridan','Dave Smith','Arthur C. Twomey','Richard C. Vogt','John W. Wenzel','John J. Wiens']);
  const withoutCount=label=>label.replace(/ \([\d,]+\)$/,'');
  const staff=initialStaff;
  assert.deepEqual(staff,roster.filter(name=>!['David J. Morafka','M. Moya'].includes(name)));
  const names=(await loc('#who option').allTextContents()).map(withoutCount);
  assert.deepEqual(names.filter(n=>roster.includes(n)),roster);
  assert.equal(new Set(names).size,names.length);
  for(const name of ['Eliana Faria de Oliveira','Will Selman','Peter V. Lindeman','Jacob A. McCartney','Gustavo Ernesto Quintero-Díaz','Josiah H. Townsend','Carlos M. O’Reilly','Mario R. Espinal','Rony E. Valle'])assert(names.includes(name));
  for(const alias of ['Eliana F. Oliveira','W. Selman','Peter Lindeman','Jacob McCartney','Neil H. Richmond','Gustavo E. Quintero-Díaz','Josiah Townsend','Carlos O’Reilly','Mario Espinal','Rony Valle'])assert(!names.includes(alias));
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
   if(!base)assert.equal(expected.sha256,hash(src));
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
   assert.equal(await loc('#series,.citationBar').count(),0);assert.equal(await text('.data-date'),'(as of 31 Dec 2026)');assert.equal(await loc('#hist button').count(),22);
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
    assert.equal(await text('#summary'),thesisCount+' of '+expected.ranges['2005-2026'].metrics[2]+' reviewed works');
    await click('#clear');
   }
   assert.equal(await text('#ylive'),'2005–2026 · 219 reviewed works · 174 articles with confirmed specimen use');
   assert.match(await text('#pairsLabel'),new RegExp('^'+expected.ranges['2005-2026'].repeats.toLocaleString('en-US')+' '));
   assert.match(await text('#useBreakdown'),/11,642.+5,720.+3,320/);
   await click('#useBreakdown [data-do="plain"]');
   assert.equal(await page.evaluate(()=>filtered.length),5720);
   assert.match(await text('#summary'),/3,320 distinct confirmed records/);
   await loc('#extra').selectOption('Exclude Bionomia');
   assert.equal(await page.evaluate(()=>filtered.length),6199);
   await click('#useBreakdown [data-do="p:R149"]');
   await click('#details [data-do="v:R149"]');
   assert.equal(await loc('#byStudy').inputValue(),'R149');
   assert.equal(await page.evaluate(()=>filtered.length),11642);
   await action('t:0');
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
   await loc('#extra').selectOption('Outside snapshot');
   assert.deepEqual(await page.evaluate(()=>filtered.map(p=>p.id).sort()),['R20','R217','R218','R219']);
   for(const [term,count] of [['CM 158386',3],['CM 158388',1],['6954778423',2],['KU495730',1],['KX686567',2]]){
     await loc('#term').fill(term);if(base)await literature.settled(page);assert.equal(await page.evaluate(()=>filtered.length),count,term);
   }
   await click('#clear');
   if(!base)await compareRanges(page,expected.ranges);
   for(const s of ['#staff','#role','#use','#section','#who']){
      if(s==='#who')await click('#allContributors');
      await loc(s).selectOption({index:1});assert(!await loc('#download').isDisabled(),s);await loc(s).selectOption('');
   }
   await click('#cmnhOnly');
   await action('t:1');await download('evidence','2005-2026');
   await loc('#classify').selectOption('Strong candidate');assert.match(await text('#summary'),/0 distinct confirmed/);
   await click('#clear');await loc('#byStudy').selectOption('R11');assert.match(await text('#summary'),/1 distinct confirmed/);
   await action('t:2');await download('leads','2005-2026');await click('#table [data-do^="q:"]');await loc('#info[open]').waitFor();await click('#close');
   await action('t:3');await download('index','2005-2026');
   await loc('#term').fill('WCAB 38032');await loc('#table [data-specimen="786088924"]').waitFor();await click('#clear');
   await loc('#term').fill('UF Herp 167776');await loc('#table [data-specimen="786025244"]').first().waitFor();await click('#clear');
   for(const [alias,id] of [['FMNH 53810','786083158'],['FMNH 53829','786083162'],['USNM 121185','786207686'],['USNM 121191','786207105'],['REE 150','786492571'],['MVZ 31842','785979109']]){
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
     ['152066','786505518','R203','topotypes'],
     ['P988','786172690','R204','Pennsylvania salamander'],
     ['R2728','786194007','R205','Citation only'],
     ['S6859','786204946','R206','Chico'],
     ['64613','786277036','R207','unilobatus'],
     ['27598','786083145','R210','FMNH 53828'],
     ['27601','786083158','R210','West Virginia salamander'],
     ['57505','786249737','R213','21 animals'],
     ['64613','786277036','R213','two numbers early'],
     ['S7412','786207686','R215','USNM 121185'],
     ['88751','786356431','R194','precision printed'],
     ['59911','786259021','R195','Elaphe guttata emoryi'],
     ['69004','786299640','R196','Dryadophis dorsalis'],
     ['90254','786362326','R197','Honduras'],
     ['45204','786150620','R198','zero individuals'],
     ['R313','786183636','R199','ledger transcription'],
     ['R2924','786190916','R199','Crotalus durissus'],
     ['41785','786136182','R200','intervening'],
     ['158286','1143473096','R200','BISON'],
     ['157706','1143472541','R201','branches'],
     ['51741','786227636','R202','Pacific slope'],
     ['29138','786088901','R99','9.14'],
     ['147859','786492571','R102','324 bases'],
     ['72360','786309041','R103','fifteenth'],
     ['26235','786078905','R117','follicles'],
     ['12990','786018003','R117','whiptail'],
     ['144563','786485976','R120','snake use'],
     ['144562','786485974','R120','correction'],
     ['R3198','786194514','R126','Verona'],
     ['134799','786466930','R123','Repeating'],
     ['88474','786355486','R114','hatchling'],
     ['18760','786045118','R136','offspring'],
     ['27453','786083277','R137','without a dash'],
     ['S9997','786219836','R147','undated skin'],
     ['57006','786228736','R148','lot of ten'],
     ['10968','786006769','R149','row 4040'],
     ['48368','786163836','R149','1922'],
     ['S9417','786215336','R160','Florida amphibians'],
     ['157697','1143471721','R163','prey species'],
     ['31440','786097243','R182','R175'],
     ['37194','785952494','R185','Transposing'],
     ['19887','786050341','R187','Gregory County'],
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
   for(const [id,count,token] of [['R20',63,'MH449879'],['R217',3,'13 June 2014'],['R218',2,'KX686567'],['R219',2,'KU495731']]){
     await go('?study='+id);await share('?study='+id);
     assert.equal(await loc('#details .later-record').count(),count);
     assert.equal(await loc('#details .later-record a[href*="gbif.org/occurrence/"]').count(),count);
     assert.equal(await loc('#details .later-record a[href*="ncbi.nlm.nih.gov/nuccore/"]').count(),id==='R20'?63:2);
     if(id==='R20') assert.equal(await loc('#details [data-do^="e:"]').count(),2);
     else assert.equal(await loc('#details [data-specimen],#details .review-links a').count(),0);
     assert((await text('#details')).includes(token));
     await fit();await click('#close');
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
   for(const [work,size,term] of [['97',299,'Appendix S3'],['98',481,'1,258'],['99',706,'Table S9'],['100',0,'Earlier datasets only'],['103',31,'Burress'],['114',38,'hatchlings'],['118',0,'Ian Fisher'],['120',115,'VertNet'],['126',3,'R3198'],['136',9,'one mother'],['139',17,'VertNet'],['143',11,'Mellon'],['146',1,'holotype'],['148',6,'4,893'],['149',0,'12,799'],['185',2,'R120']]){
     await go('?study=R'+work);assert.equal(await loc('#details [data-do^="e:E'+work+'-"]').count(),size);
     assert((await text('#details')).includes(term));await fit();await click('#close');
   }
   await go('?study=R51');assert.equal(await loc('#details [data-do^="e:E51-"]').count(),511);
   assert((await text('#details')).includes('1,262'));
   await fit();await click('#close');
  }
  for(const [id,person,term] of [['R14','Mariana P. Marques','Collection manager'],['R21','Chase D. Mendenhall','visualization'],['R22','Stevie Kennedy-Gold','Author'],['R25','Jennifer A. Sheridan','Author'],['R74','Stephen P. Rogers','Type photographs'],['R113','John E. Rawlins','Collector'],['R117','Mariana P. Marques','loan arrangements'],['R119','Neil D. Richmond','fieldwork'],['R143','C. J. McCoy','Posthumous'],['R149','Bonnie Isaac','self-attributions'],['R181','Arthur C. Twomey','Historical collector']]){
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
