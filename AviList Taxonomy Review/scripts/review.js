'use strict';
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat('en-US').format;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const link=(url,text)=>/^https?:\/\//.test(url)?'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(text)+'</a>':esc(text);
const opt=(v,label)=>'<option value="'+esc(v)+'">'+esc(label)+'</option>';
const fold=(h,s)=>s?'<details class="fold"><summary>'+esc(h)+'</summary>'+s+'</details>':'';
const dl=pairs=>'<dl>'+pairs.filter(p=>p[1]).map(([k,v])=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl>';
const scientific=n=>'<i>'+esc(n)+'</i>';
const press=(e,on)=>e.setAttribute('aria-pressed',String(on));
const binomial=n=>n.split(' ').slice(0,2).join(' ');
const norm=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[\u2018\u2019]/g,"'");
const unique=a=>[...new Set(a.filter(Boolean))];
const tone={Match:'green',Update:'blue',Review:'amber',Unresolved:'red','No specimen':'gray','Outside scope':'gray'};
const badge=s=>'<span class="chip '+tone[s]+'">'+esc(s)+'</span>';
const site='https://cmbirds.org/';
// The hosted site supplies the opt-out-aware tracker. This file never loads one.
function track(name){
 if(location.protocol==='https:'){
   try{window.CMBirdsAnalytics?.event?.(name)}catch{/* Optional site analytics */}
 }
}
const methods={Research:'Follow-up research',Exact:'Name in checklist',Workbook:'Earlier record review',Earlier:'Earlier name comparison',Alias:'Atlas cross-reference',
 'Species limits':'Species limits',Mixed:'Mixed identification',Moved:'Epithet under another species',Transfer:'Possible genus transfer',
 Protonym:'Original combination',Species:'Species-level comparison',Parent:'Possible parent species',Nominate:'Nominate form',
 Open:'Incomplete identification','Name check':'Individual name check',Placeholder:'No specimen',Case:'Capitalization',Missing:'No direct match'};
let years,last;
const prefs=['prep','status','type','change','link','order','family','avfamily','country','method','visibility'];
const sorts={cat:'Catalogue number',old:'ORNIS name',new:'AviList name',family:'ORNIS family',prep:'Preparation',year:'Year collected',status:'Review result',change:'Proposed change'};
const collator=new Intl.Collator('en',{sensitivity:'base',numeric:true});
const per=50;
let db,S,G,T,rows,order,reverse,page,filtered,lo,hi,undated,queryTimer,activeName,byCat,quick,strings;
let specimenNav;
let studySearch,groupSearch,reassessed,sourceFilter,library;
$('guide-open').onclick=()=>{$('guide').showModal();track('avilist-guide-open')};
$('guide').querySelector('.close').onclick=()=>$('guide').close();
$('toSources').onclick=()=>$('guide').close();
$('guide').addEventListener('click',e=>{if(e.target===$('guide')&&e.clientX<$('guide').getBoundingClientRect().left)$('guide').close()});
function references(g){return unique([...g.refs,...g.dec.flatMap(([key])=>db.decisions[key].cited)])}
function layers(r){
 return db.otherLayers[r[0]]?S[r[3]]+' · '+db.labels[db.otherLayers[r[0]]]:S[r[3]];
}
function projects(r,base=site){
 const cat=encodeURIComponent(r[0]), flags=r[15];
 const list=[['ORNIS',base+'ornis/?'+cat],['Museum Atlas',base+'atlas/?layer='+quick[S[r[3]]]+'&record='+cat]];
 if(db.otherLayers[r[0]])list.push(['Atlas · '+db.labels[db.otherLayers[r[0]]],base+'atlas/?layer='+db.otherLayers[r[0]]+'&record='+cat]);
 if(flags&1)list.push(['Egg slips',base+'egg-reader/?e='+cat]);
 if(flags&2)list.push(['Taxidermy',base+'taxidermy/?record='+cat]);
 return list;
}
function issueLinks(codes){
 return codes.map(([code,url])=>link(url,code==='2026-001'?'AviList errata':code+' · GitHub discussion')).join(' · ');
}
function paper(k){
 const [short,citation,url]=db.pubs[k];
 const lookup='https://scholar.google.com/scholar?q='+encodeURIComponent(citation.replace(/^.*?\(\d{4}[a-z]?\)\.\s+/,'').slice(0,240));
 const source=/^\d+$/.test(k)?'AviList References, row '+k:esc(short);
 const destination=k==='1049'&&url?.includes('digitalcollections.sdsu.edu/')?
   link(url,'SDSU thesis')+' <small>(may require a browser check)</small> · '+link(lookup,'Search for this study'):
   link(url||lookup,url?(/doi.org/.test(url)?'DOI':'Publication'):'Search for this study');
 return '<li class="publication">'+esc(citation)+'<br>'+destination+' <small> · '+source+'</small></li>';
}
function papers(keys){
 return keys.length?'<ol>'+keys.map(paper).join('')+'</ol>':'';
}
function recordLink(cat){
 const row=rows[byCat.get(cat)];
 return row?'<a data-go="'+esc(cat)+'" href="'+esc(specimenNav.href(row))+'">'+esc(cat)+'</a>':esc(cat);
}
function comparisons(g){
 const x=T[g.t];
 if(!x)return '';
 const parts=g.t.split(' ');
 const before=[g.o,g.f,...g.s], after=[x[3],x[4],...parts];
 const full=recordedRanks(g);
 const changes=['Order','Family','Genus','Species epithet','Subspecies'].map((k,i)=>{
   const a=before[i]||'',b=after[i]||'',c=g.status==='Update'?full[i]||'':a;
   if(a===b&&c===b)return '';
   const original=a===c?esc(a||'—'):esc(c||'—')+' (name)<br>'+esc(a||'—')+' (field)';
   return '<tr><th scope="row">'+k+'</th><td>'+original+'</td><td>'+esc(b||'—')+'</td></tr>';
 }).join('');
 return changes?'<table><thead><tr><th>Field</th><th>ORNIS</th><th>AviList</th></tr></thead><tbody>'+changes+'</tbody></table>':'';
}
function taxonInfo(n){
 const [row,seq,rank,ord,fam,auth,common,range,id,pro,bib,title,url,place,change]=T[n];
 const parent=T[binomial(n)];
 return '<div class="name">'+scientific(n)+' <span>'+esc(auth)+'</span></div>'+
  dl([['English name',common],['Rank',rank],['Order',ord],['Family',fam],['Original name',pro],['Range',range],['v2026 change',change],
      ['Taxon ID',id],['Species ID',parent?.[8]!==id?parent?.[8]:''],['Checklist','Row '+fmt(row)+' · sequence '+fmt(seq)]])+
  fold('Description of the AviList name',dl([['Title',title],['Bibliography',bib],['Type locality',place]])+
      (url?link(url,'Original description of '+(pro||n)):''));
}
function decisionInfo(g){
 const cited=new Set();
 let out='';
 for(const [key,scope] of g.dec){
   const d=db.decisions[key];
   d.cited.forEach(k=>cited.add(k));
   out+='<section class="section"><h3>AviList decision · '+scientific(scope)+'</h3><p>'+issueLinks(d.codes)+'</p>'+
        '<p>'+esc(d.summary)+'</p>'+(d.related.length?'<p>Also cited · '+issueLinks(d.related)+'</p>':'')+'<span class="scope">AviList v2026 · '+esc(T[scope][2])+' entry · row '+fmt(T[scope][0])+'</span>'+
        (d.cited.length?fold('Studies cited in this decision ('+d.cited.length+')',papers(d.cited)):'')+'</section>';
 }
 const additional=g.refs.filter(k=>!cited.has(k));
 return out+(additional.length?'<section class="section"><h3>Related studies</h3>'+papers(additional)+'</section>':'');
}
// Some ORNIS source notes repeat the collector in given-name-first order.
// Only suppress a complete duplicate. Longer notes may contain specimen evidence.
function distinctRemark(text,collector){
 if(!text || !collector || !/^Source:\s*/i.test(text))return text;
 const key=name=>name.trim().toLowerCase().replace(/\./g,'').replace(/\s+/g,' ');
 const source=key(text.replace(/^Source:\s*/i,''));
 const parts=collector.split(/,\s*/);
 return source===key(collector) || (parts.length===2 && source===key(parts[1]+' '+parts[0]))?'':text;
}
function recordEntry(i){
 const r=rows[i],cat=r[0],g=G[r[1]],t=S[r[14]],description=db.types[cat],
   [related]=db.typeNotes[cat]||[],[remark,other]=db.individual[cat]||[];
 const field=(db.notes[cat]||[]).map(id=>'<li>'+link(site+'field-notes/?note='+id,db.cards[id].join(' · '))+'</li>').join('');
 let h='<h3>Museum record</h3>'+
    dl([['Scientific name',g.n],['Order',g.o],['Family',g.f],['Genus',g.s[0]],['Species epithet',g.s[1]],['Subspecies',g.s[2]],
      ['Preparation',S[r[4]]||'Unrecorded'],['Atlas layers',layers(r)],['Sex / age',S[r[12]]],['Collected',S[r[11]]||'Undated'],['Date note',db.dateNotes[cat]],
      ['Collector',S[r[9]]],['Field number',S[r[10]]],['Locality',S[r[8]]],['County',S[r[7]]],['State / province',S[r[6]]],['Country',S[r[5]]],
      ['Previous identifications',S[r[13]]],['Remarks',distinctRemark(remark,S[r[9]])],['Related items',other]]);
 if(g.skinSource){
   const [continent,accession,otherNumbers]=g.skinSource;
   h+=dl([['Continent',continent],['Accession',accession],['Other numbers',otherNumbers]]);
 }
 if(g.deepSource)h+=dl([['Verbatim elevation',g.deepSource[0]],['Catalogue field notes',g.deepSource[1]],['Age comments',g.deepSource[2]],['Reproductive condition',g.deepSource[3]],['Disposition',g.deepSource[4]],['T number',g.deepSource[5]],['Georeference remarks',g.locationNote]]);
 if(t){
    h+='<section class="description"><h3>'+esc(description?'Original name and publication':'ORNIS type entry')+'</h3><p>'+esc(t)+'</p>';
    if(description){
       const [name,u,kind,src,peer]=description;
       h+=link(u,kind+' ↗');
       if(peer)h+='<p class="hint">This link opens the same paper at the entry for '+recordLink(peer)+'. Use the printed page above for '+esc(name)+'.</p>';
       if(src)h+='<p class="hint">AviList '+(src===name?'also uses '+scientific(name):'records '+scientific(name)+' as the original name of '+scientific(src))+' ('+esc(T[src][5])+', row '+fmt(T[src][0])+').</p>';
    }
    h+='</section>';
 }
 if(related)h+='<p>Associated record · '+recordLink(related)+'</p>';
 if(field)h+='<h3>Field notes with matching numbers</h3><ul>'+field+'</ul><p class="hint">Check the expedition and date before treating a match as certain.</p>';
 return h+'<button class="light" data-group="'+i+'">All records under this ORNIS name</button>';
}
function recordHistory(i){
 const r=rows[i],cat=r[0],g=G[r[1]],earlier=g.legacy,typeNote=db.typeNotes[cat]?.[1];
 let h='';
 if(g.research){
   const [result,prior,old]=g.research;
   h+='<p class="note">'+esc(result==='Hold'?'Further evidence needed':result)+' · '+esc(prior)+' → '+esc(g.status)+'</p>';
   if(old!==g.t)h+='<p class="hint">First comparison · '+(old?scientific(old):'No single candidate')+'</p>';
   if(g.initialHold){
     const basis={'Species only':'Species supported · subspecies still open','Name mapping':'Recorded name only · specimen identification unverified',Population:'Population and locality',Series:'Collection series or expedition',Hold:'Still awaiting evidence'};
     h+='<p class="hint">'+(g.round27Hold?'Review of 27 skins':g.round29Hold?'Review of 29 skins':g.round35Hold?'Review of 35 skins':g.round39Hold?'Review of 39 skins':g.round49Hold?'Review of 49 skins':g.round61Hold?'Review of 61 skins':g.deepHold?'Review of 79 skins':'Review of 141 skins')+' · '+esc(basis[g.round27Basis||g.round29Basis||g.round35Basis||g.round39Basis||g.round49Basis||g.round61Basis||g.deepBasis||g.skinBasis])+'</p>';
     if(g.need)h+=dl([['Evidence needed',g.need]]);
     if(g.lakePrior)h+=fold('Earlier Lake County proposal · '+esc(g.lakePrior[0]),'<p>'+esc(g.lakePrior[1])+'</p>');
     if(g.round27Hold)h+=fold('Review of 29 skins · '+(g.round29Basis==='Species only'?'Species only':'Hold')+' · '+esc(g.need29),'<p>'+esc(g.round27Hold)+'</p>');
     if(g.round29Hold)h+=fold('Review of 35 skins · '+(g.round35Basis==='Species only'?'Species only':'Hold')+' · '+esc(g.need35),'<p>'+esc(g.round29Hold)+'</p>');
     if(g.round35Hold)h+=fold('Review of 39 skins · '+(g.round39Basis==='Species only'?'Species only':'Hold')+' · '+esc(g.need39),'<p>'+esc(g.round35Hold)+'</p>');
     if(g.round39Hold)h+=fold('Review of 49 skins · Hold · '+esc(g.need49),'<p>'+esc(g.round39Hold)+'</p>');
     if(g.round49Hold)h+=fold('Review of 61 skins · Hold · '+esc(g.need61),'<p>'+esc(g.round49Hold)+'</p>');
     if(g.round61Hold)h+=fold('Review of 79 skins · Hold · '+esc(g.priorNeed),'<p>'+esc(g.round61Hold)+'</p>');
     if(g.deepHold)h+=fold('Review of 141 skins · Hold','<p>'+esc(g.deepHold)+'</p>');
     h+=fold('Earlier skin review · Hold','<p>'+esc(g.initialHold)+'</p>');
   }
   if(g.skinPass)h+=fold('Previous comparison · Pending','<p>'+esc(g.skinPass)+'</p>');
   if(g.prior481){
     const [rank,size,,scope,priorName,reason]=g.ranked481||g.named481;
     const [status,mode,refs,dec,also,flags]=g.prior481;
     h+=fold((rank?'Before the 481-record review · group '+rank+' of 203':'Earlier unnamed species comparison')+' · '+size+(size===1?' record':' records'),
        '<p>'+esc([status,scope,methods[mode],...flags].filter(Boolean).join(' · '))+'</p><p>'+(priorName?scientific(priorName):'No single candidate')+'</p><p>'+esc(reason)+'</p>'+
        (also.length?'<p>Other comparisons · '+also.map(x=>scientific(x)).join(' · ')+'</p>':'')+
        (refs.length?'<p>Earlier sources · '+refs.map(k=>esc(db.pubs[k][0])).join(' · ')+'</p>':'')+
        dec.map(([k])=>issueLinks(db.decisions[k].codes)).join(' · '));
   }
   if(g.queue){
     const [rank,size,,scope,priorName,reason]=g.queue;
     h+=fold('Before the 560-record review · group '+rank+' of 240 · '+size+(size===1?' record':' records'),
        '<p>'+esc(scope)+' · '+(priorName?scientific(priorName):'No single candidate')+'</p><p>'+esc(reason)+'</p>');
   }
   if(g.followup){
     const [rank,size,,scope,priorName,reason]=g.followup;
     h+=fold('Before the 683-record review · group '+rank+' of 304 · '+size+(size===1?' record':' records'),
        '<p>'+esc(scope)+' · '+(priorName?scientific(priorName):'No single candidate')+'</p><p>'+esc(reason)+'</p>');
   }
   if(g.priority){
     const [rank,size,,scope,priorName,reason]=g.priority;
     h+=fold('Before the 882-record review · group '+rank+' of 322 · '+size+(size===1?' record':' records'),
        '<p>'+esc(scope)+' · '+(priorName?scientific(priorName):'No single candidate')+'</p><p>'+esc(reason)+'</p>');
   }
   if(g.large){
     const [rank,size,,scope,priorName,reason]=g.large;
     h+=fold('Earlier review · group '+rank+' of 544 · '+size+(size===1?' record':' records'),
        '<p>'+esc(scope)+' · '+(priorName?scientific(priorName):'No single candidate')+'</p><p>'+esc(reason)+'</p>');
   }
   if(g.refinement){
     const [priorResult,priorName,rationale,basis]=g.refinement;
     if(basis!=='Open'&&!g.large&&!g.priority&&!g.followup&&!g.queue&&!g.prior481)h+='<p class="hint">Subspecies evidence · '+esc(basis)+'</p>';
     h+=fold('Previous comparison · '+esc(priorResult),'<p>'+scientific(priorName)+'</p><p>'+esc(rationale)+'</p>');
   }
   if(g.monotypic)h+='<p>AviList recognizes this species without subspecies. Preserve the proposed name for historical research.</p>';
   else if(result==='Species only')h+='<p>Keep the original subspecies wording pending a separate check.</p>';
 }
 if(earlier){
    if(reassessed.has(cat))h+='<p class="note">Reassessed outcome · '+esc(cat==='E841'?'No change in Eggs':earlier[3])+' → '+esc(g.status)+'</p>';
    if(earlier[1]!==g.n)h+='<p class="note">Earlier scientific name · '+scientific(earlier[1])+'</p>';
    if(earlier[2]!==g.t && earlier[2]!=='Not determined')h+='<p>Earlier proposal · '+scientific(earlier[2])+'</p>';
 }
 if(typeNote && typeNote!==g.why && !typeNote.startsWith('The earlier review proposed'))h+=fold('Earlier type note','<p>'+esc(typeNote)+'</p>');
 return h;
}
const largeSources={'Linked preparation':'Linked preparation · same individual, no independent redetermination',Series:'Conditional proposal from a published series',Song:'Song transcribed for this bird','Published number':'Published specimen number',Population:'Conditional population proposal', 'Name mapping':'Recorded name only · individual identification unverified',
 'Slip transcription':'Published slip transcription · confirm against the original', 'Egg slip':'Original egg slip', 'Checklist rank':'Species complete in AviList · historical annotation retained',Hold:'Further evidence needed'};
