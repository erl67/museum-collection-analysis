// Validate the entire visible catalogue independently of the grouping code.
import assert from 'node:assert/strict';
import {readFileSync,existsSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {chromium} from 'playwright';

const source=new URL('../review/index.html',import.meta.url);
const individually=process.argv.includes('--individual');
const comparing=process.argv.includes('--compare-saved');
const exporting=comparing||process.argv.includes('--workbook'),comparisons=[];
assert.ok(!(individually&&exporting));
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

// Build expected targets independently from every evidence source. Page anchors
// can share a citation number but each exact destination must remain reachable.
function checkSources(r,targets){
 const sid=r[0],g=groups[r[1]],ind=data.individual[sid]||{},expected=new Set();
 const add=url=>{if(url&&url.startsWith('http'))expected.add(url)};
 const marker=(url,doi)=>{add(url);if(doi)add('https://doi.org/'+doi)};
 const pub=k=>{
    const x=data.pubs[k];
    if(x)marker(k==='CMVP-B004-R0009'&&x.url.endsWith('1337506105.pdf')?'https://rhinoresourcecenter.com/library/references/the-evolution-of-perissodactyls/the-history-of-the-rhinocerotoidea/':x.url,x.doi);
 };
 for(const ref of data.rankAudit[g.id]?.refs||[])marker(ref[2],ref[5]);
 for(const ref of [...(data.independentReview[g.id]?.refs||[]),...(data.numberReview[sid]?.refs||[]),...(data.caseReview[sid]?.refs||[]),...(data.caseAdvice[g.id]?.refs||[])])marker(ref[2],ref[5]);
 for(const op of [g.opinion,...g.alt,...(ind.limited||[])])for(const [k] of data.opinions[op].refs)pub(k);
 for(const study of [data.separateCheck[sid]?null:data.priorityReview[g.id],data.intermediateQuestions[g.id],data.priorAssessments[g.id],data.lastQuestions[g.id],data.recentQuestions[g.id],data.recordChecks[sid],data.previousRecords[sid],data.previousQuestions[g.id]])for(const ref of study?.refs||[])marker(ref[2],ref[5]);
 for(const line of (ind.check?.locators||'').split(' | '))pub(line.split(' ')[0]);
 for(const set of ['cases','ages','companions','followups','updates','evidence','rechecks','publications','revisit','further','reinvestigated','quarry','verdigre','detailed','focused','tests','investigations','castSources','conflictReview','traceReview']){
  for(const ref of data[set][sid]?.refs||[])if(ref.length===6)marker(ref[2],ref[5]);else add(ref[1]);
 }
 for(const item of [data.familyStudy.groups[g.id],data.other.matches[sid]])for(const ref of item?.refs||[])add(ref[1]);
 const published=data.publicNames[sid];
 if(published){add(published.verbatim);add(published.url);for(const ref of published.links)add(ref[1])}
 if(data.catalogueHistory[sid])add(data.catalogueHistory[sid][1]);
 if(data.siteContext[sid])add(data.siteContext[sid][4]);
 if(data.quarry[sid]){add(data.ageCaveat[1]);data.quarrySources.forEach(add)}
 const lost=[...expected].filter(u=>!targets.includes(u));
 assert.deepEqual(lost,[],'Missing original source for CM '+r[2]+' '+JSON.stringify(lost));
 return expected.size;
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
  if(individually)await p.uncheck('#consolidate');
  let markers=0,works=0,targets=0,unmarked=0,duplicateLinks=0,issueCount=0;
  let n=0,singles=0,types=0,combined=0,biggest=0,shared=0,pages=0;
  do{
    const page=await p.evaluate(exporting=>{
      const list=document.querySelector('#list');
      document.querySelector('#expand').click();
      const records=[...list.querySelectorAll('details.record')].map(d=>{
        const entries=[...d.querySelectorAll('[data-member]')].map(a=>[+a.dataset.member,a.getAttribute('href')]);
        const sid=d.dataset.specimen;
        const members=sid?[[+d.dataset.i,d.querySelector('.rowfoot a').getAttribute('href')]]:entries;
        const links=[...d.querySelectorAll('.works a[data-loc]')].map(a=>a.getAttribute('href'));
        const refs=[...d.querySelectorAll('a.cite')],works=[...d.querySelectorAll('li.work')];
        const issues=[];
        if(d.querySelector('summary .copy-url, summary a, .numbers .copy-url, .numbers svg'))issues.push('Unexpected overview action');
        const footer=d.querySelector('.rowfoot');
        if(!footer||footer.querySelector('button.copy-url')?.textContent!=='Copy link'||
           footer.querySelector('a')?.textContent!==(sid?'Link to record':'Link to group'))issues.push('Footer actions');
        if(!sid&&!footer.querySelector('a').hash.startsWith('#comparison='))issues.push('Group link missing');
        const destination=footer.querySelector('.globe')?.href;
        if(!sid&&destination)issues.push('Group has an arbitrary map');
        if(!refs.length||!works.length)issues.push('No bibliography');
        if(!d.querySelector('.findings>.finding'))issues.push('No primary finding');
        let catalogue;
        if(sid){
          const box=d.querySelector('.museum'),button=box?.querySelector('[data-wording]');
          const fields=()=>[...box.querySelectorAll('dt')].map(t=>t.textContent);
          const labels=fields();
          if(box.querySelectorAll('dl').length!==1||box.querySelector('details')||!button||
              new Set(labels).size!==labels.length||!['Original name','Material','Type label','Locality','GBIF age'].every(k=>labels.includes(k)))issues.push('Incomplete or repeated museum record');
          const fieldsByName=()=>Object.fromEntries([...box.querySelectorAll('dt')].map(t=>[t.textContent,t.nextElementSibling.textContent]));
          const formatted=fieldsByName();
          button.click();
          catalogue=[formatted,fieldsByName()];
          if(!box.hasAttribute('data-exact')||fields().join()!==labels.join().replace('Material','Preparation'))issues.push('Catalogue field mismatch');
          button.click();
        }
        if(d.querySelector('.ref-head span'))issues.push('Preview hint');
        if(d.querySelectorAll('.works').length!==1)issues.push('Expected one reference list');
        if(d.querySelector('.change-note')&&d.querySelector('.change-level.empty'))issues.push('Unexpected change panel');
        if(/\bapprov(?:al|als|ed|es|e)\b|project owner/i.test(d.textContent.replaceAll('request to designate a neotype not approved','')))issues.push('Stale decision wording '+d.dataset.specimen);
        if(/CMVP-|CMI-[0-9a-f]{12}|pending approval|\bB0\d\d\b|curator review/i.test(d.textContent))issues.push('Private label '+d.textContent.match(/.{0,20}(?:CMVP-|CMI-[0-9a-f]{12}|pending approval|\bB0\d\d\b|curator review).{0,20}/i)[0]);
        for(const a of refs){
         const li=document.getElementById(a.hash.slice(1));
         if(!li||!d.contains(li)||li.querySelector('.refno').textContent!==a.textContent)issues.push('Broken '+a.hash);
         else for(const k of a.dataset.part.split(' ').filter(Boolean))if(!li.querySelector('[data-loc="'+k+'"]'))issues.push('Missing page '+a.hash);
        }
        const unmatched=works.filter(el=>!refs.some(a=>a.hash==='#'+el.id)).length;
        const dupes=links.length-new Set(links).size;
        // Capture the actual numbered reader after consolidation and reference
        // resolution. No second set of precedence or bibliography rules in Excel.
        const text=el=>el?.textContent.trim().replace(/\s+/g,' ')||'';
        const section=el=>({
          topic:text(el.querySelector('.q h3')),status:text(el.querySelector('.q .tag')),scope:text(el.querySelector('.q small')),
          key:Object.values(el.dataset)[0],kind:el.className,
          changes:[...el.querySelectorAll('.change-note>div')].map(row=>[text(row.querySelector('dt')),
            text(row.querySelector('dd span')).replace(/^Recorded/,''),text(row.querySelector('dd strong'))]),
          paragraphs:[...el.querySelectorAll(':scope>p')].map(x=>[x.className,text(x)]),
          detail:[...el.querySelectorAll('details')].map(x=>[text(x.querySelector('summary')),x.querySelectorAll('p,figcaption,tr,dl>div')].map(
            (v,i)=>i?[...v].map(t=>t.tagName==='TR'?[...t.cells].map(text).join(' · '):text(t)):v)),
          cites:[...el.querySelectorAll('a.cite')].map(a=>text(a))
        });
        const report=exporting?{
          badge:text(d.querySelector('summary .badges')),level:d.querySelector('summary .change-level').dataset.ranks||'',checks:d.querySelector('summary .change-level').dataset.checks||'',
          findings:[...d.querySelectorAll('.findings>.finding')].map(section),
          history:[...d.querySelectorAll('.history>.finding')].map(section),
          related:text(d.querySelector('.see-also')),works:works.map(w=>({
           number:text(w.querySelector('.refno')),author:text(w.querySelector('.refrow strong')),title:text(w.querySelector('.work-title')),
           links:[...w.querySelectorAll('[data-loc]')].map(a=>[text(a),a.getAttribute('href'),a.dataset.loc]),
           notes:[...w.querySelectorAll('.locators li')].map(x=>[text(x),x.dataset.location]),
           mentions:refs.filter(a=>a.hash==='#'+w.id).map(a=>[!!a.closest('.history'),a.dataset.topic,a.dataset.where,a.dataset.part])
          }))
        }:null;
        return [sid,d.dataset.comparison,members,d.querySelector('summary .cat').textContent,links,issues,refs.length,works.length,unmatched,dupes,report,catalogue,destination];
      });
      const next=document.querySelector('#navBottom [data-go="1"]');
      const more=!next.disabled;
      if(more)next.click();
      return {more,records};
    },exporting);
    pages++;
    for(const [sid,id,items,title,links,issues,citations,pubs,unused,dupes,report,catalogue,destination] of page.records){
      if(exporting)comparisons.push({items,...report});
      markers+=citations;works+=pubs;unmarked+=unused;duplicateLinks+=dupes;
      if(unused||dupes)console.log('review',rows[items[0][0]][2],unused,dupes,links.filter((k,j)=>links.indexOf(k)!==j));
      if(issues.length&&++issueCount<10)console.log(sid||id,issues);
      targets+=checkSources(rows[items[0][0]],links);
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
        if(sid)assert.equal(destination,rows[i][col.url]);
        const row=rows[i],s=row[col.sid],k=compact(row[col.cat]);
        assert.ok(!seen.has(s),'Duplicate '+s);
        seen.add(s);
        if(duplicates.get(k)>1)shared++;
        assert.equal(link,'?record='+k+(duplicates.get(k)>1?'&gbif='+s.slice(5):''),s);
        if(sid){
          assert.equal(sid,s);
          const val=k=>data.strings[row[col[k]]],g=groups[row[1]],t=data.timeLabels[data.publisher[i]];
          const no='Not recorded',geo=['era','period','epoch','stage'].map(val).filter(Boolean).join(' · ');
          const original={'Original name':g.name||no,Qualifier:g.qualifier,Classification:g.classification,Identification:g.wording,
            Rank:g.rank,'Type label':val('type')||no,Preparation:val('prep')||no,Locality:val('locality')||no,'GBIF age':geo||no,
            'Museum epoch':t[2],'Museum age or stage':t[3],'Rock group':val('rock'),Formation:val('formation'),Member:val('member'),Bed:val('bed'),
            'Field number':val('field'),'Catalogue credit':val('person'),Collected:val('date')||val('event')||row[col.year],
            'Identified by':val('identified'),'Identified on':val('dateId'),'Identification notes':val('idNote'),'Record notes':val('note'),Scope:val('scope')};
          const [pretty,raw]=catalogue;
          const canon=v=>v.replace(/\r\n?/g,'\n');
          assert.deepEqual(raw,Object.fromEntries(Object.entries(original).filter(([,v])=>v).map(([k,v])=>[k,canon(String(v))])),sid);
          const material=raw.Preparation.replace(/(^|;)cast: (NO|YES)$/,(_,sep,flag)=>(sep?' · ':'')+(flag==='YES'?'Cast':'Not a cast'));
          for(const [k,v]of Object.entries(raw)){
            const expected=k==='Preparation'?material:k==='Locality'?v.split(' | ').reverse().join(', '):k==='Classification'?v.replaceAll(' | ',' · '):v;
            assert.equal(pretty[k==='Preparation'?'Material':k].toUpperCase(),expected.toUpperCase(),sid+' '+k);
          }
          if(row[col.type])types++;
        }else{
          assert.equal(id,groups[row[col.gid]].id);
          assert.equal(first[col.gid],row[col.gid]);
          assert.deepEqual(data.individual[first[col.sid]],data.individual[s]);
          assert.ok(!row[col.type]&&!row[col.warning]&&!data.individual[s]?.check&&!data.individual[s]?.limited&&!data.recordChecks[s]&&!data.separateCheck[s]);
          for(const study of [data.cases,data.ages,data.companions,data.followups,data.other.held,data.other.matches,
              data.caseReview,data.revisit,data.quarry,data.detailed,data.familyStudy.records,data.conflictReview,data.traceReview]){
            assert.ok(!study[s],'Independent finding hidden for '+s);
          }
        }
      }
    }
    if(!page.more)break;
    assert.ok(pages<=(individually?1330:163));
  }while(true);
  assert.deepEqual([seen.size,types,n,groups.length],[66463,336,individually?66463:8136,4128]);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({pages,comparisons:n,combined,singles,markers,works,targets,unmarked,duplicateLinks,issueCount,biggest,types,records:seen.size,shared}));
  assert.deepEqual([issueCount,unmarked,duplicateLinks],[0,0,0]);
  if(exporting){
    const work=new URL('../.work/B036/',import.meta.url);
    if(comparing){
      const saved=JSON.parse(readFileSync(new URL('comparisons.json',work),'utf8'));
      const release=JSON.parse(readFileSync(new URL('../validation_B036.json',import.meta.url),'utf8'));
      assert.equal(saved.reader,release.reader_sha256);
      for(const [k,v] of Object.entries({comparisons,markers,targets,works})){
        assert.ok(JSON.stringify(v)===JSON.stringify(saved[k]),'Workbook content differs in '+k);
      }
      console.log('All findings, group memberships and references match the saved B036 export.');
    }else{
    mkdirSync(work,{recursive:true});
    writeFileSync(new URL('comparisons.json',work),JSON.stringify({
      reader:createHash('sha256').update(readFileSync(source)).digest('hex'),comparisons,markers,targets,works
    }));
    }
  }
}finally{await browser.close()}
