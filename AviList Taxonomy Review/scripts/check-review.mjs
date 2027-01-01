// Offline release test. Run from the directory containing validation.json.
import {chromium} from 'playwright';
import {checkConsolidation} from '../scripts/check-consolidation.mjs';
import {checkSpecimenLinks} from '../scripts/check-specimen-links.mjs';
import {readFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import assert from 'node:assert/strict';
const stats=JSON.parse(await readFile('validation.json','utf8'));
const mapped=stats.skinRevisit['Name mapping'],local=stats.skinRevisit.Series+stats.skinRevisit.Population;
const latest=stats.skinRevisit.Hold-stats.skinDeep.Hold;
const held=stats.skinFollowup.Hold, placed61=stats.skinDeep.Hold-stats.skinRound61.Hold;
const placed49=stats.skinRound61.Hold-stats.skinRound49.Hold, placed39=stats.skinRound39.Population+stats.skinRound39['Name mapping'];
const placed35=stats.skinRound35.Series+stats.skinRound35.Population+stats.skinRound35['Name mapping'];
const placed29=stats.skinRound29.Series;
const byDisposition={skins27:27,partial27:4,species27:23,blank27:6,transfer27:15,missing27:6};
const pendingReview=Object.values(stats.pendingReview).reduce((a,b)=>a+b,0);
const largeCounts={largest:605,largeten:479,largeplaced:175,largeheld:430,largepop:90,largecards:41,largenames:16,largemono:28};
const currentCounts={nonmixed:436,ranked481:325,placed481:45,held481:280,names481:21,series481:20,pop481:1,number481:3,species481:109,named481:6,ranked:339,rankedplaced:79,rankedheld:260,rankedpop:35,rankedseries:2,rankednames:18,rankedslips:22,rankedpairs:2,followup:401,followplaced:123,followheld:278,followpop:64,follownames:51,followpairs:7,follownumbers:1,priority:554,priorityplaced:199,priorityheld:355,prioritypop:127,priorityseries:13,prioritynames:34,prioritydirect:25,prioritynumbers:5,prioritysongs:4,priorityslips:16};
const deepCounts={...currentCounts,...largeCounts,...byDisposition,skins29:29,placed29,lakejays:7,skins35:35,placed35,records35:placed35-stats.skinRound35['Name mapping'],names35:stats.skinRound35['Name mapping'],skins39:39,placed39,records39:stats.skinRound39.Population,names39:stats.skinRound39['Name mapping'],partial39:stats.skinRound39['Species only'],skins49:49,placed49,records49:placed49-stats.skinRound49['Name mapping'],names49:stats.skinRound49['Name mapping'],skins61:61,placed61,records61:stats.skinRound61.Series+stats.skinRound61.Population,names61:stats.skinRound61['Name mapping'],skins79:79,skinlatest:latest,deepnames:stats.skinDeep['Name mapping'],deeprecords:latest-stats.skinDeep['Name mapping'],
  deeporigin:stats.skinNeeds.Provenance,...(stats.skinNeeds['Population limits']?{deeplimits:stats.skinNeeds['Population limits']}:{}),deepcheck:stats.skinNeeds['Specimen comparison']};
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
    const fields=['prep','status','type','change','order','family','avfamily','country','method','link','visibility'];
    const selected=fields.map(id=>[id,document.getElementById(id).value]).filter(([,value])=>value);
    const counts=Object.fromEntries(fields.map(id=>[id,new Map()]));
    const revisedIds=new Set(db.reassessed);
    const ranks=['Order','Family','Genus','Species','Subspecies'];
    const changeFlags=db.groups.map(g=>{
      const flags=g.flags.filter(k=>!ranks.includes(k));
      if(g.status!=='Update')return flags;
      const t=db.taxa[g.t], before=[g.o,g.f,...g.n.split(' ')], separate=[g.o,g.f,...g.s];
      const after=[t[3],t[4],...g.t.split(' ')];
      return flags.concat(ranks.filter((k,j)=>before[j]!==after[j]||(separate[j]||undefined)!==after[j]));
    });
    for(const r of db.rows){
      if(year==='undated'?!!r[2]:year&&year!==r[2])continue;
      const [cat,i]=r,g=db.groups[i],s=db.strings;
      const types=[r[14]?'any':'none',s[r[16]]];
      if(db.ornisTypes.includes(s[r[16]]))types.push('ornis');
      if(db.sheets.Types.has(cat))types.push('worksheet');
      const initial=g.research?.[1]||g.status;
      const inQueue=initial==='Review'||initial==='Unresolved';
      const result=g.research?.[0],sub=g.refinement?.[0]==='Species only';
      const vals={visibility:[g.n==='Unknown'?'unknown':g.n==='No specimen'?'empty':'named'],type:types,prep:[s[r[3]],db.labels[db.otherLayers[cat]]],status:[g.status],
        change:changeFlags[i],order:[g.o],family:[g.f],avfamily:[db.taxa[g.t]?.[4]],country:[s[r[5]]],method:[g.mode],
        link:[g.dec.length&&'decision',!g.t&&'noname',db.types[cat]&&'desc',result,
          (g.refs.length||g.dec.some(([j])=>db.decisions[j].cited.length))&&'paper',
          inQueue&&'queue',initial==='Review'&&'wasReview',initial==='Unresolved'&&'wasOpen',
          inQueue&&!result&&'pending',!result&&g.status==='Review'&&!g.flags.includes('Hybrid or intergrade')&&'pendingreview',
          g.skinPass&&'skins465',g.skinPass&&(result==='Resolved'?'skinsplaced':'skinsheld'),
          g.initialHold&&'skins141',g.initialHold&&g.skinBasis!=='Hold'&&'skinnew',
          g.initialHold&&g.skinBasis!=='Hold'&&(g.skinBasis==='Name mapping'?'skinnames':'skinrecords'),
          g.deepHold&&'skins79',g.deepHold&&g.deepBasis!=='Hold'&&'skinlatest',
          g.deepHold&&g.deepBasis!=='Hold'&&(g.deepBasis==='Name mapping'?'deepnames':'deeprecords'),
          g.round61Hold&&'skins61',g.round61Hold&&g.round61Basis!=='Hold'&&'placed61',
          g.round61Hold&&g.round61Basis!=='Hold'&&(g.round61Basis==='Name mapping'?'names61':'records61'),
          g.round49Hold&&'skins49',g.round49Hold&&g.round49Basis!=='Hold'&&'placed49',
          g.round49Hold&&g.round49Basis!=='Hold'&&(g.round49Basis==='Name mapping'?'names49':'records49'),
          g.round39Hold&&'skins39',['Population','Name mapping'].includes(g.round39Basis)&&'placed39',
          g.round39Basis==='Name mapping'&&'names39',g.round39Basis==='Population'&&'records39',g.round39Basis==='Species only'&&'partial39',
          g.round35Hold&&'skins35',g.round35Hold&&!g.round29Hold&&'placed35',
          g.round35Basis==='Name mapping'&&'names35',['Population','Series'].includes(g.round35Basis)&&'records35',
          g.round29Hold&&'skins29',g.round29Basis==='Series'&&'placed29',
          g.round27Hold&&'skins27',g.round27Hold&&(g.round27Basis==='Species only'?'partial27':'species27'),
          g.round27Hold&&({'':'blank27','Given away':'transfer27',Exchanged:'transfer27',Missing:'missing27','Destroyed or discarded':'missing27'})[g.deepSource[4]],
          (g.lakePrior||g.round29Basis==='Series')&&'lakejays',
          g.need&&({'Provenance':'deeporigin','Specimen comparison':'deepcheck','Population limits':'deeplimits'})[g.need],
          g.status==='Review'&&!g.flags.includes('Hybrid or intergrade')&&'nonmixed',
          g.named481&&'named481',g.ranked481&&'ranked481',g.ranked481&&g.ranked481[2]!=='Hold'&&'placed481',
          g.ranked481&&g.ranked481[2]==='Hold'&&g.assessment[3]!=='Open'&&'species481',
          g.ranked481&&({Population:'pop481',Series:'series481','Name mapping':'names481','Published number':'number481',Hold:'held481'})[g.ranked481[2]],
          g.queue&&'ranked',g.queue&&g.queue[2]!=='Hold'&&'rankedplaced',
          g.queue&&({Population:'rankedpop',Series:'rankedseries','Name mapping':'rankednames','Linked preparation':'rankedpairs',
            'Slip transcription':'rankedslips',Hold:'rankedheld'})[g.queue[2]],
          g.followup&&'followup',g.followup&&g.followup[2]!=='Hold'&&'followplaced',
          g.followup&&({Population:'followpop','Name mapping':'follownames','Linked preparation':'followpairs',
            'Published number':'follownumbers',Hold:'followheld'})[g.followup[2]],
          g.priority&&'priority',g.priority&&g.priority[2]!=='Hold'&&'priorityplaced',
          g.priority&&['Song','Egg slip','Published number'].includes(g.priority[2])&&'prioritydirect',
          g.priority&&({Population:'prioritypop',Series:'priorityseries','Name mapping':'prioritynames',
            'Published number':'prioritynumbers','Egg slip':'priorityslips',Song:'prioritysongs',Hold:'priorityheld'})[g.priority[2]],
          g.large&&'largest',g.large&&g.large[0]<=10&&'largeten',
          g.large&&(g.large[2]==='Hold'?'largeheld':'largeplaced'),
          g.large&&g.large[2]==='Population'&&'largepop',g.large&&g.large[2]==='Egg slip'&&'largecards',
          g.large&&g.large[2]==='Name mapping'&&'largenames',g.large&&g.large[2]==='Checklist rank'&&'largemono',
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
async function checkCaptions(){
  const captions=await p.evaluate(()=>{
    const counts={records:0,updates:0,ranks:0,cleared:0};
    const checked=new Set(),tmpl=document.createElement('template');
    for(const [i,[cat,j]] of rows.entries()){
      const g=G[j],x=T[g.t];
      counts.records++;
      if(g.status==='Update'){
        counts.updates++;
        counts.ranks+=g.levels.length;
        if(g.levels.includes('Subspecies')&&x[2]==='species')counts.cleared++;
      }
      if(checked.has(j))continue;
      checked.add(j);
      tmpl.innerHTML=summary(i);
      const cell=tmpl.content.querySelector('.taxon.new');
      const common=cell.querySelector('.common');
      if((common?.textContent||'')!==(x?.[6]||'') || (g.status==='Update'&&!common?.textContent))throw Error('Common name '+cat);
      const notes=[...cell.querySelectorAll('.changed')];
      if(notes.length!==g.levels.length)throw Error('Change count '+cat);
      const [genus,species,subspecies]=(g.t||'').split(' ');
      const after={Order:x?.[3],Family:x?.[4],Genus:genus,Species:species,Subspecies:subspecies};
      for(const [k,note] of notes.entries()){
        const level=g.levels[k],value=after[level];
        if(note.dataset.rank!==level)throw Error('Wrong rank '+cat);
        if(value){
          if(!note.textContent.endsWith(': '+value)||!note.textContent.includes(level.toLowerCase()))throw Error('Wrong target '+cat);
        }else if(g.monotypic){
          if(level!=='Subspecies'||note.textContent!=='No subspecies in AviList')throw Error('Monotypic species '+cat);
        }else if(level!=='Subspecies'||!/^(Remove subspecies: .+|Clear subspecies field)$/.test(note.textContent))throw Error('Subspecies removal '+cat);
      }
    }
    return counts;
  });
  assert.equal(captions.records,stats.records);
  assert.equal(captions.updates,stats.status.Update);
  assert.equal(captions.ranks,Object.values(stats.changeLevels).reduce((a,b)=>a+b,0));
  console.log('Checked list captions',captions);
}
async function screenshot(name,fullPage=false){
  await p.screenshot({path:'.work/'+name+'.png',fullPage});
}
async function fits(w,comment){
  const result=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
  assert.equal(result[0],w,'Horizontal overflow '+comment+' at '+w);
}
async function csv(n,id=n){
  const done=p.waitForEvent('download',{timeout:80000});
  await click('#export');
  const d=await done;
  assert.equal(d.suggestedFilename(),'ORNIS-AviList-v2026-'+n+'.csv');
  await d.saveAs('.work/check-'+id+'.csv');
}
try{
  await p.goto(url);
  await el('.record').first().waitFor();await count(stats.defaultRecords);
  console.log('Local file loaded in', Math.round(await p.evaluate(()=>performance.now())),'ms');
  assert.equal(await el('#prep option').count(),10);
  assert.equal(await el('a[href*="docs.google.com"]').count(),0);
  assert.equal(await el('#sheets a[href^="#set="]').count(),3);
  assert.ok(await el('.dodo').evaluate(e=>e.complete&&e.naturalWidth===32));
  assert.ok((await el('link[rel="icon"]').getAttribute('href')).startsWith('data:image/svg+xml;base64,'));
  assert.equal((await el('footer .independence').innerText()).replace(/\s+/g,' ').trim(),
    'This is an unofficial, independently created and maintained website. It is not owned, operated, sponsored, or endorsed by Carnegie Museums of Pittsburgh or Carnegie Museum of Natural History (CMNH). The content presented here is independently maintained and does not represent official museum communications or institutional positions.');
  assert.equal(await el('main:has(#sources) + footer#about').count(),1);
  assert.equal(await el('footer .projects-home').getAttribute('href'),'https://cmbirds.org/');
  assert.equal(await el('footer #licensing-link').getAttribute('href'),'https://cmbirds.org/licensing/');
  assert.equal(await el('footer bird-contact a').count(),1);
  await screenshot('main');
  await checkConsolidation(p,url);
  await checkSpecimenLinks(p,url,stats.defaultRecords);
  assert.equal(stats.defaultRecords,206753);
  await checkMenus();
  await optionCount('status','Unresolved',93);
  await optionCount('status','No specimen',0);
  await optionCount('visibility','named',206753);
  assert.equal(await el('[data-tab=""] b').innerText(),'206,753');
  await click('#more');
  await choose('visibility','unknown',392);await checkMenus();
  await choose('visibility','empty',232);await checkMenus();
  await choose('visibility','',stats.records);await checkMenus();
  await click('#clear');
  await search('A3000',0);await click('#clear');
  await p.goto(url+'#record=A3000');await el('.record[open]').waitFor();await count(1);
  await click('#clear');await count(stats.defaultRecords);
  await checkCaptions();
  for(const [cat,common,...lines] of [
    ['P165502','Clapper Rail','New species: crepitans'],
    ['A39','Strong-billed Woodcreeper','New family: Furnariidae'],
    ['P4','Pied-billed Grebe','New order: Podicipediformes'],
    ['P291','Double-crested Cormorant','New genus: Nannopterum','New species: auritum','New subspecies: floridanum'],
    ['P38861','Puerto Rican Mango','New species: aurulentus','Remove subspecies: aurulentus'],
    ['P172265','Mississippi Kite','Clear subspecies field'],
    ['A324','Marsh Tchagra','Set genus field: Bocagia'],
    ['P101137','Northern Fiscal','Set species field: humeralis'],
    ['S11606','Great Skua']
  ]){
    await search(cat,1);
    assert.deepEqual(await el('.taxon.new small').allTextContents(),[common,...lines],cat);
    assert.ok(await el('.taxon.new .common').isVisible());
    if(cat==='P165502')assert.equal(await el('.taxon.new').innerText(),'Rallus crepitans waynei\nClapper Rail\nNew species: crepitans');
  }
  await click('#clear');
  for(const direction of ['change','-change']){
    await click('.head [data-sort="change"]');
    assert.equal(await el('#sort').inputValue(),direction);
    assert.ok(await p.evaluate(()=>selection.every((i,n)=>Boolean(G[rows[i][1]].levels.length)===(n<db.stats.status.Update))));
    assert.ok(await el('.levels').evaluateAll(cells=>cells.every(cell=>cell.textContent!=='—')));
  }
  await click('#clear');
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
  await click('#more');await choose('visibility','',stats.records);await click('#more');
  for(const [key,vals] of Object.entries({prep:stats.preparations,status:stats.status,type:stats.typeEntries,change:{...stats.flags,...stats.changeLevels},method:stats.methods,
    link:{...deepCounts,skins465:465,skins141:141,skinnew:mapped+local,skinnames:mapped,skinrecords:local,skinsplaced:stats.skinFollowup.Resolved,skinsheld:stats.skinFollowup.Hold,pendingreview:pendingReview,subskins:698,subopen:stats.subspecies.skinSpeciesonly,submono:28,subresolved:stats.subspecies.skinResolved,submore:stats.subspecies.related,field:stats.links.fieldNotes,mount:stats.links.taxidermy,egg:stats.links.eggSlips,
    sheetEggs:10174,sheetFluids:6836,queue:8237,wasOpen:561,wasReview:7676,Resolved:stats.secondPass.Resolved,
    'Species only':stats.secondPass['Species only'],Hold:stats.secondPass.Hold,pending:stats.secondPass.Pending,
    sheets:stats.earlierUniqueRecords,revised:stats.reassessedRecords,prior:2196,
    noname:stats.records-stats.coverage.withAviListEntry,decision:stats.coverage.withDecision,paper:stats.coverage.withStudy}})){
    if(key==='method')await click('#more');
    for(const [v,n] of Object.entries(vals))await choose(key,v,n);
    await choose(key,'',stats.records);
  }
  await click('#clear');
  for(const [hash,n] of [['change=family',stats.changeLevels.Family],['research=skins61&change=species',16],['research=skins29&change=species',2],['research=skins35&change=subspecies',3],['research=skins49&change=genus',2],['set=ornis-types',755],['prep=types',534],['set=types',534],['set=eggs',10174],['set=fluids',6809],['prep=skins',169798],['research=resolved',stats.secondPass.Resolved],['research=subresolved',stats.subspecies.skinResolved],['research=subskins',698],['research=pendingreview',pendingReview],['research=skins465',465],['research=skins141',141],...Object.entries(deepCounts).map(([k,v])=>['research='+k,v]),['research=skinnew',mapped+local],['research=skinnames',mapped],['research=skinrecords',local],['research=skinsplaced',stats.skinFollowup.Resolved],['research=skinsheld',stats.skinFollowup.Hold],['research=subopen',stats.subspecies.skinSpeciesonly],['research=submono',28],['research=submore',stats.subspecies.related]]){
    await p.goto(url+'#'+hash);
    await p.waitForFunction(s=>document.querySelector('#count b')?.innerText===s,n.toLocaleString('en-US'));
    if(['research=ranked481','research=placed481','research=named481','research=held481','research=species481','research=ranked','research=rankedplaced','research=followup','research=followplaced','research=priority','research=nonmixed','research=priorityplaced'].includes(hash)){
      await checkMenus();await csv(n,hash.split('=')[1]);
      await optionCount('status','Review',hash==='research=nonmixed'?436:hash==='research=priority'?249:hash==='research=followup'?226:hash==='research=ranked'?228:hash==='research=ranked481'||hash==='research=held481'?280:hash==='research=species481'?109:0);
    }
    if(hash==='research=largest'){
      await optionCount('status','Review',347);await optionCount('status','Update',246);await csv(n,'largest');
    }
    if(hash==='research=largeplaced'){
      await optionCount('status','Match',12);await optionCount('status','Review',0);await csv(n,'largeplaced');
    }
    if(hash==='research=subskins')await csv(698);
    if(hash==='research=skins141'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',held);
      await choose('status','Review',held);await checkMenus();
      await optionCount('link','skinnew',0);
      await optionCount('link','skinsheld',held);
    }
    const cohort=hash.split('=')[1];
    if(hash.startsWith('research=')&&Object.hasOwn(byDisposition,cohort)){
      await csv(n,cohort);await checkMenus();
      await optionCount('status','Review',n);await optionCount('status','Update',0);
      if(cohort==='skins27'){
        if(!await el('#country').isVisible())await click('#more');
        await choose('country','Philippines',2);await checkMenus();
        await optionCount('link','partial27',2);await optionCount('link','blank27',2);
        await optionCount('link','transfer27',0);await optionCount('link','species27',0);
      }
    }
    if(['research=skins29','research=placed29','research=lakejays'].includes(hash)){
      await csv(n,hash.split('=')[1]);await checkMenus();
      await optionCount('status','Review',hash==='research=skins29'?held:0);
      await optionCount('change','Species',hash==='research=lakejays'?7:2);
      if(hash==='research=skins29'){
        await choose('status','Review',held);
        await optionCount('link','deeporigin',21);await optionCount('link','deepcheck',6);
        await choose('link','deepcheck',6);await checkMenus();
      }else{
        await optionCount('status','Update',n);
        await optionCount('change','Subspecies',0);
        assert.ok(await el('.taxon.new').evaluateAll(nodes=>nodes.length>0&&nodes.every(row=>row.innerText.includes('California Scrub Jay')&&row.innerText.includes('New species: californica'))));
        await screenshot(hash.endsWith('lakejays')?'lakejays':'placements29');
      }
    }
    if(['research=skins35','research=placed35','research=records35','research=names35'].includes(hash)){
      await csv(n,hash.split('=')[1]);await checkMenus();
      await optionCount('status','Review',hash==='research=skins35'?held:0);
      if(hash==='research=skins35'){
        await optionCount('change','Species',7);await optionCount('change','Subspecies',3);
        await choose('status','Update',placed35+placed29);await checkMenus();
        await optionCount('link','placed39',4);await optionCount('link','placed35',6);
        await choose('change','Subspecies',3);await optionCount('link','names35',2);
        if(!await el('#country').isVisible())await click('#more');
        await choose('country','Mexico',1);await checkMenus();
        assert.equal((await el('.cat').innerText()).trim(),'P122881');
      }else if(hash==='research=placed35')await screenshot('placements35');
    }
    if(['research=skins39','research=placed39','research=records39','research=names39','research=partial39'].includes(hash)){
      await csv(n,hash.split('=')[1]);await checkMenus();
      if(hash==='research=skins39'){
        await optionCount('status','Review',held);await optionCount('status','Update',placed39+placed35+placed29);
        await optionCount('change','Species',10);await optionCount('change','Subspecies',5);
        await choose('status','Review',held);await optionCount('link','partial39',2);
        await choose('link','partial39',2);
        assert.ok(await el('.taxon.new').evaluateAll(cells=>cells.every(c=>c.textContent.startsWith('Anarhynchus alexandrinus')&&!c.querySelector('.changed'))));
      }else if(hash==='research=placed39')await screenshot('placements39');
    }
    if(['research=skins49','research=placed49','research=records49','research=names49'].includes(hash)){
      await csv(n,hash.split('=')[1]);await checkMenus();
      await optionCount('status','Update',hash==='research=skins49'?placed49+placed39+placed35+placed29:n);
      await optionCount('status','Review',hash==='research=skins49'?held:0);
      if(hash==='research=skins49'){
        await optionCount('link','deeplimits',0);
        await optionCount('change','Subspecies',13);
        await optionCount('change','Species',12);
        await optionCount('change','Genus',2);
        await optionCount('change','Family',0);
        await choose('status','Update',placed49+placed39+placed35+placed29);await checkMenus();
        await optionCount('link','placed61',placed61);
        await choose('change','Genus',2);await optionCount('country','Japan',2);
        await checkMenus();
      }
      if(hash==='research=placed49'){
        await screenshot('placements49');
        if(!await el('#country').isVisible())await click('#more');
        await choose('country','Mexico',5);await checkMenus();
        await optionCount('link','names49',2);await optionCount('link','records49',3);
        await choose('link','records49',3);await optionCount('family','Troglodytidae',3);
        await checkMenus();
      }
    }
    if(hash==='research=skins61'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',held);
      await optionCount('status','Update',placed61+placed49+placed39+placed35+placed29);
      await optionCount('change','Species',16);
      await optionCount('change','Subspecies',22);
      await optionCount('change','Family',0);
      await choose('change','Species',16);await checkMenus();
      await choose('change','Subspecies',22);await checkMenus();
      await optionCount('link','names61',2);
      await choose('link','names61',2);await checkMenus();
    }
    if(['research=placed61','research=records61','research=names61'].includes(hash)){
      await csv(n);await optionCount('status','Review',0);
      await optionCount('status','Update',n);
      if(hash==='research=placed61'){
        await click('.head [data-sort="change"]');
        assert.equal(await el('#sort').inputValue(),'change');
        assert.equal(await el('.levels').first().innerText(),'Species');
        if(!await el('#sort').isVisible())await click('#more');
        await choose('sort','-change');
        assert.equal(await el('.levels').first().innerText(),'Subspecies');
        await screenshot('placements61');
      }
    }
    if(hash==='research=skins79'){
      await csv(n);await checkMenus();
      await optionCount('status','Review',held);
      await optionCount('status','Update',latest+placed61+placed49+placed39+placed35+placed29);
      await optionCount('prep','Skins',79);
      await choose('status','Update',latest+placed61+placed49+placed39+placed35+placed29);await checkMenus();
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
      await csv(n,hash.split('=')[1]);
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
  for(const v of ['Order','Family','Genus','Species','Subspecies']){
    await choose('change',v,stats.changeLevels[v]);
    await optionCount('status','Review',0);await optionCount('status','Match',0);
    assert.ok(await el('.levels').evaluateAll((cells,v)=>cells.length>0&&cells.every(cell=>cell.textContent.split(' · ').includes(v)),v));
    assert.ok(await el('.taxon.new').evaluateAll((cells,v)=>cells.length>0&&cells.every(c=>c.querySelector('.common')?.textContent&&c.querySelector('.changed[data-rank="'+v+'"]')),v));
    const types={Order:0,Family:59,Genus:37,Species:38,Subspecies:69}[v];
    await optionCount('prep','Types',types);
    if(types){await choose('prep','Types',types);await checkMenus();await choose('prep','')}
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
  await click('[data-tab=""]');await count(stats.defaultRecords);
  await click('#unknown');await count(7179);await checkMenus('undated');
  await search('S2067',1);
  assert.equal(await el('.year').innerText(),'Undated');
  assert.match(await el('.entry').innerText(),/1560.*McKees Rocks/);
  assert.equal(await el('#lower').isDisabled(),true);
  await csv(1,'s2067');await click('#clear');
  const visibleYears=await el('#from option').allTextContents();
  assert.deepEqual(visibleYears.slice(0,6),['1842','1845','1859','1860','1861','1863']);
  assert.equal(visibleYears.at(-1),'2022');
  assert.deepEqual(visibleYears,await p.evaluate(()=>[...new Set(filtered.map(i=>rows[i][2]).filter(Boolean))].sort().map(String)));
  await click('#histogram button:first-child');await count(1);assert.ok((await el('.cat').innerText()).includes('P165502'));
  await click('#histogram button:nth-child(2)');await count(1);assert.ok((await el('.cat').innerText()).includes('P152073'));
  await click('#allTime');await count(stats.defaultRecords);
  const at1900=visibleYears.indexOf('1900');
  await choose('from',String(at1900));await choose('to',String(at1900));
  await count(await p.evaluate(()=>rows.filter(r=>r[2]===1900&&!['Unknown','No specimen'].includes(G[r[1]].n)).length));
  await checkMenus(1900);
  await el('#lower').press('ArrowLeft');assert.equal(await el('#from').inputValue(),String(at1900-1));
  await el('#upper').press('ArrowRight');assert.equal(await el('#to').inputValue(),String(at1900+1));
  await click('#allTime');await click('[data-sort="year"]');
  assert.match(await el('.year').first().innerText(),/^1842/);
  await click('#navTop button:last-child');assert.equal(await el('#navBottom input').inputValue(),'2');
  const comparisons=await p.evaluate(()=>displayed.length);
  await el('#navTop input').fill(String(Math.ceil(comparisons/50)));await el('#navTop input').press('Enter');
  assert.equal(await el('#records > details').count(),comparisons%50||50);
  await el('#consolidate').uncheck();
  await el('#navTop input').fill(String(Math.ceil(stats.defaultRecords/50)));await el('#navTop input').press('Enter');
  assert.equal(await el('.record').count(),stats.defaultRecords%50);
  await click('#clear');
  await click('[data-tab="Holotype"]');await count(520);await csv(520);
  assert.match(await el('#typeNote').innerText(),/13 syntypes/);
  await choose('link','desc',520);
  await click('#expand');assert.equal(await el('.record[open] .pair').count(),50);
  await click('#expand');assert.equal(await el('.record[open]').count(),0);
  await el('#consolidate').check();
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
  await search('P19409',1);
  assert.match(await el('.report').innerText(),/Conditional Willow Flycatcher/);
  assert.match(await el('.report').innerText(),/group 1 of 544 · 157 records/);
  await search('P162463',1);assert.match(await el('.report').innerText(),/Peterson’s 1931/);
  assert.ok(await el('.record a[href*="wilsonbulletin"]').count());
  for(const [cat,clue,rank] of [['P68087',/16312/,'Vireo chivi'],['P105437',/3376/,'Vireo chivi'],
    ['P72186',/8922/,'Vireo chivi'],['P84019',/26 March/,'Vireo'],['P8941',/MHHS 8941/,'Vireo flavoviridis'],['P49576',/active flight-feather/,'Empidonax'],
    ['A1245',/Kwatta/,'Furnariidae'],['P138304',/18855/,'Copsychus cebuensis'],['P54772',/anolaimae/,'Patagioenas plumbea bogotensis'],
    ['A3434',/N046/,'Icterus'],['P138946',/October birds/,'Phylloscopus'],['P53192',/74.5 mm/,'Vireo chivi chivi']]){
    await search(cat,1);
    const detail=await el('.report').innerText();
    assert.match(detail,clue);assert.match(detail,/Rank findings/);assert.ok(detail.includes(rank),cat);
  }
  await search('P36660',1);assert.match(await el('.report').innerText(),/Myiochanes virens/);
  await search('S9770',1);assert.match(await el('.report').innerText(),/P154589/);
  await search('E7957',1);assert.ok(await el('.record a[href*="issues/N46.md"]').count());
  assert.match(await el('.report').innerText(),/Brandt/);
  await search('E8812',1);assert.match(await el('.record').innerText(),/Hill Prinia/i);
  await search('P71504',1);assert.ok(await el('.record a[href*="issues/729.md"]').count());
  await search('P137454',1);assert.match(await el('.record > summary').innerText(),/No subspecies in AviList/);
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
  assert.equal(await el('.levels').innerText(),'Species · Subspecies');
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
  assert.match(await el('.report').innerText(),/andersoni/);
  assert.equal(await el('.levels').innerText(),'Subspecies');
  assert.ok(await el('.record [data-go="P104390"]').count());
  await search('P138382',1);
  assert.ok(await el('.record a[href*="/part/143514"]').count());
  assert.match(await el('.report').innerText(),/prebasic molt/);
  await search('P4708',1);assert.deepEqual(await el('.taxon.new small').allTextContents(),['Striolated Manakin','New species: striolatus','New subspecies: antioquiae']);
  assert.match(await el('.report').innerText(),/20 skins/);
  await search('P102239',1);assert.match(await el('.report').innerText(),/spotted juvenile/);
  await search('P149937',1);assert.match(await el('.report').innerText(),/AMNH 700141/);
  await search('P150882',1);assert.match(await el('.report').innerText(),/Certhia brasiliana/);
  await search('P122881',1);assert.match(await el('.report').innerText(),/GMS 8079/);
  assert.deepEqual(await el('.taxon.new small').allTextContents(),['Hermit Thrush','New subspecies: polionotus']);
  assert.ok(await el('.record a[href*="opmns/vol1/iss3"]').count());
  assert.ok(await el('.record [data-go="P122882"]').count());
  await search('P127212',1);assert.equal(await el('.levels').innerText(),'Species');
  assert.ok(await el('.record a[href*="MVZ:Bird:71937"]').count());
  assert.ok(await el('.record a[href*="issues/1099.md"]').count());
  await search('P108113',1);assert.match(await el('.report').innerText(),/Recorded name only/);
  assert.match(await el('.record').innerText(),/Topotype of Manacus cerritus/);
  assert.equal(await el('.levels').innerText(),'Species · Subspecies');
  for(const k of ['P127402','P127404','P127286','P127376']){
    await search(k,1);
    assert.deepEqual(await el('.taxon.new small').allTextContents(),['California Scrub Jay','New species: californica']);
    assert.ok(await el('.record a[href*="230014/page/n415"]').count());
    assert.ok(await el('.record a[href*="issues/1099.md"]').count());
    if(k.startsWith('P1274'))assert.match(await el('.report').innerText(),/Review of 29 skins/);
    else assert.match(await el('.report').innerText(),/Earlier Lake County proposal · Aphelocoma woodhouseii/);
  }
  for(const [id,pattern,ref] of [['P18509',/subspecies still open/,'proceedingsofuni1241968unit'],['P130721',/87.5–94.5/,'proceedingsofuni1241968unit'],['P10149',/O10145/,'1571701472'],['P1806',/Santa Cruz Island/,'auk31886amer'],['P143904',/USNM 314787/,'1320929194']]){
    await search(id,1);
    assert.match(await el('.report').innerText(),pattern);
    assert.match(await el('.report').innerText(),/Review of 27 skins/);
    assert.ok(await el('.record a[href*="'+ref+'"]').count());
  }
  await search('P12071',1);assert.match(await el('.report').innerText(),/March 1931/);
  await search('P94931',1);assert.ok(await el('.record a[href*="668087585"]').count());assert.match(await el('.report').innerText(),/three Kentish Plovers/);assert.match(await el('.report').innerText(),/subspecies still open/);
  assert.ok(await el('.record a[href*="issues/933.md"]').count());
  await search('P172274',1);
  assert.match(await el('.report').innerText(),/Review of 49 skins/);
  assert.match(await el('.report').innerText(),/BB00748/);
  assert.ok(await el('.record a[href*="CW69-14-18"]').count());
  assert.equal(await el('.levels').innerText(),'Subspecies');
  await search('P140392',1);assert.match(await el('.report').innerText(),/Recorded name only/);
  assert.match(await el('.record').innerText(),/Paratopotype/);
  assert.ok(await el('.record a[href*="4082717"]').count());
  await search('P133796',1);assert.match(await el('.report').innerText(),/nominate type locality/);
  assert.match(await el('.report').innerText(),/Review of 61 skins/);
  await search('P81967',1);assert.equal(await el('.levels').innerText(),'Genus · Subspecies');
  assert.ok(await el('.record a[href*="biostor-103129"]').count());
  await search('P481',1);assert.equal(await el('.levels').innerText(),'Species');
  assert.ok(await el('.record [data-go="P480"]').count());
  await search('P166997',1);assert.ok(await el('.record [data-go="A4506"]').count());
  assert.match(await el('.report').innerText(),/Further evidence needed/);
  assert.equal(await el('.levels').innerText(),'—');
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
  assert.equal(p.url(),url+'?record=P57348');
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
  await click('#context button');await count(stats.defaultRecords);
  for(const q of ['Vireo swainsoni','2026-021','Carpenter 2022','Warbling Vireo','Carriker Venezuela']){
    await search(q);assert.ok(await el('#records > details').count(),q);
  }
  await search('xx-no-such-bird-xx',0);await click('#clearEmpty');
  for(const w of [1024,915,768,681,390,360,320]){
    await p.setViewportSize({width:w,height:930});
    await fits(w,'home');if(w===390)await screenshot('mobileall');
    if(w===320){await click('#openIndex');assert.ok(await el('#library').evaluate(e=>e.scrollWidth===e.clientWidth));await p.keyboard.press('Escape')}
    await choose('link','placed29',2);await fits(w,'placements from 29');
    await choose('link','lakejays',7);await fits(w,'Lake County jays');
    await choose('link','placed35',6);await fits(w,'placements from 35');
    await choose('link','placed39',4);await fits(w,'three collecting years');
    assert.equal(await el('#histogram button').count(),3);
    await click('#clear');
    await search('P165502',1);await fits(w,'species change');assert.ok(await el('.taxon.new .common').isVisible());
    await search('P73093',1);await fits(w,'three changes');
    await search('P171378',1);await fits(w,'multiple ranks');if(w===390)await screenshot('ranks-mobile');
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
  if(process.argv.includes('--all')){
    await csv(stats.defaultRecords,'named');
    await click('#more');await choose('visibility','',stats.records);await csv(stats.records);
  }
  await p.goto(url+'#sources');await p.reload();
  await el('.record').first().waitFor({state:'attached'});
  await count(stats.defaultRecords,'Direct sources link');
  assert.deepEqual(errors,[]);
  console.log('Offline filters, cross-links, literature, navigation, CSV and layout checks passed');
}finally{
  if(errors.length)console.error(errors.slice(0,4));
  await browser.close();
}
