// Read the prepared companion in place. A routing-only catalogue card has no literature return.
const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict');
const {asset,settled}=require('../../review-style/literature-test.cjs');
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
    const response=asset(r,site+lit,dist,lit);if(response)return response;
    if(address===site+'assets/analytics.js')return r.fulfill({body:'',contentType:'text/javascript'});
    if(address===site+'assets/contact.js')return r.fulfill({path:path.join(dist,'assets/contact.js')});
    errors.push(address);return r.abort()
   });
   const added=process.argv.includes('--new');
   const previous=[['68241','786293825','R29'],['49012','786165927','R12'],
       ['72360','786309041','R18'],['127720','786533880','R18'],['52753','786229084','R95'],
       ['37480','786117575','R96'],['143110','786480662','R51'],
       ['4181','785968221','R98'],['34314','786108423','R97'],['135787','786468831','R99'],['135531','786467978','R51'],
       ['29138','786088901','R99'],['147859','786492571','R102'],['72360','786309041','R103'],
       ['R3198','786194514','R126'],['144563','786485976','R120'],['144562','786485974','R120'],
       ['12990','786018003','R117'],['134799','786466930','R123'],['88474','786355486','R114'],
       ['157693','1143471726',null]];
   const current=[['P988','786172690','R204'],['27601','786083158','R210'],['57505','786249737','R213'],
       ['S7412','786207686','R215'],['64613','786277036','R207'],['157606','1143471717','R149'],['27453','786083277','R137'],['S9417','786215336','R160'],
       ['157697','1143471721','R163'],['57006','786228736','R148'],['116306','786440152','R169'],
       ['37194','785952494','R185'],['157706','1143472541','R201'],
       ['R313','786183636','R199'],['51741','786227636','R202'],['41785','786136182','R200'],['157693','1143471726',null]];
   for(const [cat,id,work] of (added?current:previous)){
    const q='?record='+cat+'&gbif='+id;
    await p.goto(site+lit+q+(work?'&work='+work:''));
    await settled(p);
    if(added&&work)assert.equal(await p.locator('#info[open] [data-do="p:'+work+'"]').count(),1);
    const next=await p.locator('#info[open] .review-links a').getAttribute('href');
    assert.equal(next,site+tax+q);
    await p.goto(next);
    const card=p.locator('.record[open]');await card.waitFor();
    const back=card.locator('.review-links a');
    const registered=await p.evaluate(key=>reviewTarget.matches.includes(key),id+'/'+cat);
    if(!added||!work||cat==='37194')assert.equal(registered,!!work);
    assert.equal(await back.count(),registered?1:0);
    if(work&&!registered)console.log(site,cat,work,'awaiting taxonomy refresh');
    if(registered){
     // Taxonomy checks the paired input and now generates catalogue-only links.
     // Verify the resulting literature card still selects the original occurrence.
     const link=await back.getAttribute('href');assert.equal(link,site+lit+'?record='+cat);
     await p.goto(link);await settled(p);
     assert.equal(await p.locator('#info[open] h2 [data-specimen]').getAttribute('data-specimen'),id);
     assert.equal(await p.locator('#details [data-do="p:'+work+'"]').count(),1);
    }
    assert.deepEqual(errors,[]);
    if(!work||registered)console.log(site,cat,work||'no evidence','OK');
   }
   await p.close()
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
