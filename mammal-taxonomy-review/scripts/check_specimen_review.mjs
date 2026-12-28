// Exercise the offline viewer through the same file URL that opens from Explorer.
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {chromium} from 'playwright';

const url=new URL('../review/index.html',import.meta.url).href;
const browser=await chromium.launch({headless:true,...(existsSync(chromium.executablePath())?{}:{channel:'msedge'})});
try{
 const p=await browser.newPage({viewport:{width:1280,height:860}});
 const errors=[],requests=[];
 const savePreview=async name=>{
   if(process.argv.includes('--preview'))await p.screenshot({path:'.work/B026/'+name+'.png'});
 };
 p.on('pageerror',e=>errors.push(e.message));
 p.on('request',r=>{if(!r.url().startsWith('file:'))requests.push(r.url())});
 p.setDefaultTimeout(6000);
 await p.goto(url);
 const count=async(n,g)=>{
  const text=n.toLocaleString('en-US')+' record'+(n===1?'':'s');
  await p.waitForFunction(t=>document.getElementById('count').innerText.startsWith(t+' ·'),text)
    .catch(async()=>assert.fail('Expected '+text+' got '+await p.locator('#count').innerText()));
  const s=(await p.locator('#count').innerText()).replace(/ · [0-9,]+ comparisons?/,'');
  if(g!==undefined)assert.equal(s,text+' · '+g.toLocaleString('en-US')+' identification group'+(g===1?'':'s'));
 };
 const pick=(k,v)=>p.selectOption('#'+k,v);
 const checkWording=async selector=>{
   const bad=await p.locator(selector).evaluateAll(nodes=>nodes.flatMap(n=>[...n.textContent.matchAll(/\bB0\d{2}\b|CMVP-B\d+-|curator review/gi)].map(m=>m.input.slice(Math.max(0,m.index-20),m.index+45))));
   assert.deepEqual(bad.slice(0,3),[]);
 };
 const reset=async()=>{await p.click('#clear');await count(66463,4128)};
 await count(66463,4128);
 assert.equal(await p.locator('.record').count(),50);
 await savePreview('all');
 assert.equal(await p.isChecked('#consolidate'),true);
 assert.equal(await p.innerText('#count'),'66,463 records · 7,374 comparisons · 4,128 identification groups');
 const optionFor=async(id,value)=>p.locator('#'+id+' option[value="'+value+'"]');
 const assertMenu=async(id,v,label)=>assert.equal(await (await optionFor(id,v)).textContent(),label);
 await assertMenu('type','yes','Holotype (336)');
 await assertMenu('changeLevel','Family','Family (3,110)');
 await p.fill('#search','CMI-710874269726eb4ab2ea');await count(38,1);
 assert.equal(await p.locator('.record').count(),1);
 assert.equal(await p.innerText('.record .age'),'3 ages');
 assert.equal(await p.locator('.record .taxon').innerText(),'Cainotherium commune');
 await assertMenu('age','epoch|Oligocene','Oligocene (33)');
 await assertMenu('material','Jaws','Jaws (33)');
 assert.ok(await (await optionFor('type','yes')).evaluate(el=>el.hidden&&el.disabled&&el.textContent.endsWith('(0)')));
 await pick('age','epoch|Oligocene');await count(33,1);
 await assertMenu('material','Jaws','Jaws (28)');
 await pick('material','Jaws');await count(28,1);
 await assertMenu('age','epoch|Miocene','Miocene (4)');
 await assertMenu('material','Skulls','Skulls (3)');
 await assertMenu('order','ARTIODACTYLA','Artiodactyla (28)');
 await assertMenu('family','CAINOTHERIIDAE','Cainotheriidae (28)');
 await p.click('#histogram [data-i="6"]');await count(28,1);
 await p.waitForFunction(()=>document.querySelector('option[value="epoch|Miocene"]').disabled);
 await assertMenu('age','epoch|Miocene','Miocene (0)');
 await p.click('#allTime');await pick('material','');await pick('age','');await count(38,1);
 await p.locator('.record > summary').focus();await p.keyboard.press('Enter');
 await p.waitForSelector('[data-member]');assert.equal(await p.locator('[data-member]').count(),38);
 assert.ok(!/record=|specimen=/.test(p.url()));
 await p.locator('#results').evaluate(e=>e.scrollIntoView());
 await savePreview('consolidated');
 await p.fill('.find-number','CM 2261');
 assert.equal(await p.locator('[data-member]:visible').count(),1);
 await p.locator('[data-member]:visible').focus();await p.keyboard.press('Enter');
 await p.waitForSelector('.member-detail .rowfoot');
 assert.match(p.url(),/[?#](record|specimen)=2261$/);
 assert.equal(await p.locator('.member-detail .globe').getAttribute('href'),'https://cmbirds.org/atlas/paleo?layer=paleontology-jaw&record=2261');
 assert.equal(await p.locator('.member-detail .rowfoot a').first().getAttribute('href'),'?record=2261');
 await p.click('[data-close-member]');assert.ok(!/record=|specimen=/.test(p.url()));
 await p.fill('.find-number','');await p.click('[data-copy-numbers]');
 await p.waitForFunction(()=>/Copied 38|Select and copy/.test(document.querySelector('.member-hint').textContent));
 await p.uncheck('#consolidate');await count(38,1);assert.equal(await p.locator('.record').count(),38);
 await p.check('#consolidate');await p.click('.record > summary');assert.equal(await p.locator('.record').count(),1);
 for(const width of [390,320,768,1280]){
   await p.setViewportSize({width,height:850});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Grouped layout '+width);
   if(width===390){await p.locator('#results').evaluate(e=>e.scrollIntoView());await savePreview('consolidated-phone')}
 }
 await reset();await p.click('[data-view=teethcasts]');await count(7,6);await p.click('#expand');
 assert.equal(await p.locator('.trace-study .proposal:has-text("Pending approval")').count(),7);
 assert.equal(await p.locator('.trace-study table').count(),7);
 assert.equal(await p.locator('.trace-study li a[href^="https://"]').count(),40);
 await checkWording('.trace-study');
 await pick('filter','trace:Jaw position');await count(2,1);
 assert.equal(await p.locator('.record').count(),2);
 await p.click('.tabs [data-view=all]');await count(2,1);
 await assertMenu('filter','trace:Type citation','Type citation (1)');
 await reset();await p.fill('#search','CM 12005');await count(1,1);
 await p.waitForSelector('.record[open] .trace-study');
 assert.match(await p.innerText('.badges'),/Type comparison\s*Agreement/);
 assert.match(await p.innerText('.change-note'),/Ischyromyidae.*Eutypomyidae/s);
 assert.match(await p.innerText('.trace-study'),/CM 9951/);
 await p.locator('.record').evaluate(e=>e.scrollIntoView());await savePreview('janimus');
 await reset();

 assert.equal(await p.locator('script#specimen-links').count(),1);
 const recordOpened=async(cat,sid,suffix='')=>{
   await count(1,1);
   const row=p.locator('.record[open] .rowfoot');
   await row.waitFor({state:'visible'});
   assert.ok((await row.innerText()).includes(sid));
   assert.equal(await row.locator('a:first-of-type').getAttribute('href'),'?record='+cat+suffix);
 };
 for(const q of ['?37','?CM37','?record=37','#CMVP-1271928605']){
   await p.goto(url+q);await recordOpened('37','CMVP-1271928605');
 }
 await p.goto(url+'?1159');const choices=p.locator('dialog.specimen-picker a');
 await choices.first().waitFor({state:'visible'});
 assert.deepEqual((await choices.evaluateAll(all=>all.map(a=>a.getAttribute('href')))).sort(),
   ['?record=1159&gbif=1271929670','?record=1159&gbif=1271968507']);
 await p.locator('dialog.specimen-picker a[href$="1271968507"]').click();
 await recordOpened('1159','CMVP-1271968507','&gbif=1271968507');
 await p.goto(url+'?record=1159&gbif=1271929670');
 await recordOpened('1159','CMVP-1271929670','&gbif=1271929670');
 await p.goto(url+'?record=37&gbif=1271968507');
 await p.waitForSelector('dialog.specimen-picker h2:has-text("Specimen not found")');
 await p.click('dialog.specimen-picker button');
 await p.goto(url);await count(66463,4128);
 await p.fill('#search','CM 37');await recordOpened('37','CMVP-1271928605');
 assert.ok(/[?&#](?:record|specimen)=37(?:&|$)/.test(p.url()),p.url());
 await reset();
 assert.deepEqual(await p.locator('.filters select').evaluateAll(els=>els.map(x=>x.id)),['type','status','changeLevel','material','filter','age']);
 for(const id of ['status','material','filter'])assert.ok(await p.locator('#'+id).isVisible());
 for(const id of ['group','order','family'])assert.ok(await p.locator('#'+id).isHidden());
 for(const [key,n,g] of [['any',5683,606],['Order',401,70],['Family',3110,263],['Subfamily',2,2],['Genus',2121,267],
    ['Species',673,158],['Subspecies',25,8],['Higher placement',1,1],['Record type',1,1],['Qualifier',2,1],['Multiple ranks',638,152]]){
   await pick('changeLevel',key);await count(n,g);
   const labels=await p.locator('.record>summary .change-level span').allTextContents();
   assert.ok(labels.length && labels.every(t=>key==='any'?!!t:key==='Multiple ranks'?t.includes(' · '):t.split(' · ').includes(key)),key);
 }
 await pick('status','Proposed change');await count(634,151);
 await p.click('[data-sort=change]');
 const sorted=async()=>await p.locator('.record>summary .change-level span').allTextContents();
 const ordered=await sorted(),cmp=new Intl.Collator('en',{numeric:true,sensitivity:'base'}).compare;
 assert.deepEqual(ordered,[...ordered].sort(cmp));
 await p.focus('[data-sort=change]');await p.keyboard.press('Enter');
 const reversed=await sorted();
 assert.deepEqual(reversed,[...reversed].sort((a,b)=>cmp(b,a)));assert.notDeepEqual(reversed,ordered);
 await p.locator('.record>summary').first().click();
 await p.locator('.change-note').waitFor({state:'visible'});
 assert.ok(await p.locator('.change-note dt').count()>1);
 await checkWording('.change-note');
 await p.locator('.record[open]').scrollIntoViewIfNeeded();await savePreview('ranks');
 await reset();
 await p.click('[data-sort=change]');assert.equal(await p.locator('.record>summary .change-level.empty').count(),0);
 await p.click('[data-sort=change]');assert.equal(await p.locator('.record>summary .change-level.empty').count(),0);
 await reset();
 await p.click('[data-view=pronghorn]');await count(37,1);
 await pick('changeLevel','Genus');await count(37,1);await p.locator('.record>summary').first().click();
 assert.match(await p.locator('.change-note').innerText(),/Merycodus.*Cosoryx/s);
 assert.ok(await (await optionFor('changeLevel','Species')).evaluate(el=>el.hidden&&el.disabled&&el.textContent.endsWith('(0)')));await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#castmodels"]');await count(6,5);
 assert.equal(await p.locator('.record>summary .badges:has-text("Strong lead")').count(),4);
 assert.equal(await p.locator('.record>summary .badges:has-text("Possible lead")').count(),2);
 await p.click('#expand');await checkWording('.cast-source');
 assert.equal(await p.locator('.cast-source .proposal:has-text("Pending approval")').count(),6);
 assert.equal(await p.locator('.cast-source ol a[href^="https://"]').count(),35);
 assert.equal(await p.locator('.cast-source .compare a[href^="#CMVP-"]').count(),8);
 assert.equal(await p.locator('.cast-source dl dt').count(),19);
 assert.equal(await p.locator('.cast-source:has-text("Unconfirmed")').count(),6);
 for(const match of ['UCMP 63025 · MNHN MP12','Paris N.P. 10 · possible link','ANSP 10656','USNM 264303','UW 12566','F:AM 27530'])
   assert.equal(await p.locator('.cast-source').filter({hasText:match}).count(),1,match);
 await p.locator('.cast-source .skull-plate summary').click();
 assert.deepEqual(await p.locator('.cast-source .skull-plate figure img').evaluate(async i=>{
   await i.decode();return [i.naturalWidth,i.naturalHeight,i.src.startsWith('data:image/webp;base64,')]}),[1497,1086,true]);
 if(process.argv.includes('--preview'))await p.locator('.cast-source .skull-plate').screenshot({path:'.work/B026/leidy-preview.png'});
 await pick('filter','cast:Strong lead');await count(4,3);
 await pick('filter','cast:Possible lead');await count(2,2);
 await reset();
 await pick('filter','cast:Strong lead');await count(4,3);
 await reset();
 await p.goto(url+'#CMVP-CS-1271940960');await count(1,1);
 await p.locator('.cast-source').waitFor({state:'visible'});
 assert.match(await p.locator('.cast-source').innerText(),/six versus five/);
 assert.equal(await p.locator('.cast-source a[href$="Campichii-Millette.jpg"]').count(),2);
 if(process.argv.includes('--preview'))await p.locator('.cast-source').screenshot({path:'.work/B026/palate.png'});
 await p.setViewportSize({width:360,height:830});
 await p.goto(url+'#castmodels');await count(6,5);await p.click('#expand');
 await p.locator('.cast-source details').evaluateAll(nodes=>nodes.forEach(n=>n.open=true));
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&
     [...document.querySelectorAll('.cast-source')].every(el=>el.scrollWidth<=el.clientWidth+1)),'Cast details on phone');
 await p.setViewportSize({width:1280,height:860});
 for(const sid of ['1271928559','1271928573','1271940810']){
   await p.goto(url+'#CMVP-'+sid);await count(1,1);
   await p.locator('.rhino-context').waitFor({state:'visible'});
   assert.equal(await p.locator('.change-note').count(),0);
   assert.equal(await p.locator('.record dt:has-text("Proposed")').count(),0);
   assert.match(await p.locator('.family-context').innerText(),/No group name change proposed/);
   assert.equal(await p.locator('dt:has-text("Family already recorded") + dd').innerText(),'Rhinocerotidae');
   assert.match(await p.locator('.rhino-context').innerText(),/front teeth/);
 }
 await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#conflictreview"]');await count(10,7);
 assert.equal(await p.locator('[data-view=conflictreview]').getAttribute('aria-pressed'),'true');
 await savePreview('conflict-filter');
 for(const [label,n,g] of [['Name proposal',2,1],['Published referral',3,3],['Number check',1,1],['Tooth position',2,1],['Cast lead',2,2]]){
   await pick('filter','conflict:'+label);await count(n,g);
   assert.ok((await p.locator('.record .badges').allTextContents()).every(x=>x===label));
 }
 await pick('filter','');await count(10,7);
 await pick('changeLevel','Multiple ranks');await count(2,1);
 await pick('changeLevel','');await count(10,7);await p.click('#expand');
 const revised=p.locator('.conflict-study');
 await checkWording('.conflict-study');
 assert.equal(await revised.count(),10);
 for(const [n,gbif] of Object.entries({'38674':'1271965971','38682':'1271966020','91654':'4455687229','91674':'4455687151','91677':'4455687134'})){
   const specimen=p.locator('.record[open]').filter({has:p.locator('summary .cat',{hasText:'CM '+n})});
   const url=await specimen.locator('.review-links a').evaluate(a=>a.href);
   assert.equal(url,'https://cmbirds.org/research/vp/literature/?record='+n+'&gbif='+gbif);
 }
 assert.equal(await revised.locator('.proposal:has-text("Pending approval")').count(),10);
 assert.equal(await revised.locator('.proposal:has-text("Evidence note only")').count(),8);
 assert.equal(await revised.locator('table').count(),10);
 assert.equal(await revised.locator('li a[href^="https://"]').count(),51);
 assert.equal(await revised.locator('a[href*="5054400807"]').count(),1);
 assert.equal(await revised.locator('.proposal:has-text("Walshina")').count(),2);
 assert.equal(await revised.locator('.proposal:has-text("Earlier proposal")').count(),4);
 assert.equal(await p.locator('.record[open] .family-study:visible').count(),0);
 for(const n of ['CMVP-1271931748','CMVP-1271931742']){
   const fig=p.locator('[data-specimen='+n+'] .conflict-study .skull-plate');
   await fig.locator('summary').click();
   await fig.locator('figure img').evaluate(el=>el.decode());
   assert.ok(await fig.locator('figure img').evaluate(el=>el.naturalWidth>800&&el.src.startsWith('data:image/jpeg;')));
   if(process.argv.includes('--preview'))await fig.screenshot({path:'.work/B026/'+n+'-art.png'});
 }
 for(const width of [320,390,768,1280]){
   await p.setViewportSize({width,height:850});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1 &&
     [...document.querySelectorAll('.conflict-study,.conflict-study table,.record>summary')].every(el=>el.scrollWidth<=el.clientWidth+1)),'Recheck on '+width);
   if([390,1280].includes(width)&&process.argv.includes('--preview')){
     await p.locator('[data-specimen=CMVP-1271956566] .conflict-study').screenshot({path:'.work/B026/badwater-'+width+'.png'});
   }
 }
 await reset();await pick('filter','conflict:all');await count(10,7);
 await p.goto(url+'?record=15799');await recordOpened('15799','CMVP-1271944429');
 assert.match(await revised.innerText(),/Walshina shifrae/);
 await p.goto(url+'#CMVP-1271956566');await recordOpened('29005','CMVP-1271956566');
 assert.match(await revised.innerText(),/Sand Quarry/);
 await reset();await pick('filter','conflict:all');await count(10,7);await p.fill('#search','Walshina');await p.waitForFunction(()=>document.querySelector('#count').innerText.startsWith('2 records'));
 await count(2,1);
 await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#familyreview"]');await count(784,66);
 assert.equal(await p.locator('[data-view=familyreview]').getAttribute('aria-pressed'),'true');
 for(const [label,n,g] of [['Name proposal',5,1],['Cast lead',2,2],['Number check',1,1],['Tooth position',2,1],['Published referral',3,3],['Numbered evidence',33,5],['Follow-up',25,9],['Group evidence',713,58]]){
   await pick('filter','family:'+label);await count(n,g);await p.click('#expand');await checkWording('.family-study');
   assert.equal(await p.locator('.family-study').count(),Math.min(n,50));
   if(label==='Name proposal'){
     assert.equal(await p.locator('.family-study .proposal:has-text("Hemiacodon gracilis")').count(),2);
     const main=p.locator('.family-study:visible li:has-text("Main comparison") a');
     assert.equal(await main.count(),3);
     assert.equal(await main.and(p.locator('[href="https://doi.org/10.1016/j.jhevol.2012.03.010"]')).count(),2);
     assert.equal(await main.filter({hasText:"Tornow (2005)"}).count(),1);
     assert.deepEqual(await p.locator('.record[open]').evaluateAll(a=>a.map(e=>e.dataset.specimen).sort()),['CMVP-1271944429','CMVP-1271956566','CMVP-1271962260','CMVP-1271962295','CMVP-1271962296']);
     assert.equal(await p.locator('.change-level:has-text("Specimen only")').count(),5);
     assert.equal(await p.locator('.family-study .proposal:has-text("Omomys sp.")').count(),1);
     assert.equal(await p.locator('[data-specimen=CMVP-1271962260] .change-level span').innerText(),'Genus');
     assert.ok(await p.locator('.change-level small').evaluateAll(notes=>notes.every(el=>
       el.getBoundingClientRect().top>=el.previousElementSibling.getBoundingClientRect().bottom-1)),'Separate the scope from the rank on desktop');
     await savePreview('five-proposals');
   }else if(label==='Cast lead'){
     assert.equal(await p.locator('.family-study:has-text("AMNH 7333")').count(),1);
     assert.equal(await p.locator('.family-study:has-text("AMNH 12933")').count(),1);
   }else if(label==='Tooth position'){
     assert.equal(await p.locator('.conflict-study:has-text("lower first or second molars")').count(),2);
   }
 }
 await pick('filter','');await count(784,66);
 await pick('changeLevel','Species');await count(4,1);await pick('changeLevel','Genus');await count(5,1);
 assert.ok(await (await optionFor('changeLevel','Family')).evaluate(el=>el.hidden&&el.disabled&&el.textContent.endsWith('(0)')));
 await reset();await pick('filter','family:all');await count(784,66);
 await p.goto(url+'?record=26');await count(1,1);
 await p.locator('.family-study').waitFor();assert.match(await p.locator('.family-study').innerText(),/lower molar.*Chadronian/s);
 await p.locator('.family-study').scrollIntoViewIfNeeded();await savePreview('family-rhino');
 for(const width of [320,390,768,1280]){
   await p.setViewportSize({width,height:840});
   await p.goto(url+'?record=34804');await p.locator('.family-study .proposal').waitFor();
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1 &&
      [...document.querySelectorAll('.family-study,.record>summary')].every(el=>el.scrollWidth<=el.clientWidth+1)),'Family proposal on '+width);
   if(width===390){await p.locator('.family-study').scrollIntoViewIfNeeded();await savePreview('family-phone')}
 }
 await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#specimenevidence"]');await count(7,5);
 await p.click('#expand');await checkWording('.evidence-note');
 assert.equal(await p.locator('.evidence-note .proposal:has-text("Pending approval")').count(),7);
 assert.equal(await p.locator('.evidence-note ol a[href^="https://"]').count(),43);
 assert.equal(await p.locator('.evidence-note .compare a[href^="#CMVP-"]').count(),23);
 assert.equal(await p.locator('.evidence-note:has-text("4.54 mm")').count(),1);
 assert.equal(await p.locator('.evidence-note:has-text("FAM 65252")').count(),2);
 assert.equal(await p.locator('.evidence-note:has-text("UF 243697")').count(),2);
 assert.equal(await p.locator('.evidence-note:has-text("CM 21245")').count(),1);
 assert.equal(await p.locator('.evidence-note:has-text("third lobe")').count(),1);
 await p.goto(url+'#CMVP-XF-1271940558');await count(1,1);
 assert.match(await p.locator('.evidence-note').innerText(),/AMNH 18253 remains a plausible model/);
 assert.equal(await p.locator('.evidence-note .compare a:has-text("11749")').count(),1);
 if(process.argv.includes('--preview'))await p.locator('.evidence-note').screenshot({path:'.work/B026/frick.png'});
 await reset();
 for(const width of [1151,911,768,681,390,320]){
   await p.setViewportSize({width,height:840});
   await pick('changeLevel','Multiple ranks');await count(638,152);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Change level filter at '+width);
   if(width===390){
     await p.click('[data-sort=change]');await p.locator('.record>summary').first().click();
     await p.locator('.change-note').waitFor({state:'visible'});
     await p.locator('.head').evaluate(node=>node.scrollIntoView());
     await savePreview('ranks-phone');
   }
 }
 await p.setViewportSize({width:1280,height:860});await reset();
 for(const [k,n] of [['Supported',88],['Partial',13],['Index match',1]]){
   await pick('filter','current:'+k);await count(n);
   assert.ok((await p.locator('.record .badges').allTextContents()).every(x=>x===k));
 }
 await pick('filter','');await count(66463,4128);
 await pick('material','Teeth');await count(43436,2153);await pick('material','');
 await pick('status','Proposed change');await count(5678,605);await reset();

 await p.click('#guide-open');assert.ok(await p.locator('#guide').isVisible());
 await checkWording('#guide');
 assert.match(await p.innerText('#guide'),/For 100, the main evidence was digitized publication text.*For 57, we reassessed/);
 await p.keyboard.press('Escape');assert.ok(await p.locator('#guide').isHidden());
 await reset();await p.click('.tabs [data-view="types"]');await count(336,332);
 const seen=new Set();
 for(let i=0;i<7;i++){
   if(i)await p.click('#navTop [data-go="1"]');
   await p.click('#expand');
   await checkWording('.record');
   const values=await p.locator('.record').evaluateAll(rows=>rows.map(r=>[r.id,r.open,
    r.querySelector('.rowfoot .outlink.globe:last-child')?.href,r.querySelector('.report .box:not(.specific) h3')?.textContent]));
   for(const [id,open,href,heading] of values){
     assert.match(id,/^CMVP-B0(09|10)-T\d{4}$/);assert.ok(open);assert.match(href,/^https:\/\//);
     assert.match(heading,/Holotype comparison/);seen.add(id);
   }
 }
 assert.equal(seen.size,336);
 assert.equal([...seen].filter(k=>k.startsWith('CMVP-B010')).length,157);
 const followTab=async(k,n)=>{await p.click('#followSets [data-view="'+k+'"]');await count(n)};
 await p.click('.tabs [data-view="followup"]');await count(95);
 const checks=new Set();
 let citations=0,related=0;
 async function readChecks(){
   await p.click('#expand');
   const items=await p.locator('.record').evaluateAll(rows=>rows.map(r=>{
     const box=r.querySelector('.report .follow-report');
     return [box.dataset.finding,box.textContent,box.querySelectorAll('ol a[href^="https://"]').length,
       box.querySelectorAll('.compare a[href^="#CMVP-"]').length,r.querySelector('.badges .chip').textContent,
       box.querySelector('h3 .chip').textContent];
   }));
   for(const [id,text,refs,links,list,result] of items){
     assert.match(id,/^CMVP-B01[12345]-F\d{4}$/);assert.match(text,/Pending approval/);assert.equal(list,result);
     assert.ok(!checks.has(id)&&refs>0);checks.add(id);citations+=refs;related+=links;
   }
 }
 await readChecks();await p.click('#navTop [data-go="1"]');await readChecks();
 assert.equal(checks.size,95);
 for(const [view,n,stats] of [['followup',95,[82,1,12,0]],['issues',56,[47,0,9,0]],['unresolved',35,[31,1,3,0]],
     ['paratypes',4,[4,0,0,0]],['moretypes',7,[6,0,1,0]]]){
   await followTab(view,n);
   if(view==='moretypes')await readChecks();
   const labels=['Supported','Index match','Partial','Still open'];
   for(const [i,c] of stats.entries()){
     if(!c)continue;
     await pick('outcome',labels[i]);await count(c);
     assert.ok((await p.locator('.record .badges').allTextContents()).every(v=>v===labels[i]));
   }
 }
 assert.deepEqual([checks.size,citations,related],[102,264,222]);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B012')).length,23);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B013')).length,13);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B014')).length,6);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B015')).length,22);
 await p.click('#expand');assert.match(await p.innerText('.follow-report'),/47943.*right jaw/);
 await followTab('literature',64);await count(64,63);
 for(const width of [320,375,680,768,891,1024,1280]){
   await p.setViewportSize({width,height:850});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px literature layout');
 }
 for(const [earlier,n,stats] of [['Index match',22,[21,1,0,0]],['Partial',33,[24,0,9,0]],['Still open',9,[6,0,3,0]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);await p.click('#expand');
   // Two formerly open cases were partial by the next assessment.
   assert.equal(await p.locator('.record .earlier-report').count(),n+({22:21,33:56,9:14})[n]);
   assert.equal(await p.locator('.record .report h3:has-text("Literature review")').count(),n);
   assert.equal(await p.locator('.rowfoot a[href^="?record="]').count(),n);
   if(n===22)assert.equal(await p.locator('.follow-report:has(a[href^="https://doi.org/"])').count(),22);
   for(const [j,v] of ['Supported','Index match','Partial','Still open'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await p.goto(url+'#literature');await count(64);
 await p.fill('#search','CM 71442');await count(1,1);
 assert.equal(await p.innerText('.badges .chip'),'Supported');
 await p.fill('#search','');await count(64);
 await pick('outcome','Index match');await count(1);
 assert.match(await p.innerText('.cat'),/89403/);
 await followTab('evidence',41);await count(41,40);
 await p.click('#expand');
 assert.equal(await p.locator('.record .earlier-report').count(),132);
 assert.equal(await p.locator('.report h3:has-text("Evidence review")').count(),41);
 assert.equal(await p.locator('.follow-report ol a[href^="https://"]').count(),122);
 assert.equal(await p.locator('.follow-report .compare a').count(),124);
 await checkWording('#list');
 for(const [need,n] of [['Assess proposal',28],['Original publication',3],['Specimen or label',4],['Field records',5],['Competing interpretations',1]]){
   await pick('need',need);await count(n);
 }
 for(const [earlier,n,stats] of [['Index match',8,[7,1,0,0]],['Partial',28,[19,0,9,0]],['Still open',5,[2,0,3,0]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);
   assert.equal(await p.inputValue('#need'),'');
   for(const [j,v] of ['Supported','Index match','Partial','Still open'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await pick('outcome','');await pick('need','Assess proposal');await count(2);
 assert.deepEqual((await p.locator('.cat').allTextContents()).map(x=>x.replace('Holotype','').trim()),['CM 725 A','CM 9353']);
 await p.click('#guide-open');await p.click('#guide a[href="#sources"]');await count(28,27);
 await savePreview('sources');
 await p.click('#expand');
 assert.equal(await p.locator('.record .earlier-report').count(),106);
 assert.equal(await p.locator('.report h3:has-text("Source review")').count(),28);
 assert.equal(await p.locator('.follow-report ol a[href^="https://"]').count(),84);
 assert.equal(await p.locator('.follow-report .compare a').count(),99);
 assert.equal(await p.locator('.follow-report a[href^="https://www.jstor.org/action/doBasicSearch"]').filter({hasText:'Search JSTOR for'}).count(),3);
 await checkWording('#list');
 for(const [need,n] of [['Assess proposal',15],['Original publication',3],['Specimen or label',4],['Field records',5],['Competing interpretations',1]]){
   await pick('need',need);await count(n);
 }
 for(const [earlier,n,stats] of [['Index match',7,[6,1,0,0]],['Partial',17,[8,0,9,0]],['Still open',4,[1,0,3,0]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);
   for(const [j,v] of ['Supported','Index match','Partial','Still open'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await followTab('publications',22);await count(22,21);
 await savePreview('publications');
 await p.click('#expand');await checkWording('#list');
 assert.equal(await p.locator('.record .earlier-report').count(),88);
 assert.equal(await p.locator('.follow-report h3:has-text("Publication checks")').count(),22);
 assert.equal(await p.locator('.follow-report .compare a').count(),83);
 assert.equal(await p.locator('.follow-report ol a[href^="https://"]').count(),66);
 for(const [earlier,n,stats] of [['Index match',6,[5,1,0]],['Partial',15,[4,0,11]],['Still open',1,[0,0,1]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);
   for(const [j,v] of ['Supported','Index match','Partial'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await p.goto(url+'#CMVP-B015-F0060');await p.waitForSelector('.record[open] .follow-report:has-text("right lower jaw")');
 await p.goto(url+'#CMVP-B014-F0061');await p.waitForSelector('.record[open] .follow-report:has-text("Prothero")');
 assert.equal(await p.locator('.follow-report a[href="https://www.jstor.org/stable/1305171"]').count(),1);
 assert.equal(await p.locator('.record .earlier-report').count(),3);
 await p.goto(url+'#sources');await count(28,27);
 await p.fill('#search','CMVP-B014-F0057');await count(1,1);await p.waitForSelector('.record[open] .follow-report:has-text("9253")');
 await p.goto(url+'#CMVP-B013-F0025');await p.waitForSelector('.record[open] .follow-report');
 assert.match(await p.innerText('.follow-report'),/AMNH FM 105378/);
 assert.doesNotMatch(await p.textContent('.record[open]'),/MCZ VPM 8622 is a cast/);
 await p.goto(url+'#CMVP-1271978313');await p.waitForSelector('.follow-report:has-text("Korth")');
 assert.equal(await p.locator('.follow-report a[href="https://www.jstor.org/stable/30126378"]').count(),1);
 await p.click('#guide-open');await p.click('#guide a[href="#evidence"]');await count(41,40);
 await p.fill('#search','McKenna, Robinson and Taylor');await count(1,1);
 assert.match(await p.innerText('.cat'),/12061/);
 for(const id of ['CMVP-B011-F0082','CMVP-B012-F0082','CMVP-1271991841']){
   await p.goto(url+'#'+id);await p.waitForSelector('.record[open] .cat:has-text("71442")');
   assert.match(await p.innerText('.record[open] .follow-report'),/Supported/);
   assert.equal(await p.locator('.record[open] .rowfoot a:first-of-type').getAttribute('href'),'?record=71442');
 }
 await p.click('.record[open] .fold:has(.earlier-report) > summary');
 assert.match(await p.innerText('.earlier-report'),/Still open/);
 await p.goto(url+'#issues');await count(56,56);
 await p.click('#guide-open');await p.click('#guide a[href="#literature"]');await count(64,63);
 await p.goto(url+'#followup');await count(95);
 await pick('type','no');await count(4);
 await reset();await p.fill('#search','CMVP-B011-F0054');await count(1);
 await p.waitForSelector('.record[open] .follow-report');
 assert.match(await p.innerText('.follow-report'),/84658.*84662/);
 await p.click('.follow-report .compare a');await p.waitForSelector('.record[open] .cat:has-text("84658")');
 await p.click('.crosslinks a:has-text("84662")');await p.waitForSelector('.record[open] .cat:has-text("84662")');
 await p.goto(url+'#CMVP-B011-F0095');await p.waitForSelector('.record[open] .follow-report:has-text("ultimus")');
 assert.match(await p.innerText('.follow-report .compare'),/11801 A/);
 await p.click('#guide-open');await p.click('#guide a[href="#CMVP-1272002442"]');
 await p.waitForSelector('.record[open] .cat:has-text("84662")');assert.ok(await p.locator('#guide').isHidden());
 await reset();await p.click('.tabs [data-view="types"]');await count(336,332);
 await p.click('[data-view="new"]');await count(157,157);
 await p.click('[data-view="links"]');await count(10,9);
 await p.click('#expand');assert.equal(await p.locator('.report .box.specific:not(.follow-report) a[href^="#CMVP"]').count(),10);
 await p.click('.tabs [data-view="ages"]');await count(95,20);
 await p.click('[data-view="turolian"]');await count(90);
 await p.click('[data-view="caravaca"]');await count(5);await p.click('#expand');
 assert.equal(await p.locator('.entry:has-text("EARLY RUSCINIAN OR LATE TUROLIAN")').count(),5);
 assert.equal(await p.locator('.report .specific:has-text("Utrecht gift register")').count(),5);
 assert.equal(await p.locator('.report .specific a[href="https://doi.org/10.1016/j.palaeo.2006.03.013"]').count(),5);
 await p.click('[data-view="moreages"]');await count(235,107);
 await p.click('[data-view="identity"]');await count(1,1);
 await p.click('#expand');assert.match(await p.locator('.report').innerText(),/Permian/);
 await reset();await pick('age','museum3|TUROLIAN');await count(90);
 await reset();await pick('age','stage|Turonian');await count(95,20);
 await pick('type','yes');await count(1,1);await p.click('#expand');
 assert.match(await p.locator('.report').innerText(),/Holotype comparison/);
 assert.match(await p.locator('.report').innerText(),/Age review/);
 await reset();await p.click('.tabs [data-view="types"]');
 await p.click('[data-view="review"]');
 for(const [v,n,g] of [['Needs review',28,27],['Agreement',71,70],['Partial match',47,47],['Discrepancy',33,33]]){
   await pick('filter',v);await count(n,g);
 }
 assert.ok(await (await optionFor('filter','none')).evaluate(el=>el.hidden&&el.disabled&&el.textContent.endsWith('(0)')));await reset();await pick('filter','none');await count(66127);
 await pick('filter','current:Index match');await count(1);
 await reset();await pick('type','yes');await count(336,332);
 await p.click('#more');
 for(const id of ['group','order','family'])assert.ok(await p.locator('#'+id).isVisible());
 await pick('order','PRIMATES');await pick('family','OMOMYIDAE');await pick('age','epoch|Eocene');await count(13,13);
 await p.click('#group');await p.fill('#groupSearch','nettingi');await p.keyboard.press('Enter');await count(1,1);
 assert.match(await p.locator('.record').innerText(),/9426/);
 await reset();await p.click('#more');await pick('order','RODENTIA');await pick('family','CRICETIDAE');await pick('age','epoch|Pleistocene');await count(3487,137);
 await reset();await p.click('#more');await pick('rock','WHITE RIVER');await count(4781);
 await pick('rock','');await pick('formation','WIND RIVER');await count(9789);
 await pick('formation','');await pick('material','Teeth');await count(43436,2153);
 await pick('material','');await pick('status','Proposed change');await count(5678,605);
 await pick('status','');
 for(const [v,n] of [['screened',726],['nameset',753],['screenonly',64593],['exception',670],['individual',5084],['candidate',32],['cast',8],['age',95],['other',235],
                    ['period',143],['interval',47],['mixed',49],['geo',330],['extra',10],['broad',4676]]) {
   await pick('checked',v);await count(n);
   if(['age','other','period','interval','mixed','geo','extra'].includes(v)){
     assert.equal(await p.locator('.record .reviewflag').count(),Math.min(n,50));
   }
 }
 await reset();
 await p.click('#histogram [data-i="5"]');await count(28807,1667);
 await p.focus('#upper');await p.keyboard.press('ArrowRight');await count(36684,2051);
 await p.click('#allTime');await count(66463);
 const rail=await p.locator('#rail').boundingBox(),x=rail.x+11,y=rail.y+12;
 await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x+(rail.width-22)*.9,y,{steps:9});await p.mouse.up();
 await count(13763);
 await p.click('#unknown');await count(233);
 await p.click('#calendar');await count(66463);await p.click('#unknown');await count(10325);
 const yearKey=(id,y)=>p.locator('#'+id+' option').filter({hasText:new RegExp('^'+y+' ')}).getAttribute('value');
 await pick('from',await yearKey('from',1960));await pick('to',await yearKey('to',1969));await count(11876,1132);
 await reset();
 await p.fill('#search','CM 1159');await count(2,2);await p.click('#expand');
 assert.deepEqual((await p.locator('.outlink').allTextContents()).map(v=>v.trim()).sort(),['','']);
 assert.equal(await p.locator('.rowfoot .globe:last-child svg[viewBox="0 0 48 48"]').count(),2);
 assert.equal(await p.locator('.globe').first().getAttribute('aria-label'),'Open this specimen in the Paleo Atlas');
 assert.deepEqual(await p.locator('.rowfoot .globe').evaluateAll(aa=>aa.map(a=>a.href).sort()),[
   'https://cmbirds.org/atlas/paleo?layer=paleontology-teeth&record=1159&gbif=1271929670',
   'https://cmbirds.org/atlas/paleo?layer=paleontology-types&record=1159&gbif=1271968507']);
 assert.equal(await p.locator('.record .review-links a').count(),1);
 assert.equal(await p.locator('.record .review-links a').evaluate(a=>a.href),'https://cmbirds.org/research/vp/literature/?record=1159&gbif=1271968507');
 await p.fill('#search','CMVP-B009-T0053');await count(1,1);
 assert.ok(await p.locator('#CMVP-B009-T0053[open]').count());
 await p.click('.relatives');await count(3,1);
 await reset();await p.fill('#search','no_such_catalogue_entry');await count(0,0);
 await p.click('#emptyReset');await count(66463);
 await p.uncheck('#consolidate');await p.focus('#navTop select');await p.selectOption('#navTop select','1329');
 assert.equal(await p.locator('.record').count(),13);
 await p.goto(url+'#CMVP-B009-T0006');await count(1,1);
 assert.ok(await p.locator('#CMVP-B009-T0006[open]').count());
 await p.goto(url+'#CMVP-1271938652');await count(1,1);
 await p.waitForSelector('.record[open] .report:has-text("Tabrum")');
 await p.goto(url+'#CMVP-B010-T0104');await p.waitForSelector('#CMVP-B010-T0104[open] .report:has-text("figure 11")');
 await p.goto(url+'#CMVP-B010-A1271964020');await p.waitForSelector('#CMVP-B010-T0118[open] .report:has-text("Turolian")');
 await reset();
 for(const width of [320,360,375,390,430,600,680,768,900,1024,1160,1280]){
   await p.setViewportSize({width,height:820});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px page');
   assert.ok(await p.evaluate(()=>[...document.querySelectorAll('#ticks span')].every((s,i,a)=>
     !i||s.getBoundingClientRect().left>=a[i-1].getBoundingClientRect().right-1)),width+' px labels');
 }
 await p.setViewportSize({width:390,height:844});
 await savePreview('small');
 await p.click('#more');
 for(const id of ['order','family','group'])assert.ok(await p.locator('#'+id).isVisible());
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Expanded filters on mobile');
 await p.click('#more');
 await p.click('.tabs [data-view="types"]');await p.click('[data-view="new"]');await p.click('#expand');
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Expanded mobile page');
 await p.click('.tabs [data-view="followup"]');await count(95);
 await followTab('unresolved',35);await pick('outcome','Index match');await count(1);await p.click('#expand');
 await p.setViewportSize({width:320,height:844});
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Expanded follow-up phone view');
 await followTab('literature',64);await pick('earlier','Index match');await count(22);
 await pick('outcome','Supported');await count(21);await p.click('#expand');
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Expanded literature phone view');
 await followTab('evidence',41);await pick('need','Field records');await count(5);await p.click('#expand');
 await followTab('sources',28);await p.click('#expand');
 for(const width of [320,360,375,680,768,900,1141,1280]){
   await p.setViewportSize({width,height:820});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px evidence layout');
 }
 await p.click('.tabs [data-view="otherchecks"]');await count(726);
 await savePreview('otherchecks');
 await p.click('#otherSets [data-view="priority"]');await count(9);
 for(const [result,n] of [['Supported',5],['Likely',3],['Partial',1]]){
   await pick('filter','recent:'+result);await count(n);await p.click('#expand');
   assert.equal(await p.locator('.revisit').count(),n);
   await checkWording('.revisit');
   if(result==='Partial')assert.match(await p.innerText('.revisit'),/12.68/);
 }
 await pick('filter','check:Cast source');await count(1,1);
 await p.click('#expand');assert.match(await p.innerText('.check-entry'),/CM 54093/);
 assert.ok(await (await optionFor('type','yes')).evaluate(el=>el.hidden&&el.disabled&&el.textContent.endsWith('(0)')));await reset();await pick('type','yes');await count(336,332);await reset();
 await p.click('.tabs [data-view="otherchecks"]');await count(726);
 for(const [v,n] of [['Cast source',5],['Number conflict',9],['Identifier check',33],['Anatomy conflict',8],['Type series',8],['Name comparison',46],['Published qualifier',35],['Tooth position',3],['Inventory check',9],['Field number',2],['Type wording',5],['Juvenile material',58],['List comparison',505]]){
   await pick('filter','check:'+v);await count(n);await p.click('#expand');
   assert.equal(await p.locator('.check-entry').count(),Math.min(n,50));
   await checkWording('.check-entry');
 }
 await pick('filter','');
 for(const [v,n] of [['priority',9],['conflicts',17],['names',84],['badwater',68],['series',8],['identifiers',33],['priorcases',55],['unmarked',66127]]){
   await p.click('#otherSets [data-view="'+v+'"]');await count(n);
 }
 if(!await p.locator('#checked').isVisible())await p.click('#more');
 await pick('checked','screenonly');await count(64593);
 await p.goto(url+'#CMVP-N-4455687898');await p.waitForSelector('.record[open] .check-entry:has-text("TTU-P 4093")');
 await p.click('.check-entry a:has-text("54093")');await p.waitForSelector('.record[open] .cat:has-text("54093")');
 await p.goto(url+'#badwater');await count(68);
 await pick('filter','check:Name comparison');await count(5);await p.click('#expand');
 assert.match(await p.locator('.check-entry').allTextContents().then(t=>t.join(' ')),/p. 232/);
 await pick('filter','check:List comparison');await count(41);
 await pick('filter','check:Published qualifier');await count(22);
 await p.goto(url+'#conflicts');await count(17);await p.click('#expand');
 await savePreview('conflicts');
 for(const width of [320,375,600,768,1024,1280]){
    await p.setViewportSize({width,height:844});
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px other checks');
    if(width===375)await savePreview('conflict-small');
 }
 await p.click('.tabs [data-view="unresolvednames"]');await count(753,148);
 await savePreview('names');
 {
 const visited=new Set();
 let citations=0,neighbors=0;
 for(const [key,n,g] of [['numbered',50,24],['context',693,134],['castmodels',6,5],['catalogue',4,3]]){
   await p.click('#nameSets [data-view="'+key+'"]');await count(n,g);
   for(let i=0;i<Math.ceil(n/50);i++){
     if(i)await p.click('#navTop [data-go="1"]');
     await p.click('#expand');
     const findings=await p.locator('.revisit').evaluateAll(nodes=>nodes.map(x=>[x.dataset.new,
       x.querySelectorAll('ol a[href^="https://"]').length,x.querySelectorAll('.compare a[href^="#CMVP-"]').length,
       x.innerText.includes('Pending approval')]));
     await checkWording('.revisit');
     assert.equal(findings.length,Math.min(50,n-i*50));
     for(const [id,refs,links,pending]of findings){
       assert.ok(/^CMVP-(?:U|FE|SR)-\d+$/.test(id)&&pending&&refs>0&&!visited.has(id),id);
       visited.add(id);citations+=refs;neighbors+=links;
     }
   }
 }
 assert.equal(visited.size,753);
 console.log('Unresolved names',visited.size,'linked sources',citations,'links to specimens',neighbors);
 assert.equal([...visited].filter(x=>x.startsWith('CMVP-FE-')).length,412);
 assert.equal([...visited].filter(x=>x.startsWith('CMVP-SR-')).length,73);
 assert.equal(citations,1280);assert.equal(neighbors,1154);
 await p.goto(url+'#continued');await count(471,116);
 await pick('filter','recent:Class needs review');await count(1);await p.click('#expand');
 assert.match(await p.innerText('.revisit'),/tibiotarsus/);
 await pick('filter','recent:Possible cast source');await count(6,5);
 await p.click('#expand');
 assert.match(await p.locator('#list').innerText(),/Paris N\.P\. 10/);
 await p.goto(url+'#newnumbers');await count(16);
 await p.click('#expand');await checkWording('.record');
 assert.equal(await p.locator('.previous-record').count(),16);
 assert.match(await p.locator('#list').innerText(),/11,300/);
 assert.match(await p.locator('#list').innerText(),/11,335/);
 await p.goto(url+'#numbered');await count(50,24);
 await pick('filter','recent:Narrowed');await count(5);
 await p.click('#expand');await savePreview('numbered');
 await p.goto(url+'#synonyms');await count(4,1);
 await p.click('#expand');await checkWording('.revisit');
 assert.match(await p.locator('.revisit').first().innerText(),/Alexandromys oeconomus/);
 await p.goto(url+'#disagreements');await count(10);
 await p.click('#expand');await savePreview('accounts');
 assert.equal(await p.locator('.previous-record').count(),12);
 assert.match(await p.locator('#list').innerText(),/0\.95 mm/);
 const counts=[['Supported detail',2],['Likely explanation',1],['Narrowed',5],['Still open',2]];
 for(const [value,n]of counts){await pick('filter','recent:'+value);await count(n);}
 await p.goto(url+'#openaccounts');await count(2,2);await p.click('#expand');
 assert.equal(await p.locator('.previous-record').count(),4);
 assert.equal(await p.locator('.print-match').count(),2);
 assert.match(await p.innerText('#list'),/2\.13–2\.33 mm/);
 assert.match(await p.innerText('#list'),/Schlosser/);
 assert.equal(await p.locator('.revisit .catalogue-history').count(),2);
 await p.locator('.revisit details:has(.catalogue-history) summary').first().click();
 assert.match(await p.locator('.revisit .catalogue-history').first().innerText(),/urn:catalog:CM:VertPaleo:/);
 assert.ok((await p.locator('.catalogue-history a').first().getAttribute('href')).endsWith('&v=4.0'));
 await savePreview('open-accounts');
 await p.goto(url+'#reexamined');await count(71,42);
 await pick('filter','recent:Published comparison');await count(63);
 await pick('filter','recent:No external match');await count(4,3);
 await pick('filter','recent:Possible cast source');await count(4,4);await p.click('#expand');
 for(const label of ['UW 12566','USNM 264303','Plate XIII, figure 1'])assert.ok((await p.innerText('#list')).includes(label));
 await savePreview('models');
 assert.equal(await p.locator('.skull-plate').count(),2);
 assert.equal(await p.locator('.cast-source .skull-plate').count(),1);
 assert.equal(await p.locator('.test-study .skull-plate').count(),1);
 await p.goto(url+'#catalogue');await count(4,3);await p.click('#expand');await checkWording('.record');
 await p.goto(url+'#verdigre');await count(130,31);
 const ageCases=new Set();let siteComparisons=0;
 for(let j=0;j<3;j++){
   if(j)await p.click('#navTop [data-go="1"]');
   await p.click('#expand');await checkWording('.quarry-age');
   assert.equal(await p.locator('.quarry-age .catalogue-history').count(),await p.locator('.quarry-age').count());
   assert.equal(await p.locator('.quarry-age .age-caveat a[href^="https://"]').count(),4*await p.locator('.quarry-age').count());
   siteComparisons+=await p.locator('.quarry-age .index-entry a[href^="https://paleobiodb.org/"]').count();
   for(const [id,links,pending]of await p.locator('.quarry-age').evaluateAll(nodes=>nodes.map(x=>[
       x.dataset.new,x.querySelectorAll('ol a[href^="https://"]').length,x.innerText.includes('Pending approval')]))){
     assert.ok(/^CMVP-VQ-\d+$/.test(id)&&!ageCases.has(id)&&pending&&links===3,id);ageCases.add(id);
   }
 }
 assert.equal(ageCases.size,130);assert.equal(siteComparisons,99);
 await pick('filter','verd:Field series');await count(121);
 await pick('filter','verd:Numbered specimen');await count(7,2);
 await pick('filter','verd:Anatomy conflict');await count(2);await p.click('#expand');await savePreview('verdigre');
 assert.match(await p.locator('#list').innerText(),/18877/);
 await p.goto(url+'#quarrynames');await count(43);await p.click('#expand');
 assert.equal(await p.locator('.quarry-age .index-entry').count(),43);
 await p.fill('#search','Cosoryx furcatus');await count(37,1);
 await p.fill('#search','Procranioceras skinneri');await count(3);
 await p.fill('#search','');await count(43);
 await p.fill('#search','Procamelus occidentalis');await count(3);
 await p.waitForSelector('#list .record>summary:has-text("Procamelus")');
 await p.click('#expand');await p.locator('.quarry-age details:has(.index-entry) summary').first().click();
 assert.match(await p.locator('.index-entry').first().innerText(),/cf\. grandis/);
 await p.locator('.quarry-age details:has(.age-caveat) summary').first().click();
 assert.match(await p.locator('.age-caveat').first().innerText(),/late Miocene/);
 await savePreview('quarry-names');
 await p.goto(url+'#quarryjaws');await count(2,1);await p.click('#expand');
 assert.match(await p.innerText('#list'),/4\.62 × 4\.54/);
 await p.goto(url+'#quarrynumbers');await count(9,2);await p.click('#expand');
 assert.equal(await p.locator('.quarry-age .print-match').count(),9);
 assert.match(await p.innerText('#list'),/CMNH 19678/);
 assert.doesNotMatch(await p.innerText('#list'),/CMNH 19677/);
 await savePreview('numbered-quarry');
 for(const key of ['CMVP-VQ-1271947536','CMVP-VD-1271947536','CMVP-1271947536']){
   await p.goto(url+'#'+key);await count(1,1);
   assert.match(await p.innerText('.quarry-age'),/Leptocyon vafer/);
   assert.equal(await p.locator('.previous-record').count(),1);
 }
 await p.goto(url+'#CMVP-SR-1271970378');await count(1,1);
 assert.match(await p.innerText('.revisit'),/UW 12566/);
 for(const [key,sid]of [['urn:catalog:CM:VertPaleo:000408','CMVP-1271928986'],
      ['urn:catalog:CM:VP:408','CMVP-1271928986'],['urn:catalog:CM:VP:19678','CMVP-1271947536']]){
   await reset();await p.fill('#search',key);await count(1,1);
   const cat=sid==='CMVP-1271928986'?'408':'19678';
   await p.waitForSelector('.record[open] .rowfoot a[href="?record='+cat+'"]');
   assert.match(await p.innerText('.record[open] .rowfoot'),new RegExp(sid));
   assert.equal(await p.locator('.record .catalogue-history').count(),1);
 }
 await reset();await p.fill('#search','USNM 264303');await count(1,1);
 await p.goto(url+'#CMVP-VD-1271946795');await count(1);
 assert.match(await p.innerText('.quarry-age'),/Barstovian/);
 assert.match(await p.innerText('.revisit'),/Pliauchenia/);
 await p.goto(url+'#CMVP-FE-1271940723');await count(1);
 assert.ok(await p.locator('.previous-record').count()===1);
 await p.goto(url+'#CMVP-U-1271940723');await count(1);
 assert.ok(await p.locator('.previous-record').count()===1);
 await p.goto(url+'#CMVP-P-4455687898');await count(1);
 assert.match(await p.innerText('.revisit'),/TTU-P 4093/);
 assert.match(await p.innerText('.check-entry'),/Earlier specimen check/);
 await p.click('#guide-open');await p.click('#guide a[href="#detailed"]');await count(50,10);
 await savePreview('detailed');
 await p.click('#expand');await checkWording('.detail-study');
 assert.equal(await p.locator('.detail-study').count(),50);
 assert.equal(await p.locator('.public-check').count(),50);
 assert.equal(await p.locator('.public-check a[href^="https://api.gbif.org/"]').count(),100);
 assert.equal(await p.locator('.public-check ul a').count(),104);
 assert.equal(await p.locator('.public-check:has-text("Cosoryx furcatus")').count(),37);
 assert.equal(await p.locator('.detail-study .proposal:has-text("Pending approval")').count(),50);
 assert.equal(await p.locator('.detail-study ol a[href^="https://"]').count(),265);
 assert.equal(await p.locator('.detail-study .compare a[href^="#CMVP-"]').count(),109);
 assert.equal(await p.locator('.quarry-age').count(),45);
 assert.equal(await p.locator('.detail-study').evaluateAll(a=>new Set(a.map(v=>v.dataset.detail)).size),50);
 await pick('filter','focus:Name proposal');await count(37,1);
 await pick('filter','focus:Anatomy conflict');await count(2,1);
 await pick('filter','');
 for(const [k,n,g]of [['pronghorn',37,1],['skinneri',3,2],['procamelus',3,2],['beavers',2,1],['untraced',5,4]]){
   await p.click('#detailSets [data-view="'+k+'"]');await count(n,g);
   await p.click('#expand');assert.equal(await p.locator('.detail-study').count(),n);
 }
 await p.click('#guide-open');await p.click('#guide a[href="#evidencecheck"]');await count(10,7);
 await savePreview('evidence');
 await p.click('#expand');await checkWording('.focus-study');await checkWording('.test-study');
 assert.equal(await p.locator('.test-study').count(),10);
 assert.equal(await p.locator('.test-study .proposal:has-text("Pending approval")').count(),10);
 assert.equal(await p.locator('.test-study ol a[href^="https://"]').count(),66);
 assert.equal(await p.locator('.test-study .compare a[href^="#CMVP-"]').count(),25);
 assert.equal(await p.locator('.test-study table caption').count(),10);
 assert.equal(await p.locator('.test-study').evaluateAll(a=>new Set(a.map(v=>v.dataset.study)).size),10);
 assert.equal(await p.locator('.test-study table:has-text("Sawyer Quarry")').count(),3);
 assert.equal(await p.locator('.test-study table:has-text("19672")').count(),2);
 assert.equal(await p.locator('.test-study table:has-text("64 / 66")').count(),2);
 assert.equal(await p.locator('.test-study table:has-text("70-4, 70-6")').count(),1);
 assert.equal(await p.locator('.test-study table:has-text("Wilsoneumys")').count(),1);

 assert.equal(await p.locator('.focus-study').count(),10);
 assert.equal(await p.locator('.focus-study .proposal:has-text("Pending approval")').count(),10);
 assert.equal(await p.locator('.focus-study ol a[href^="https://"]').count(),65);
 assert.equal(await p.locator('.focus-study .compare a[href^="#CMVP-"]').count(),28);
 assert.equal(await p.locator('.focus-study table caption').count(),10);
 assert.equal(await p.locator('.focus-study').evaluateAll(a=>new Set(a.map(v=>v.dataset.study)).size),10);
 assert.equal(await p.locator('.focus-study table:has-text("Black Hawk Ranch")').count(),3);
 assert.equal(await p.locator('.focus-study:has-text("24 possible")').count(),2);
 assert.equal(await p.locator('.focus-study .table-note:has-text("Stewart Quarry")').count(),2);
 assert.equal(await p.locator('.focus-study a[href*="korth-2006a"]').count(),2);
 for(const [name,n,g]of [['Published synonymy',3,2],['Anatomy conflict',2,1],['Family supported',1,1],
   ['Spelling lead',1,1],['Cast untraced',2,1],['Provenance lead',1,1]]){
     await pick('filter','study:'+name);await count(n,g);
 }
 for(const [name,n,g]of [['Regional comparison',3,2],['Anatomy conflict',2,1],['Possible cast source',1,1],
   ['Genus unresolved',1,1],['Cast untraced',2,1],['Notation unresolved',1,1]]){
     await pick('filter','test:'+name);await count(n,g);
 }
 await p.goto(url+'#CMVP-ST-1271940558');await count(1,1);
 assert.match(await p.locator('.test-study').innerText(),/Microtomarctus conferta/);
 assert.match(await p.locator('.test-study').innerText(),/on hold/);
 assert.equal(await p.locator('.focus-study').isVisible(),false);
 if(process.argv.includes('--preview'))await p.locator('.test-study').screenshot({path:'.work/B026/skull.png'});
 await p.locator('.skull-plate summary').click();
 assert.deepEqual(await p.locator('.skull-plate figure img').evaluate(async i=>{await i.decode();return [i.naturalWidth,i.naturalHeight,i.src.startsWith('data:image/webp;base64,')]}),[1021,1616,true]);
 assert.match(await p.locator('.skull-plate figcaption').innerText(),/page 97, figure 17/);
 if(process.argv.includes('--preview'))await p.locator('.skull-plate').screenshot({path:'.work/B026/plate.png'});
 await p.locator('.skull-plate summary').click();
 await p.locator('.test-study details:has(ol) summary').click();
 assert.equal(await p.locator('.test-study ol a[href$="#page=39"]').count(),1);
 await p.locator('.test-study .compare a:has-text("11747")').click();await count(1,1);
 await p.waitForSelector('.crosslinks a:has-text("11748")');
 await reset();await p.fill('#search','AMNH 18253');await count(1,1);
 await p.goto(url+'#CMVP-EF-1271947489');await count(1,1);
 assert.match(await p.locator('.focus-study').innerText(),/None indexed/);
 await p.locator('.focus-study details summary').click();
 assert.match(await p.locator('.focus-study ol').innerText(),/1030817/);
 assert.equal(await p.locator('.focus-study ol a[href*="417572178"]').count(),1);
 assert.match(await p.locator('.focus-study').innerText(),/Chapter 2 confirms/);
 assert.match(await p.locator('.focus-study').innerText(),/All six indexed/);
 await p.locator('.focus-study details summary').click();
 if(process.argv.includes('--preview'))await p.locator('.focus-study').screenshot({path:'.work/B026/camel.png'});
 await p.locator('.focus-study .compare a:has-text("19621")').click();
 await p.waitForSelector('[data-study="CMVP-ST-1271947477"]');
 await p.locator('.fold:has(> [data-study="CMVP-EF-1271947477"]) > summary').click();
 await p.waitForSelector('[data-study="CMVP-EF-1271947477"]');
 await reset();await p.fill('#search','PBDB 1030820');await count(3,2);
 await reset();await p.fill('#search','CMVP-EF-1271956762');await count(1,1);
 assert.match(await p.locator('.focus-study table').innerText(),/ELIOMYS/);
 await p.goto(url+'#CMVP-DE-1271946855');await count(1,1);
 assert.match(await p.locator('.detail-study').innerText(),/3\.61 mm/);
 await p.locator('.detail-study details:has(ol) summary').click();
 await p.locator('.detail-study details:has(.public-check) summary').click();
 assert.match(await p.locator('.public-check').innerText(),/Eucastor Allen, 1877/);
 assert.match(await p.locator('.public-check').innerText(),/Eucastor Leidy, 1858/);
 if(process.argv.includes('--preview'))await p.locator('.public-check').screenshot({path:'.work/B026/authority.png'});
 await p.locator('.detail-study').scrollIntoViewIfNeeded();
 await savePreview('beaver-detail');
 await p.locator('.detail-study .compare a:has-text("18877")').click();
 await p.waitForSelector('[data-study="CMVP-ST-1271946845"]');
 await p.locator('.fold:has(> [data-study="CMVP-EF-1271946845"]) > summary').click();
 await p.waitForSelector('[data-study="CMVP-EF-1271946845"]');
 await p.locator('.fold:has(> [data-detail="CMVP-DE-1271946845"]) > summary').click();
 await p.waitForSelector('[data-detail="CMVP-DE-1271946845"]');
 await reset();await pick('filter','focus:Name proposal');await count(37,1);
 await reset();await p.fill('#search','PBDB 1030817');await count(3,2);
 await p.goto(url+'#pronghorn');await count(37,1);await p.fill('#search','CM 19657');await count(1,1);
 await p.waitForSelector('.record[open] .detail-study');
 assert.match(await p.locator('.detail-study .proposal').innerText(),/Cosoryx furcatus Leidy, 1869/);
 if(process.argv.includes('--preview'))await p.locator('.detail-study').screenshot({path:'.work/B026/pronghorn.png'});
 const footer=p.locator('#about');
 const normalize=s=>s.trim().replace(/\s+/g,' ');
 assert.equal(normalize(await footer.locator('.independence').innerText()),'This is an unofficial, independently created and maintained website. It is not owned, operated, sponsored, or endorsed by Carnegie Museums of Pittsburgh or Carnegie Museum of Natural History (CMNH). The content presented here is independently maintained and does not represent official museum communications or institutional positions.');
 assert.equal(await footer.locator('.projects-home').getAttribute('href'),'https://cmbirds.org/');
 assert.equal(await footer.locator('#licensing-link').getAttribute('href'),'https://cmbirds.org/licensing/');
 assert.equal(await footer.locator('#contact a').count(),1);
 assert.ok(await p.evaluate(()=>document.querySelector('.record-footer').getBoundingClientRect().bottom<=document.querySelector('footer').getBoundingClientRect().top));
 const sizes=await p.evaluate(async()=>{
   const icon=document.querySelector('link[rel=icon]');
   const img=new Image();img.src=icon.href;await img.decode();
   return [img.naturalWidth,img.naturalHeight,document.querySelector('.projects-home img').naturalWidth>0];
 });
 assert.deepEqual(sizes,[32,32,true]);
 if(process.argv.includes('--preview')){
   const iconData=await p.locator('link[rel=icon]').getAttribute('href');
   const sheet=await browser.newPage({viewport:{width:264,height:146}});
   await sheet.setContent('<main style="display:flex;gap:16px;align-items:center">'+[128,48,32,16].map(w=>'<img width="'+w+'" src="'+iconData+'">').join('')+'</main>');
   await sheet.screenshot({path:'.work/B026/icon.png'});await sheet.close();
 }
 for(const width of [1280,1024,720,590,390,360,320]){
    await p.setViewportSize({width,height:844});
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&
       [...document.querySelectorAll('.tabs button')].every(b=>b.scrollWidth<=b.clientWidth+1)),width+' px page and navigation');
    if([390,1280].includes(width)&&process.argv.includes('--preview'))await footer.screenshot({path:'.work/B026/footer'+width+'.png'});
 }
 await p.goto(url+'#beavers');await count(2,1);await p.click('#expand');
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Phone detail');
 if(process.argv.includes('--preview'))await p.locator('.test-study').first().screenshot({path:'.work/B026/jaw-phone.png'});
 await p.goto(url+'#evidencecheck');await count(10,7);await p.click('#expand');
 assert.equal(await p.locator('.focus-study table').count(),10);
 assert.equal(await p.locator('.test-study table').count(),10);
 await p.locator('.skull-plate summary').click();
 assert.ok(await p.locator('.skull-plate figure img').isVisible());
 if(process.argv.includes('--preview'))await p.locator('.skull-plate').screenshot({path:'.work/B026/plate-phone.png'});
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&
   [...document.querySelectorAll('.test-study table,.focus-study table')].every(t=>t.scrollWidth<=t.clientWidth+1)),'All ten on phone');
 await p.goto(url+'#unresolvednames');await count(753,148);await savePreview('names-phone');
 }
 await p.click('#guide-open');await p.click('#guide .close');
 assert.deepEqual(requests,[]);assert.deepEqual(errors,[]);
 console.log('Offline review verified. 7,374 comparisons, 38 Cainotherium commune records, dynamic facets, seven new evidence notes and 40 links. 784 family records, 66 groups, five individual specimen proposals including two new teeth, 10 conflict reviews, 51 citations, two illustrated cast leads, 6 cast comparisons, 35 citations, 3 rhinoceros records, 7 earlier checks with 43 citations, 605 group proposals across 5,678 records, all change filters and both sorts. 10 specimen tests with 66 citations and 25 comparisons, 10 follow-ups with 65 sources and 28 comparisons, 50 detailed records, 265 specimen citations, 104 additional references, 50 paired GBIF comparisons, 109 comparisons, 336 comparisons, 102 follow-ups including 64 literature, 41 evidence, 28 source and 22 publication checks, 726 earlier checks, nine priority follow-ups, 753 unresolved records including 73 reassessments, 130 independent Verdigre age checks including 9 published numbers, footer, icon, 264 current citations, 222 related links, earlier and current results, age sets, filters, range controls, globe, guide and desktop/phone widths passed.');
}finally{await browser.close()}
