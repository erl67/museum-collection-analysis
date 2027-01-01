// Exercise the offline viewer through the same file URL that opens from Explorer.
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {chromium} from 'playwright';

const url=new URL('../review/index.html',import.meta.url).href;
const browser=await chromium.launch({headless:true,...(existsSync(chromium.executablePath())?{}:{channel:'msedge'})});
try{
 const p=await browser.newPage({viewport:{width:1280,height:860}});
 const errors=[],requests=[];
 await p.route(/^https?:/,r=>r.abort());
 const savePreview=async name=>{
   if(process.argv.includes('--preview'))await p.screenshot({path:'.work/reader-layout/'+name+'.png'});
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
 assert.equal(await p.innerText('#count'),'66,463 records · 8,136 comparisons · 4,128 identification groups');
 const optionFor=async(id,value)=>p.locator('#'+id+' option[value="'+value+'"]');
 const assertMenu=async(id,v,label)=>assert.equal(await (await optionFor(id,v)).textContent(),label);
 await assertMenu('type','yes','Holotype (336)');
 await assertMenu('changeLevel','Family','Family (3,669)');
 await assertMenu('status','Preferred change','Preferred change (2,153)');
 await assertMenu('changeLevel','proposed','Still proposed (5,531)');
 await pick('status','Preferred change');await count(2153,54);
 await assertMenu('changeLevel','Family','Family (1,637)');
 await pick('changeLevel','Genus');await count(382,7);
 await p.locator('.record>summary').first().click();
 assert.match(await p.locator('.record[open] .name-study').first().innerText(),/Preferred change.*(Altasciurus|Pseudadjidaumo|Aenocyon)/s);
 await reset();
 await pick('changeLevel','openNames');await count(23709,2025);
 await pick('changeLevel','check:Locality');await count(6149,138);
 assert.ok((await p.locator('.record>summary .change-level').evaluateAll(els=>els.map(x=>x.dataset.checks))).every(v=>v.includes('Locality')));
 await reset();
 await pick('filter','advice:all');await count(2254,106);
 await pick('filter','advice:Hold as written');await count(3,1);
 await pick('filter','advice:Latest proposal checks');await count(98,11);
 await pick('filter','follow:all');await count(299,35);
 for(const [tag,n] of [['Earlier follow-ups',26],['Early horses',113],['Badwater primates',106],['Additional accounts',54],['Two published referrals',5],['Excluded horse numbers',2],['Unprinted leads',11]]){
   await pick('filter','follow:'+tag);await count(n);
 }
 await pick('filter','number:all');await count(589);
 await pick('filter','number:Illustrated');await count(20);
 await pick('filter','number:Individual measurements');await count(29);
 for(const [cat,test,selector] of [['51237',/22 December 2022/,'follow'],['15016',/m1 fragment and m2/,'follow'],['23794',/23796.*1\/72/,'follow'],['22019',/Table 5.*M2/,'follow'],['39690',/Bown and Kihm.*Kitts/s,'follow'],['61770',/weak rear transverse crest/,'follow'],['44814',/Minippus index.*Protorohippus venticolum/s,'follow'],['827',/Plate locality conflict/,'follow'],['45186',/Check first.*Sifrhippus index/s,'assessment'],['42137',/lower m2 or m3.*an upper tooth/s,'number'],['23787',/upper M1.*upper M2/s,'number'],['2505',/Recommend adoption.*indianensis/s,'assessment']]){
   await p.goto(url+'?record='+cat);await count(1,1);
   const box=p.locator('.record[open] .findings>.'+selector+'-study');
   assert.match(await box.innerText(),test);
   assert.ok(await box.locator('a.cite').count());
 }
 await reset();
 await pick('changeLevel','rankSuggestions');await count(2002,92);
 await pick('filter','advice:Recommend adoption');await count(1953,86);
 await pick('filter','advice:Check first');await count(49,6);
 await pick('filter','advice:Moderate rank proposals');await count(870,24);
 await pick('filter','');await count(2002,92);
 await pick('status','Unresolved');await count(58,13);
 await reset();
 await p.goto(url+'?record=69');await count(1,1);
 const skull=p.locator('.record[open]');
 assert.equal(await skull.locator('summary .change-level').getAttribute('data-ranks'),'Genus');
 assert.equal(await skull.locator('summary .change-level').getAttribute('data-checks'),'Family · Species · Locality · Cast source');
 assert.equal(await skull.locator('.change-note strong').innerText(),'Stegodon');
 assert.match(await skull.locator('.findings>.name-study').innerText(),/High confidence for genus only.*ganesa provisional/s);
 assert.ok(await skull.locator('.works a[href*="10116065"]').count());
 await reset();
 await pick('changeLevel','proposed');await count(5531,644);
 await pick('filter','question:all');await count(160,6);
 await reset();
 await pick('filter','question:Open priority proposals');await count(160,6);
 await pick('filter','question:Preferred priority changes');await count(422,16);
 await pick('filter','question:Montana preference');await count(62,1);
 await pick('filter','question:Dire wolf preference');await count(37,1);
 await pick('filter','question:Wolf specimen checks');await count(10,1);
 await pick('filter','question:Separate specimen');await count(1,1);
 await pick('filter','question:Two specimens to check');await count(2,2);
 await pick('filter','question:all');await count(583,22);
 for(const [name,n,g] of [['Mioclaenid family',140,6],['Paradjidaumo synonymy',135,2],['Spurimus family',74,4],
   ['Epihippus synonymy',53,1],['Microsyops synonymy',65,1],['Pseudadjidaumo',41,5],['Dire wolf',38,2],['Verdigre pronghorns',37,1]]){
    await pick('filter','question:'+name);await count(n,g);
 }
 await reset();
 for(const [cat,phrase] of [[42864,/Preferred change.*Mioclaenidae.*Family only/s],[18114,/Preferred change.*Mioclaenidae.*Family only/s],[76958,/Preferred change.*Mioclaenidae.*V20571/s],[43895,/Preferred change.*Mioclaenidae.*Family only/s],[46515,/Proposed change.*five specimens.*paraconid/s],[11458,/Proposed change.*Bunophorus/s],[14531,/Proposed change.*FM2042/s],[19661,/Proposed change.*lower jaw/s],[46617,/Proposed change.*AMNH 15073/s]]){
   await p.goto(url+'?record='+cat);
   const focus=p.locator('.record[open] .name-study').first();
   await focus.locator('.cite').first().waitFor();
   let finding=await focus.innerText();
   const prior=p.locator('.record[open] .history>.earlier-study');
   if([46515,11458,14531,19661,46617].includes(cat)){
     await p.locator('.record[open] .history>summary').click();
     await prior.waitFor();
     finding+=' '+await prior.innerText();
     assert.match(await p.locator('.record[open] .findings>.assessment-study').innerText(),/Pending/);
   }
   assert.match(finding,phrase);
 }
 await p.goto(url+'?record=2505');
 await p.locator('.record[open] .name-study .cite').first().waitFor();
 await p.locator('.record[open] .history>summary').click();
 const oldWolf=await p.locator('.record[open] .history>.earlier-study').innerText();
 assert.match((await p.locator('.record[open] .name-study').first().innerText())+' '+oldWolf,/Elbow width.*29 dire wolf.*70 gray wolf.*43.91.*49.95.*CM 2505/s);
 await p.goto(url+'?record=51890');
 await p.locator('.record[open] .name-study .cite').first().waitFor();
 assert.match(await p.locator('.record[open] .name-study').first().innerText(),/Specimen exception.*permanent left p4/s);
 assert.doesNotMatch(await p.locator('.record[open] .name-study').first().innerText(),/Preferred name|Proposed name|Group proposal only/);
 await p.goto(url+'?record=735');
 await p.locator('.record[open] .name-study .cite').first().waitFor();
 assert.match(await p.locator('.record[open] .name-study').first().innerText(),/Preferred name.*Paradjidaumo trilophus.*62 Montana/s);
 await p.goto(url+'?record=12625');
 await p.locator('.record[open] .name-study .cite').first().waitFor();
 assert.match(await p.locator('.record[open] .name-study').first().innerText(),/Aenocyon dirus.*This review favors.*genus/s);
 await p.locator('.record[open] .record-study').first().waitFor();
 assert.match(await p.locator('.record[open] .record-study').first().innerText(),/12625a.*C4.*53.2.*1964.*1965/s);
 await p.goto(url);await count(66463,4128);
 await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}},configurable:true}));
 await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}},configurable:true}));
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
 assert.equal(await p.locator('summary a,summary .copy-url').count(),0);
 await p.locator('.record > summary').click();
 const groupURL=await p.locator('.group-footer a').getAttribute('href');
 assert.ok(groupURL.startsWith('#comparison=')&&groupURL.includes('.'));
 await p.locator('.group-footer .copy-url').click();
 await p.locator('.record > summary').click();
 assert.equal(await p.evaluate(()=>window.copied),'https://cmbirds.org/research/vp/mammals/'+groupURL);
 assert.equal(await p.locator('.record[open]').count(),0);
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
 assert.equal(await p.locator('.numbers svg,.numbers .copy-url,.number-head .copy-url').count(),0);
 const fullURL=await p.locator('.group-footer a').getAttribute('href');
 await p.goto(url+groupURL);await count(28,1);
 await p.waitForSelector('.record[open] [data-member]');
 assert.equal(await p.locator('[data-member]').count(),28);
 await p.goto(url+fullURL);await count(38,1);
 await p.waitForSelector('.record[open] .find-number');
 await p.fill('.find-number','CM 2261');
 assert.equal(await p.locator('[data-member]:visible').count(),1);
 await p.locator('[data-member]:visible').focus();await p.keyboard.press('Enter');
 await p.waitForSelector('.member-detail .rowfoot');
 assert.equal(await p.locator('.group-footer:visible').count(),0);
 await p.locator('.member-detail .copy-url').click();
 assert.equal(await p.evaluate(()=>window.copied),'https://cmbirds.org/research/vp/mammals/?record=2261');
 await p.mouse.move(0,0);
 assert.ok(await p.locator('.member-detail .rowfoot').evaluate(el=>{
   const link=getComputedStyle(el.querySelector('a')),button=getComputedStyle(el.querySelector('button'));
   return ['fontFamily','fontSize','fontWeight','color','textDecorationLine'].every(k=>link[k]===button[k]);
 }));
 await p.locator('.member-detail [data-wording]').press('Enter');
 await p.waitForSelector('.member-detail .museum[data-exact] dl');
 assert.equal(await p.locator('.member-detail .museum dl').count(),1);
 assert.match(p.url(),/[?#](record|specimen)=2261$/);
 assert.equal(await p.locator('.member-detail .globe').getAttribute('href'),'https://cmbirds.org/atlas/paleo?layer=paleontology-jaw&record=2261');
 assert.equal(await p.locator('.member-detail .rowfoot a').first().getAttribute('href'),'?record=2261');
 await p.click('[data-close-member]');assert.ok(!/record=|specimen=/.test(p.url()));
 await p.waitForSelector('.group-footer:visible');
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
 assert.equal(await p.locator('.record[open] .works').count(),7);
 assert.equal(await p.locator('.trace-study table').count(),7);
 await checkWording('.trace-study');
 await pick('filter','trace:Jaw position');await count(2,1);
 assert.equal(await p.locator('.record').count(),2);
 await p.click('.tabs [data-view=all]');await count(2,1);
 await assertMenu('filter','trace:Type citation','Type citation (1)');
 await reset();await p.fill('#search','CM 12005');await count(1,1);
 await p.waitForSelector('.record[open] .works');
 assert.match(await p.locator('.badges').textContent(),/Type comparison\s*Agreement/);
 assert.match(await p.innerText('.change-note'),/Ischyromyidae.*Eutypomyidae/s);
 assert.match(await p.innerText('.findings'),/CM 9951/);
 await p.locator('.record').evaluate(e=>e.scrollIntoView());await savePreview('janimus');
 await reset();

 assert.equal(await p.locator('script#specimen-links').count(),1);
 const recordOpened=async(cat,sid,suffix='')=>{
   await count(1,1);
   const row=p.locator('.record[open] .rowfoot');
   await row.waitFor({state:'visible'});
   assert.equal(await p.locator('.record[open]').getAttribute('data-specimen'),sid);
   assert.doesNotMatch(await row.innerText(),/CMI-|CMVP-/);
   assert.equal(await row.locator('a:first-of-type').getAttribute('href'),'?record='+cat+suffix);
 };
 for(const q of ['?37','?CM37','?record=37','#CMVP-1271928605']){
   await p.goto(url+q);await recordOpened('37','CMVP-1271928605');
 }
 await p.goto(url+'?record=26');await recordOpened('26','CMVP-1271928559');
 const foot=p.locator('.record[open] .rowfoot');
 await foot.locator('button').press('Enter');
 assert.equal(await p.evaluate(()=>window.copied),'https://cmbirds.org/research/vp/mammals/?record=26');
 await p.mouse.move(0,0);
 assert.ok(await foot.evaluate(el=>el.querySelector('a').getBoundingClientRect().left-el.getBoundingClientRect().left>=12));
 await foot.scrollIntoViewIfNeeded();await savePreview('cm26-footer');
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
 for(const [key,n,g] of [['any',7684,698],['Order',700,120],['Family',3669,296],['Subfamily',2,2],['Genus',3265,276],
    ['Species',672,158],['Subspecies',25,8],['Higher placement',1,1],['Record type',1,1],['Qualifier',2,1],['Multiple ranks',638,152]]){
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
 assert.equal(await p.locator('.cast-source dl dt').count(),19);
 assert.equal(await p.locator('.cast-source:has-text("Unconfirmed")').count(),6);
 for(const match of ['UCMP 63025 · MNHN MP12','Paris N.P. 10 · possible link','ANSP 10656','USNM 264303','UW 12566','F:AM 27530'])
   assert.equal(await p.locator('.cast-source').filter({hasText:match}).count(),1,match);
 await p.locator('.cast-source .skull-plate summary').click();
 assert.deepEqual(await p.locator('.cast-source .skull-plate figure img').evaluate(async i=>{
   await i.decode();return [i.naturalWidth,i.naturalHeight,i.src.startsWith('data:image/webp;base64,')]}),[1497,1086,true]);
 await pick('filter','cast:Strong lead');await count(4,3);
 await pick('filter','cast:Possible lead');await count(2,2);
 await reset();
 await pick('filter','cast:Strong lead');await count(4,3);
 await reset();
 await p.goto(url+'#CMVP-CS-1271940960');await count(1,1);
 await p.locator('.cast-source').waitFor({state:'visible'});
 assert.match(await p.locator('.cast-source').innerText(),/six versus five/);
 assert.equal(await p.locator('.works a[href$="Campichii-Millette.jpg"]').count(),1);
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
   assert.match(await p.innerText('.family-context'),/Rhinocerotidae is already recorded/);
   assert.match(await p.locator('.rhino-context').innerText(),/front teeth/i);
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
 assert.equal(await revised.locator('table').count(),10);
 assert.equal(await p.locator('.conflict-study .change-note:has-text("Walshina")').count(),2);
 assert.equal(await p.locator('.record .conflict-study table').count(),10);
 assert.equal(await p.locator('.record .skull-plate').count(),2);
 assert.equal(await p.locator('.record[open] .family-study:visible').count(),0);
 for(const plate of await p.locator('.record .skull-plate').all()){
   await plate.evaluate(e=>{for(let n=e;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true});
   assert.ok(await plate.locator('figure img').evaluate(async el=>{await el.decode();return el.naturalWidth>800&&el.src.startsWith('data:image/jpeg;')}));
 }
 await reset();await pick('filter','conflict:all');await count(10,7);await p.fill('#search','Walshina');await p.waitForFunction(()=>document.querySelector('#count').innerText.startsWith('2 records'));
 await count(2,1);
 await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#familyreview"]');await count(784,66);
 assert.equal(await p.locator('[data-view=familyreview]').getAttribute('aria-pressed'),'true');
 for(const [label,n,g] of [['Name proposal',5,1],['Cast lead',2,2],['Number check',1,1],['Tooth position',2,1],['Published referral',3,3],['Numbered evidence',33,5],['Follow-up',25,9],['Group evidence',713,58]]){
   await pick('filter','family:'+label);await count(n,g);await p.click('#expand');await checkWording('.family-study');
   assert.equal(await p.locator('.family-study').count(),Math.min(n,50));
   if(label==='Name proposal'){
     assert.equal(await p.locator('.family-study .change-note:has-text("Hemiacodon gracilis")').count(),2);
     assert.deepEqual(await p.locator('.record[open]').evaluateAll(a=>a.map(e=>e.dataset.specimen).sort()),['CMVP-1271944429','CMVP-1271956566','CMVP-1271962260','CMVP-1271962295','CMVP-1271962296']);
     assert.equal(await p.locator('.change-level:has-text("Specimen only")').count(),5);
     assert.equal(await p.locator('.family-study .change-note:has-text("Omomys sp.")').count(),1);
     assert.equal(await p.locator('[data-specimen=CMVP-1271962260] .change-level span').innerText(),'Genus');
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
   await p.goto(url+'?record=34804');await p.locator('.family-study .change-note').waitFor();
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1 &&
      [...document.querySelectorAll('.family-study,.record>summary')].every(el=>el.scrollWidth<=el.clientWidth+1)),'Family proposal on '+width);
   if(width===390){await p.locator('.family-study').scrollIntoViewIfNeeded();await savePreview('family-phone')}
 }
 await reset();
 await p.click('#guide-open');await p.click('#guide a[href="#specimenevidence"]');await count(7,5);
 await p.click('#expand');await checkWording('.evidence-note');
 assert.equal(await p.locator('.evidence-note').count(),7);
 assert.equal(await p.locator('.evidence-note:has-text("4.54 mm")').count(),1);
 assert.equal(await p.locator('.evidence-note:has-text("FAM 65252")').count(),2);
 assert.equal(await p.locator('.evidence-note:has-text("UF 243697")').count(),2);
 assert.equal(await p.locator('.evidence-note:has-text("CM 21245")').count(),1);
 assert.equal(await p.locator('.evidence-note:has-text("third lobe")').count(),1);
 await p.goto(url+'#CMVP-XF-1271940558');await count(1,1);
 assert.match(await p.locator('.evidence-note').innerText(),/AMNH 18253 remains a plausible model/);
 assert.equal(await p.locator('.see-also a:has-text("11749")').count(),1);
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
 await pick('status','Proposed change');await count(5526,643);await reset();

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
    r.querySelector('.rowfoot .outlink.globe:last-child')?.href,r.querySelector('.type-study h3')?.textContent]));
   for(const [id,open,href,heading] of values){
     assert.match(id,/^CMVP-B0(09|10)-T\d{4}$/);assert.ok(open);assert.match(href,/^https:\/\//);
     assert.match(heading,/Holotype/);seen.add(id);
   }
 }
 assert.equal(seen.size,336);
 assert.equal([...seen].filter(k=>k.startsWith('CMVP-B010')).length,157);
 const followTab=async(k,n)=>{await p.click('#followSets [data-view="'+k+'"]');await count(n)};
 await p.click('.tabs [data-view="followup"]');await count(95);
 const checks=new Set();
 async function readChecks(){
   await p.click('#expand');
   const items=await p.locator('.record').evaluateAll(rows=>rows.map(r=>{
     const box=r.querySelector('.follow-report');
     return [box.dataset.finding,box.querySelectorAll('.cite').length,r.querySelector('.badges .chip').textContent,box.querySelector('.q .tag').textContent];
   }));
   for(const [id,refs,list,result] of items){
     assert.match(id,/^CMVP-B01[12345]-F\d{4}$/);assert.equal(list,result);
     assert.ok(!checks.has(id)&&refs>0);checks.add(id);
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
 assert.equal(checks.size,102);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B012')).length,23);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B013')).length,13);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B014')).length,6);
 assert.equal([...checks].filter(id=>id.startsWith('CMVP-B015')).length,22);
 await followTab('literature',64);await count(64,63);
 for(const width of [320,375,680,768,891,1024,1280]){
   await p.setViewportSize({width,height:850});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),width+' px literature layout');
 }
 for(const [earlier,n,stats] of [['Index match',22,[21,1,0,0]],['Partial',33,[24,0,9,0]],['Still open',9,[6,0,3,0]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);await p.click('#expand');
   // Two formerly open cases were partial by the next assessment.
   assert.equal(await p.locator('.history .follow-report').count(),n+({22:21,33:56,9:14})[n]);
   assert.equal(await p.locator('.rowfoot a:first-child[href^="?record="]').count(),n);
   for(const [j,v] of ['Supported','Index match','Partial','Still open'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await p.goto(url+'#literature');await count(64);
 await p.fill('#search','CM 71442');await count(1,1);
 assert.equal(await p.locator('.badges .chip').textContent(),'Supported');
 await p.fill('#search','');await count(64);
 await pick('outcome','Index match');await count(1);
 assert.match(await p.innerText('.cat'),/89403/);
 await followTab('evidence',41);await count(41,40);
 await p.click('#expand');
 assert.equal(await p.locator('.history .follow-report').count(),132);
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
 assert.equal(await p.locator('.history .follow-report').count(),106);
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
 assert.equal(await p.locator('.history .follow-report').count(),88);
 for(const [earlier,n,stats] of [['Index match',6,[5,1,0]],['Partial',15,[4,0,11]],['Still open',1,[0,0,1]]]){
   if(await p.inputValue('#outcome'))await pick('outcome','');if(await p.isVisible('#need')&&await p.inputValue('#need'))await pick('need','');await pick('earlier',earlier);await count(n);
   for(const [j,v] of ['Supported','Index match','Partial'].entries()){
     if(stats[j]){await pick('outcome',v);await count(stats[j])}
   }
 }
 await p.goto(url+'#CMVP-B015-F0060');await p.waitForSelector('.record[open] .follow-report:has-text("right lower jaw")');
 await p.goto(url+'#CMVP-B014-F0061');await p.waitForSelector('.record[open] .follow-report:has-text("Prothero")');
 assert.equal(await p.locator('.works a[href="https://www.jstor.org/stable/1305171"]').count(),1);
 await p.goto(url+'#sources');await count(28,27);
 await p.fill('#search','CMVP-B014-F0057');await count(1,1);await p.waitForSelector('.record[open] .follow-report:has-text("9253")');
 await p.goto(url+'#CMVP-B013-F0025');await p.waitForSelector('.record[open] .follow-report');
 await p.click('#guide-open');await p.click('#guide a[href="#evidence"]');await count(41,40);
 await p.fill('#search','McKenna, Robinson and Taylor');await count(1,1);
 assert.match(await p.innerText('.cat'),/12061/);
 for(const id of ['CMVP-B011-F0082','CMVP-B012-F0082','CMVP-1271991841']){
   await p.goto(url+'#'+id);await p.waitForSelector('.record[open] .cat:has-text("71442")');
   assert.ok(await p.locator('.record[open] .follow-report').count()>0);
 }
 await reset();await p.click('.tabs [data-view="types"]');await count(336,332);
 await p.click('[data-view="new"]');await count(157,157);
 await p.click('[data-view="links"]');await count(10,9);
 await p.click('#expand');assert.equal(await p.locator('.companion-study').count(),10);
 await p.click('.tabs [data-view="ages"]');await count(95,20);
 await p.click('[data-view="turolian"]');await count(90);
 await p.click('[data-view="caravaca"]');await count(5);await p.click('#expand');
 assert.equal(await p.locator('.entry:has-text("EARLY RUSCINIAN OR LATE TUROLIAN")').count(),5);
 assert.equal(await p.locator('.age-study:has-text("Utrecht gift register")').count(),5);
 assert.equal(await p.locator('.works a[href="https://doi.org/10.1016/j.palaeo.2006.03.013"]').count(),5);
 await p.click('[data-view="moreages"]');await count(235,107);
 await p.click('[data-view="identity"]');await count(1,1);
 await p.click('#expand');assert.match(await p.locator('.findings').innerText(),/Permian/);
 await reset();await pick('age','museum3|TUROLIAN');await count(90);
 await reset();await pick('age','stage|Turonian');await count(95,20);
 await pick('type','yes');await count(1,1);await p.click('#expand');
 assert.match(await p.locator('.findings').innerText(),/Holotype/);
 assert.match(await p.locator('.findings').innerText(),/Age review/);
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
 await pick('material','');await pick('status','Proposed change');await count(5526,643);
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
 await p.waitForSelector('.record[open] .details:has-text("Tabrum")');
 await p.goto(url+'#CMVP-B010-T0104');await p.waitForSelector('#CMVP-B010-T0104[open] .details:has-text("figure 11")');
 await p.goto(url+'#CMVP-B010-A1271964020');await p.waitForSelector('#CMVP-B010-T0118[open] .details:has-text("Turolian")');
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
 await p.click('#expand');assert.match(await p.innerText('.findings'),/CM 54093/);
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
 await p.click('.see-also a:has-text("54093")');await p.waitForSelector('.record[open] .cat:has-text("54093")');
 await p.goto(url+'#badwater');await count(68);
 await pick('filter','check:Name comparison');await count(5);await p.click('#expand');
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
 for(const [key,n,g] of [['numbered',50,24],['context',693,134],['castmodels',6,5],['catalogue',4,3]]){
   await p.click('#nameSets [data-view="'+key+'"]');await count(n,g);
   for(let i=0;i<Math.ceil(n/50);i++){
     if(i)await p.click('#navTop [data-go="1"]');
     await p.click('#expand');
     for(const id of await p.locator('.revisit').evaluateAll(nodes=>nodes.map(x=>x.dataset.new))){
       assert(!visited.has(id));visited.add(id);
     }
   }
 }
 assert.equal(visited.size,753);
 assert.equal([...visited].filter(x=>x.startsWith('CMVP-FE-')).length,412);
 assert.equal([...visited].filter(x=>x.startsWith('CMVP-SR-')).length,73);
 }
 await p.goto(url+'#verdigre');await count(130,31);
 const ageCases=new Set();let siteComparisons=0;
 for(let j=0;j<3;j++){
   if(j)await p.click('#navTop [data-go="1"]');
   await p.click('#expand');await checkWording('.quarry-age');
   assert.equal(await p.locator('.quarry-age .catalogue-history').count(),await p.locator('.quarry-age').count());
   siteComparisons+=await p.locator('.quarry-age .index-entry').count();
   for(const id of await p.locator('.quarry-age').evaluateAll(nodes=>nodes.map(x=>x.dataset.new)))ageCases.add(id);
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
   assert.equal(await p.locator('.record[open]').getAttribute('data-specimen'),sid);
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
 await p.click('#guide-open');await p.click('#guide a[href="#detailed"]');await count(50,10);
 await savePreview('detailed');
 await p.click('#expand');await checkWording('.detail-study');
 assert.equal(await p.locator('.detail-study').count(),50);
 assert.equal(await p.locator('.public-check').count(),50);
 assert.equal(await p.locator('.public-check:has-text("Cosoryx furcatus")').count(),37);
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
 assert.equal(await p.locator('.focus-study table caption').count(),10);
 assert.equal(await p.locator('.focus-study').evaluateAll(a=>new Set(a.map(v=>v.dataset.study)).size),10);
 assert.equal(await p.locator('.focus-study table:has-text("Black Hawk Ranch")').count(),3);
 assert.equal(await p.locator('.focus-study:has-text("24 possible")').count(),2);
 for(const [name,n,g]of [['Published synonymy',3,2],['Anatomy conflict',2,1],['Family supported',1,1],
   ['Spelling lead',1,1],['Cast untraced',2,1],['Provenance lead',1,1]]){
     await pick('filter','study:'+name);await count(n,g);
 }
 for(const [name,n,g]of [['Regional comparison',3,2],['Anatomy conflict',2,1],['Possible cast source',1,1],
   ['Genus unresolved',1,1],['Cast untraced',2,1],['Notation unresolved',1,1]]){
     await pick('filter','test:'+name);await count(n,g);
 }
 await p.goto(url+'#CMVP-ST-1271940558');await count(1,1);
 await p.waitForSelector('.history[open] .test-study');await p.click('.test-study .skull-plate summary');
 assert.equal(await p.locator('.test-study .skull-plate figure img').evaluate(async img=>{await img.decode();return img.naturalWidth}),1021);
 await p.goto(url+'?record=12048');await p.waitForSelector('.record[open] .works');
 assert.equal(await p.locator('.work').count(),4);
 assert.equal(await p.locator('.findings > .finding').count(),3);
 assert.equal(await p.locator('.findings a:has-text("CM 12049")').count(),1);
 assert.match(await p.innerText('.findings'),/Big Sand Draw Sandstone Lentil/);
 assert.doesNotMatch(await p.innerText('.findings'),/Discrepancy|CMVP-|CMI-/);
 await p.click('.history>summary');
 assert.match(await p.innerText('.history'),/Discrepancy/);
 await p.click('.history>summary');
 const first=p.locator('.cite').first();await first.hover();await p.waitForSelector('#ref-preview');
 await p.keyboard.press('Escape');assert.ok(await p.locator('#ref-preview').isHidden());
 const second=p.locator('.cite').nth(1);
 await second.focus();await p.waitForSelector('#ref-preview');await p.keyboard.press('Enter');
 assert.match(await p.locator('li.picked').innerText(),/Colbert/);
 await p.keyboard.press('Enter');assert.ok(await second.evaluate(a=>document.activeElement===a));
 await p.goto(url+'?record=12005');await p.waitForSelector('.record[open] .works');
 const dawson=p.locator('.work:has(.refrow strong:has-text("Dawson"))');assert.equal(await dawson.count(),1);
 for(const n of [102,103,109,111]){
   const cite=p.locator('.findings > .finding .cite[data-topic^="Page '+n+'"]').first();
   await cite.hover();assert.match(await p.innerText('#ref-preview'),/Dawson/);
   await p.click('#ref-preview .ref-jump');
   assert.match(await dawson.locator('.current-page').getAttribute('href'),new RegExp('/'+n+'[.]jpg$'));
   await p.click('.ref-back:visible');assert.ok(await cite.evaluate(a=>document.activeElement===a));
 }
 const m=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,offline:true});
 m.on('pageerror',err=>errors.push(err.message));
 await m.goto(url+'?record=12048');await m.waitForSelector('.record[open] .works');
 await m.locator('.cite').first().tap();await m.waitForSelector('#ref-preview');
 await m.tap('.ref-jump');assert.match(await m.innerText('.picked'),/Lucas/);
 await m.tap('.ref-back:visible');await m.close();
 for(const [n,material,original]of [[33,'Skeleton with jaws · Cast','SKELETON WITH JAWS;cast: YES'],[68,'Molar · Cast','MOLAR;cast: YES']]){
   await p.goto(url+'?record='+n);await p.waitForSelector('.record[open] .museum');
   const box=p.locator('.record[open] .museum'),toggle=box.locator('[data-wording]');
   const values=()=>box.evaluate(e=>Object.fromEntries([...e.querySelectorAll('dt')].map(t=>[t.textContent,t.nextElementSibling.textContent])));
   assert.equal((await values()).Material,material);
   if(n===33)assert.deepEqual(await values(),{'Original name':'Diprotodon australis',Classification:'Mammalia · Marsupialia · Diprotodontidae · Diprotodon',
     'Type label':'Not recorded',Material:material,Locality:'Darling Down, Australia','GBIF age':'Cenozoic · Quaternary · Pleistocene','Museum epoch':'Pleistocene',Formation:'No Data'});
   await toggle.press('Enter');assert.equal((await values()).Preparation,original);
   assert.equal(await box.locator('dl').count(),1);
   await toggle.press('Space');assert.equal((await values()).Material,material);
 }
 for(const n of [33,68,12048,12005,37,3001,91674,11748,18877,15799,26,34804,406]){
  await p.goto(url+'?record='+n);await p.waitForSelector('.record[open] .works');
  await p.evaluate(()=>document.querySelectorAll('.details details').forEach(e=>e.open=true));
  for(const width of [1280,1024,768,550,390,320]){
    await p.setViewportSize({width,height:844});
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1 &&
     [...document.querySelectorAll('.finding,.change-note,.work,.museum,.record>summary')].every(el=>el.scrollWidth<=el.clientWidth+1)),n+' layout '+width);
  }
 }
 await p.setViewportSize({width:1280,height:844});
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
   await sheet.screenshot({path:'.work/reader-layout/icon.png'});await sheet.close();
 }
 await p.click('#guide-open');await p.click('#guide .close');
 assert.deepEqual(requests,[]);assert.deepEqual(errors,[]);
 console.log('Offline controls, record links, response to filters, research history, numbered references, return links, plates and mobile layout passed.');
}finally{await browser.close()}
