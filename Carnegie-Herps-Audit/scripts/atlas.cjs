// Intercept both layouts at the browser boundary. No live requests, no changes to Atlas.
const {chromium} = require('playwright');
const path = require('node:path'), fs = require('node:fs'), assert = require('node:assert/strict');
const dist = path.resolve(__dirname,'../../../museum-atlas/dist');
const cards = [
 ['types','P988','786172690','Holotype'],
 ['syntypes-paratypes','P985','786172677','Paratype'],
 ['alcohol','27601','786083158',undefined],
 ['alcohol','57505','786249737',undefined],
 ['types','51741','786227636','Holotype'],
 ['syntypes-paratypes','39983','786126507','Paratype'],
 ['alcohol','157706','1143472541',undefined],
 ['alcohol','27453','786083277',undefined],
 ['alcohol','157697','1143471721',undefined],
 ['alcohol','S9417','786215336',undefined],
 ['syntypes-paratypes','29138','786088901','Paratype'],
 ['alcohol','R3198','786194514',undefined],
 ['alcohol','147859','786492571',undefined],
 ['alcohol','26235','786078905',undefined],
 ['types','3312','785967935','Holotype'],
 ['syntypes-paratypes','P1772','786176907','Syntype'],
 ['syntypes-paratypes','3283','785967623','Paratype'],
 ['syntypes-paratypes','14136','786021644','Paratype'],
 ['syntypes-paratypes','38978','786123193','Paratype'],
 ['syntypes-paratypes','53198','786231592','Paratype'],
 ['alcohol','68241','786293825',undefined],
 ['alcohol','127720','786533880',undefined],
 ['alcohol','52753','786229084',undefined],
 ['alcohol','59651','786258920',undefined],
 ['alcohol','157606','1143471717',undefined],
 ['syntypes-paratypes','P1772','785967623','mismatch']
];
async function inspect(b,base,width) {
 const p=await b.newPage({viewport:{width,height:820},serviceWorkers:'block'});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.setDefaultTimeout(65000);
 await p.route(/^https?:/,async r=>{
   const u=new URL(r.request().url()), key=u.origin+decodeURIComponent(u.pathname);
   if(key.startsWith(base+'assets/'))return r.fulfill({contentType:'application/javascript',body:''});
   if(!key.startsWith(base+'atlas/'))return r.abort();
   const f=path.resolve(dist,key.slice((base+'atlas/').length)||'index.html');
   if(!f.startsWith(dist+path.sep)||!fs.existsSync(f)){errors.push('missing '+f);return r.abort()}
   return r.fulfill({path:f,...(f.endsWith('.js')?{contentType:'text/javascript'}:{})});
 });
 try{
 for(const [layer,cat,g,type] of cards){
   await p.goto(base+'atlas/?layer=herps-'+layer+'&record='+cat+'&gbif='+g);
   const panel=p.locator('#details');
   if(type==='mismatch'){
     await p.locator('#notice').filter({hasText:/unavailable/}).waitFor();
     assert(!await panel.isVisible());
   }else{
     await panel.waitFor();
     assert.equal(await p.locator('#detail-title').innerText(),cat);
     assert.equal(await panel.locator('a[href*="gbif.org/occurrence/"]').first().getAttribute('href'),'https://www.gbif.org/occurrence/'+g);
     const fields=await panel.locator('.field').evaluateAll(rows=>Object.fromEntries(rows.map(row=>[row.querySelector('dt').textContent,row.querySelector('dd').textContent])));
     assert.equal(fields['Type status'],type);
     assert(fields.Preparation.toLowerCase().includes('alcohol'));
   }
   assert.deepEqual(errors,[]);
   console.log('Atlas',base,cat,g,type||'preparation','OK');
 }
 }catch(e){console.error(errors.slice(0,5),await p.locator('#notice').textContent({timeout:500}).catch(()=>''));throw e}
 finally{await p.close()}
}
(async()=>{
 const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']});
 try{for (const [base,width] of [['https://cmbirds.org/',1280],['https://ericlaslo.com/birds/',390]])await inspect(b,base,width)}
 finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
