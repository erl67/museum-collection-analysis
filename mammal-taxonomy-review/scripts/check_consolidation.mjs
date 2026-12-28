// Validate the entire visible catalogue independently of the grouping code.
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {chromium} from 'playwright';

const source=new URL('../review/index.html',import.meta.url);
const packed=readFileSync(source,'utf8').split('<script id="payload" type="application/octet-stream">')[1].split('</script>')[0];
const data=JSON.parse(gunzipSync(Buffer.from(packed,'base64')));
const {rows,groups}=data;
const col=Object.fromEntries(data.keys.map((k,i)=>[k,i]));
const compact=s=>s.replace(/\s+/g,'').toUpperCase().replace(/^([A-Z]*)0+(?=\d)/,'$1');
const duplicates=new Map();
for(const r of rows){
  const n=compact(r[col.cat]);
  duplicates.set(n,(duplicates.get(n)||0)+1);
}
const browser=await chromium.launch({headless:true,...(existsSync(chromium.executablePath())?{}:{channel:'msedge'})});
try{
  const errors=[],seen=new Set();
  const ctx=await browser.newContext({serviceWorkers:'block',viewport:{width:1280,height:880}});
  await ctx.route('**/*',r=>{
    if(r.request().url().startsWith('file:'))return r.continue();
    errors.push('Unexpected request');return r.abort();
  });
  const p=await ctx.newPage();
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(source.href);await p.waitForSelector('.record');
  let n=0,singles=0,types=0,combined=0,biggest=0,shared=0,pages=0;
  do{
    const page=await p.evaluate(()=>{
      const list=document.querySelector('#list');
      document.querySelector('#expand').click();
      const records=[...list.querySelectorAll('details.record')].map(d=>{
        const entries=[...d.querySelectorAll('[data-member]')].map(a=>[+a.dataset.member,a.getAttribute('href')]);
        const sid=d.dataset.specimen;
        const members=sid?[[+d.dataset.i,d.querySelector('.rowfoot a').getAttribute('href')]]:entries;
        return [sid,d.dataset.comparison,members,d.querySelector('summary .cat').innerText];
      });
      const next=document.querySelector('#navBottom [data-go="1"]');
      const more=!next.disabled;
      if(more)next.click();
      return {more,records};
    });
    pages++;
    for(const [sid,id,items,title] of page.records){
      n++;
      if(sid){
        assert.equal(items.length,1);singles++;
      }else{
        assert.ok(id&&items.length>1);
        assert.ok(title.startsWith(items.length.toLocaleString('en-US')+' records'));
        combined++;biggest=Math.max(biggest,items.length);
      }
      const first=rows[items[0][0]];
      for(const [i,link] of items){
        const row=rows[i],s=row[col.sid],k=compact(row[col.cat]);
        assert.ok(!seen.has(s),'Duplicate '+s);
        seen.add(s);
        if(duplicates.get(k)>1)shared++;
        assert.equal(link,'?record='+k+(duplicates.get(k)>1?'&gbif='+s.slice(5):''),s);
        if(sid){
          assert.equal(sid,s);
          if(row[col.type])types++;
        }else{
          assert.equal(id,groups[row[col.gid]].id);
          assert.equal(first[col.gid],row[col.gid]);
          assert.deepEqual(data.individual[first[col.sid]],data.individual[s]);
          assert.ok(!row[col.type]&&!row[col.warning]&&!data.individual[s]?.check&&!data.individual[s]?.limited);
          for(const study of [data.cases,data.ages,data.companions,data.followups,data.other.held,data.other.matches,
              data.revisit,data.quarry,data.detailed,data.familyStudy.records,data.conflictReview,data.traceReview]){
            assert.ok(!study[s],'Independent finding hidden for '+s);
          }
        }
      }
    }
    if(!page.more)break;
    assert.ok(pages<=148);
  }while(true);
  assert.deepEqual([seen.size,types,n,groups.length],[66463,336,7374,4128]);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({pages,comparisons:n,combined,singles,biggest,types,records:seen.size,shared}));
}finally{await browser.close()}
