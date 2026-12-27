// Offline release test. Run from the directory containing validation.json.
import {chromium} from 'playwright';
import {readFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import assert from 'node:assert/strict';
const stats=JSON.parse(await readFile('validation.json','utf8'));
const mapped=stats.skinRevisit['Name mapping'],local=stats.skinRevisit.Series+stats.skinRevisit.Population;
const latest=stats.skinRevisit.Hold-stats.skinDeep.Hold;
const deepCounts={skins79:79,skinlatest:latest,deepnames:stats.skinDeep['Name mapping'],deeprecords:latest-stats.skinDeep['Name mapping'],
  deeporigin:stats.skinNeeds.Provenance,deeplimits:stats.skinNeeds['Population limits'],deepcheck:stats.skinNeeds['Specimen comparison']};
const url=new URL('../review/index.html',import.meta.url).href;
const browser=await chromium.launch({headless:true,...(existsSync(chromium.executablePath())?{}:{channel:'msedge'})});
const p=await browser.newPage({viewport:{width:1340,height:950},acceptDownloads:true});
p.setDefaultTimeout(8000);
const errors=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,240))});
await p.route(/^https?:/,r=>{errors.push('External request '+r.request().url());return r.abort()});
const el=s=>p.locator(s);
const click=s=>el(s).click();
async function count(n,reason){
  const value=await el('#count b').innerText();
  assert.equal(value,n.toLocaleString('en-US'),reason);
}
async function choose(id,v,n){
  await el('#'+id).selectOption(v);
  if(n!=null)await count(n,id+' '+v);
}
async function search(q,n){
  await el('#search').fill(q);await el('#search').press('Enter');
  if(n!=null)await count(n,q);
}
async function optionCount(id,value,expected,selected=false){
  const option=el('#'+id+' option[value="'+value+'"]');
  assert.equal(Number((await option.textContent()).split(' · ').at(-1).replaceAll(',','')),expected,id+' '+value);
  assert.equal(await option.evaluate(e=>e.hidden&&e.disabled),!expected&&!selected);
}
// Count raw memberships without using the application's bit masks, groups of
// matching rows or histogram. Exercise both directions of each selection.
async function checkMenus(year){
  const problems=await p.evaluate(year=>{
    const fields=['prep','status','type','change','order','family','avfamily','country','method','link'];
    const selected=fields.map(id=>[id,document.getElementById(id).value]).filter(([,value])=>value);
    const counts=Object.fromEntries(fields.map(id=>[id,new Map()]));
    const revisedIds=new Set(db.reassessed);
    for(const r of db.rows){
      if(year==='undated'?!!r[2]:year&&year!==r[2])continue;
      const [cat,i]=r,g=db.groups[i],s=db.strings;
      const types=[r[14]?'any':'none',s[r[16]]];
      if(db.ornisTypes.includes(s[r[16]]))types.push('ornis');
      if(db.sheets.Types.has(cat))types.push('worksheet');
      const initial=g.research?.[1]||g.status;
      const inQueue=initial==='Review'||initial==='Unresolved';
      const result=g.research?.[0],sub=g.refinement?.[0]==='Species only';
      const vals={type:types,prep:[s[r[3]],db.labels[db.otherLayers[cat]]],status:[g.status],
        change:g.flags,order:[g.o],family:[g.f],avfamily:[db.taxa[g.t]?.[4]],country:[s[r[5]]],method:[g.mode],
        link:[g.dec.length&&'decision',!g.t&&'noname',db.types[cat]&&'desc',result,
          (g.refs.length||g.dec.some(([j])=>db.decisions[j].cited.length))&&'paper',
          inQueue&&'queue',initial==='Review'&&'wasReview',initial==='Unresolved'&&'wasOpen',
          inQueue&&!result&&'pending',!result&&g.status==='Review'&&!g.flags.includes('Hybrid or intergrade')&&'pendingreview',
          g.skinPass&&'skins465',g.skinPass&&(result==='Resolved'?'skinsplaced':'skinsheld'),
          g.initialHold&&'skins141',g.initialHold&&g.skinBasis!=='Hold'&&'skinnew',
          g.initialHold&&g.skinBasis!=='Hold'&&(g.skinBasis==='Name mapping'?'skinnames':'skinrecords'),
          g.deepHold&&'skins79',g.deepHold&&result==='Resolved'&&'skinlatest',
          g.deepHold&&result==='Resolved'&&(g.deepBasis==='Name mapping'?'deepnames':'deeprecords'),
          g.need&&({'Provenance':'deeporigin','Specimen comparison':'deepcheck','Population limits':'deeplimits'})[g.need],
          sub&&'subskins',sub&&(g.monotypic?'submono':result==='Resolved'?'subresolved':'subopen'),
          g.refinement&&!sub&&'submore',r[15]&1&&'egg',r[15]&2&&'mount',r[15]&4&&'field',
          g.legacy&&'sheets',db.sheets.Eggs.has(cat)&&'sheetEggs',db.sheets.Fluids.has(cat)&&'sheetFluids',
          r[17]&&'prior',revisedIds.has(cat)&&'revised']};
      for(const id of fields){
        if(selected.some(([key,v])=>id!==key&&!vals[key].includes(v)))continue;
        for(const v of ['',...new Set(vals[id].filter(Boolean))])counts[id].set(v,(counts[id].get(v)||0)+1);
      }
    }
    const errors=[];
    for(const id of fields)for(const opt of document.getElementById(id).options){
      const n=counts[id].get(opt.value)||0,hidden=!!opt.value&&!n&&!opt.selected;
      if(!opt.textContent.endsWith(' · '+n.toLocaleString('en-US'))||opt.hidden!==hidden||opt.disabled!==hidden)
        errors.push([id,opt.value,n,opt.textContent,hidden,opt.hidden,opt.disabled]);
    }
    return errors.slice(0,6);
  },year);
  assert.deepEqual(problems,[]);
}
async function screenshot(name,fullPage=false){
  await p.screenshot({path:'.work/'+name+'.png',fullPage});
}
async function fits(w,comment){
  const result=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
  assert.equal(result[0],w,'Horizontal overflow '+comment+' at '+w);
}
async function csv(n){
  const done=p.waitForEvent('download',{timeout:80000});
  await click('#export');
  const d=await done;
  assert.equal(d.suggestedFilename(),'ORNIS-AviList-v2026-'+n+'.csv');
  await d.saveAs('.work/check-'+n+'.csv');
}
try{
  await p.goto(url);
  await el('.record').first().waitFor();await count(stats.records);
  console.log('Local file loaded in', Math.round(await p.evaluate(()=>performance.now())),'ms');
  assert.equal(await el('#prep option').count(),10);
  assert.equal(await el('a[href*="docs.google.com"]').count(),0);
  assert.equal(await el('#sheets a[href^="#set="]').count(),3);
  assert.ok(await el('.flamingo').evaluate(e=>e.complete&&e.naturalWidth===32));
  assert.ok((await el('link[rel="icon"]').getAttribute('href')).startsWith('data:image/svg+xml;base64,'));
  assert.equal((await el('footer .independence').innerText()).replace(/\s+/g,' ').trim(),
    'This is an unofficial, independently created and maintained website. It is not owned, operated, sponsored, or endorsed by Carnegie Museums of Pittsburgh or Carnegie Museum of Natural History (CMNH). The content presented here is independently maintained and does not represent official museum communications or institutional positions.');
  assert.equal(await el('main:has(#sources) + footer#about').count(),1);
  assert.equal(await el('footer .projects-home').getAttribute('href'),'https://cmbirds.org/');
  assert.equal(await el('footer #licensing-link').getAttribute('href'),'https://cmbirds.org/licensing/');
  assert.equal(await el('footer bird-contact a').count(),1);
  await screenshot('main');
  await click('#guide-open');assert.ok(await el('#guide').isVisible());
  await p.keyboard.press('Escape');assert.ok(!await el('#guide').isVisible());
  await click('#openIndex');
  assert.equal(await el('#indexCount').innerText(),'1–15 of '+stats.decisions);
  await click('#indexNext');assert.ok((await el('#indexCount').innerText()).startsWith('16–'));
  await el('#indexQuery').fill('2026-021');await screenshot('decision-index');
  assert.ok(await el('#indexResults a[href*="issues/21.md"]').count());
  await choose('indexMode','paper');
  assert.equal(await el('#indexCount').innerText(),'1–15 of '+stats.publications.toLocaleString('en-US'));
  await el('#indexQuery').fill('Carpenter 2022');
  assert.equal(await el('#indexResults section').count(),1);
  const btn=el('#indexResults [data-result]').first();
  const related=Number((await btn.innerText()).replace(/[^0-9]/g,''));
  await btn.click();await count(related,'linked records');await optionCount('status','',related);await optionCount('prep','',related);
  await search('E85',1);await click('#clear');
  await click('#sourceIndex');await choose('indexMode','type');
  assert.equal(await el('#indexCount').innerText(),'1–15 of 520');
  await el('#indexQuery').fill('P16981');await btn.click();await count(1);
  await click('#clear');
  for(const [key,vals] of Object.entries({prep:stats.preparations,status:stats.status,type:stats.typeEntries,change:stats.flags,method:stats.methods,
    link:{...deepCounts,skins465:465,skins141:141,skinnew:mapped+local,skinnames:mapped,skinrecords:local,skinsplaced:stats.skinFollowup.Resolved,skinsheld:stats.skinFollowup.Hold,pendingreview:413,subskins:698,subopen:stats.subspecies.skinSpeciesonly-stats.subspecies.monotypic,submono:28,subresolved:stats.subspecies.skinResolved,submore:stats.subspecies.related,field:stats.links.fieldNotes,mount:stats.links.taxidermy,egg:stats.links.eggSlips,
    sheetEggs:10174,sheetFluids:6836,queue:8237,wasOpen:561,wasReview:7676,Resolved:stats.secondPass.Resolved,
    'Species only':stats.secondPass['Species only'],Hold:stats.secondPass.Hold,pending:stats.secondPass.Pending,
    sheets:stats.earlierUniqueRecords,revised:stats.reassessedRecords,prior:2196,
    noname:stats.records-stats.coverage.withAviListEntry,decision:stats.coverage.withDecision,paper:stats.coverage.withStudy}})){
    if(key==='method')await click('#more');
    for(const [v,n] of Object.entries(vals))await choose(key,v,n);
    await choose(key,'',stats.records);
  }
  await click('#clear');
  for(const [hash,n] of [['set=ornis-types',755],['prep=types',534],['set=types',534],['set=eggs',10174],['set=fluids',6836],['prep=skins',169811],['research=resolved',stats.secondPass.Resolved],['research=subresolved',stats.subspecies.skinResolved],['research=subskins',698],['research=pendingreview',413],['research=skins465',465],['research=skins141',141],...Object.entries(deepCounts).map(([k,v])=>['research='+k,v]),['research=skinnew',mapped+local],['research=skinnames',mapped],['research=skinrecords',local],['research=skinsplaced',stats.skinFollowup.Resolved],['research=skinsheld',stats.skinFollowup.Hold],['research=subopen',stats.subspecies.skinSpeciesonly-28],['research=submono',28],['research=submore',stats.subspecies.related]]){
    await p.goto(url+'#'+hash);
    await p.waitForFunction(s=>document.querySelector('#count b')?.innerText===s,n.toLocaleString('en-US'));
    if(hash==='research=subskins')await csv(698);
    if(hash==='research=skins141'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',stats.skinDeep.Hold);
      await choose('status','Review',stats.skinDeep.Hold);await checkMenus();
      await optionCount('link','skinnew',0);
      await optionCount('link','skinsheld',stats.skinDeep.Hold);
    }
    if(hash==='research=skins79'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',stats.skinDeep.Hold);
      await optionCount('status','Update',latest);
      await optionCount('prep','Skins',79);
      await choose('status','Update',latest);await checkMenus();
      // Switching options within the same menu keeps the status filter only.
      await optionCount('link','skinnew',57);
      await optionCount('link','skinlatest',latest);
    }
    if(hash==='research=skinlatest'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',0);
      await optionCount('link','skinrecords',local);
      if(!await el('#country').isVisible())await click('#more');
      await choose('country','Philippines',5);await checkMenus();
      await optionCount('link','deeprecords',5);await optionCount('link','deepnames',0);
      await choose('order','Columbiformes',4);await checkMenus();
    }
    if(hash.startsWith('research=deep')){
      await csv(n);
      await optionCount('prep','Skins',n);
      await optionCount('status','Review',hash.endsWith('names')||hash.endsWith('records')?0:n);
    }
    if(['research=skinnames','research=skinrecords','research=skinnew'].includes(hash)){
      await csv(n);await optionCount('status','Review',0);await optionCount('prep','Skins',n);
    }
    if(hash==='research=skins465'){
      await csv(465);await checkMenus();
      await optionCount('status','Review',stats.skinFollowup.Hold);
      await optionCount('prep','Skins',465);
      if(!await el('#country').isVisible())await click('#more');
      await choose('country','Nigeria');await checkMenus();
      for(const [key,v] of Object.entries({order:'Passeriformes',family:'Dicruridae',avfamily:'Dicruridae',
          change:'Name',method:'Research',type:'none',prep:'Skins',status:'Update'}))await choose(key,v);
      await count(1);await checkMenus();
      assert.equal((await el('.cat').innerText()).trim(),'P142326');
      await choose('country','Kenya',2);await checkMenus();
    }
    if(hash==='research=skinsplaced'||hash==='research=skinsheld')await csv(n);
    if(hash==='research=pendingreview')await optionCount('prep','Skins',0);
    if(hash==='prep=types'){
      await csv(534);
      await checkMenus();
      for(const [v,n] of Object.entries({Holotype:520,Syntype:13,any:533,none:1}))await optionCount('type',v,n);
      for(const [v,n] of Object.entries({Match:304,Update:169,Review:60,Unresolved:1}))await optionCount('status',v,n);
      await choose('status','Update',169);await checkMenus();
      await choose('status','',534);
      await choose('type','Syntype',13);await choose('type','Holotype',520);await choose('type','none',1);
      await count(1);assert.match(await el('.cat').innerText(),/E841/);
    }
    if(hash==='set=types'){
      assert.ok(await el('#typeNote').isVisible());
      await choose('prep','Eggs',1);assert.match(await el('.cat').innerText(),/E841/);
    }
  }
  await click('#clear');
  await choose('type','Syntype',40);await optionCount('prep','Types',13);await checkMenus();
  await choose('prep','Types',13);await checkMenus();
  await optionCount('type','Holotype',520);await optionCount('prep','',40);
  await choose('type','Holotype',520);await checkMenus();
  await search('E841',0);await optionCount('type','Holotype',0,true);await optionCount('type','none',1);
  await choose('type','none',1);
  await click('#clear');
  await choose('prep','Skins');
  await choose('link','Resolved',stats.researchByPreparation['Skins · Resolved']);
  await choose('link','Species only',stats.researchByPreparation['Skins · Species only']);
  await choose('link','');
  await click('[data-tab="Update"]');await count(stats.byPreparation['Skins · Update']);
  await click('[data-tab=""]');await count(stats.records);
  await click('#unknown');await count(stats.coverage.undated);await checkMenus('undated');
  await click('#histogram button:first-child');await count(1);assert.ok((await el('.cat').innerText()).includes('S2067'));
  await click('#allTime');await count(stats.records);
  await choose('from','61');await choose('to','61');
  await count(await p.evaluate(()=>rows.filter(r=>r[2]===1900).length));
  await checkMenus(1900);
  await el('#lower').press('ArrowLeft');assert.equal(await el('#from').inputValue(),'60');
  await el('#upper').press('ArrowRight');assert.equal(await el('#to').inputValue(),'62');
  await click('#allTime');await click('[data-sort="year"]');
  assert.equal(await el('.year').first().innerText(),'1560');
  await click('#navTop button:last-child');assert.equal(await el('#navBottom input').inputValue(),'2');
  await el('#navTop input').fill('4148');await el('#navTop input').press('Enter');
  assert.equal(await el('.record').count(),stats.records%50);
  await click('#clear');
  await click('[data-tab="Holotype"]');await count(520);await csv(520);
  assert.match(await el('#typeNote').innerText(),/13 syntypes/);
  await choose('link','desc',520);
  await click('#expand');assert.equal(await el('.record[open] .pair').count(),50);
  await click('#expand');assert.equal(await el('.record[open]').count(),0);
  await click('#clear');
  await search('P115833',1);
  assert.match(await el('.report').innerText(),/Red Pass/);
  assert.ok(await el('.report a[href*="page=89"]').count());
  assert.match(await el('.report').textContent(),/Previous comparison/);
  await search('P142075',1);
  assert.ok(await el('.record a[href*="issues/107.md"]').count());
  assert.ok(await el('.record a[href*="ParkesPhillips_1999"]').count());
  assert.ok(await el('.record a[href*="ukae058"]').count());
  assert.ok(await el('.record [data-go="P143125"]').count());
  await search('P30908',1);
  assert.match(await el('.report').innerText(),/10 March 1909/);
  assert.match(await el('.report').innerText(),/13 March/);
  await search('S16539',1);
  assert.ok(await el('.record a[href*="01393.x"]').count());
  assert.ok(await el('.record a[href*="issues/889.md"]').count());
  assert.ok(await el('.record a[href*="tb07952.x"]').count());
  await search('P127324',1);assert.match(await el('.report').innerText(),/Great Basin/);
  await search('P137454',1);assert.match(await el('.report').innerText(),/without subspecies/);
  await search('P171604',1);assert.match(await el('.report').innerText(),/Species only/);
  await search('A6515',1);assert.match(await el('.report').innerText(),/questions the identification/);
  await search('P937',1);
  assert.ok(await el('.record a[href*="digitalcollections.sdsu.edu"]').count());
  assert.ok(await el('.record a[href*="scholar.google.com"]').count());
  await search('P137847',1);assert.ok(await el('.record a[href*="s41559-017-0364-7"]').count());
  await search('P171378',1);
  assert.ok(await el('.record [data-go="S15204"]').count());
  assert.match(await el('.record').innerText(),/Weight: 16 g/);
  assert.match(await el('.report').innerText(),/Review of 141 skins/);
  await search('P72318',1);assert.ok(await el('.record [data-go="P72038"]').count());
  await search('P35930',1);
  assert.match(await el('.report').innerText(),/Recorded name only/);
  assert.ok(await el('.record a[href*="issues/1036.md"]').count());
  await search('P149950',1);
  assert.ok(await el('.record a[href*="1364706"]').count());
  await search('P166997',1);assert.match(await el('.record').innerText(),/7727/);
  await search('P80156',1);
  assert.ok(await el('.record [data-go="P80155"]').count());
  assert.match(await el('.report').innerText(),/7889–7891/);
  assert.match(await el('.report').innerText(),/Earlier skin review/);
  await search('P120680',1);
  assert.match(await el('.record').innerText(),/North America/);
  assert.match(await el('.record').innerText(),/11202/);
  await search('P153548',1);
  assert.match(await el('.report').innerText(),/Whitney Expedition/);
  assert.ok(await el('.record a[href*="issues/424.md"]').count());
  await search('P167002',1);
  assert.match(await el('.report').innerText(),/Recorded name only/);
  await search('P104391',1);
  assert.match(await el('.report').innerText(),/Further evidence needed/);
  assert.ok(await el('.record [data-go="P104390"]').count());
  await search('P142326',1);
  assert.match(await el('.report').innerText(),/occidentalis/);
  assert.ok(await el('.record a[href*="issues/698.md"]').count());
  await search('P145253',1);assert.match(await el('.report').innerText(),/Kakamega/);
  await search('P35931',1);assert.ok(await el('.record a[href*="/issues/87.md"]').count());
  assert.ok(await el('.record a[href*="/pub/317858"]').count());
  await search('P92646',1);assert.match(await el('.report').innerText(),/fatimalimae/);
  await search('P33265',1);assert.ok(await el('.record a[href*="4442.4.4"]').count());
  await search('CM E841',1);
  await optionCount('prep','Eggs',1);await optionCount('prep','Types',1);
  await optionCount('prep','',1);await optionCount('type','none',1);await optionCount('type','Holotype',0);
  assert.match(await el('.record').innerText(),/Reassessed outcome/);
  assert.equal(await el('.cat em').count(),0);
  assert.equal(await el('.record a[href$="layer=types&record=E841"]').count(),1);
  assert.equal(await el('.record a[href$="layer=eggs&record=E841"]').count(),1);
  assert.equal(await el('.record a[href$="egg-reader/?e=E841"]').count(),1);
  await click('[data-go="P57348"]');
  await p.waitForFunction(()=>document.querySelector('.cat')?.textContent.includes('P57348'));
  assert.ok(p.url().endsWith('#record=P57348'));
  await p.reload();await el('.pair').waitFor();assert.equal(await el('.cat em').innerText(),'Holotype');
  await click('[data-go="E841"]');
  await p.waitForFunction(()=>document.querySelector('.cat')?.textContent==='E841');
  await search('P16981',1);assert.match(await el('.report').innerText(),/publication year/);
  await screenshot('type',true);
  for(const id of ['P72471','P92314','P92997','S16532','A795']){
    await search(id,1);assert.match(await el('.report').innerText(),/No single AviList taxon/,id);
  }
  for(const [id,u] of [['P4','taxidermy/?record=P4'],['P31521','field-notes/?note='],['E1738','v2026/taxonomic/issues/67.md'],
     ['E1431','v2025/taxonomic/issues/710.md'],['E1431','v2025/taxonomic/issues/1201.md'],['E85','v2026/taxonomic/issues/21.md'],
     ['E85','10.1038/s41437-022-00529-x']]){
    await search(id,1);assert.ok(await el('.record a[href*="'+u+'"]').count(),id+' '+u);
  }
  assert.doesNotMatch(await el('.record').textContent(),/Black-throated Green Warbler/);
  await click('button[data-group]');assert.ok(await el('#context').isVisible());
  await click('#context button');await count(stats.records);
  for(const q of ['Vireo swainsoni','2026-021','Carpenter 2022','Warbling Vireo','Carriker Venezuela']){
    await search(q);assert.ok(await el('.record').count(),q);
  }
  await search('xx-no-such-bird-xx',0);await click('#clearEmpty');
  for(const w of [1024,915,768,681,390,320]){
    await p.setViewportSize({width:w,height:930});
    await fits(w,'home');if(w===390)await screenshot('mobileall');
    if(w===320){await click('#openIndex');assert.ok(await el('#library').evaluate(e=>e.scrollWidth===e.clientWidth));await p.keyboard.press('Escape')}
    await search('P16981',1);await fits(w,'holotype');
    if(w===390)await screenshot('mobile',true);
    await search('E85',1);await click('.section .fold summary');await fits(w,'studies');
    await click('#clear');
  }
  const checked=await p.evaluate(()=>{
    const seen=new Set();
    let total=0;
    for(const [i,r] of rows.entries()){
      if(seen.has(r[1])&&!r[14]&&!r[15])continue;
      seen.add(r[1]);total++;
      const html=renderDetail(i);
      if(/(?:\bundefined\b|\bNaN\b)/.test(html))throw Error('Bad output for '+r[0]);
    }
    return [total,seen.size];
  });
  console.log('Expanded',checked[0],'records across',checked[1],'comparison groups');
  if(process.argv.includes('--all'))await csv(stats.records);
  await p.goto(url+'#sources');await p.reload();
  await el('.record').first().waitFor({state:'attached'});
  await count(stats.records,'Direct sources link');
  assert.deepEqual(errors,[]);
  console.log('Offline filters, cross-links, literature, navigation, CSV and layout checks passed');
}finally{
  if(errors.length)console.error(errors.slice(0,4));
  await browser.close();
}
