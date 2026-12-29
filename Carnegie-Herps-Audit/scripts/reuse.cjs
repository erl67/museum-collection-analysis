// Check the new attribution and measurement filters against the actual exported IDs.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),
  fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),
  {spawnSync}=require('node:child_process');
const home=path.resolve(__dirname,'..'),dist=path.resolve(home,'../../ericlaslo-website/dist');
const src=path.join(home,'deliverables/Carnegie_Herps_Audit_2005-2026.html');
const route='research/herps/literature/';
const compare=String.raw`
import csv,io,sqlite3,sys
c=sqlite3.connect('file:private/audit.sqlite?mode=ro',uri=True)
rows=list(csv.DictReader(io.TextIOWrapper(sys.stdin.buffer,encoding='utf-8-sig',newline='')))
if sys.argv[1] in ('exact','all'):
    q="select id from works where credit='Dataset-only'"
    if sys.argv[1]=='exact':
        q+=" and json_extract(public,'$.type') in ('Journal article','Museum serial') and id in (select work from confirmed)"
    assert all(r['attribution']=='Dataset-only' for r in rows)
    assert ('R100' in {r['id'] for r in rows})==(sys.argv[1]=='all')
else:
    q="select evidence_id from reuse_links"
    assert all(r['use']=='Reuse of species means' and r['confirmed_use']=='Yes' for r in rows)
    assert not any(r['catalogue'] in ('135531','135532','29814','11431') for r in rows)
    assert sum(r['catalogue']=='4181' for r in rows)==2
    assert sum(r['catalogue']=='135787' for r in rows)==1
    assert sum(r['id'].startswith('E99-') for r in rows)==704
ids={r[0] for r in c.execute(q)}
assert len(rows)==len(ids) and {r['id'] for r in rows}==ids
print(sys.argv[1],len(ids),'rows match')
`;
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
  for(const base of ['', 'https://cmbirds.org/', 'https://ericlaslo.com/birds/']){
    const p=await b.newPage({viewport:{width:base.includes('birds/')?375:1280,height:840},serviceWorkers:'block',acceptDownloads:true});
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.route(/^https?:/,r=>{
      const u=new URL(r.request().url()),key=u.origin+u.pathname;
      if(base&&key===base+route)return r.fulfill({path:path.join(dist,route,'index.html')});
      if(base&&key===base+'assets/contact.js')return r.fulfill({path:path.join(dist,'assets/contact.js')});
      if(base&&key===base+'assets/analytics.js')return r.fulfill({body:'',contentType:'application/javascript'});
      errors.push(key);return r.abort();
    });
    await p.goto(base?base+route:pathToFileURL(src).href);
    const check=async mode=>{
      const [d]=await Promise.all([p.waitForEvent('download'),p.locator('#download').click()]);
      const run=spawnSync('python',['-B','-c',compare,mode],{cwd:home,windowsHide:true,input:fs.readFileSync(await d.path()),encoding:'utf8'});
      assert.equal(run.status,0,run.stderr);console.log(base||'file',run.stdout.trim());
    };
    for(const [view,selector] of [['exact','#creditExact'],['all','#creditAll']]){
      await p.locator(selector).click();
      await p.locator('#gradeBar [data-do="credit:Dataset-only"]').click();
      await check(view);
      await p.locator('#creditClear').click();
    }
    await p.locator('[data-do="t:1"]').first().click();
    await p.locator('#use').selectOption('Reuse of species means');
    await check('reuse');
    assert.deepEqual(errors,[]);await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
