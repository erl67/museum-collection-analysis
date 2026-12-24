// Exercise actual local record links on the Atlas preview. Block all third-party requests.
import fs from 'node:fs/promises';
import {chromium} from 'playwright';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const samples=JSON.parse(await fs.readFile('.work/workbook.json','utf8')).sample_links;
const root=resolve(process.argv[3]||'../../museum-atlas');
const python=process.argv[2]||'python';
const server=spawn(python,['-B','atlas.py','preview','--port','0'],{
   cwd:root,windowsHide:true,stdio:['ignore','pipe','pipe']});
let errors='',browser;
server.stderr.on('data',x=>{errors=(errors+x).slice(-2000)});
try{
  const base=await new Promise((ok,fail)=>{
    let s='';
    const timer=setTimeout(()=>fail(Error('Preview did not start. '+errors)),18000);
    server.stdout.on('data',b=>{
      s+=b;
      const address=s.match(/http:\/\/127\.0\.0\.1:\d+/);
      if(address){clearTimeout(timer);ok(address[0]);}
    });
    server.once('exit',()=>{clearTimeout(timer);fail(Error(errors));});
  });
  const engine=process.env.CHROME_BIN ? {executablePath:process.env.CHROME_BIN} :
    process.platform==='win32'?{channel:'msedge'}:{};
  browser=await chromium.launch({headless:true,...engine,args:['--enable-unsafe-swiftshader','--disable-background-networking']});
  const context=await browser.newContext({serviceWorkers:'block',reducedMotion:'reduce'});
  await context.route('**/*',r=>{
    const url=new URL(r.request().url());
    return /^https?:$/.test(url.protocol)&&url.origin!==base?r.abort():r.continue();
  });
  const page=await context.newPage();
  page.on('pageerror',e=>console.warn(String(e).slice(0,240)));
  const passed=[];
  for(const test of samples){
    const target=new URL(test.url);
    assert.equal(target.host,'cmbirds.org');
    const response=await page.goto(base+target.pathname+target.search);
    assert.equal(response.status(),200);
    const result=await page.evaluate(async()=>{
      await (await import(document.querySelector('script[type=module]').src)).ready;
      return [document.getElementById('detail-title')?.innerText,document.querySelector('#details a[href*="gbif.org/occurrence/"]')?.href];
    });
    assert.deepEqual(result,[test.number,'https://www.gbif.org/occurrence/'+test.gbif]);
    console.log('Matched',test.layer,test.number,test.gbif);
    passed.push(test);
  }
  await fs.writeFile('.work/browser.json',JSON.stringify({mode:'loopback',tested:passed},null,2));
}finally{
  if (browser) await browser.close();
  if(server.exitCode===null){server.kill();await once(server,'exit');}
}
