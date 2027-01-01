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
 await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>window.copied=text}}));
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
 await p.locator('#guide-open').focus();await p.keyboard.press('Enter');await p.waitForSelector('#guide[open]');assert.match(await p.innerText('#guide'),/31 December 2026/);await p.keyboard.press('Escape');
 await p.locator('[data-view="types"]').click();await count('1,996');
 for(const [label,n] of [['Syntype','22'],['Paratype','1,822'],['Holotype','152']]){
  await p.selectOption('#type',label);await count(n);
 }
 await p.click('#clear');await count('170,040');
 await p.click('#unknown');await count('9,726');await p.click('#allTime');await count('170,040');
 await p.focus('#lower');await p.keyboard.press('ArrowRight');await p.waitForFunction(()=>document.getElementById('from').value==='1');
 await p.waitForFunction(()=>!document.getElementById('count').innerText.includes('170,040'));
 await p.click('#clear');await count('170,040');
 const end=Number(await p.inputValue('#upper'));
 await p.focus('#upper');await p.keyboard.press('ArrowLeft');
 await p.waitForFunction(n=>Number(document.getElementById('upper').value)===n,end-1);
 await p.click('#clear');await count('170,040');
 await p.click('#more');await p.selectOption('#order','Testudines');await count('28,896');
 await p.selectOption('#family','Chelidae');await count('118');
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
 await p.selectOption('#changeLevel','Class');await count(fmt(report.all_by_rank.Class));
 await p.selectOption('#changeLevel','Order');await count(fmt(report.all_by_rank.Order));
 await p.selectOption('#changeLevel','Genus');await count(fmt(report.all_by_rank.Genus));
 await p.selectOption('#changeLevel','Family');await count(fmt(report.all_by_rank.Family));
 await p.selectOption('#changeLevel','Multiple ranks');await count(fmt(report.multiple_ranks+report.partial_multiple));
 await p.click('#clear');await count('170,040');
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
 const share=p.locator('.record[open] .rowfoot').first();
 const shareBase=(base||'https://cmbirds.org/')+route;
 assert.equal(await share.locator('a').first().innerText(),'Link to group');
 const hash=await share.locator('a').first().getAttribute('href');
 assert.match(hash,/^#comparison=/);
 await share.locator('.copy-url').click();
 assert.equal(await p.evaluate(()=>window.copied),shareBase+hash);
 assert.equal(await p.innerText('.share-note'),'Group link copied');
 const nMembers=await pick.locator('option').count();
 await p.goto(url+hash);await p.reload();await pick.waitFor();
 assert.equal(await pick.locator('option').count(),nMembers);
 await pick.selectOption({index:2});const chosen=await pick.locator('option:checked').textContent();
 await p.waitForFunction(c=>location.href.includes(c),chosen.slice(3));
 const grouped=p.locator('.record[open]').first();
 assert.equal(await grouped.locator('.rowfoot a').first().getAttribute('href'),new URL(p.url()).search);
 assert.equal(new URL(await grouped.locator('.globe').getAttribute('href')).searchParams.get('record'),chosen.slice(3));
 assert.ok((await grouped.locator('.cat').textContent()).startsWith(chosen));
 await share.locator('.copy-url').click();
 assert.equal(await p.evaluate(()=>window.copied),shareBase+'?record='+chosen.slice(3));
 assert.equal(await p.innerText('.share-note'),'Record link copied');
 await p.goBack();await p.locator('.group-footer').waitFor();await p.goForward();await p.waitForFunction(c=>location.href.includes(c),chosen.slice(3));
 // Bookmarked links still resolve but the address and all generated links use the catalogue.
 await p.goto(url+'?record=1727&gbif=785960482');
 const pickerel=p.locator('.record[open]');await pickerel.locator('.globe').waitFor();
 assert.equal(new URL(p.url()).search,'?record=1727');
 assert.equal(await pickerel.locator('.rowfoot a').first().getAttribute('href'),'?record=1727');
 assert.equal(await pickerel.locator('.occurrence').getAttribute('href'),'https://www.gbif.org/occurrence/785960482');
 assert.equal(await pickerel.locator('.work').count(),2);
 assert.deepEqual(await pickerel.locator('.refno').allTextContents(),['[1]','[2]']);
 assert.equal(await pickerel.locator('a[href*="cm_herps"],a[href*="gbif="]').count(),0);
 assert.equal(await p.locator('a[href*="cm_herps"]').count(),1);
 await p.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:null});window.prompt=(label,url)=>window.fallback=url});
 await pickerel.locator('.copy-url').click();
 assert.equal(await p.evaluate(()=>window.fallback),shareBase+'?record=1727');
 await p.reload();await pickerel.locator('.globe').waitFor();
 assert.match(await pickerel.innerText(),/Lithobates palustris/);
 for(const [cat,id,layer,status] of examples){
  await p.goto(url+'?record='+cat+'&gbif='+id);await p.locator('.record[open] .globe').waitFor();
  const link=p.locator('.record[open] .globe');
  assert.equal(await link.getAttribute('href'),(base||'https://cmbirds.org/')+'atlas/herps?layer=herps-'+layer+'&record='+cat);
  const specimen=p.locator('.record[open]'),foot=specimen.locator('.rowfoot');
  assert.equal((await foot.innerText()).replace(/\s+/g,' ').trim(),'Link to record · Copy link');
  assert.equal(await foot.locator('a').first().getAttribute('href'),'?record='+cat);
  assert.equal(new URL(p.url()).search,'?record='+cat);
  assert.equal(await foot.locator('a.globe svg').getAttribute('viewBox'),'0 0 48 48');
  assert.equal(await foot.locator('a.globe rect').getAttribute('fill'),'#21473f');
  assert.equal(await specimen.locator('.museum .occurrence').getAttribute('href'),'https://www.gbif.org/occurrence/'+id);
  assert.ok((await specimen.innerText()).toLowerCase().includes(status.toLowerCase()));
 }
 if(report.exact_companion_links){
  await p.goto(url+'?record=126882');await p.locator('.record[open] .review-links a').waitFor();
  assert.equal(await p.locator('.record[open] .review-links a').getAttribute('href'),(base||'https://cmbirds.org/')+'research/herps/literature/?record=126882');
  await p.goto(url+'?record=135531&gbif=786467978');await p.locator('.record[open] .review-links a').waitFor();
  assert.match(await p.innerText('.record[open]'),/2010 reidentification/);
  assert.equal(await p.locator('.record[open] .review-links a').getAttribute('href'),(base||'https://cmbirds.org/')+'research/herps/literature/?record=135531');
 }
 for(const [number,words] of [['52754',/lineola/],['65381',/roatanae/],['65387',/Trujillo/],['41258',/Cerro Pelón/],['55650',/nigropunctata/],['49530',/Guyana/],['S7920',/Marisora/],['S7986',/39735/],['S7987',/39736/],['S7985',/2427/],['P2404',/20124/],['P1705',/20123/],['R1546',/11738/],['38221',/Banta/],['54549',/36820/],['6714',/21163/],['6703',/21238/],['6854',/21235/],['6755',/21170/],['6646',/6846/],['11030',/Weiss/],['69883',/32236/],['6908',/21188/],['6825',/21222/],['48133',/144744/],['144744',/48133/],['27595',/53831/],['27602',/53829/],['27616',/53832/],['27610',/Barbareta/],['R104',/1515/],['S7977',/337 mm/],['S7981',/147 ventrals/],['S4156',/30541/],['105995',/179343/],['105997',/547-26/],['45933',/4954/],['54554',/37000/],['56751',/195358/],['R48',/568 mm/],['R361',/581 mm/],['R2573',/883/],['R339',/109081/],['R2919',/Buenavista/],['52405',/Powakka/],['32774',/7286/],['17812',/2080/],['6556',/coachwhip/],['32442',/2176/],['42493',/9503/],['56749',/195337/],['54557',/37296/],['36117',/97746/],['P1038',/S9992/],['69133',/philippinensis/],['R2573',/Griffin/],['5507',/emeljanovi/],['45135',/sierrae/],['112289',/disarticulated/],['44474',/54166/],['44530',/SDSNJ/],['44554',/54776/],['6264',/Necturus/],['R2036',/732/],['20395',/90349/],['20406',/Hanlon/],['139392',/26688/],['67930',/255202/],['S6909',/S6908/],['16786',/ramspotti/],['25571',/Sandyrana/],['107284',/1832/],['P875',/R-11142/],['P829',/paternus/],['P830',/head removal/],['P827',/R-11144/],['90370',/23965/],['45933',/3835/],['7177',/FMNH 19929/],['S9365',/DEH 10/],['14940',/Leptopelis rufus/],['P2404',/73376/],['53584',/siamensis/],['36155',/Ameerega boehmei/],['P472',/R-10956/],['S6810',/FMNH 19468/],['S7199',/lineatus/],['157337',/SCF 094/],['P697',/cychlura/],['105696',/Anolis ustus/],['9510',/FMNH 25007/],['92651',/2014 figure 1/],['S7865',/24 November 1929/],['145770',/25 February 1980/],['S7449',/praesignis/],['S7370',/Orosaura nebulosylvestris/],['7822',/missing S/],['S7454',/EGH 412/],['S4291',/FMNH 25014/],['62344',/Aneides vagrans/],['S7272',/1929-07-12/],['9511',/WC 58/],['11607',/Unflagged holotype/],['11609',/A-24521/],['11608',/A-24522/],['12295',/A-24527/],['12296',/A-24526/],['39664',/Mecistops leptorhynchus/],['39665',/Central African/],['7860',/Transfer conflict/],['7351',/albolabris/],['90089',/Ichthyophis/],['146402',/Lampropeltis rhombomaculata/],['P1091',/CM 37312/],['P2039',/old tag 2039/],['P2040',/found mixed/],['R3132',/1978 MCZ/],['P2404',/R-20124/],['R466',/Squamata/],['3803',/wax model/],['S9996',/leg, tail and neck/],['47463',/Mauremys/],['157434',/subglossa/],['114346',/Incilius nebulifer/],['27580',/Kinosternon cruentatum/],['111727',/Pantherophis/],['54540',/Pelophylax saharicus/],['29084',/seven paratypes/],['43723',/ANSP 9178/],['32806',/intergrades/],['S8116',/CNHM 2535/],['6823',/A-26993/],['32138',/UCM 35886/],['S5633',/R-35551/],['90629',/Wynn/],['52460',/18262/],['39890',/blank class/],['71806',/Jar O accounts for CM 71806–71816/],['71823',/illegible/],['70495',/recording temperature/],['70496',/recording note belongs to CM 70495/],['157393',/conjoined triplet embryos/],['30267',/16 animals/],['39955',/Marshall University/],['145220',/two partly articulated/],['149166',/4\.26 cm/],['143869',/CMFS 68391/],['32664',/Mitchell/],['26238',/58\.62 mm/],['748',/Species only/],['144071',/Fisher/],['83892',/Reported hybrid/],['145300',/Mixed preparation/],['14276',/UF 167776/],['S5829',/UMMZ 76697/],['S4380',/R-18600/],['83051',/12–13 July/],['76257',/FML 00683/],['112377',/paratopotypes/],['41160',/Outside type series/],['20451',/Eleutherodactylus rogersi/],['R101',/407 mm/],['R93',/11860/],['3308',/detached/],['3300',/A3300\/F319/],['P2220',/22561/],['18116',/109226/],['20387',/90348/],['40319',/154773/],['R313',/17699/],['10937',/Brandon/],['S4778',/11819/],['R92',/11825/],['91033',/LJV 1526/],['91037',/LJV 1530/],['P2256',/metal tag 37/],['60584',/12236/],['19325',/possible hybrid/],['6825',/21222/],['33516',/93034/],['40328',/5801/],['P1770',/1952/],['R2722',/52144/],['67931',/67879/],['37900',/aurifer/],['40220',/5861/],['R2145',/Balabac/i],['6613',/pusilla/],['17385',/454 mm/],['S5651',/18484/],['14183',/23055/],['5296',/32680/],['119046',/PSF 3125/],['107285',/LLH 382/],['3301',/84518/],['84517',/A3300\/F319/],['84577',/22507/],['5884',/13\.5 cm/],['15808',/metcalfi/],['S8113',/1294/],['147717',/REE 201/],['53948',/paratopotypes/],['3297',/22515/],['45851',/45821/],['37811',/ten untagged/],['52265',/18 July 1968/],['54140',/52300/],['45933',/35751/],['38800',/57325/],['R2291',/printed range/],['S7371',/121206/],['8679',/59\.5 mm/],['39612',/Antillotyphlops naugus/],['39445',/24 July 1962/],['37806',/7140/],['40592',/direction/],['56790',/ASFS V25884/],['83302',/RT 7685/],['S5724',/51\.5 mm/],['S5932',/46\.6 mm/],['P1947',/juvenile/],['P2504',/R559/],['39991',/UIMNH 20672/],['S5655',/62 mm/],['6754',/72\.1 mm/],['S5646',/38384/],['41595',/17 June 1968/],['36085',/12 paratypes/],['37433',/20 mm adult female/],['50406',/CJG 2317/],['38696',/A-36155/],['52882',/MCZ 43360/],['115565',/63263/],['53198',/63198/],['S8801',/limb skeleton/],['29291',/JCN 1022/],['26263',/Plethodon dixi/],['135235',/45\.5 mm/],['R216',/180 mm/],['14101',/Unflagged paratype/],['5294',/plate XXX/i],['34854',/18597/],['3279',/A-10483/],['36118',/LACM 92096/],['112087',/CJG 2280/],['140202',/137.8 mm/],['140246',/JFB 15235/],['40637',/1961/],['52285',/Panolopus saonae/],['P1975',/This record only/],['P1987',/loose/i],['65203',/DEH 6644/],['R198',/508 mm/],['R2321',/R152/],['53884',/a–d/],['3496',/Platymantis laticeps/],['130371',/35\.6 mm/]]){
  // Exercise both shared addresses and the keyboard search with prefixed and plain catalogue numbers.
  if(['8679','39612','S5724','P2504','R198','3496'].includes(number)){
   await p.goto(url+'?record='+number);
  }else{
   await p.fill('#search','CM '+number);
   await p.press('#search','Enter');
   const row=p.locator('.record summary');
   await row.waitFor();
   assert.equal((await row.locator('.cat').evaluate(e=>e.firstChild.textContent)).trim(),'CM '+number);
   await row.focus();await p.keyboard.press('Enter');
  }
  await p.locator('.record[open] .globe').waitFor();
  const detail=await p.innerText('.record[open]');
  assert.equal(await p.locator('.record[open] a[href*="gbif="],.record[open] a[href*="cm_herps"]').count(),0);
  assert.match(detail,words);
  if(number==='9510'){
    assert.match(detail,/Unflagged paratype/);
    assert.match(detail,/Pseudobranchus axanthus/);
  }
  if(number==='145770'){
    assert.match(detail,/Reptilia/);
    assert.match(detail,/Squamata/);
  }
  if(number==='11607'){
    assert.match(detail,/Caecilia caribea/);
    assert.match(detail,/A-24520/);
    assert.match(detail,/Neither CM export flags the type/);
  }
  if(['111727','R466','47463','145770'].includes(number)){
    const d=p.locator('.record[open]');
    assert.match(await d.locator('.change-note').innerText(),/Proposed ranks only/);
    const rank=d.locator('summary').filter({hasText:'Rank assessment'});
    await rank.press('Enter');assert.match(await d.innerText(),/Subspecies/);
    if(number==='111727'){
      assert.equal(await d.locator('.change-note dl dt').count(),1);
      await p.setViewportSize({width:365,height:850});await width();
      await d.locator('.report').scrollIntoViewIfNeeded();
      await p.screenshot({path:output+report.version+'/ranks-'+(base?new URL(base).host:'offline')+'.png'});
      await p.setViewportSize({width:1300,height:920});
    }
  }
  if(number==='3803')assert.equal(await p.locator('.record[open] .change-note').count(),0);
  if(number==='P2220'){
    assert.match(detail,/Hold the group proposal/);
    assert.equal(await p.locator('.record[open] .change-note').count(),0);
    assert.match(await p.innerText('.record[open] .report .chip'),/Needs review/);
  }
  if(number==='R198'){
    const d=p.locator('.record[open]');
    assert.equal(await d.locator('.history[open]').count(),0);
    assert.equal(await d.locator('details.history > summary').innerText(),'Research history and scope');
    await d.locator('.history > summary').press('Enter');
    assert.equal(await d.locator('.history[open]').count(),1);
    assert.equal(await d.locator('.work').count(),await d.locator('.refno').count());
    const urls=await d.locator('.ref-links a').evaluateAll(a=>a.map(x=>x.href));
    assert.equal(new Set(urls).size,urls.length);
    const cite=d.locator('.cite').first();
    await cite.focus();await p.locator('#ref-preview').waitFor();
    await cite.press('Enter');await d.locator('.work.picked').waitFor();
    await d.locator('.picked .ref-back').press('Enter');
    assert.ok(await cite.evaluate(e=>e===document.activeElement));
    assert.equal(await d.locator('.work.picked').count(),0);
    assert.equal(await d.locator('.work').filter({hasText:/A catalog of the Ophidia/}).count(),1);
    assert.equal(await d.locator('.ref-links a[href*="34484"]').count(),1);
    assert.match(await d.innerText(),/Paratype evidence/);
  }
  if(number==='R198') assert.ok((await p.locator('.record[open] .globe').getAttribute('href')).includes('herps-types&record=R198'));
  if(number==='20451') assert.match(detail,/Unflagged paratype/);
  if(number==='3496'||number==='20451') assert.match(detail,/This record only/);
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
  assert.match(await f.evaluate(()=>testlinks.related('92')), /herps\/literature\/\?record=P001\+A"/);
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
   const query='?record='+cat;
   await page.goto(url+query);const item=page.locator('.record[open]');await item.waitFor();
   assert.equal(await item.locator('.globe').getAttribute('href'),(base||'https://cmbirds.org/')+'atlas/herps?layer=herps-'+layer+'&record='+cat);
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
