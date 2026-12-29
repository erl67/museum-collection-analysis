// Exercise the same routes in the offline file and in the prepared website.
// The caller supplies a browser page with non-local requests blocked.
import assert from 'node:assert/strict';

export async function checkSpecimenLinks(p,url,defaultCount){
  const el=s=>p.locator(s);
  const row='.record > summary';
  const address=async cat=>{
    const target=url+(cat?'?record='+cat:'');
    await p.waitForFunction(s=>location.href===s,target);
    assert.equal(p.url(),target);
  };
  const opened=async (cat,search=cat)=>{
    await p.waitForFunction(c=>document.querySelector('#count b')?.textContent==='1' &&
      document.querySelector('.record[open] .cat')?.firstChild.textContent===c,cat);
    await address(cat);
    assert.equal(await el('#search').inputValue(),search);
  };
  const reset=async()=>{
    await el('#clear').click();
    await address('');
    assert.equal(await el('#count b').innerText(),defaultCount.toLocaleString('en-US'));
  };
  async function copy(cat){
    // Intercept just this page's write, leaving the system clipboard untouched.
    await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,
      value:{writeText:async value=>{window.copiedLink=value}}}));
    try{
      await el('[data-copy="'+cat+'"]').click();
      assert.equal(await p.evaluate(()=>window.copiedLink),(url.startsWith('file:')?'https://cmbirds.org/research/avilist/':url)+'?record='+cat);
    }finally{
      await p.evaluate(()=>{delete navigator.clipboard;delete window.copiedLink});
    }
  }
  await p.goto(url+'?record=P28274');
  await opened('P28274');
  const specimen=el('.record[open]');
  const home=await el('#about .projects-home').evaluate(a=>a.href);
  const foot=specimen.locator('.pair + .rowfoot');
  assert.deepEqual(await foot.locator(':scope > *').evaluateAll(nodes=>nodes.slice(0,4).map(n=>n.textContent)),['Link to record','·','Copy link','ORNIS ↗']);
  assert.equal(await foot.locator('a').first().getAttribute('href'),'?record=P28274');
  assert.equal(await foot.locator('a[href*="ornis/"]').evaluate(a=>a.href),home+'ornis/?P28274');
  assert.equal(await foot.locator('.globe').evaluate(a=>a.href),home+'atlas/?layer=types&record=P28274');
  assert.equal(await foot.locator('.globe svg').count(),1);
  assert.equal((await foot.locator('.globe').textContent()).trim(),'');
  assert.match(await foot.locator('.globe').getAttribute('aria-label'),/P28274.*Atlas.*Types/);
  assert.equal(await specimen.locator('a[href^="#set="],a[href*="explore.avilist.org"],a[href*="avilist.org/checklist/"]').count(),0);
  assert.equal(await el('.sources a[href*="explore.avilist.org"],.sources a[href*="avilist.org/checklist/"]').count(),2);
  assert.match(await specimen.innerText(),/Carriker Jr., Melbourne Armstrong/);
  assert.doesNotMatch(await specimen.textContent(),/Catalogue remarks|Source: Melbourne|ORNIS · P28274|Earlier types review/);
  assert.match(await specimen.innerText(),/agree with AviList/);
  await p.goto(url+'?record=P8503');
  await opened('P8503');
  assert.match(await specimen.innerText(),/Source: Witmer Stone/);
  await reset();
  for(const [input,cat] of [['?record=P4','P4'],['?S11606','S11606'],['?record=A1','A1'],['?CM%20p004','P4'],
    ['#record=P4','P4'],['#record=A3000','A3000'],['#specimen=S11606','S11606']]){
    await p.goto(url+input);
    await opened(cat);
    if (cat==='S11606'||cat==='A1') {
      const related=el('.record[open] .review-links a');
      const match=cat==='S11606'||await p.evaluate(c=>reviewTarget.matches.includes(c),cat);
      assert.equal(await related.count(),match?1:0);
      if(match){
        const root=await el('#about .projects-home').evaluate(a=>a.href);
        assert.equal(await related.innerText(),'Literature review');
        assert.equal(await related.evaluate(a=>a.href),new URL('research/literature/?record='+cat,root).href);
      }
    }
    await copy(cat);
    await reset();
  }
  for(const [input,cat] of [['?37','P37'],['?CM37','A37']]){
    await p.goto(url+input);
    const picker=el('.specimen-picker[open]');
    await picker.waitFor();
    const choices=['A37','E37','F37','P37','S37'].map(c=>'?record='+c);
    assert.deepEqual(await picker.locator('a').evaluateAll(items=>items.map(a=>a.getAttribute('href'))),choices);
    assert.ok(await picker.evaluate(d=>d.scrollWidth<=d.clientWidth));
    await picker.locator('a[href="?record='+cat+'"]').press('Enter');
    await opened(cat);
    if (cat==='S11606'||cat==='A1') {
      const related=el('.record[open] .review-links a');
      const match=cat==='S11606'||await p.evaluate(c=>reviewTarget.matches.includes(c),cat);
      assert.equal(await related.count(),match?1:0);
      if(match){
        const root=await el('#about .projects-home').evaluate(a=>a.href);
        assert.equal(await related.innerText(),'Literature review');
        assert.equal(await related.evaluate(a=>a.href),new URL('research/literature/?record='+cat,root).href);
      }
    }
    await copy(cat);
    await reset();
  }
  await p.goto(url+'?record=S9999999');
  await el('.specimen-picker[open]').waitFor();
  assert.equal(await el('#specimen-picker-title').innerText(),'Specimen not found');
  await p.keyboard.press('Escape');
  await address('');
  await el('#consolidate').uncheck();
  // Bulk expansion is not a selection. The most recently opened row is.
  await el('#expand').click();
  await address('');
  await el('#expand').click();
  await el(row).first().press('Enter');
  await address('A1');
  await el(row).nth(1).click();
  await address('A2');
  await el(row).nth(1).click();
  await address('A1');
  await el(row).first().press('Enter');
  await address('');
  await el('#consolidate').check();
  await el('#search').fill('CM E841');
  await el('#search').press('Enter');
  await opened('E841','CM E841');
  assert.equal(await el('.record a[data-go="P57348"]').getAttribute('href'),'?record=P57348');
  await el('.record a[data-go="P57348"]').click();
  await opened('P57348');
  await p.goBack();await opened('E841');
  await p.goForward();await opened('P57348');
  await p.reload();await opened('P57348');
  await el('.record a[data-go="E841"]').click();await opened('E841');
  await reset();
  await p.goto(url+'#prep=types');
  await el('#typeNote a[href="?record=E841"]').click();
  await opened('E841');
  await p.goBack();
  await p.waitForFunction(()=>document.querySelector('#count b')?.textContent==='534');
  assert.equal(p.url(),url+'#prep=types');
  await reset();
  await p.goto(url+'?private=local-test&record=P4');
  await el('.record[open] [data-copy="P4"]').waitFor();
  await copy('P4');
  await p.goto(url);
  await p.waitForFunction(s=>document.querySelector('#count b')?.textContent===s,defaultCount.toLocaleString('en-US'));
  console.log('Record links, picker, copy, keyboard, history and bookmarks passed on',new URL(url).protocol);
}
