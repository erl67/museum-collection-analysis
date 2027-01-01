// Check the new attribution and measurement filters against the actual exported IDs.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),
  fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),
  {spawnSync}=require('node:child_process');
const home=path.resolve(__dirname,'..'),dist=path.resolve(home,'../../ericlaslo-website/dist');
const src=path.join(home,'deliverables/Carnegie_Herps_Audit_2005-2026.html');
const route='research/herps/literature/';
const compare=String.raw`
import csv,io,sqlite3,sys,re
c=sqlite3.connect('file:private/audit.sqlite?mode=ro',uri=True)
body=sys.stdin.buffer.read().decode('utf-8-sig')
assert not re.search(r'(?i)decimalLatitude|decimalLongitude|verbatimLocality|georeferenceRemarks|identificationRemarks|[A-Z]:\\Users|/private/|file://|localhost|(?:access_token|signature|api_key)=',body)
rows=list(csv.DictReader(io.StringIO(body,newline='')))
assert rows and all(None not in r and all(not v.startswith(('=','+','-','@','\t','\r')) for v in r.values()) for r in rows)
if sys.argv[1] not in ('exact','all'):
    assert list(rows[0])=='id work year record catalogue printed source locator use confidence confirmed_use basis discrepancy'.split()
if sys.argv[1] in ('exact','all'):
    q="select id from works where credit='Dataset-only'"
    if sys.argv[1]=='exact':
        q+=" and json_extract(public,'$.type') in ('Journal article','Museum serial') and id in (select work from confirmed)"
    assert all(r['attribution']=='Dataset-only' for r in rows)
    assert ('R100' in {r['id'] for r in rows})==(sys.argv[1]=='all')
elif sys.argv[1] in ('R194','R195','R196','R197','R198','R199','R200','R201','R202','R203','R204','R205','R206','R207','R208','R209','R210','R212','R213','R215'):
    work=sys.argv[1]
    expected=set(c.execute("""select e.id,cat,printed,grade,iif(e.id in (select id from confirmed),'Yes','No')
        from evidence e join records using(g) where e.work=?""",(work,)))
    actual={(r['id'],r['catalogue'],r['printed'],r['confidence'],r['confirmed_use']) for r in rows}
    assert expected==actual and len(actual)==len(rows)==[6,11,3,1,107,44,271,11,2,15,2,1,39,19,8,2,43,0,1,105,0,29][int(work[1:])-194]
    assert all(r['work']==work for r in rows)
    print(work,len(rows),'rows verified with grade, use and printed token')
    sys.exit(0)
elif sys.argv[1] in ('R149','other'):
    q="select id from confirmed where work"+('=' if sys.argv[1]=='R149' else '!=')+"'R149'"
    assert all(r['confirmed_use']=='Yes' and (r['work']=='R149')==(sys.argv[1]=='R149') for r in rows)
elif sys.argv[1] in ('R117','R120','R123','R140','R143','R144','R146','R148','R158','R161','R169','R185'):
    work=sys.argv[1]
    keys=[int(r['catalogue']) for r in rows]
    assert keys==sorted(keys)
    actual=[(r['id'],r['catalogue'],r['printed'],r['confidence'],r['confirmed_use']) for r in rows]
    expected=list(c.execute("""select e.id,cat,printed,grade,iif(e.id in (select id from confirmed),'Yes','No')
        from evidence e join records using(g) where e.work=? order by cast(cat as integer)""",(work,)))
    assert actual==expected and len(actual)=={'R117':7,'R120':115,'R123':2,'R140':4,'R143':11,'R144':9,'R146':1,'R148':6,'R158':8,'R161':5,'R169':2,'R185':2}[work]
    assert all(r['work']==work for r in rows)
    print(work,len(rows),'catalogues checked in order')
    sys.exit(0)
else:
    q="select evidence_id from reuse_links"
    assert all(r['use']=='Reuse of species means' and r['confirmed_use']=='Yes' for r in rows)
    assert not any(r['catalogue'] in ('135531','135532','29814','11431') for r in rows)
    assert sum(r['catalogue']=='4181' for r in rows)==2
    assert sum(r['catalogue']=='135787' for r in rows)==1
    assert sum(r['id'].startswith('E99-') for r in rows)==706
    assert {r['catalogue'] for r in rows if r['id'].startswith('E99-') and r['catalogue'] in ('29138','29139')}=={'29138','29139'}
    assert sum(r['id'].startswith('E103-') for r in rows)==31
    assert any(r['id']=='E103-786309041' and r['catalogue']=='72360' for r in rows)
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
    await p.locator('#clear').click();
    await p.locator('#byStudy').selectOption('R149');
    await check('R149');
    await p.locator('#clear').click();
    await p.locator('#extra').selectOption('Confirmed uses outside Bionomia');
    await check('other');
    await p.locator('#clear').click();
    await p.locator('#order').selectOption('cat');
    for(const id of ['R117','R120','R123','R140','R143','R144','R146','R148','R158','R161','R169','R185','R194','R195','R196','R197','R198','R199','R200','R201','R202','R203','R204','R205','R206','R207','R208','R209','R210','R212','R213','R215']){
      await p.locator('#byStudy').selectOption(id);
      await check(id);
    }
    assert.deepEqual(errors,[]);await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
