// Exercise grouped and individual listings against the same catalogue.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';

export async function checkConsolidation(p,url){
  const el=s=>p.locator(s);
  const fits=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  const group=el('.comparison').first();
  const address=async id=>p.waitForFunction(u=>location.href===u,url+(id?'?record='+id:''));
  async function allUnder(cat){
    await el('#search').fill(cat);
    await el('#search').press('Enter');
    await el('.record[open] [data-copy="'+cat+'"]').waitFor();
    await el('.record[open] [data-group]').click();
    await address('');
  }
  const numbers=async()=>{
    await group.locator('a[data-member]').first().waitFor({state:'attached'});
    return group.locator('a[data-member]').evaluateAll(links=>
      links.map(a=>new URL(a.href).searchParams.get('record')));
  };
  const audit=async(n,k)=>{
    assert.equal(await el('#count b').innerText(),n.toLocaleString('en-US'));
    assert.equal(await el('#count strong').innerText(),k.toLocaleString('en-US')+' comparisons');
    assert.ok(await p.evaluate(()=>{
      const seen=new Set();
      if(sets.size!==displayed.length)return false;
      for(const lead of displayed){
        const key=comparisonKey[rows[lead][1]],members=sets.get(key);
        if(members[0]!==lead)return false;
        for(const i of members){
          if(key!==comparisonKey[rows[i][1]]||seen.has(i))return false;
          seen.add(i);
        }
      }
      return seen.size===filtered.length&&filtered.every(i=>seen.has(i));
    }));
    await fits();
  };
  assert.ok(await el('#consolidate').isChecked());
  await audit(206753,13764);
  // Keep this independent of the comparison key. A new evidence field must
  // never cause a representative to replace different rendered evidence.
  assert.ok(await p.evaluate(()=>{
    const seen=new Map();
    return G.every((g,i)=>{
      const key=comparisonKey[i];
      if(!seen.has(key)){seen.set(key,g);return true}
      const other=seen.get(key);
      return rationale(g)===rationale(other)&&evidence(g)===evidence(other);
    });
  }));
  // A mixed-preparation comparison narrows to just the selected preparation.
  await allUnder('A1');
  assert.equal((await numbers()).length,336);
  await el('#prep').selectOption('Skins');
  assert.equal((await numbers()).length,195);
  assert.ok(await group.locator('.numbers').evaluate(g=>[...g.children].every(a=>a.title.includes('Skins'))));
  await el('#clear').click();
  await el('[data-tab="Update"]').click();
  await audit(30614,3002);
  await el('#clear').click();
  await el('[data-tab="Review"]').click();
  await audit(1548,413);
  await el('#clear').click();
  await allUnder('P25907');
  assert.equal(await el('#records > details').count(),1);
  assert.equal(await group.locator('.reason .box > p').count(),1);
  assert.match(await group.locator(':scope > summary').innerText(),/50 records/);
  const ids=await numbers();
  assert.equal(ids.length,50);
  const share=group.locator('.group-footer');
  assert.equal(await share.locator('a').innerText(),'Link to group');
  assert.equal(await share.locator('button').innerText(),'Copy link');
  const hash=await share.locator('a').getAttribute('href');
  assert.match(hash,/^#comparison=[A-Z]\d+$/);
  await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,
    value:{writeText:async value=>{window.testCopy=value}}}));
  try{
    await share.locator('button').click();
    assert.equal(await p.evaluate(()=>window.testCopy),(url.startsWith('file:')?'https://cmbirds.org/research/avilist/':url)+hash);
  }finally{await p.evaluate(()=>{delete navigator.clipboard;delete window.testCopy})}
  await share.locator('a').click();
  await el('#context button').waitFor();
  assert.deepEqual(await numbers(),ids);
  await el('#clear').click();
  await allUnder('P25907');
  assert.deepEqual(ids,await p.evaluate(()=>filtered.map(i=>rows[i][0])));
  assert.equal(new Set(ids).size,50);
  await fits();
  const find=group.locator('.find-number');
  await find.fill('CM '+ids.at(-1).toLowerCase());
  const shown=group.locator('a[data-member]:visible');
  assert.equal(await shown.count(),1);
  await shown.press('Enter');
  await address(ids.at(-1));
  assert.ok(await share.isHidden());
  assert.equal(await group.locator('.member-detail .rowfoot a').first().innerText(),'Link to record');
  assert.ok((await group.locator('.member-detail').innerText()).includes(ids.at(-1)));
  await fits();
  // A local search helps navigate. It never silently trims the copy or CSV.
  await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,
    value:{writeText:async value=>{window.testCopy=value}}}));
  try{
    await group.locator('[data-copy]').click();
    assert.equal(await p.evaluate(()=>window.testCopy),(url.startsWith('file:')?'https://cmbirds.org/research/avilist/':url)+'?record='+ids.at(-1));
    await group.locator('[data-copy-numbers]').click();
    assert.deepEqual(await p.evaluate(()=>window.testCopy.split('\n')),ids);
  }finally{
    await p.evaluate(()=>{delete navigator.clipboard;delete window.testCopy});
  }
  await find.fill('ZZZ');
  assert.equal(await shown.count(),0);
  assert.ok(await group.locator('.member-detail').isHidden());
  await address('');
  await find.fill('');
  await shown.first().click();await address(ids[0]);
  assert.equal(await group.locator('.member-hint').innerText(),'Showing '+ids[0]+' below.');
  await shown.nth(1).click();await address(ids[1]);
  assert.equal(await group.locator('.member-hint').innerText(),'Showing '+ids[1]+' below.');
  await p.goBack();await address('');
  assert.equal(await group.locator('.numbers a[aria-current]').count(),0);
  assert.deepEqual(await numbers(),ids);
  await shown.first().click();await group.locator('[data-dismiss]').click();await address('');
  const [d]=await Promise.all([p.waitForEvent('download'),el('#export').click()]);
  assert.ok(d.suggestedFilename().endsWith('-50.csv'));
  const csv=await readFile(await d.path(),'utf8');
  assert.deepEqual(Array.from(csv.matchAll(/^"(P\d+)",/gm),m=>m[1]),ids);
  await el('#consolidate').uncheck();
  assert.deepEqual(await el('.record .cat').allInnerTexts(),ids);
  await el('#consolidate').check();
  assert.deepEqual(await numbers(),ids);
  await el('#histogram button:last-child').click();
  const narrowed=await p.evaluate(()=>filtered.map(i=>rows[i][0]));
  assert.ok(narrowed.length&&narrowed.length<ids.length);
  if(narrowed.length>1)assert.deepEqual(await numbers(),narrowed);
  else assert.equal(await el('.record .cat').innerText(),narrowed[0]);
  if(narrowed.length>1){
    await share.locator('a').click();
    await p.waitForFunction(()=>document.querySelector('#context').innerText.includes('Shared comparison'));
    assert.deepEqual(await numbers(),narrowed);
  }
  await el('#clear').click();
  await allUnder('S11606');
  assert.equal((await numbers()).length,14);
  assert.equal(await group.locator('.review-links a').count(),0);
  await group.locator('.numbers [href="?record=S11606"]').click();
  assert.match(await group.locator('.member-detail .review-links a').getAttribute('href'),/research\/literature\/\?record=S11606$/);
  await group.locator(':scope > summary').click();await address('');
  await el('#clear').click();
  await allUnder('E841');
  await el('#expand').evaluate(b=>{if(b.textContent==='Expand page')b.click()});
  const pair=el('.comparison:has(.numbers [href="?record=E841"])');
  await pair.locator('.numbers [href="?record=E841"]').click();
  assert.ok(await pair.locator('.member-detail a[href*="egg-reader/?e=E841"]').count());
  assert.equal(await pair.locator('.member-detail .rowfoot .globe svg').count(),2);
  assert.equal(await pair.locator('.member-detail .rowfoot a[href$="ornis/?E841"]').count(),1);
  assert.equal(await pair.locator('a[href^="#set="],a[href*="explore.avilist.org"],a[href*="avilist.org/checklist/"]').count(),0);
  assert.match(await pair.locator('.member-detail').innerText(),/Eggs from holotype/);
  await pair.locator('.numbers [href="?record=P57348"]').click();
  assert.equal(await pair.locator('.member-detail a[href*="egg-reader/?e=E841"]').count(),0);
  assert.ok(await pair.locator('.member-detail [data-copy="P57348"]').count());
  await el('#clear').click();
  // Same ORNIS and AviList names but different evidence must stay separate.
  await p.goto(url+'#research=lakejays');
  await p.waitForFunction(()=>document.querySelector('#count b').textContent==='7');
  const why=[];
  for(const id of ['P127402','P127404']){
    const single=el('.record').filter({has:el('.cat').filter({hasText:id})});
    await single.locator(':scope > summary').click();
    why.push(await single.locator('.box > p').first().innerText());
  }
  assert.notEqual(why[0],why[1]);
  await el('#clear').click();await address('');
  console.log('Consolidation passed. All visible records covered once, 50→1, copy, CSV, links, filters and distinct evidence.');
}
