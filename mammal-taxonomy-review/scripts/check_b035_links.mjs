// Exercise each new VP occurrence in both directions with all requests intercepted.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
const dist=path.resolve(root,'../../ericlaslo-website/dist');
const reportFolder=process.argv.includes('--b036')?'B036':'B035';
const handoff=process.argv.indexOf('--handoff');
const input=handoff<0 ? path.join(root,'.work',reportFolder,'hosted.json') : process.argv[handoff+1];
const report=JSON.parse(fs.readFileSync(input,'utf8'));
const added=handoff<0 ? report.added : report.missing;
assert.equal(added.length,handoff<0 ? 24 : report.shared-report.old+report.extra.length);
assert.ok(added.length && new Set(added).size===added.length);
const widths=process.argv.includes('--alternate') ? [375,1280] : [1280,375];
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--host-resolver-rules=MAP * ~NOTFOUND']});
try {
  for(const [base,width] of [['https://cmbirds.org/',widths[0]],['https://ericlaslo.com/birds/',widths[1]]]){
    const ctx=await browser.newContext({serviceWorkers:'block',viewport:{width,height:850},reducedMotion:'reduce'});
    const errors=[];
    ctx.on('weberror',e=>errors.push(e.error().message));
    const mammals=base+'research/vp/mammals/',paleo=base+'research/vp/literature/';
    await ctx.route('**/*',route=>{
      const u=new URL(route.request().url());
      const target=u.origin+u.pathname;
      if(target===base+'assets/analytics.js')return route.fulfill({contentType:'text/javascript',body:''});
      if(target===base+'assets/contact.js')return route.fulfill({path:path.join(dist,'assets/contact.js')});
      if(target===mammals||target===paleo)return route.fulfill({path:path.join(dist,target.slice(base.length),'index.html')});
      errors.push(target);
      return route.abort();
    });
    const page=await ctx.newPage();
    const check=async(p,selector,label,dest)=>{
      const a=p.locator(selector+' .review-links a');
      await a.waitFor({state:'visible'});
      assert.equal(await a.innerText(),label);
      assert.equal(await a.getAttribute('href'),dest);
      assert.equal(await a.getAttribute('target'),'_blank');
      assert.equal(await a.getAttribute('rel'),'noopener noreferrer');
      return a;
    };
    for(const key of added){
      const [id,cat]=key.split('/');
      const query='?'+new URLSearchParams({record:cat,gbif:id});
      await page.goto(mammals+query);
      const forward=await check(page,'.record[open]','Literature review',paleo+query);
      assert.equal(await page.locator('.record[open]').getAttribute('data-specimen'),'CMVP-'+id);
      const [other]=await Promise.all([page.waitForEvent('popup'),forward.click()]);
      const reverse=await check(other,'#info[open]','Taxonomy review',mammals+query);
      assert.ok((await other.locator('#details').innerText()).includes(id),key);
      assert.ok(await other.evaluate(()=>!window.opener&&!document.referrer));
      const [back]=await Promise.all([other.waitForEvent('popup'),reverse.click()]);
      await check(back,'.record[open]','Literature review',paleo+query);
      assert.equal(await back.locator('.record[open]').getAttribute('data-specimen'),'CMVP-'+id);
      assert.ok(await back.evaluate(()=>!window.opener&&!document.referrer));
      await back.close();
      await other.close();
      assert.deepEqual(errors,[]);
    }
    console.log(base,width,added.length,'new literature destinations and exact return links passed');
    await ctx.close();
  }
} finally { await browser.close(); }
