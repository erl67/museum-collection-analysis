// Read the prepared companion in place. A routing-only catalogue card has no literature return.
const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict');
const dist=path.resolve(__dirname,'../../../ericlaslo-website/dist');
const lit='research/herps/literature/',tax='research/herps/taxonomy/';
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const [site,width] of [['https://cmbirds.org/',1280],['https://ericlaslo.com/birds/',375]]){
   const p=await b.newPage({viewport:{width,height:840},serviceWorkers:'block'});
   const errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.route(/^https?:/,r=>{
    const u=new URL(r.request().url()),address=u.origin+u.pathname;
    for(const dir of [lit,tax])if(address===site+dir)return r.fulfill({path:path.join(dist,dir,'index.html')});
    if(address===site+'assets/analytics.js')return r.fulfill({body:'',contentType:'text/javascript'});
    if(address===site+'assets/contact.js')return r.fulfill({path:path.join(dist,'assets/contact.js')});
    errors.push(address);return r.abort()
   });
   for(const [cat,id,work] of [['68241','786293825','R29'],['49012','786165927','R12'],
       ['72360','786309041','R18'],['127720','786533880','R18'],['52753','786229084','R95'],
       ['37480','786117575','R96'],['143110','786480662','R51'],
       ['4181','785968221','R98'],['34314','786108423','R97'],['135787','786468831','R99'],['135531','786467978','R51'],
       ['157606','1143471717',null]]){
    const q='?record='+cat+'&gbif='+id;
    await p.goto(site+lit+q+(work?'&work='+work:''));
    const next=await p.locator('#info[open] .review-links a').getAttribute('href');
    assert.equal(next,site+tax+q);
    await p.goto(next);
    const card=p.locator('.record[open]');await card.waitFor();
    const back=card.locator('.review-links a');
    assert.equal(await back.count(),work?1:0);
    if(work){
     // Taxonomy checks the paired input and now generates catalogue-only links.
     // Verify the resulting literature card still selects the original occurrence.
     const link=await back.getAttribute('href');assert.equal(link,site+lit+'?record='+cat);
     await p.goto(link);
     assert.equal(await p.locator('#info[open] h2 [data-specimen]').getAttribute('data-specimen'),id);
     assert.equal(await p.locator('#details [data-do="p:'+work+'"]').count(),1);
    }
    assert.deepEqual(errors,[]);
    console.log(site,cat,work||'no evidence','OK');
   }
   await p.close()
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