function rationale(g,history=''){
 const evidence=g.ranked481||g.named481||g.queue||g.followup||g.priority||g.large;
 const ranks=g.assessment?'<h4>Rank findings · '+(g.named481?'named unresolved records':'481-record review')+'</h4>'+
   dl(['Order','Family','Genus','Species','Subspecies'].map((label,i)=>[label,g.assessment[i]]))+
   '<p class="hint">AviList v2026 · row '+fmt(g.assessmentRow[0])+' · '+esc(g.assessmentRow[1])+
   (g.assessmentRow[2]?' · '+esc(g.assessmentRow[2]):'')+'</p>':'';
 const note=g.ranked481?.[2]==='Published number'?'<p class="hint">Conditional proposal · matching catalogue or field number</p>':evidence?'<p class="hint">'+esc(largeSources[evidence[2]])+'</p>':'';
 return '<div class="box"><h3>'+esc(methods[g.mode])+' '+badge(g.status)+'</h3>'+note+'<p>'+esc(g.why)+'</p>'+ranks+comparisons(g)+history+'</div>';
}
function evidence(g){
 const x=T[g.t];
 let h='';
 if(x)h+='<p class="label">AviList v2026'+(g.status==='Review'?' · provisional comparison':'')+'</p>'+taxonInfo(g.t);
 else if(g.status!=='No specimen')h+='<p>No single AviList taxon assigned.</p>';
 for(const name of g.also)h+=fold('Compare '+name,taxonInfo(name));
 return h+decisionInfo(g);
}
function shareLinks(href,cat){
 return '<a href="'+esc(href)+'">Link to '+(cat?'record':'group')+'</a>'+
   '<span aria-hidden="true">·</span><button type="button" class="copy-url"'+
   (cat?' data-copy="'+esc(cat)+'"':'')+'>Copy link</button>';
}
const shareNote=document.createElement('div');
shareNote.className='share-note';
shareNote.setAttribute('role','status');
document.body.append(shareNote);
let shareTimer;
function notifyShare(text){
 clearTimeout(shareTimer);
 shareNote.textContent=text;
 shareTimer=setTimeout(()=>shareNote.textContent='',2500);
}
const atlasSymbol=$('atlas-icon').innerHTML;
function recordFooter(r){
 const base=document.querySelector('#about .projects-home').href;
 const links=projects(r,base);
 const maps=links.filter(([,url])=>url.startsWith(base+'atlas/'));
 const others=links.filter(([,url])=>!url.startsWith(base+'atlas/'));
 const globes=maps.map(([,url])=>{
   const layer=db.labels[new URL(url).searchParams.get('layer')];
   const label=esc('Open '+r[0]+' in the Museum Atlas · '+layer);
   return '<a class="outlink globe" href="'+esc(url)+'" title="'+label+'" aria-label="'+label+
     '" target="_blank" rel="noopener noreferrer">'+atlasSymbol+(maps.length>1?esc(layer):'')+'</a>';
 });
 return '<div class="rowfoot">'+shareLinks(specimenNav.href(r),r[0])+others.map(([name,url])=>link(url,name+' ↗')).join('')+
    '<span class="maps">'+globes.join('')+'</span></div>'+specimenNav.related(r);
}
function renderDetail(i){
 const r=rows[i],g=G[r[1]];
 return '<div class="pair"><div class="entry">'+recordEntry(i)+'</div><div class="report">'+
    rationale(g,recordHistory(i))+evidence(g)+'</div></div>'+recordFooter(r);
}
function recordedRanks(g){
 const [genus,species,...annotation]=g.n.split(' ');
 return [g.o,g.f,genus,species,annotation.join(' ')];
}
function changeCaptions(g,x){
 if(!g.levels.length)return '';
 const target=[x[3],x[4],...g.t.split(' ')];
 const recorded=recordedRanks(g);
 return g.levels.map(rank=>{
   const i=rankNames.indexOf(rank),value=target[i],previous=recorded[i];
   // A separate ORNIS field can differ even when the displayed name agrees.
   let text;
   if(rank==='Subspecies'&&!value){
     text=g.monotypic?'No subspecies in AviList':previous?'Remove subspecies: '+scientific(previous):'Clear subspecies field';
   }else{
     const label=value===previous?'Set '+rank.toLowerCase()+' field':'New '+rank.toLowerCase();
     text=label+': '+(i<2?esc(value):scientific(value));
   }
   return '<small class="changed" data-rank="'+rank+'">'+text+'</small>';
 }).join('');
}
// Current taxonomy and evidence can agree across worksheets. Keep accession,
// type, preparation, prior reviews and collection links on each specimen.
function comparisonKeys(){
 const keys=new Map();
 return G.map(g=>{
   const key=JSON.stringify([g.n,g.o,g.f,g.s,g.t,g.status,g.levels,g.mode,g.flags,g.why,g.also,g.dec,g.refs,g.assessment]);
   if(!keys.has(key))keys.set(key,keys.size);
   return keys.get(key);
 });
}
let comparisonKey,sets,displayed,selectedMember;
function groupResults(){
 // Iterate in the chosen sort order. A group takes the position of its first
 // matching member. The original filtered array still drives CSV and counts.
 sets=new Map();
 displayed=[];
 for(const i of filtered){
   const key=comparisonKey[rows[i][1]];
   let members=sets.get(key);
   if(!members){
     members=[];sets.set(key,members);displayed.push(i);
   }
   members.push(i);
 }
}
function groupStats(members){
 let first=Infinity,last=0,undated=0;
 const preps=new Map(),types=new Map();
 for(const i of members){
   const r=rows[i],prep=layers(r),type=S[r[16]];
   preps.set(prep,(preps.get(prep)||0)+1);
   if(type)types.set(type,(types.get(type)||0)+1);
   if(!r[2])undated++;
   else {first=Math.min(first,r[2]);last=Math.max(last,r[2])}
 }
 const sorted=Array.from(preps).sort((a,b)=>b[1]-a[1]||collator.compare(a[0],b[0]));
 const dated=!last?'Undated':first===last?String(first):first+'–'+last;
 const description=sorted.map(([k,v])=>k+' '+fmt(v)).join(' · ');
 const info=Array.from(types,([k,v])=>k+' '+fmt(v)).join(' · ');
 const tag=types.size===1?info:types.size?'Mixed types':'';
 return {
   dates:dated+(last&&undated?'<small>+ undated</small>':''),
   preparation:'<span title="'+esc(description)+'">'+esc(sorted[0][0])+(sorted.length>1?'<small>+'+(sorted.length-1)+' more</small>':'')+'</span>',
   tag,details:[description,info,undated?fmt(undated)+' undated':''].filter(Boolean).join(' · ')
 };
}
function memberList(members){
 const links=members.map(i=>{
   const r=rows[i],type=S[r[16]],caption=[r[0],type,layers(r),r[2]||'Undated',S[r[5]]].filter(Boolean).join(' · ');
   return '<a data-member="'+i+'" href="'+esc(specimenNav.href(r))+'" title="'+esc(caption)+'" aria-label="'+esc(caption)+'">'+
      esc(r[0])+(type?'<small>'+esc(type)+'</small>':'')+'</a>';
 });
 const n=fmt(members.length);
 return '<div class="number-head"><h3>Catalogue numbers <span class="member-count">'+n+'</span></h3>'+
   '<button class="plain" data-copy-numbers>Copy all numbers</button></div>'+
   '<p class="breakdown">'+esc(groupStats(members).details)+'</p>'+
   (members.length>16?'<input class="find-number" type="search" autocomplete="off" spellcheck="false" placeholder="Find a number" aria-label="Find a catalogue number in this comparison">':'')+
   '<div class="numbers">'+links.join('')+'</div>'+
   '<p class="member-hint" role="status">Choose a number for specimen details and links.</p>'+
   '<div class="member-detail" hidden></div>';
}
// Use catalogue numbers, never transient group indexes. A filtered subset
// carries all its members so reopening it cannot silently add other records.
const comparisonSizes=new Map();
let sharedMembers=null;
function groupLink(key,members){
 const ids=members.map(i=>rows[i][0]).sort();
 return '#comparison='+(comparisonSizes.get(key)===ids.length?ids[0]:ids.join('.'));
}
function readGroup(token){
 const ids=token.split('.');
 const first=rows[byCat.get(ids[0])];
 if(!first)return null;
 const key=comparisonKey[first[1]];
 if(comparisonSizes.get(key)<2)return null;
 if(ids.length===1)return new Set(rows.filter(r=>comparisonKey[r[1]]===key).map(r=>r[0]));
 if(ids.length>comparisonSizes.get(key)||new Set(ids).size!==ids.length)return null;
 return ids.every(id=>comparisonKey[rows[byCat.get(id)]?.[1]]===key)?new Set(ids):null;
}
function groupDetail(key){
 const members=sets.get(key),g=G[rows[members[0]][1]];
 return '<div class="pair"><div class="report reason">'+rationale(g)+'</div>'+
   '<div class="entry">'+memberList(members)+'</div>'+
   '<div class="report sources-for-name">'+evidence(g)+'</div></div>'+
   '<div class="rowfoot group-footer">'+shareLinks(groupLink(key,members))+'</div>';
}
function memberHint(entry){
 const hint=entry.querySelector('.member-hint');
 const current=entry.querySelector('[data-member][aria-current]');
 if(current){
   hint.textContent='Showing '+rows[+current.dataset.member][0]+' below.';
 }else if(entry.querySelector('.find-number')?.value.trim()){
   const n=entry.querySelectorAll('[data-member]:not([hidden])').length;
   hint.textContent=n?fmt(n)+' of '+fmt(entry.querySelector('.numbers').childElementCount)+' numbers':
     'No matching numbers in this comparison.';
 }else hint.textContent='Choose a number for specimen details and links.';
}
function hideMember(clear=true){
 if(!selectedMember)return;
 const panel=selectedMember.closest('.entry').querySelector('.member-detail');
 selectedMember.closest('.comparison').querySelector('.group-footer').hidden=false;
 panel.hidden=true;
 panel.replaceChildren();
 selectedMember.removeAttribute('aria-current');
 memberHint(panel.closest('.entry'));
 selectedMember=null;
 if(clear)specimenNav.clear();
}
function openMember(a,keyboard){
 const i=Number(a.dataset.member),r=rows[i],entry=a.closest('.entry');
 const panel=entry.querySelector('.member-detail');
 const push=!selectedMember;
 hideMember(false);
 selectedMember=a;
 entry.closest('.comparison').querySelector('.group-footer').hidden=true;
 a.setAttribute('aria-current','true');
 panel.innerHTML='<div class="member-actions"><strong>'+esc(r[0])+'</strong>'+
   '<button class="plain" data-dismiss>Close record</button></div>'+
   recordEntry(i)+recordHistory(i)+recordFooter(r);
 panel.hidden=false;
 memberHint(entry);
 specimenNav.select(r,null,push);
 if(keyboard)panel.querySelector('button').focus();
 else if(panel.getBoundingClientRect().top>window.innerHeight-140){
   // Keep the selected number in view while revealing the start of the record.
   panel.querySelector('h3').scrollIntoView({block:'nearest'});
 }
}
$('records').addEventListener('input',e=>{
 if(!e.target.matches('.find-number'))return;
 const entry=e.target.closest('.entry'),grid=entry.querySelector('.numbers');
 const q=e.target.value.toUpperCase().replace(/^CM\s*/,'').replace(/\s+/g,'');
 for(const a of grid.children)a.hidden=!rows[+a.dataset.member][0].includes(q);
 if(selectedMember?.hidden&&grid.contains(selectedMember))hideMember();
 grid.scrollTop=0;
 memberHint(entry);
});
function summary(i,members){
 const r=rows[i],g=G[r[1]],x=T[g.t],type=S[r[16]],s=g.status;
 const right=x?esc(g.t):'<span class="quiet">'+(g.flags.includes('Hybrid or intergrade')?'Mixed identification':s==='Review'?(g.also.length?'Compare candidates':'No assignment'):s==='No specimen'?'—':'No assignment')+'</span>';
 const detail=x?'<small class="common">'+esc(x[6])+'</small>'+changeCaptions(g,x):'';
 const many=members?.length>1,stats=many?groupStats(members):null;
 const head=many?'<details class="comparison '+tone[s]+'" data-set="'+comparisonKey[r[1]]+'">':
   '<details class="record '+tone[s]+'" data-row="'+i+'">';
 const tag=many?stats.tag:type;
 const catalogue=many?'<strong>'+fmt(members.length)+' records</strong><small>'+esc(r[0])+
   (members.length===2?' · '+esc(rows[members[1]][0]):' …')+'</small>':esc(r[0]);
 return head+'<summary>'+
  '<span class="cat">'+catalogue+(tag?'<em>'+esc(tag)+'</em>':'')+'</span>'+
  '<span class="taxon">'+esc(g.n)+'<small>'+esc(g.f)+'</small></span>'+
  '<span class="taxon new">'+right+detail+'</span>'+
  '<span class="meta">'+(many?stats.preparation:esc(layers(r)))+'</span>'+
  '<span class="year">'+(many?stats.dates:r[2]||'Undated')+'</span><span class="badges">'+badge(s)+'</span>'+
  '<span class="levels"'+(g.levels.length?'':' aria-label="No proposed change"')+'>'+(g.levels.join(' · ')||'—')+'</span></summary></details>';
}
function showDetail(el){
 if(el.querySelector('.pair'))return;
 const html=el.hasAttribute('data-set')?groupDetail(+el.dataset.set):renderDetail(+el.dataset.row);
 el.insertAdjacentHTML('beforeend',html);
}
$('records').addEventListener('toggle',e=>{
 if(e.target.parentElement!==$('records'))return;
 if(e.target.open)showDetail(e.target);
 else if(selectedMember&&e.target.contains(selectedMember))hideMember();
 $('expand').textContent=$('records').querySelector(':scope > details:not([open])')?'Expand page':'Collapse page';
},true);
// Keep the preceding specimen in history. A modified click still opens a normal link.
$('browser').addEventListener('click',e=>{
 const a=e.target.closest('a[href^="?record="]');
 if(!a||e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 if(a.hasAttribute('data-member')){
   e.preventDefault();
   openMember(a,e.detail===0);
   return;
 }
 const row=rows[byCat.get(new URL(a.href).searchParams.get('record'))];
 if(!row)return;
 e.preventDefault();
 specimenNav.select(row);
 specimenNav.read();
});
$('records').onclick=async e=>{
 if(e.target.closest('.record > summary'))hideMember();
 const b=e.target.closest('button');
 if(!b)return;
 if(b.hasAttribute('data-dismiss')){
    const target=selectedMember;
    hideMember();target.focus();
 }else if(b.dataset.group){
    const n=G[rows[+b.dataset.group][1]].n;
    reset(false);activeName=n;apply();window.scrollTo(0,0);
 }else if(b.matches('.copy-url,[data-copy-numbers]')){
    const all=b.hasAttribute('data-copy-numbers');
    const value=all?sets.get(+b.closest('.comparison').dataset.set).map(i=>rows[i][0]).join('\n'):
      new URL(b.closest('.rowfoot').querySelector('a').getAttribute('href'),
        location.protocol==='file:'?site+'research/avilist/':location.origin+location.pathname).href;
    try{
      await navigator.clipboard.writeText(value);
      notifyShare(all?'Numbers copied':b.dataset.copy?'Record link copied':'Group link copied');
    }catch{window.prompt(all?'Catalogue numbers':'Copy this link',value)}
 }
};
const bars=[];
let dateRange=null;
function setupTime(){
 for(const id of ['from','to','lower','upper']){
   $(id).oninput=e=>{
     const at=+e.target.value;
     setRange(...(['lower','from'].includes(id)?[at,Math.max(hi,at)]:[Math.min(lo,at),at]));
   };
   $(id).onchange=$(id).oninput;
 }
 $('unknown').onclick=()=>setRange(0,last,true);
 $('allTime').onclick=()=>setRange(0,last,false,true);
 $('rail').onclick=e=>{
   if(!years.length||e.target.tagName==='INPUT')return;
   const rect=$('rail').getBoundingClientRect();
   const at=Math.max(0,Math.min(last,Math.round((e.clientX-rect.left-11)/(rect.width-22)*last)));
   if(Math.abs(at-lo)<=Math.abs(at-hi))setRange(at,hi);else setRange(lo,at);
 };
}
// A stop is a year represented in the current selection. Keep any explicit
// bounds so filtering out a year never broadens a date search silently.
function calendar(totals){
 const next=unique([...totals.keys(),...(dateRange||[])]).sort((a,b)=>a-b);
 if(!years||years.length!==next.length||years.some((v,i)=>v!==next[i])){
   years=next;last=Math.max(0,years.length-1);
   const ys=years.map((y,i)=>opt(i,y)).join('')||opt(0,'—');
   $('from').innerHTML=$('to').innerHTML=ys;
   for(const id of ['upper','lower'])$(id).max=last;
   for(const id of ['from','to','lower','upper'])$(id).disabled=!years.length;
   $('histogram').replaceChildren();$('ticks').replaceChildren();$('barTip').hidden=true;
   bars.length=0;
   const left=i=>last?'calc(11px + (100% - 22px) * '+i/last+')':'50%';
   const ticks=new Set();
   if(years.length){
     const steps=Math.min(6,last);
     for(let j=0;j<=steps;j++)ticks.add(steps?Math.round(j*last/steps):0);
   }
   for(const i of ticks){
     const t=document.createElement('span');
     t.textContent=years[i];t.style.left=left(i);$('ticks').append(t);
   }
   for(let i=0;i<years.length;){
     let j=i;
     if(years.length>40)while(j<last&&Math.floor(years[j+1]/5)===Math.floor(years[i]/5))j++;
     const el=document.createElement('button');
     el.innerHTML='<i></i>';
     el.style.left=left((i+j)/2);
     // Sparse years sit at the thumb centers. Keep their hit areas inside narrow screens.
     const cap=i===j?36:68;
     el.style.setProperty('--bar','min('+cap+'px, calc((100% - 22px) * '+(j-i+1)/Math.max(1,last)+' + 1px))');
     el.style.setProperty('--pad','1px');
     const start=i;
     el.onclick=()=>setRange(start,j,false,false,true);
     el.onfocus=el.onmouseenter=()=>{
       const e=$('barTip');e.textContent=el.getAttribute('aria-label');e.hidden=false;
       e.style.left=Math.max(0,Math.min(el.offsetLeft-e.offsetWidth/2,el.parentElement.offsetWidth-e.offsetWidth))+'px';
     };
     el.onblur=el.onmouseleave=()=>$('barTip').hidden=true;
     bars.push({i,j,el});$('histogram').append(el);
     i=j+1;
   }
 }
 lo=dateRange?years.indexOf(dateRange[0]):0;hi=dateRange?years.indexOf(dateRange[1]):last;
 plot(bars.map(({i,j})=>years.slice(i,j+1).reduce((n,y)=>n+(totals.get(y)||0),0)));
}
function setRange(l,h,u=false,clear=false,bar=false){
 if(!years.length&&!clear&&!u)return;
 const previous=dateRange;
 undated=u;
 dateRange=u||clear||(!bar&&l===0&&h===last&&last>0)?null:[years[l],years[h]];
 if(previous&&!dateRange){apply();return}
 lo=l;hi=h;updateTime();
}
function updateTime(){
 $('lower').value=$('from').value=lo;
 $('upper').value=$('to').value=hi;
 $('lower').setAttribute('aria-valuetext',years[lo]||'No dated records');
 $('upper').setAttribute('aria-valuetext',years[hi]||'No dated records');
 $('lower').style.zIndex=lo===last?'2':'1';
 $('activeRange').style.left=(last?100*lo/last:0)+'%';
 $('activeRange').style.width=(last?100*(hi-lo)/last:100)+'%';
 $('activeRange').hidden=undated||!years.length;
 press($('allTime'),!dateRange&&!undated);
 press($('unknown'),undated);
 for(const bar of bars)bar.el.classList.toggle('out',undated||bar.j<lo||bar.i>hi);
 listByTime();
}
function plot(bins){
 const tallest=Math.max(1,...bins);
 bars.forEach(({el,i,j},b)=>{
   el.style.setProperty('--size',bins[b]?Math.max(4,bins[b]/tallest*100)+'%':'0%');
   el.setAttribute('aria-label',years[i]+(i===j?'':'–'+years[j])+' · '+fmt(bins[b])+(bins[b]===1?' record':' records'));
 });
}
// Index each membership once. One specimen can have two Atlas layers, several
// flags and several kinds of evidence. Menu counts never sum those memberships.
const menus={}, entries=[];
let offsets,codes,bits,misses,nearby;
function menu(id,title,options){
 const bit=1<<prefs.indexOf(id),byValue=new Map();
 const select=$(id);
 select.innerHTML=opt('',title)+options.map(pair=>Array.isArray(pair)?opt(...pair):opt(pair,pair)).join('');
 for(const el of select.options){
   byValue.set(el.value,entries.length);
   entries.push({el,bit,label:el.textContent});
 }
 menus[id]=byValue;
}
function indexFilters(){
 offsets=new Uint32Array(rows.length+1);
 misses=new Uint16Array(rows.length);
 nearby=new Uint32Array(rows.length);
 bits=Uint16Array.from(entries,e=>e.bit);
 codes=new Uint16Array(rows.length*12);
 let at=0;
 const pushCode=code=>{
   if(at===codes.length){const more=new Uint16Array(at*2);more.set(codes);codes=more}
   codes[at++]=code;
 };
 const add=(id,value)=>{
   if(!value)return;
   const code=menus[id].get(value);
   if(code===undefined)throw Error('Missing filter option '+id+' '+value);
   pushCode(code);
 };
 const link=v=>add('link',v);
 const groups=G.map(g=>{
   const start=at;
   add('status',g.status);add('order',g.o);add('family',g.f);add('avfamily',T[g.t]?.[4]);add('method',g.mode);
   for(const level of g.levels)add('change',level);
   for(const flag of new Set(g.flags))if(!rankNames.includes(flag))add('change',flag);
   add('visibility',g.n==='Unknown'?'unknown':g.n==='No specimen'?'empty':'named');
   if(g.dec.length)link('decision');
   if(references(g).length)link('paper');
   if(!g.t)link('noname');
   if(g.legacy)link('sheets');
   const initial=g.research?.[1]||g.status;
   if(initial==='Review'||initial==='Unresolved'){
     link('queue');link(initial==='Review'?'wasReview':'wasOpen');link(g.research?.[0]||'pending');
     if(!g.research&&g.status==='Review'&&!g.flags.includes('Hybrid or intergrade'))link('pendingreview');
   }
   if(g.status==='Review'&&!g.flags.includes('Hybrid or intergrade'))link('nonmixed');
   if(g.named481)link('named481');
   if(g.ranked481){
     link('ranked481');
     const basis=g.ranked481[2];
     if(basis!=='Hold')link('placed481');
     link(({Hold:'held481','Name mapping':'names481',Population:'pop481',Series:'series481','Published number':'number481'})[basis]);
     if(basis==='Hold'&&g.assessment[3]!=='Open')link('species481');
   }
   if(g.queue){
     const basis=g.queue[2];
     link('ranked');
     if(basis!=='Hold')link('rankedplaced');
     link(({Population:'rankedpop',Series:'rankedseries','Name mapping':'rankednames','Linked preparation':'rankedpairs',
       'Slip transcription':'rankedslips',Hold:'rankedheld'})[basis]);
   }
   if(g.followup){
     const basis=g.followup[2];
     link('followup');
     if(basis!=='Hold')link('followplaced');
     link(({Population:'followpop','Name mapping':'follownames','Linked preparation':'followpairs',
       'Published number':'follownumbers',Hold:'followheld'})[basis]);
   }
   if(g.priority){
     const basis=g.priority[2];
     link('priority');
     if(basis!=='Hold')link('priorityplaced');
     if(['Song','Egg slip','Published number'].includes(basis))link('prioritydirect');
     link(({Population:'prioritypop',Series:'priorityseries','Name mapping':'prioritynames',
       'Egg slip':'priorityslips','Published number':'prioritynumbers',Song:'prioritysongs',Hold:'priorityheld'})[basis]);
   }
   if(g.large){
     link('largest');
     if(g.large[0]<=10)link('largeten');
     const basis=g.large[2];
     if(basis!=='Hold')link('largeplaced');
     link(({Population:'largepop','Name mapping':'largenames','Egg slip':'largecards','Checklist rank':'largemono',Hold:'largeheld'})[basis]);
   }
   if(g.refinement?.[0]==='Species only'){
     link('subskins');link(g.monotypic?'submono':g.research[0]==='Resolved'?'subresolved':'subopen');
   }else if(g.refinement)link('submore');
   if(g.skinPass){link('skins465');link(g.research[0]==='Resolved'?'skinsplaced':'skinsheld')}
   if(g.initialHold){
     link('skins141');
     if(g.deepHold){
       link('skins79');
       if(g.deepBasis!=='Hold'){
         link('skinlatest');link(g.deepBasis==='Name mapping'?'deepnames':'deeprecords');
       }else if(g.round61Hold){
         link('skins61');
         if(g.round61Basis!=='Hold'){
           link('placed61');link(g.round61Basis==='Name mapping'?'names61':'records61');
         }else if(g.round49Hold){
           link('skins49');
           if(g.round49Basis!=='Hold'){
             link('placed49');link(g.round49Basis==='Name mapping'?'names49':'records49');
           }else if(g.round39Hold){
             link('skins39');
             if(g.round35Hold){
               if(g.round39Basis==='Species only')link('partial39');
               link('skins35');
               if(g.round29Hold){
                 link('skins29');
                 if(g.round27Hold){
                   link('skins27');
                   link(g.round27Basis==='Species only'?'partial27':'species27');
                   const disposition=g.deepSource[4];
                   if(!disposition)link('blank27');
                   else if(['Given away','Exchanged'].includes(disposition))link('transfer27');
                   else if(['Destroyed or discarded','Missing'].includes(disposition))link('missing27');
                   if(g.need)link(g.need==='Provenance'?'deeporigin':g.need==='Population limits'?'deeplimits':'deepcheck');
                 }else link('placed29');
               }else{
                 link('placed35');link(g.round35Basis==='Name mapping'?'names35':'records35');
               }
             }else{
               link('placed39');link(g.round39Basis==='Name mapping'?'names39':'records39');
             }
           }
         }
       }
     }
     if(g.lakePrior||g.round29Basis==='Series')link('lakejays');
     if(g.skinBasis!=='Hold'){
       link('skinnew');link(g.skinBasis==='Name mapping'?'skinnames':'skinrecords');
     }
   }
   const list=codes.slice(start,at);at=start;return list;
 });
 for(let i=0;i<rows.length;i++){
   const r=rows[i],cat=r[0],type=S[r[16]];
   offsets[i]=at;
   for(const code of groups[r[1]])pushCode(code);
   add('prep',S[r[3]]);add('prep',db.labels[db.otherLayers[cat]]);add('country',S[r[5]]);
   add('type',r[14]?'any':'none');add('type',type);
   if(db.ornisTypes.includes(type))add('type','ornis');
   if(db.sheets.Types.has(cat))add('type','worksheet');
   if(db.sheets.Eggs.has(cat))link('sheetEggs');
   if(db.sheets.Fluids.has(cat))link('sheetFluids');
   if(r[15]&1)link('egg');
   if(r[15]&2)link('mount');
   if(r[15]&4)link('field');
   if(reassessed.has(cat))link('revised');
   if(db.types[cat])link('desc');
   if(r[17])link('prior');
 }
 offsets[rows.length]=at;
}
// For each menu ignore just its own selection. A row that missed one filter
// contributes alternatives only there. Two misses cannot affect any count.
let nearbyCount=0;
function refreshMenus(all){
 const counts=new Uint32Array(entries.length),extra=new Uint32Array(1<<prefs.length);
 for(const i of filtered)for(let p=offsets[i];p<offsets[i+1];p++)counts[codes[p]]++;
 for(let j=0;j<nearbyCount;j++){
   const i=nearby[j],y=rows[i][2],bit=misses[i];
   if(!all&&(undated?!!y:y<years[lo]||y>years[hi]))continue;
   extra[bit]++;
   for(let p=offsets[i];p<offsets[i+1];p++)if(bits[codes[p]]===bit)counts[codes[p]]++;
 }
 for(let i=0;i<entries.length;i++){
   const {el,bit,label}=entries[i],n=el.value?counts[i]:filtered.length+extra[bit];
   const hidden=!!el.value&&!n&&!el.selected;
   if(el.hidden!==hidden){el.hidden=hidden;el.disabled=hidden}
   if(entries[i].last!==n){
     el.textContent=label+' · '+fmt(n);
     entries[i].last=n;
   }
 }
 for(const group of $('change').querySelectorAll('optgroup'))group.hidden=![...group.children].some(el=>!el.hidden);
 for(const id of prefs)$(id).title=$(id).selectedOptions[0]?.textContent||'';
 for(const b of document.querySelectorAll('[data-tab]')){
   const v=b.dataset.tab;
   if(!v){
     b.title='Reset to named records';
     b.setAttribute('aria-pressed',String(!dateRange&&!undated&&prefs.every(id=>$(id).value===(id==='visibility'?'named':''))&&!$('search').value.trim()&&!sourceFilter&&!activeName));
     continue;
   }
   const n=counts[menus[v==='Holotype'?'type':'status'].get(v)];
   b.querySelector('b').textContent=fmt(n);b.disabled=!n&&b.getAttribute('aria-pressed')!=='true';
 }
}
const rankNames=['Order','Family','Genus','Species','Subspecies'];
function prepare(){
 ({strings:S,groups:G,taxa:T,rows}=db);
 G.forEach((g,i)=>g.levels=db.ranks[i]);
 comparisonKey=comparisonKeys();
 quick=Object.fromEntries(Object.entries(db.labels).map(([k,v])=>[v,k]));
 reassessed=new Set(db.reassessed);
 byCat=new Map();
 rows.forEach((r,i)=>{
   byCat.set(r[0],i);
   const key=comparisonKey[r[1]];
   comparisonSizes.set(key,1+(comparisonSizes.get(key)||0));
 });
 const a=db.stats;
 $('tabs').innerHTML=[['','All records',a.defaultRecords],['Update','Updates',a.status.Update],['Review','Review',a.status.Review],
    ['Unresolved','Unresolved',a.status.Unresolved],['Holotype','Holotypes',a.typeEntries.Holotype]].map(
   ([k,label,n])=>'<button data-tab="'+k+'"><b>'+fmt(n)+'</b><span>'+label+'</span></button>').join('');
 $('tabs').onclick=e=>{
   const b=e.target.closest('button');
   if(!b)return;
   const t=b.dataset.tab;
   if(!t){reset();return}
   if(t==='Holotype'&&b.getAttribute('aria-pressed')!=='true')track('avilist-holotypes-open');
   $(t==='Holotype'?'type':'status').value=t;
   apply();
 };
 menu('visibility','Include all entries',[['named','Named records'],['unknown','Unknown only'],['empty','No specimen only']]);
 menu('prep','All preparations',Object.keys(a.preparations));
 menu('status','All outcomes',Object.keys(a.status));
 menu('type','All records',[['ornis','ORNIS Types'],['worksheet','Original Types worksheet'],['any','Any type entry'],['none','No type entry'],...Object.keys(a.typeEntries).sort()]);
 const issues=Object.keys(a.flags).filter(k=>!rankNames.includes(k));
 menu('change','All fields',[...rankNames,...issues.map(k=>[k,({Name:'Name differs',Rank:'Rank differs'})[k]||k])]);
 for(const [label,fields] of [['Proposed change',rankNames],['Differences and review issues',issues]]){
   const group=document.createElement('optgroup');
   group.label=label;
   for(const key of fields)group.append(entries[menus.change.get(key)].el);
   $('change').append(group);
 }
 const batch=a.largeReview;
 const latest=a.ranked481Review,basis=a.ranked481Basis;
 $('prioritySummary').textContent='We rechecked '+fmt(latest.examined)+' of 481 records in 61 comparisons, including the 33 largest. The '+fmt(latest.placed)+' conditional proposals cover '+basis['Name mapping']+' records mapped by name, '+basis.Series+' by series, '+basis['Published number']+' by matching numbers and one by population. Each comparison shows findings at five ranks. A separate check covers six unresolved woodcreepers. Choose Review excluding hybrids and intergrades for the '+fmt(481-latest.placed)+' remaining records outside hybrids and intergrades. The preceding review checked 339 of 560 records. Verify its slip transcriptions against the originals.';
 $('largeSummary').textContent='An earlier review ranked 544 comparisons by number of records. It checked '+fmt(batch.examined)+' records across 29 groups, including all '+fmt(batch.topTen)+' in the ten largest. That round added '+fmt(batch.placed)+' placements and left '+fmt(batch.held)+' records for later study.';
 const pass=a.secondPass,sub=a.subspecies,skins=a.skinFollowup,recheck=a.skinRevisit,deep=a.skinDeep;
 $('researchSummary').textContent='The first comparison left 7,676 records in Review and 561 Unresolved. Follow-up research resolved '+fmt(pass.Resolved)+' records. Of the original 698 skins placed to species only, '+fmt(sub.skinResolved)+' now have a proposed subspecies, '+fmt(sub.monotypic)+' are placed in a species with no recognized subspecies and '+fmt(sub.skinSpeciesonly)+' still need subspecies review. Of 465 additional skins, 324 were placed in the first pass and '+fmt(141-recheck.Hold)+' in the review of 141. The review of 79 added '+fmt((deep.Series||0)+deep.Population)+' placements based on population or series evidence and '+fmt(deep['Name mapping'])+' based on the recorded name alone. Name mappings carry forward identifications without independently verifying specimens. The review of 61 added '+fmt(a.skinRound61.Series)+' proposals from series, '+fmt(a.skinRound61.Population)+' from populations and '+fmt(a.skinRound61['Name mapping'])+' from published name corrections. The review of 49 added '+fmt((a.skinRound49.Series||0)+a.skinRound49.Population)+' proposals based on series or localities and '+fmt(a.skinRound49['Name mapping'])+' based on the recorded name. Of the next 39, '+fmt(a.skinRound39.Population)+' received conditional population proposals and '+fmt(a.skinRound39['Name mapping'])+' have a proposed name change based on the recorded identification. The review of 35 added '+fmt(a.skinRound35.Series)+' expedition proposal, '+fmt(a.skinRound35.Population)+' population proposals and '+fmt(a.skinRound35['Name mapping'])+' changes to the recorded name alone. The review of 29 added '+fmt(a.skinRound29.Series)+' conditional California Scrub Jay proposals. Pitelka’s station list also supports revising two earlier Woodhouse’s Scrub Jay proposals. The remaining '+fmt(skins.Hold)+' skins still need evidence, including two Philippine plovers placed only to species. ORNIS remains unchanged.';
 menu('link','All sources',[
   ['nonmixed','Review excluding hybrids and intergrades'],
   ['ranked481','481 records · examined this round'],['placed481','481 records · proposed placements'],
   ['names481','481 records · recorded names'],['series481','481 records · series'],
   ['number481','481 records · matching numbers'],['pop481','481 records · population'],
   ['held481','481 records · still open'],['species481','481 records · species supported, race open'],
   ['named481','Named unresolved · woodcreepers'],
   ['ranked','560 records · all examined'],['rankedplaced','560 records · proposed placements'],
   ['rankedheld','560 records · held that round'],['rankedpop','560 records · population proposals'],
   ['rankedseries','560 records · published series'],['rankednames','560 records · recorded names'],
   ['rankedslips','560 records · slip transcriptions'],['rankedpairs','560 records · linked preparations'],
   ['followup','683 records · all examined'],['followplaced','683 records · proposed placements'],
   ['followheld','683 records · held that round'],['followpop','683 records · population proposals'],
   ['follownames','683 records · recorded names'],['followpairs','683 records · linked preparations'],
   ['follownumbers','683 records · published number'],['priority','882 records · all examined'],
   ['priorityplaced','882 records · proposed placements'],['priorityheld','882 records · held at that review'],
   ['prioritydirect','Song notes, egg slips or published numbers'],['prioritysongs','882 records · song notes'],
   ['priorityslips','882 records · egg slips'],['prioritynumbers','882 records · published numbers'],
   ['prioritynames','882 records · recorded names'],['priorityseries','882 records · series proposals'],
   ['prioritypop','882 records · population proposals'],
   ['largest','Earlier large groups and related records'],['largeten','Ten largest review groups'],
   ['largeplaced','Placements from large groups'],['largepop','Large groups · population proposals'],
   ['largecards','Large groups · egg slips'],['largenames','Large groups · name mappings'],
   ['largemono','Large groups · no subspecies in AviList'],['largeheld','Held in the earlier large groups review'],
   ['queue','Original queue'],['Resolved','Resolved in follow-up'],['Species only','Species only · earlier review'],
   ['Hold','Held for evidence'],['pending','Awaiting follow-up'],
   ['skins465','Skin follow-up'],['skinsplaced','Skin placements'],['skins141','Review of 141 skins'],['skinnew','Placements from 141'],
   ['skinrecords','141 · series or locality'],['skinnames','141 · recorded name only'],
   ['skins79','Review of 79 skins'],['skinlatest','Placements from 79'],
   ['deeprecords','79 · series or locality'],['deepnames','79 · recorded name only'],['skins61','Review of 61 skins'],['placed61','Placements from 61'],
   ['records61','61 · series or locality'],['names61','61 · recorded name only'],
   ['skins49','Review of 49 skins'],['placed49','Placements from 49'],['records49','49 · series or locality'],['names49','49 · recorded name only'],['skins39','Review of 39 skins'],['placed39','Placements from 39'],['records39','39 · population evidence'],['names39','39 · recorded name only'],['partial39','39 · species only'],['skins35','Review of 35 skins'],['placed35','Placements from 35'],['records35','35 · series or locality'],['names35','35 · recorded name only'],['skins29','Review of 29 skins'],['placed29','Placements from 29'],['lakejays','Lake County scrub-jays'],['skins27','Review of 27 skins'],
   ['partial27','27 · subspecies open'],['species27','27 · species open'],['blank27','27 · no disposition recorded'],
   ['transfer27','27 · given away or exchanged'],['missing27','27 · missing or discarded'],['skinsheld','Skins held for evidence'],
   ['deeporigin','Held · provenance'],['deeplimits','Held · population limits'],['deepcheck','Held · specimen comparison'],
   ['subskins','Subspecies review'],['subresolved','Subspecies proposed'],['subopen','Subspecies still open'],
   ['submono','No subspecies in AviList'],['submore','Related records checked'],
   ['pendingreview','Pending review excluding hybrids and intergrades'],
   ['wasOpen','Originally unresolved'],['wasReview','Originally in review'],
   ['decision','AviList decision'],['paper','Research study'],['desc','Original description'],['noname','No single taxon'],
   ['egg','Egg slips'],['mount','Taxidermy'],['field','Field notes'],['sheets','Earlier worksheets'],['sheetEggs','Original Eggs worksheet'],['sheetFluids','Original Fluids worksheet'],['prior','Earlier affected records'],['revised','Reassessed outcomes']]);
 const distinct=list=>[...new Set(list)].filter(Boolean).sort(collator.compare);
 menu('order','All orders',distinct(G.map(g=>g.o)));
 menu('family','All families',distinct(G.map(g=>g.f)));
 menu('avfamily','All families',distinct(G.map(g=>T[g.t]?.[4])));
 menu('country','All countries',distinct(rows.map(r=>S[r[5]])));
 menu('method','All methods',Object.keys(a.methods).map(k=>[k,methods[k]]).sort((a,b)=>a[1].localeCompare(b[1])));
 $('sort').innerHTML=Object.entries(sorts).flatMap(([k,label])=>[opt(k,label+' ↑'),opt('-'+k,label+' ↓')]).join('');
 for(const [k,ids] of Object.entries(db.sheets))db.sheets[k]=new Set(ids);
 $('sheets').innerHTML='Original worksheet records · '+Object.entries(db.sheets).map(([k,ids])=>{
   const named=[...ids].filter(cat=>!['No specimen','Unknown'].includes(G[rows[byCat.get(cat)][1]].n)).length;
   return '<a href="#set='+k.toLowerCase()+'">'+k+' ('+fmt(named)+(named===ids.size?'':' named of '+fmt(ids.size))+')</a>';
 }).join(' · ')+
  ' · '+link('https://github.com/erl67/museum-collection-analysis/tree/main/AviList%20Taxonomy%20Review','Methods');
 $('scope').textContent=fmt(a.records)+' total records · '+fmt(a.defaultRecords)+' visible by default · '+fmt(a.names)+' ORNIS name strings · '+fmt(a.decisions)+
  ' decision summaries · '+fmt(a.discussions)+' GitHub discussions · '+fmt(a.publications)+' bibliography entries. The CSV download includes all filtered records, across pages.';
 indexFilters();
 setupTime();
 for(const name of prefs)$(name).onchange=apply;
 $('search').oninput=()=>{clearTimeout(queryTimer);queryTimer=setTimeout(apply,160)};
 $('search').onkeydown=e=>{if(e.key==='Enter')apply()};
 $('more').onclick=()=>{
   $('extra').hidden=!$('extra').hidden;
   $('more').setAttribute('aria-expanded',String(!$('extra').hidden));
 };
 $('clear').onclick=$('clearEmpty').onclick=()=>reset();
 $('sort').onchange=()=>{order=$('sort').value.replace('-','');reverse=$('sort').value.startsWith('-');sortRows();listByTime()};
 document.querySelectorAll('[data-sort]').forEach(b=>b.onclick=()=>{
   reverse=order===b.dataset.sort?!reverse:false;order=b.dataset.sort;sortRows();listByTime();
 });
 $('back').onclick=()=>{$('search').focus({preventScroll:true});window.scrollTo(0,0)};
 $('expand').onclick=()=>{
   const open=$('expand').textContent==='Expand page';
   hideMember();
   for(const e of $('records').children){if(open)showDetail(e);e.open=open}
   $('expand').textContent=open?'Collapse page':'Expand page';
 };
 $('consolidate').onchange=()=>{
   const anchor=displayed[page*per];
   listByTime(anchor);
 };
 $('export').onclick=download;
 setupIndex();
 $('browser').hidden=false;$('loading').hidden=true;
 specimenNav=specimenLinks({
   keys:rows,birds:true,number:r=>r[0],
   describe:r=>G[r[1]].n+' · '+layers(r),
   show:r=>restore(r[0]),reset:()=>selectedMember?hideMember(false):reset()
 });
 bindSpecimenRows($('records'),el=>rows[+el.dataset.row],specimenNav);
 // Back from a query to a bookmarked filter can fire popstate alone.
 // A plain fragment navigation can also send hashchange for the same URL.
 let restoredFragment='';
 window.addEventListener('popstate',()=>{
   restoredFragment='';
   if(location.hash&&!location.hash.startsWith('#specimen=')){
     restoredFragment=location.href;
     restore();
   }
 });
 window.addEventListener('hashchange',e=>{
   if(e.newURL===restoredFragment||location.hash.startsWith('#specimen='))return;
   if(location.hash||!new URLSearchParams(location.search).has('record'))restore();
 });
 restore();
 if(!location.hash||location.hash.startsWith('#specimen='))specimenNav.read();
}
function forgetLink(){
 if(/^#(comparison|record|set|prep|research|change)=/.test(location.hash))history.replaceState(null,'',location.href.split('#')[0]);
}
function restore(requested){
 if(!requested&&location.hash==='#sources'){
   if(!filtered)reset();
   requestAnimationFrame(()=>$('sources').scrollIntoView({block:'start'}));
   return;
 }
 const params=new URLSearchParams(location.hash.slice(1)),cat=requested||params.get('record');
 reset(false);
 if(!cat&&params.has('comparison')){
   sharedMembers=readGroup(params.get('comparison'));
   if(!sharedMembers){reset();notifyShare('This comparison is no longer available.');return}
   $('consolidate').checked=true;
   if([...sharedMembers].some(id=>['Unknown','No specimen'].includes(G[rows[byCat.get(id)][1]].n)))$('visibility').value='';
   apply(true);
   requestAnimationFrame(()=>$('results').scrollIntoView({block:'start'}));
   return;
 }
 const sheet=Object.keys(db.sheets).find(k=>k.toLowerCase()===params.get('set'));
 if(params.get('set')==='ornis-types')$('type').value='ornis';
 else if(sheet==='Types')$('type').value='worksheet';
 else if(sheet)$('link').value='sheet'+sheet;
 else if(db.labels[params.get('prep')])$('prep').value=db.labels[params.get('prep')];
 else if(['nonmixed','ranked481','placed481','held481','names481','series481','number481','pop481','species481','named481','ranked','rankedplaced','rankedheld','rankedpop','rankedseries','rankednames','rankedslips','rankedpairs','followup','followplaced','followheld','followpop','follownames','followpairs','follownumbers','priority','priorityplaced','priorityheld','prioritypop','priorityseries','prioritynames','prioritydirect','priorityslips','prioritysongs','prioritynumbers','largest','largeten','largeplaced','largepop','largecards','largenames','largemono','largeheld','subskins','subresolved','subopen','submono','submore','pendingreview','skins465','skinsplaced','skins141','skinnew','skinrecords','skinnames','skinsheld','skins79','skinlatest','deeprecords','deepnames','skins61','placed61','records61','names61','skins49','placed49','records49','names49','skins39','placed39','records39','names39','partial39','skins35','placed35','records35','names35','skins29','placed29','lakejays','skins27','partial27','species27','blank27','transfer27','missing27','deeporigin','deeplimits','deepcheck'].includes(params.get('research')))$('link').value=params.get('research');
 else if(params.get('research')==='resolved')$('link').value='Resolved';
 const level=rankNames.find(k=>k.toLowerCase()===params.get('change')?.toLowerCase());
 if(level)$('change').value=level;
 if(cat){
   $('search').value=cat;
   const i=byCat.get(cat.toUpperCase());
   if(i!=null&&['Unknown','No specimen'].includes(G[rows[i][1]].n))$('visibility').value='';
 }
 apply(true);
 if(cat)requestAnimationFrame(()=>$('results').scrollIntoView({block:'start'}));
 else if(level||params.has('set')||params.has('prep')||params.has('research'))requestAnimationFrame(()=>document.querySelector('.filters').scrollIntoView({block:'start'}));
}
function reset(run=true){
 clearTimeout(queryTimer);
 for(const key of prefs)$(key).value='';
 $('search').value='';activeName='';sourceFilter=null;sharedMembers=null;reverse=false;order='cat';
 $('extra').hidden=true;$('more').setAttribute('aria-expanded','false');
 $('visibility').value='named';lo=0;hi=last;undated=false;dateRange=null;
 if(run)apply();
}
function makeSearch(){
 strings=S.map(norm);
 studySearch=Object.fromEntries(Object.entries(db.pubs).map(([k,v])=>[k,norm(v[0]+' '+v[2])]));
 groupSearch=G.map(g=>norm([g.n,g.f,g.o,...g.s,g.t,...g.also,...(g.legacy||[]),
    ...[g.n,g.t,...g.also].flatMap(n=>{const x=T[n];return x?[x[3],x[4],x[5],x[6],x[8],x[9]]:[]}),
    ...g.dec.flatMap(([id])=>[...db.decisions[id].codes,...db.decisions[id].related].map(x=>x[0])),
    ...references(g).map(k=>studySearch[k])].join(' ')));
}
let selection=[];
function apply(keepLink=false){
 clearTimeout(queryTimer);
 if(keepLink!==true)forgetLink();
 const wanted=new Uint16Array(entries.length);
 let required=0;
 for(const id of prefs){
   const value=$(id).value;
   $(id).classList.toggle('used',!!value);
   if(value){
     const code=menus[id].get(value);
     wanted[code]=bits[code];required|=bits[code];
   }
 }
 const prep=$('prep').value,status=$('status').value,type=$('type').value;
 const hiddenN=prefs.slice(5).filter(id=>$(id).value!==(id==='visibility'?'named':'')).length;
 $('more').querySelector('span').textContent='More filters'+(hiddenN?' ('+hiddenN+')':'');
 const raw=$('search').value.trim();
 const cat=raw.toUpperCase().replace(/^CM\s+/,'').replace(/\s+/g,'');
 const single=/^[A-Z]+\d+$/.test(cat)&&byCat.has(cat);
 const terms=single||!raw?[]:norm(raw).split(/\s+/);
 if(terms.length&&!strings)makeSearch();
 document.querySelectorAll('[data-tab]').forEach(b=>{
   const v=b.dataset.tab;
   press(b,v==='Holotype'?type===v:v?status===v:!required&&!raw&&!sourceFilter&&!sharedMembers&&!activeName&&lo===0&&hi===last&&!undated);
 });
 $('typeNote').hidden=!(type==='worksheet'||type==='ornis'||type==='Holotype'||prep==='Types');
 $('context').hidden=!activeName&&!sourceFilter&&!sharedMembers;
 $('context').innerHTML=activeName?'ORNIS name · '+scientific(activeName)+' <button class="plain">Remove name filter ×</button>':'';
 if(sourceFilter)$('context').innerHTML='Source · '+esc(sourceFilter.label)+' <button class="plain">Remove source filter ×</button>';
 if(sharedMembers)$('context').innerHTML='Shared comparison <button class="plain">Remove group filter ×</button>';
 if(activeName||sourceFilter||sharedMembers)$('context').querySelector('button').onclick=()=>{activeName='';sourceFilter=null;sharedMembers=null;apply()};
 const can=G.map((g,j)=>{
   if((sourceFilter&&!sourceFilter.groups.has(j))||(activeName&&activeName!==g.n))return null;
   return terms.length?terms.filter(q=>!groupSearch[j].includes(q)):true;
 });
 const annual=new Map();
 selection=[];nearbyCount=0;
 const start=single?byCat.get(cat):0,end=single?start+1:rows.length;
 for(let i=start;i<end;i++){
   const r=rows[i],match=can[r[1]];
   if(!match||(sharedMembers&&!sharedMembers.has(r[0])))continue;
   let missed=required;
   if(required){
     for(let p=offsets[i];p<offsets[i+1]&&missed;p++)missed&=~wanted[codes[p]];
     if(missed&(missed-1))continue;
   }
   if(match!==true&&match.length&&!match.every(q=>r[0].toLowerCase().includes(q)||strings[r[8]].includes(q)||
     strings[r[9]].includes(q)||strings[r[5]].includes(q)||strings[r[6]].includes(q)||strings[r[7]].includes(q)||
     strings[r[10]].includes(q)||strings[r[11]].includes(q)||strings[r[13]].includes(q)||strings[r[14]].includes(q)||
     strings[r[4]].includes(q)))continue;
   if(missed){nearby[nearbyCount++]=i;misses[i]=missed;continue}
   selection.push(i);
   if(r[2])annual.set(r[2],(annual.get(r[2])||0)+1);
 }
 calendar(annual);sortRows();updateTime();
}
function sortRows(){
 const keys={old:g=>g.n,new:g=>g.t||'~',family:g=>g.f+' '+g.n,status:g=>g.status,change:g=>g.levels.join(' · ')};
 const key=keys[order];
 if(key){
   const sorted=unique(G.map(key)).sort(collator.compare);
   const rank=new Map(sorted.map((v,i)=>[v,i]));
   // Keep rows with no proposal after all change labels in both directions.
   const missing=order==='change'&&reverse?-1:sorted.length;
   const scores=G.map(g=>rank.get(key(g))??missing);
   selection.sort((a,b)=>scores[rows[a][1]]-scores[rows[b][1]]||a-b);
 }else if(order==='year')selection.sort((a,b)=>(rows[a][2]||9999)-(rows[b][2]||9999)||a-b);
 else if(order==='prep'){
   const rank=Object.keys(quick).sort().reduce((ob,k,i)=>{ob[k]=i;return ob},{});
   selection.sort((a,b)=>rank[S[rows[a][3]]]-rank[S[rows[b][3]]]||a-b);
 }else selection.sort((a,b)=>a-b);
 if(reverse)selection.reverse();
 $('sort').value=(reverse?'-':'')+order;
 document.querySelectorAll('[data-sort]').forEach(el=>{
   const on=el.dataset.sort===order;press(el,on);
   el.textContent=el.textContent.replace(/ [↑↓]$/,'')+(on?reverse?' ↓':' ↑':'');
 });
}
function listByTime(anchor){
 const all=!dateRange&&!undated;
 filtered=all?selection:selection.filter(i=>{
   const y=rows[i][2];return undated?!y:y>=years[lo]&&y<=years[hi];
 });
 refreshMenus(all);
 const names=new Set();
 for(const i of filtered)names.add(G[rows[i][1]].n);
 const grouped=$('consolidate').checked;
 if(grouped)groupResults();
 else {sets=null;displayed=filtered}
 const unit=displayed.length===1?'comparison':'comparisons';
 $('count').innerHTML='<b>'+fmt(filtered.length)+'</b> record'+(filtered.length===1?'':'s')+
   (grouped?' · <strong>'+fmt(displayed.length)+' '+unit+'</strong>':'')+
   ' · <span>'+fmt(names.size)+' ORNIS name'+(names.size===1?'':'s')+'</span>';
 $('empty').hidden=!!filtered.length;
 $('expand').disabled=$('export').disabled=!filtered.length;
 let position=0;
 if(anchor!=null){
   const lead=grouped?sets.get(comparisonKey[rows[anchor][1]])[0]:anchor;
   position=displayed.indexOf(lead);
 }
 page=Math.max(0,Math.floor(position/per));renderPage();
}
function renderPage(scroll=false){
 selectedMember=null;
 specimenNav?.clear();
 const start=page*per,stop=Math.min(start+per,displayed.length),total=Math.ceil(displayed.length/per);
 $('records').innerHTML=displayed.slice(start,stop).map(i=>summary(i,sets?.get(comparisonKey[rows[i][1]]))).join('');
 $('expand').textContent='Expand page';
 if(displayed.length===1){
   const el=$('records').firstElementChild;showDetail(el);el.open=true;$('expand').textContent='Collapse page';
   if(filtered.length===1){
     const r=rows[filtered[0]];
     if($('search').value.toUpperCase().replace(/^CM\s*/,'').replace(/\s+/g,'')===r[0])specimenNav.select(r,null,false);
   }
 }
 for(const id of ['navTop','navBottom']){
   const nav=$(id);
   nav.innerHTML=total<=1?'':'<span class="range">'+fmt(start+1)+'–'+fmt(stop)+'</span>'+
    '<button aria-label="Previous page" '+(page===0?'disabled':'')+'>←</button>'+
    '<input type="number" min="1" max="'+total+'" aria-label="Page number" value="'+(page+1)+'"><span>of '+fmt(total)+'</span>'+
    '<button aria-label="Next page" '+(page+1===total?'disabled':'')+'>→</button>';
   if(total<=1)continue;
   const input=nav.querySelector('input'),move=to=>{
     if(!Number.isInteger(to)||to<0||to>=total||to===page){input.value=page+1;return}
     page=to;renderPage(true);
   };
   nav.querySelector('button').onclick=()=>move(page-1);
   nav.querySelector('button:last-child').onclick=()=>move(page+1);
   input.onchange=()=>move(Number(input.value)-1);
   input.onkeydown=e=>{if(e.key==='Enter')input.blur()};
 }
 if(scroll)$('results').scrollIntoView({block:'start'});
}

function setupIndex(){
 const modes=[['decision','Decisions',db.stats.decisions],['paper','References',db.stats.publications],['type','Holotypes',db.stats.typeEntries.Holotype]];
 $('indexMode').innerHTML=modes.map(([k,title,num])=>opt(k,title+' · '+fmt(num))).join('');
 const dialog=$('library');
 dialog.querySelector('.close').onclick=()=>dialog.close();
 $('openIndex').disabled=$('sourceIndex').disabled=false;
 $('openIndex').onclick=$('sourceIndex').onclick=()=>{
   track('avilist-sources-open');
   if(!library){library=sourceEntries();displayIndex()}
   dialog.showModal();
 };
 $('indexQuery').oninput=()=>displayIndex();
 $('indexMode').onchange=()=>{$('indexQuery').value='';displayIndex()};
 $('indexResults').onclick=e=>{
   const b=e.target.closest('button[data-result]');
   if(!b)return;
   const item=library[$('indexMode').value][+b.dataset.result];
   dialog.close();
   reset(false);
   if(item.cat)$('search').value=item.cat;
   else sourceFilter=item;
   apply();
   window.scrollTo(0,0);
 };
}
function sourceEntries(){
 const result={decision:[],paper:[],type:[]},sizes=new Uint32Array(G.length);
 for(const r of rows){
   sizes[r[1]]++;
   if(S[r[16]]==='Holotype'){
     const cat=r[0],g=G[r[1]],entry=S[r[14]],orig=db.types[cat];
     result.type.push({cat,label:cat,search:norm([cat,g.n,g.t,entry,...orig].join(' ')),
       body:'<p>'+esc(entry)+'</p>'+link(orig[1],orig[2]+' ↗')});
   }
 }
 const buckets={decision:new Map(),paper:new Map()};
 function add(kind,key,j,name){
   const items=buckets[kind];
   if(!items.has(key))items.set(key,{groups:new Set(),names:new Set(),count:0});
   const s=items.get(key);
   if(!s.groups.has(j))s.count+=sizes[j];
   s.groups.add(j);
   if(name)s.names.add(name);
 }
 G.forEach((g,j)=>{
   for(const [key,name] of g.dec)add('decision',key,j,name);
   for(const key of references(g))add('paper',key,j);
 });
 for(const [key,item] of buckets.decision){
   const d=db.decisions[key];
   item.label=d.codes.map(c=>c[0]).join(', ')+' · '+[...item.names].join(', ');
   item.search=norm([item.label,d.summary,...d.related.map(c=>c[0])].join(' '));
   item.body='<p>'+esc(d.summary)+'</p>'+issueLinks(d.codes)+(d.related.length?'<p>Also cited · '+issueLinks(d.related)+'</p>':'')+
      (d.cited.length?fold('References ('+d.cited.length+')',papers(d.cited)):'');
   result.decision.push(item);
 }
 for(const [key,item] of buckets.paper){
   const [author,citation,url]=db.pubs[key];
   item.label=author+' · '+(key.match(/^\d+$/)?'AviList row '+key:'Related study');
   item.search=norm([item.label,citation,url].join(' '));
   item.body='<ul>'+paper(key)+'</ul>';
   result.paper.push(item);
 }
 result.decision.sort((a,b)=>collator.compare(b.label,a.label));
 result.paper.sort((a,b)=>collator.compare(a.label,b.label));
 Object.values(result).forEach(list=>list.forEach((item,i)=>item.index=i));
 return result;
}
function displayIndex(start=0){
 const terms=norm($('indexQuery').value.trim()).split(/\s+/);
 const result=library[$('indexMode').value].filter(item=>terms.every(q=>item.search.includes(q)));
 const size=15,stop=Math.min(start+size,result.length);
 $('indexCount').textContent=stop?fmt(start+1)+'–'+fmt(stop)+' of '+fmt(result.length):'No matching sources';
 $('indexPrev').disabled=start===0;
 $('indexNext').disabled=stop===result.length;
 $('indexPrev').onclick=()=>displayIndex(start-size);
 $('indexNext').onclick=()=>displayIndex(stop);
 $('indexResults').innerHTML=result.slice(start,stop).map(item=>
   '<section><h3>'+esc(item.label)+'</h3>'+item.body+'<div><button class="light" data-result="'+item.index+'">'+
   (item.cat?'Open '+item.cat:'Show '+fmt(item.count)+(item.count===1?' record':' records'))+' →</button></div></section>').join('');
 $('library').scrollTop=0;
}

async function download(){
 const selected=filtered,btn=$('export');
 const quote=v=>{
    const s=String(v??'');
    return '"'+(/^\s*[=+\-@]/.test(s)?"'":'')+s.replace(/"/g,'""')+'"';
 };
 const header=['Catalog number','Preparation group','Preparation','Year','Country','State or province','Locality','Collector','Field number',
   'Type entry','ORNIS order','ORNIS family','ORNIS name','Genus','Specific epithet','Infraspecific epithet','Previous identifications',
   'Outcome','Reason','Fields and issues','AviList comparison','English name','AviList order','AviList family','Rank','Taxon ID','AviList v2026 row',
   'Other comparisons','Earlier worksheet','Earlier outcome','Reassessed outcome','Earlier review name','Earlier proposal','Original publication link','Link scope','GitHub or errata','Related studies',
   'ORNIS','Atlas','Egg slip','Taxidermy','Field notes','Date collected','County','Sex / age','Comparison method','Earlier affected row','Original queue outcome','Original queue candidate','Research result','AviList original name link','Additional Atlas link','Previous research result','Previous comparison','Previous reasoning','Subspecies evidence','Alternative description links','Initial hold reason','Recheck basis','Associated catalogue number','Recheck continent','Recheck accession','Recheck other numbers','Recheck hold reason','Latest basis','Evidence needed','Verbatim elevation','Catalogue field notes','Age comments','Reproductive condition','Disposition','T number','Catalogue remarks','79 basis','79 hold reason','79 evidence needed','61 basis','Georeference remarks','61 hold reason','61 evidence needed','49 basis','49 hold reason','49 evidence needed','39 basis','39 hold reason','39 evidence needed','35 basis','35 hold reason','35 evidence needed','29 basis','29 hold reason','29 evidence needed','27 basis','Earlier Lake County proposal','Earlier Lake County reasoning','Date note','Proposed change levels',
   'Starting group','Starting size','Large group evidence','Prior result in group','Prior comparison in group','Prior reasoning in group',
   '882 review group','882 review size','882 review evidence','Result before 882 review','Comparison before 882 review','Reasoning before 882 review',
   '683 review starting group','683 review starting size','683 review evidence','Prior result before 683 review','Prior comparison before 683 review','Prior reasoning before 683 review',
   'Latest starting group','Latest starting size','Latest evidence','Prior result before latest review','Prior comparison before latest review','Prior reasoning before latest review',
   '481 review group','481 review size','481 review evidence','Result before 481 review','Comparison before 481 review','Reasoning before 481 review',
   '481 review cohort','Order finding','Family finding','Genus finding','Species finding','Subspecies finding','Support row','Support name','Support ID',
   'Prior outcome 481','Prior method 481','Prior sources 481','Prior decisions 481','Prior alternatives 481','Prior flags 481'];
 const chunks=['\ufeff'+header.map(quote).join(',')+'\r\n'];
 btn.disabled=true;btn.textContent='Preparing…';
 try{
   for(let pos=0;pos<selected.length;pos+=3000){
     const lines=selected.slice(pos,pos+3000).map(i=>{
       const r=rows[i],g=G[r[1]],t=T[g.t]||[],a=Object.fromEntries(projects(r)),orig=db.types[r[0]]||[];
       return [r[0],layers(r),S[r[4]],r[2]||'',S[r[5]],S[r[6]],S[r[8]],S[r[9]],S[r[10]],S[r[14]],g.o,g.f,g.n,...g.s,S[r[13]],
         g.status,g.why,g.flags.join(' | '),g.t,t[6],t[3],t[4],t[2],t[8],t[0],g.also.join(' | '),r[0]==='E841'?'Types | Eggs':g.legacy?.[0],r[0]==='E841'?'Review | No change':g.legacy?.[3],reassessed.has(r[0])?'Yes':'',g.legacy?.[1],g.legacy?.[2],orig[1],orig[2],
         unique(g.dec.flatMap(([k])=>[...db.decisions[k].codes,...db.decisions[k].related].map(p=>p[1]))).join(' | '),
         references(g).map(k=>db.pubs[k][2]||db.pubs[k][1]).join(' | '),
         a.ORNIS,a['Museum Atlas'],a['Egg slips'],a.Taxidermy,(db.notes[r[0]]||[]).map(id=>site+'field-notes/?note='+id).join(' | '),
         S[r[11]],S[r[7]],S[r[12]],methods[g.mode],r[17]||'',
         g.research?.[1]||(['Review','Unresolved'].includes(g.status)?g.status:''),g.research?.[2]??(['Review','Unresolved'].includes(g.status)?g.t:''),
         g.research?.[0]||(['Review','Unresolved'].includes(g.status)?'Pending':''),t[12],a['Atlas · Types'],...(g.refinement||(g.skinPass?['Pending',g.research[2],g.skinPass,'']:['','','',''])),
         g.also.filter(n=>T[n][12]).map(n=>n+' '+T[n][12]).join(' | '),
         g.initialHold,g.skinBasis,db.typeNotes[r[0]]?.[0],...(g.skinSource||['','','']),
         g.deepHold,g.round27Basis||g.round29Basis||g.round35Basis||g.round39Basis||g.round49Basis||g.round61Basis||g.deepBasis,g.need,...(g.deepSource||Array(7).fill('')),
         g.deepBasis,g.round61Hold,g.priorNeed,g.round61Basis,g.locationNote,g.round49Hold,g.need61,g.round49Basis,g.round39Hold,g.need49,g.round39Basis,g.round35Hold,g.need39,g.round35Basis,g.round29Hold,g.need35,g.round29Basis,g.round27Hold,g.need29,g.round27Basis,...(g.lakePrior||['','']),db.dateNotes[r[0]],g.levels.join(' | '),...(g.large||Array(6).fill('')),...(g.priority||Array(6).fill('')),...(g.followup||Array(6).fill('')),...(g.queue||Array(6).fill('')),
         ...(g.ranked481||g.named481||Array(6).fill('')),g.ranked481?'Review':g.named481?'Named unresolved':'',
         ...(g.assessment||Array(5).fill('')),...(g.assessmentRow||Array(3).fill('')),
         ...(g.prior481?g.prior481.map((v,i)=>i<2?v:JSON.stringify(v)):Array(6).fill(''))
       ].map(quote).join(',');
     });
     chunks.push(new Blob([lines.join('\r\n')+'\r\n']));
     if(pos%15000===0)await new Promise(ok=>setTimeout(ok,0));
   }
   const a=document.createElement('a');
   const u=URL.createObjectURL(new Blob(chunks,{type:'text/csv;charset=utf-8'}));
   a.href=u;a.download='ORNIS-AviList-v2026-'+selected.length+'.csv';
   document.body.append(a);a.click();a.remove();track('avilist-csv-download');setTimeout(()=>URL.revokeObjectURL(u),30000);
 }finally{btn.textContent='Download CSV';btn.disabled=!filtered.length}
}
async function openCatalogue(){
 const el=$('payload'),binary=atob(el.textContent.trim());
 el.remove();
 const data=new Uint8Array(binary.length);
 for(let i=0;i<data.length;++i)data[i]=binary.charCodeAt(i);
 db=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
 prepare();
}
openCatalogue().catch(e=>{
 $('loading').hidden=false;$('loading').textContent='This copy could not open the catalogue. Use a current browser and check that the complete HTML file was saved.';
 console.error(e);
});
