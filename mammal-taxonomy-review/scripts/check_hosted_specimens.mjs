import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
// Run from mammal-taxonomy-review. Only the website's loopback preview may receive requests.
const site=path.resolve('../../ericlaslo-website');
fs.mkdirSync('.work/reader-layout/hosted',{recursive:true});
const proc=spawn('python',['-B','preview.py','--port','0'],{cwd:site,windowsHide:true,stdio:['ignore','pipe','pipe']});
let browser;
try{
 const line=await Promise.race([once(proc.stdout,'data').then(([l])=>l.toString()),once(proc,'exit').then(()=>{throw Error('Preview unavailable')})]);
 const host=line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
 browser=await chromium.launch({headless:true,...(fs.existsSync(chromium.executablePath())?{}:{channel:'msedge'}),args:['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
 const ctx=await browser.newContext({serviceWorkers:'block'}),out=[],bad=[],loaded=new Set();
 await ctx.route('**/*',r=>{
   const url=new URL(r.request().url());
   if(url.origin===host)return r.continue();
   out.push(url.hostname);return r.abort();
 });
 const p=await ctx.newPage();
 await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}},configurable:true}));
 p.setDefaultTimeout(9000);
 p.on('pageerror',e=>bad.push(e.message));p.on('response',r=>{if(r.status()>=400)bad.push(r.url());loaded.add(r.url())});
 const count=async n=>p.waitForFunction(n=>document.getElementById('count')?.textContent.startsWith(n+' record'),n);
 const paths=process.argv.includes('--root-only')?['/']:process.argv.includes('--birds-only')?['/birds/']:['/','/birds/'];
 for(const pre of paths){
  const base=host+pre,dest=base+'research/vp/mammals/';
  for(const origin of ['','research/','research/vp/']){
   const doc=await (await ctx.request.get(base+origin,{maxRedirects:0})).text();
   const link=doc.match(/href="([^"]*mammals\/)" data-analytics="report-view-mammal-review"/);
   assert.equal(new URL(link[1],base+origin).href,dest);
  }
  for(const width of [1280,375]){
   await p.setViewportSize({width,height:850});
   const defaultMark=fs.readFileSync('review/index.html','utf8').match(/<link rel="icon"[^>]*href="([^"]+)"/)[1];
   for(const dir of ['research/','research/vp/']){
     await p.goto(base+dir);
     const anchor=p.locator('a[data-analytics="report-view-mammal-review"]');
     assert.equal(await anchor.evaluate(a=>a.href),dest);
     const card=p.locator('.entry').filter({has:anchor});
     const cardImage=card.locator('img.ico');
     await cardImage.evaluate(i=>i.decode());
     assert.equal(await cardImage.getAttribute('src'),defaultMark);
     assert.equal(await cardImage.evaluate(i=>i.naturalWidth),32);
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
     if(pre==='/birds/')await card.screenshot({path:'.work/reader-layout/hosted/'+(dir==='research/'?'research':'vp')+width+'.png'});
     await anchor.focus();await p.keyboard.press('Enter');await count('66,463');assert.equal(p.url(),dest);
   }
   assert.equal(await p.locator('link[rel="icon"]').getAttribute('href'),defaultMark);
   assert.equal(await p.locator('header img.mark').getAttribute('src'),defaultMark);
   assert.ok(await p.locator('header img.mark').evaluate(img=>[16,32].every(size=>{
     const c=document.createElement('canvas');c.width=c.height=size;
     const ctx=c.getContext('2d');ctx.drawImage(img,0,0,size,size);
     const pixels=ctx.getImageData(0,0,size,size).data;
     return pixels.some((n,i)=>i%4===0&&n>=222)&&pixels.some((n,i)=>i%4===0&&n>=130&&n<=141);
   })));
   assert.ok(await p.evaluate(()=>document.querySelector('header img.mark').naturalWidth===32 && document.documentElement.scrollWidth<=innerWidth+1));
   if(pre==='/birds/'){
     await p.screenshot({path:'.work/reader-layout/hosted/host'+width+'.png'});
     await p.click('#guide-open');await p.locator('#guide').waitFor({state:'visible'});
     await p.screenshot({path:'.work/reader-layout/hosted/guide'+width+'.png'});
     await p.keyboard.press('Escape');
   }

   assert.equal(await p.locator('link[rel=canonical]').getAttribute('href'),'https://cmbirds.org/research/vp/mammals/');
   assert.equal(await p.locator('meta[property="og:title"]').getAttribute('content'),await p.title());
   assert.equal(await p.locator('.projects-home').evaluate(a=>a.href),base);
   assert.equal(await p.locator('#licensing-link').evaluate(a=>a.href),base+'licensing/');
   assert.equal((await ctx.request.get(base+'licensing/',{maxRedirects:0})).status(),200);
   assert.equal(await p.locator('footer #contact a').count(),1);
   assert.ok(await p.evaluate(()=>document.querySelector('.projects-home img').naturalWidth>0));
   assert.ok(loaded.has(base+'assets/analytics.js?v=15'));
   await p.locator('#guide-open').focus();await p.keyboard.press('Enter');await p.locator('#guide').waitFor({state:'visible'});
   assert.match(await p.locator('#guide').textContent(),/What does a preferred change mean.*Preferred change.*currently favors.*Proposed change.*Needs review.*further check.*2,153.*5,531/s);
   await p.keyboard.press('Escape');
   assert.equal(await p.locator('.mast').evaluate(el=>getComputedStyle(el).borderTopWidth),'0px');
   const opened=async(cat,id,suffix='')=>{
     await count('1');
     await p.waitForSelector('.record[open] .rowfoot');
     assert.equal(await p.locator('.record[open]').getAttribute('data-specimen'),'CMVP-'+id);
     assert.doesNotMatch(await p.locator('.record[open] .details').textContent(),/CMVP-|CMI-|Pending approval/i);
     const query='?record='+cat+suffix;
     assert.equal(await p.locator('.record[open] .rowfoot a:first-of-type').getAttribute('href'),query);
     await p.waitForURL(dest+query);
   };
   await p.selectOption('#status','Preferred change');await count('2,153');
   await p.selectOption('#changeLevel','Genus');await count('382');
   await p.click('#clear');await count('66,463');
   await p.selectOption('#filter','question:Open priority proposals');await count('160');
   await p.selectOption('#filter','question:Preferred priority changes');await count('422');
   await p.selectOption('#filter','question:Montana preference');await count('62');
   assert.equal(await p.locator('.record[data-specimen="CMVP-4455688390"]').count(),0);
   await p.selectOption('#filter','question:Separate specimen');await count('1');
   assert.equal(await p.locator('.record[data-specimen="CMVP-4455688390"]').count(),1);
   await p.selectOption('#filter','question:Dire wolf preference');await count('37');
   await p.selectOption('#filter','question:Wolf specimen checks');await count('10');
   await p.selectOption('#filter','question:Two specimens to check');await count('2');
   await p.selectOption('#filter','question:all');await count('583');
   await p.selectOption('#filter','question:Paradjidaumo synonymy');await count('135');
   assert.equal(await p.locator('.record[data-specimen="CMVP-4455688390"]').count(),1);
   for(const [cat,id,phrase] of [[735,'1271929372',/Preferred name.*Paradjidaumo trilophus.*62 Montana/s],[1956,'1271930377',/Preferred change.*Altasciurus relictus/s],
                                  [12625,'1271941416',/Aenocyon dirus.*This review favors.*genus/s],
                                  [2505,'1271931222',/Elbow width.*29 dire wolf.*70 gray wolf.*43.91.*49.95.*CM 2505/s],
                                  [51890,'4455688390',/Specimen exception.*permanent left p4/s]]){
     await p.goto(dest+'?record='+cat);await opened(cat,id);
     const box=p.locator('.record[open] .name-study').first();
     let finding=await box.innerText();
     if(cat===2505){
       await p.locator('.record[open] .history>summary').click();
       finding+=' '+await p.locator('.record[open] .history>.earlier-study').innerText();
       assert.match(await p.locator('.record[open] .findings>.assessment-study').innerText(),/Recommend adoption.*indianensis/s);
     }
     assert.match(finding,phrase);
     if(cat===51890)assert.doesNotMatch(await box.innerText(),/Preferred name|Proposed name|Group proposal only/);
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
     if(pre==='/birds/')await box.screenshot({path:'.work/B036/CM'+cat+'-'+width+'.png'});
   }
   await p.goto(dest+'?record=12625');
   const wolf=p.locator('.record[open] .record-study').first();
   await wolf.waitFor();assert.match(await wolf.innerText(),/12625a.*C4.*53.2.*1964.*1965/s);
   assert.ok(await wolf.locator('.cite').count()>0);
   assert.match(await p.locator('.record[open] .museum').textContent(),/14TH CERVICAL VERTEBRA.*PROXIMAL HALF R HUMERUS.*Nov 1964/s);
   const scans=await p.locator('.record[open] a[href*="annalsofcarnegi431971carn.pdf#page="]').evaluateAll(links=>links.map(a=>[a.textContent.trim(),a.hash]));
   for(const [name,h]of [['Page 249','#page=259'],['Page 274','#page=284'],['Page 281','#page=291']])
     assert.ok(scans.some(([txt,hash])=>txt===name&&hash===h),JSON.stringify(scans));
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   if(pre==='/birds/')await wolf.screenshot({path:'.work/B036/cave-'+width+'.png'});
   await p.goto(dest+'?record=33');await p.waitForSelector('.record[open] .museum');
   const museum=p.locator('.record[open] .museum');
   assert.equal(await museum.locator('dl').count(),1);
   assert.match(await museum.innerText(),/Skeleton with jaws · Cast[\s\S]*Darling Down, Australia/);
   assert.equal(await p.locator('.ref-head span,.museum details').count(),0);
   await museum.locator('[data-wording]').press('Enter');
   assert.match(await museum.innerText(),/SKELETON WITH JAWS;cast: YES[\s\S]*AUSTRALIA \| DARLING DOWN/);
   await museum.locator('[data-wording]').press('Enter');
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await museum.screenshot({path:'.work/reader-layout/hosted/record'+width+'.png'});
   for(const query of ['?37','?CM37','?record=37']){
     await p.goto(dest+query);await opened(37,'1271928605');assert.equal(await p.locator('.record .review-links a').count(),0);
   }
   await p.goto(dest+'?1159');await p.waitForSelector('dialog.specimen-picker');
   assert.equal(await p.locator('dialog.specimen-picker a').count(),2);
   assert.deepEqual((await p.locator('dialog.specimen-picker a').evaluateAll(a=>a.map(x=>x.search))).sort(),
     ['?record=1159&gbif=1271929670','?record=1159&gbif=1271968507']);
   if(pre==='/birds/')await p.screenshot({path:'.work/reader-layout/hosted/picker'+width+'.png'});
   await p.locator('dialog.specimen-picker a[href$="1271968507"]').click();
   await opened(1159,'1271968507','&gbif=1271968507');assert.equal(await p.locator('.record .review-links a').evaluate(a=>a.href),base+'research/vp/literature/?record=1159&gbif=1271968507');
   await p.reload();await opened(1159,'1271968507','&gbif=1271968507');assert.equal(await p.locator('.record .review-links a').evaluate(a=>a.href),base+'research/vp/literature/?record=1159&gbif=1271968507');
   await p.locator('.record[open] .rowfoot .copy-url').click();
   assert.equal(await p.evaluate(()=>window.copied),dest+'?record=1159&gbif=1271968507');
   assert.equal(await p.locator('.record[open] .rowfoot .globe').evaluate(a=>a.href),base+'atlas/paleo?layer=paleontology-types&record=1159&gbif=1271968507');
   await p.goto(dest+'?record=1159&gbif=1271929670');await opened(1159,'1271929670','&gbif=1271929670');assert.equal(await p.locator('.record .review-links a').count(),0);
   await p.goto(dest+'#CMVP-1271928605');await count('1');
   assert.equal(await p.locator('.record[open] .rowfoot a:first-of-type').getAttribute('href'),'?record=37');
   await p.click('#clear');await count('66,463');
   await p.fill('#search','CM 26');await opened(26,'1271928559');
   const footer26=p.locator('.record[open] .rowfoot');
   assert.equal(await footer26.locator('a').first().innerText(),'Link to record');
   await footer26.locator('.copy-url').click();
   assert.equal(await p.evaluate(()=>window.copied),dest+'?record=26');
   if(pre==='/birds/')await footer26.screenshot({path:'.work/B036/footer-'+width+'.png'});
   await p.click('#clear');await count('66,463');assert.equal(p.url(),dest);
   assert.equal(await p.isChecked('#consolidate'),true);
   await p.fill('#search','CMI-710874269726eb4ab2ea');await count('38');
   assert.equal(await p.locator('.record').count(),1);
   await p.selectOption('#age','epoch|Oligocene');await count('33');
   assert.equal(await p.locator('#material option[value="Jaws"]').textContent(),'Jaws (28)');
   await p.selectOption('#material','Jaws');await count('28');
   assert.equal(await p.locator('summary a,summary button').count(),0);
   await p.locator('.record > summary').press('Enter');
   await p.locator('.group-footer .copy-url').press('Enter');
   await p.locator('.record > summary').press('Enter');
   const subset=await p.evaluate(()=>window.copied);
   assert.ok(subset.startsWith(dest+'#comparison=')&&subset.includes('.'));
   assert.equal(await p.locator('.record[open]').count(),0);
   await p.uncheck('#consolidate');assert.equal(await p.locator('.record').count(),28);
   await p.check('#consolidate');await p.selectOption('#material','');await p.selectOption('#age','');await count('38');
   await p.locator('.record > summary').focus();await p.keyboard.press('Enter');
   await p.waitForSelector('.member-entry');
   assert.equal(p.url(),dest);
   assert.equal(await p.locator('[data-member]').count(),38);
   await p.locator('.group-footer .copy-url').click();
   const linkAll=await p.evaluate(()=>window.copied);
   assert.ok(linkAll.startsWith(dest+'#comparison=')&&linkAll!==subset);
   await p.goto(subset);await count('28');
   assert.equal(await p.locator('.record[open] .numbers [data-member]').count(),28);
   await p.goto(linkAll);await count('38');
   await p.reload();await count('38');await p.waitForSelector('.record[open] .numbers');
   assert.equal(await p.locator('.numbers svg,.numbers .copy-url').count(),0);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await p.fill('.find-number','2261');
   assert.equal(await p.locator('.member-detail:visible').count(),0);
   await p.locator('[data-member]:visible').click();
   await p.waitForURL(dest+'?record=2261');
   assert.equal(await p.locator('.member-detail .globe').evaluate(a=>a.href),base+'atlas/paleo?layer=paleontology-jaw&record=2261');
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   if(pre==='/birds/')await p.screenshot({path:'.work/reader-layout/hosted/group'+width+'.png'});
   assert.equal(await p.locator('.record[open] .rowfoot:visible').count(),1);
   await p.locator('.member-detail .copy-url').click();
   assert.equal(await p.evaluate(()=>window.copied),dest+'?record=2261');
   await p.locator('.member-detail .rowfoot a:first-child').click();
   await opened(2261,'1271930899');
   await p.click('#clear');
   await p.goto(dest+'#teethcasts');await count('7');
   await p.click('#expand');
   assert.equal(await p.locator('.trace-study').count(),7);
   assert.equal(await p.locator('.record[open] .works').count(),7);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1&&
     [...document.querySelectorAll('.trace-study,.trace-study table,.record>summary')].every(el=>el.scrollWidth<=el.clientWidth+1)));
   await p.goto(dest+'?record=12005');await opened(12005,'1271940756');
   assert.match(await p.innerText('.findings'),/CM 9951/);
   assert.equal(await p.locator('.badges .check-scope').textContent(),'Type comparison');
   assert.match(await p.innerText('.change-note'),/Ischyromyidae.*Eutypomyidae/s);
   const cite=p.locator('.findings > .finding .cite[data-topic^="Page 103"]');
   await cite.hover();await p.waitForSelector('#ref-preview:visible');assert.match(await p.innerText('#ref-preview'),/Dawson/);
   await cite.click();assert.equal(p.url(),dest+'?record=12005');
   assert.match(await p.locator('.work.picked .current-page').getAttribute('href'),/103\.jpg$/);
   await p.click('.ref-back:visible');assert.ok(await cite.evaluate(el=>el===document.activeElement));
   await p.goto(dest+'#conflictreview');await count('10');
   await p.selectOption('#filter','conflict:Name proposal');await count('2');
   await p.click('#expand');
   assert.equal(await p.locator('.conflict-study .change-note:has-text("Walshina")').count(),2);
   await p.selectOption('#filter','conflict:Published referral');await count('3');
   await p.selectOption('#filter','conflict:Tooth position');await count('2');
   await p.selectOption('#filter','conflict:Number check');await count('1');
   await p.selectOption('#filter','conflict:Cast lead');await count('2');
   await p.click('#expand');
   assert.equal(await p.locator('.record .skull-plate').count(),2);
   for(const [cat,id,word] of [[3001,'1271931742','AMNH 12933'],[3000,'1271931748','AMNH 7333'],
       [29005,'1271956566','Sand Quarry'],[15799,'1271944429','Walshina shifrae']]){
     await p.goto(dest+'?record='+cat);await opened(cat,id);
     const note=p.locator('.findings');
     assert.ok((await note.innerText()).includes(word));
     if(cat<3100){
       await note.locator('.skull-plate').evaluate(el=>{for(let n=el.parentElement;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true});
       await note.locator('.skull-plate summary').click();
       await note.locator('figure img').evaluate(i=>i.decode());
     }
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
     if(pre==='/birds/'&&[3001,29005].includes(cat))await note.screenshot({path:'.work/reader-layout/hosted/record-'+cat+'-'+width+'.png'});
   }
   for(const [cat,id] of [[38674,'1271965971'],[38682,'1271966020'],[91654,'4455687229'],[91674,'4455687151'],[91677,'4455687134']]){
     const q='?record='+cat+'&gbif='+id;
     await p.goto(dest+q);
     await p.locator('.record[open] .conflict-study').waitFor({state:'attached'});
     const link=p.locator('.record[open] .review-links a');
     assert.equal(await link.evaluate(a=>a.href),base+'research/vp/literature/'+q);
     const [lit]=await Promise.all([p.waitForEvent('popup'),link.click()]);
     await lit.locator('#info[open] .review-links a').waitFor();
     const back=lit.locator('#info[open] .review-links a');
     assert.equal(await back.evaluate(a=>a.href),dest+q);
     assert.ok((await lit.locator('#info[open]').innerText()).includes('Pilgrim Creek'));
     const [again]=await Promise.all([lit.waitForEvent('popup'),back.click()]);
     await again.locator('.record[open] .conflict-study').waitFor({state:'attached'});
     assert.equal(await again.locator('.record[open]').getAttribute('data-specimen'),'CMVP-'+id);
     for(const page of [lit,again])assert.ok(await page.evaluate(()=>!window.opener&&!document.referrer));
     await again.close();await lit.close();
   }
   await p.goto(dest+'#familyreview');await count('784');
   await p.selectOption('#filter','family:Name proposal');await count('5');
   await p.click('#expand');assert.equal(await p.locator('.family-study .change-note:has-text("Hemiacodon gracilis")').count(),2);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await p.goto(dest+'?record=26');await opened(26,'1271928559');
   assert.match(await p.locator('.family-study').innerText(),/lower molar.*Chadronian/s);
   await p.goto(dest+'#castmodels');await count('6');
   const cm=p.locator('.record > summary').filter({hasText:'12438'}).first();
   await cm.focus();await p.keyboard.press('Enter');await p.waitForURL(dest+'?record=12438');
   await p.keyboard.press('Enter');await p.waitForURL(dest);
   await p.click('#expand');assert.equal(p.url(),dest);
   assert.equal(await p.locator('.cast-source').count(),6);
   assert.equal(await p.locator('.record[open]:has(.cast-source) .works').count(),6);
   await p.locator('.cast-source .skull-plate summary').click();
   assert.equal(await p.locator('.cast-source .skull-plate figure img').evaluate(async i=>{await i.decode();return i.naturalWidth}),1497);
   await p.selectOption('#filter','cast:Strong lead');await count('4');
   await p.selectOption('#filter','cast:Possible lead');await count('2');
   await p.goto(dest+'#CMVP-CS-1271940960');await count('1');
   assert.match(await p.locator('.cast-source').innerText(),/six versus five/);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await p.locator('.cast-source').screenshot({path:'.work/reader-layout/hosted/palate'+width+'.png'});
   await p.goto(dest+'#CMVP-1271928559');await p.locator('.rhino-context').waitFor({state:'visible'});
   assert.equal(await p.locator('.record dt:has-text("Proposed")').count(),0);
   assert.match(await p.innerText('.family-context'),/Rhinocerotidae is already recorded/);
   await p.locator('.rhino-context').scrollIntoViewIfNeeded();
   await p.screenshot({path:'.work/reader-layout/hosted/rhino'+width+'.png'});
   await p.click('#clear');await count('66,463');
   await p.selectOption('#filter','follow:all');await count('299');
   await p.selectOption('#filter','follow:Two published referrals');await count('5');
   await p.selectOption('#filter','');await count('66,463');
   await p.selectOption('#changeLevel','rankSuggestions');await count('2,002');
   await p.selectOption('#filter','advice:Recommend adoption');await count('1,953');
   await p.selectOption('#filter','advice:Check first');await count('49');
   await p.selectOption('#filter','');await count('2,002');
   await p.goto(dest+'?record=69');await opened('69','1271928645');
   const skull=p.locator('.record[open]');
   assert.equal(await skull.locator('.change-note strong').innerText(),'Stegodon');
   assert.match(await skull.locator('.open-topics').innerText(),/Family · Species · Locality · Cast source/);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   if(pre==='/birds/')await skull.locator('.findings>.name-study').screenshot({path:'.work/B036/skull-'+width+'.png'});
   await p.click('#clear');await count('66,463');
   await p.selectOption('#changeLevel','Family');await count('3,669');
   await p.focus('[data-sort=change]');await p.keyboard.press('Enter');
   assert.ok((await p.locator('.change-level span').allTextContents()).every(x=>x.includes('Family')));
   await p.selectOption('#changeLevel','Genus');await count('3,265');
   await p.selectOption('#changeLevel','Species');await count('672');
   await p.click('#clear');await count('66,463');
   await p.locator('#lower').focus();await p.keyboard.press('ArrowRight');
   assert.equal(await p.locator('#lower').inputValue(),'1');
   await p.click('#clear');await p.fill('#search','CM 11748');await count('1');
   await p.waitForURL(dest+'?record=11748');
   await p.locator('.cast-source').waitFor();assert.match(await p.innerText('.cast-source'),/AMNH 18253/);
   await p.locator('.history > summary').click();assert.match(await p.innerText('.evidence-note'),/AMNH 18253/);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.ok((await p.locator('.rowfoot .outlink').getAttribute('href')).startsWith('../../../atlas/paleo?'));
   await p.goto(dest+'#specimenevidence');await count('7');
   await p.click('#expand');assert.equal(await p.locator('.evidence-note').count(),7);
   await p.goto(dest+'#CMVP-1271946855');await count('1');await p.locator('.evidence-note').waitFor({state:'attached'});
   assert.match(await p.innerText('.evidence-note'),/4.54 mm/);
   await p.goto(dest+'#pronghorn');await count('37');
   await p.locator('.record>summary').first().click();await p.locator('.change-note').waitFor({state:'visible'});
   assert.match(await p.innerText('.change-note'),/Merycodus.*Cosoryx/s);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await p.goto(dest+'#literature');await count('64');
   assert.equal(await p.locator('button[data-view=literature]').first().getAttribute('aria-pressed'),'true');
   console.log(pre,width,'passed');
  }
 }
 assert.deepEqual(out,[]);assert.deepEqual(bad,[]);
 console.log(paths.join(', '),'desktop and phone, footer links, guide, filters, navigation, casts, literature round trips and mammoth icon passed. No external requests.');
}finally{
 if(browser)await browser.close();
 proc.kill();
}
