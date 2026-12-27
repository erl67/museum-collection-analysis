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
const years=[1560,...Array.from({length:183},(_,i)=>1840+i)],last=years.length-1;
const prefs=['prep','status','type','change','link','order','family','avfamily','country','method'];
const sorts={cat:'Catalogue number',old:'ORNIS name',new:'AviList name',family:'ORNIS family',prep:'Preparation',year:'Year collected',status:'Review result'};
const collator=new Intl.Collator('en',{sensitivity:'base',numeric:true});
const per=50;
let db,S,G,T,rows,order,reverse,page,filtered,lo,hi,undated,queryTimer,activeName,byCat,quick,strings,recordLink;
let studySearch,groupSearch,reassessed,sourceFilter,library;
$('guide-open').onclick=()=>{$('guide').showModal();track('avilist-guide-open')};
$('guide').querySelector('.close').onclick=()=>$('guide').close();
$('toSources').onclick=()=>$('guide').close();
$('guide').addEventListener('click',e=>{if(e.target===$('guide')&&e.clientX<$('guide').getBoundingClientRect().left)$('guide').close()});
function references(g){return unique([...g.refs,...g.dec.flatMap(([key])=>db.decisions[key].cited)])}
function layers(r){
 return db.otherLayers[r[0]]?S[r[3]]+' · '+db.labels[db.otherLayers[r[0]]]:S[r[3]];
}
function projects(r){
 const cat=encodeURIComponent(r[0]), flags=r[15];
 const list=[['ORNIS',site+'ornis/?'+cat],['Museum Atlas',site+'atlas/?layer='+quick[S[r[3]]]+'&record='+cat]];
 if(db.otherLayers[r[0]])list.push(['Atlas · '+db.labels[db.otherLayers[r[0]]],site+'atlas/?layer='+db.otherLayers[r[0]]+'&record='+cat]);
 if(flags&1)list.push(['Egg slips',site+'egg-reader/?e='+cat]);
 if(flags&2)list.push(['Taxidermy',site+'taxidermy/?record='+cat]);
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
function recordButton(cat,caption){
 return '<button class="inline" data-go="'+esc(cat)+'">'+esc(caption||cat)+'</button>';
}
function comparisons(g){
 const x=T[g.t];
 if(!x)return '';
 const parts=g.t.split(' ');
 const before=[g.o,g.f,...g.s], after=[x[3],x[4],...parts];
 const changes=['Order','Family','Genus','Species epithet','Subspecies'].map((k,i)=>
   (before[i]||'')===(after[i]||'')?'':'<tr><th scope="row">'+k+'</th><td>'+esc(before[i]||'—')+'</td><td>'+esc(after[i]||'—')+'</td></tr>').join('');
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
function renderDetail(i){
 const r=rows[i],cat=r[0],g=G[r[1]],x=T[g.t],t=S[r[14]],description=db.types[cat],
   [related,typeNote]=db.typeNotes[cat]||[],[remark,other]=db.individual[cat]||[];
 const field=(db.notes[cat]||[]).map(id=>'<li>'+link(site+'field-notes/?note='+id,db.cards[id].join(' · '))+'</li>').join('');
 const earlier=g.legacy;
 let h='<div class="pair"><div class="entry"><h3>ORNIS · '+esc(cat)+'</h3>'+
    '<div class="links">'+projects(r).map(([label,u])=>link(u,label+' ↗')).join('')+'</div>'+
    dl([['Scientific name',g.n],['Order',g.o],['Family',g.f],['Genus',g.s[0]],['Species epithet',g.s[1]],['Subspecies',g.s[2]],
      ['Preparation',S[r[4]]||'Unrecorded'],['Atlas layers',layers(r)],['Sex / age',S[r[12]]],['Collected',S[r[11]]||'Undated'],
      ['Collector',S[r[9]]],['Field number',S[r[10]]],['Locality',S[r[8]]],['County',S[r[7]]],['State / province',S[r[6]]],['Country',S[r[5]]],
      ['Previous identifications',S[r[13]]]]);
 if(g.skinSource){
   const [continent,accession,otherNumbers]=g.skinSource;
   h+=dl([['Continent',continent],['Accession',accession],['Other numbers',otherNumbers]]);
 }
 if(g.deepSource)h+=dl([['Verbatim elevation',g.deepSource[0]],['Catalogue field notes',g.deepSource[1]],['Age comments',g.deepSource[2]],['Reproductive condition',g.deepSource[3]],['Disposition',g.deepSource[4]],['T number',g.deepSource[5]]]);
 if(t){
    h+='<section class="description"><h3>'+esc(description?'Original name and publication':'ORNIS type entry')+'</h3><p>'+esc(t)+'</p>';
    if(description){
       const [name,u,kind,src,peer]=description;
       h+=link(u,kind+' ↗');
       if(peer)h+='<p class="hint">This link opens the same paper at the entry for '+recordButton(peer)+'. Use the printed page above for '+esc(name)+'.</p>';
       if(src)h+='<p class="hint">AviList '+(src===name?'also uses '+scientific(name):'records '+scientific(name)+' as the original name of '+scientific(src))+' ('+esc(T[src][5])+', row '+fmt(T[src][0])+').</p>';
    }
    h+='</section>';
 }
 if(related)h+='<p>Associated record · '+recordButton(related)+'</p>';
 if(remark||other)h+=fold('Catalogue remarks',dl([['Remarks',remark],['Related items',other]]));
 if(field)h+='<h3>Field notes with matching numbers</h3><ul>'+field+'</ul><p class="hint">Check the expedition and date before treating a match as certain.</p>';
 h+='<button class="light" data-group="'+i+'">All records under this ORNIS name</button></div><div class="report">';
 h+='<div class="box"><h3>'+esc(methods[g.mode])+' '+badge(g.status)+'</h3><p>'+esc(g.why)+'</p>'+comparisons(g);
 if(g.research){
   const [result,prior,old]=g.research;
   h+='<p class="note">'+esc(result==='Hold'?'Further evidence needed':result)+' · '+esc(prior)+' → '+esc(g.status)+'</p>';
   if(old!==g.t)h+='<p class="hint">First comparison · '+(old?scientific(old):'No single candidate')+'</p>';
   if(g.initialHold){
     const basis={'Name mapping':'Recorded name only · specimen identification unverified',Population:'Population and locality',Series:'Collection series or expedition',Hold:'Still awaiting evidence'};
     h+='<p class="hint">'+(g.deepHold?'Review of 79 skins':'Review of 141 skins')+' · '+esc(basis[g.deepBasis||g.skinBasis])+'</p>';
     if(g.need)h+=dl([['Evidence needed',g.need]]);
     if(g.deepHold)h+=fold('Review of 141 skins · Hold','<p>'+esc(g.deepHold)+'</p>');
     h+=fold('Earlier skin review · Hold','<p>'+esc(g.initialHold)+'</p>');
   }
   if(g.skinPass)h+=fold('Previous comparison · Pending','<p>'+esc(g.skinPass)+'</p>');
   if(g.refinement){
     const [priorResult,priorName,rationale,basis]=g.refinement;
     if(basis!=='Open')h+='<p class="hint">Subspecies evidence · '+esc(basis)+'</p>';
     h+=fold('Previous comparison · '+esc(priorResult),'<p>'+scientific(priorName)+'</p><p>'+esc(rationale)+'</p>');
   }
   if(g.monotypic)h+='<p>AviList recognizes this species without subspecies. Preserve the proposed name for historical research.</p>';
   else if(result==='Species only')h+='<p>Keep the original subspecies wording pending a separate check.</p>';
 }
 if(earlier){
    if(reassessed.has(cat))h+='<p class="note">Reassessed outcome · '+esc(cat==='E841'?'No change in Eggs':earlier[3])+' → '+esc(g.status)+'</p>';
    h+='<p class="hint"><a href="#set='+earlier[0].toLowerCase()+'">Earlier '+earlier[0].toLowerCase()+' review</a> · '+esc(earlier[3])+
       (r[17]?' · Affected records, row '+fmt(r[17]):' · All names')+'</p>';
    if(cat==='E841')h+='<p class="hint"><a href="#set=eggs">Earlier egg review</a> · No change · All names</p>';
    if(earlier[1]!==g.n)h+='<p class="note">Earlier scientific name · '+scientific(earlier[1])+'</p>';
    if(earlier[2]!==g.t && earlier[2]!=='Not determined')h+='<p>Earlier proposal · '+scientific(earlier[2])+'</p>';
 }
 if(typeNote && typeNote!==g.why && !typeNote.startsWith('The earlier review proposed'))h+=fold('Earlier type note','<p>'+esc(typeNote)+'</p>');
 h+='</div>';
 if(x)h+='<p class="label">AviList v2026'+(g.status==='Review'?' · provisional comparison':'')+'</p>'+taxonInfo(g.t);
 else if(g.status!=='No specimen')h+='<p>No single AviList taxon assigned.</p>';
 for(const name of g.also)h+=fold('Compare '+name,taxonInfo(name));
 h+=decisionInfo(g);
 h+='</div></div><div class="rowfoot"><button class="plain" data-copy="'+cat+'">Copy record link</button>'+
  link('https://www.avilist.org/checklist/v2026/','AviList v2026')+link('https://explore.avilist.org/','AviList Explorer ↗')+'</div>';
 return h;
}
function summary(i){
 const r=rows[i],g=G[r[1]],x=T[g.t],type=S[r[16]],s=g.status;
 const right=x?esc(g.t):'<span class="quiet">'+(g.flags.includes('Hybrid or intergrade')?'Mixed identification':s==='Review'?(g.also.length?'Compare candidates':'No assignment'):s==='No specimen'?'—':'No assignment')+'</span>';
 const detail=x?(g.f!==x[4]?'<small class="changed">'+esc(x[4])+' · family change</small>':'<small>'+esc(x[6])+'</small>'):'';
 return '<details class="record '+tone[s]+'" data-row="'+i+'"><summary>'+
  '<span class="cat">'+esc(r[0])+(type?'<em>'+esc(type)+'</em>':'')+'</span>'+
  '<span class="taxon">'+esc(g.n)+'<small>'+esc(g.f)+'</small></span>'+
  '<span class="taxon new">'+right+detail+'</span>'+
  '<span class="meta">'+esc(layers(r))+'</span><span class="year">'+(r[2]||'Undated')+'</span><span class="badges">'+badge(s)+'</span>'+
  '</summary></details>';
}
function showDetail(el){
 if(!el.querySelector('.pair'))el.insertAdjacentHTML('beforeend',renderDetail(+el.dataset.row));
}
$('records').addEventListener('toggle',e=>{
 if(!e.target.matches('.record'))return;
 if(e.target.open)showDetail(e.target);
 $('expand').textContent=$('records').querySelector('.record:not([open])')?'Expand page':'Collapse page';
},true);
$('records').onclick=async e=>{
 const b=e.target.closest('button');
 if(!b)return;
 if(b.dataset.group){
    const n=G[rows[+b.dataset.group][1]].n;
    reset(false);activeName=n;apply();window.scrollTo(0,0);
 }else if(b.dataset.go){
    location.hash='record='+encodeURIComponent(b.dataset.go);
 }else if(b.dataset.copy){
    const u=location.href.split('#')[0]+'#record='+b.dataset.copy;
    try{await navigator.clipboard.writeText(u);b.textContent='Link copied';setTimeout(()=>b.textContent='Copy record link',1800)}
    catch{window.prompt('Record link',u)}
 }
};
const bars=[];
function setupTime(){
 const ys=years.map((y,i)=>opt(i,y)).join('');
 $('from').innerHTML=$('to').innerHTML=ys;
 for(const id of ['upper','lower'])$(id).max=last;
 for(const id of ['from','to','lower','upper']){
   $(id).oninput=e=>{
     const at=+e.target.value;
     setRange(...(['lower','from'].includes(id)?[at,Math.max(hi,at)]:[Math.min(lo,at),at]));
   };
   $(id).onchange=$(id).oninput;
 }
 $('unknown').onclick=()=>setRange(0,last,true);
 $('allTime').onclick=()=>setRange(0,last);
 // The gap from 1560 to 1840 has no records. Give it a separate first position.
 const left=i=>'calc(11px + (100% - 22px) * '+i/last+')';
 for(const year of [1560,1870,1900,1930,1960,1990,2022]){
   const t=document.createElement('span');
   t.textContent=year===1560?'1560  //':year;
   t.style.left=left(years.indexOf(year));$('ticks').append(t);
 }
 for(let i=0;i<=last;i+=i===0?1:5){
   const j=i===0?0:Math.min(last,i+4);
   const el=document.createElement('button');
   el.innerHTML='<i></i>';
   el.style.left=left((i+j)/2);
   el.style.setProperty('--bar','calc((100% - 22px) * '+(j-i+1)/last+' + 1px)');
   el.style.setProperty('--pad','1px');
   el.onclick=()=>setRange(i,j);
   el.onfocus=el.onmouseenter=()=>{
     const e=$('barTip');e.textContent=el.getAttribute('aria-label');e.hidden=false;
     e.style.left=Math.max(0,Math.min(el.offsetLeft-e.offsetWidth/2,el.parentElement.offsetWidth-e.offsetWidth))+'px';
   };
   el.onblur=el.onmouseleave=()=>$('barTip').hidden=true;
   bars.push({i,j,el});$('histogram').append(el);
 }
 $('rail').onclick=e=>{
   if(e.target.tagName==='INPUT')return;
   const rect=$('rail').getBoundingClientRect();
   const at=Math.max(0,Math.min(last,Math.round((e.clientX-rect.left-11)/(rect.width-22)*last)));
   if(Math.abs(at-lo)<=Math.abs(at-hi))setRange(at,hi);else setRange(lo,at);
 };
}
function setRange(l,h,u=false){
 if(lo===l&&hi===h&&undated===u)return;
 lo=l;hi=h;undated=u;updateTime();
}
function updateTime(){
 $('lower').value=$('from').value=lo;
 $('upper').value=$('to').value=hi;
 $('lower').setAttribute('aria-valuetext',years[lo]);
 $('upper').setAttribute('aria-valuetext',years[hi]);
 $('lower').style.zIndex=lo===last?'2':'1';
 $('activeRange').style.left=(100*lo/last)+'%';
 $('activeRange').style.width=(100*(hi-lo)/last)+'%';
 $('activeRange').hidden=undated;
 press($('allTime'),lo===0&&hi===last&&!undated);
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
   for(const flag of new Set(g.flags))add('change',flag);
   if(g.dec.length)link('decision');
   if(references(g).length)link('paper');
   if(!g.t)link('noname');
   if(g.legacy)link('sheets');
   const initial=g.research?.[1]||g.status;
   if(initial==='Review'||initial==='Unresolved'){
     link('queue');link(initial==='Review'?'wasReview':'wasOpen');link(g.research?.[0]||'pending');
     if(!g.research&&g.status==='Review'&&!g.flags.includes('Hybrid or intergrade'))link('pendingreview');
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
       }else link(g.need==='Provenance'?'deeporigin':g.need==='Population limits'?'deeplimits':'deepcheck');
     }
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
 for(const id of prefs)$(id).title=$(id).selectedOptions[0]?.textContent||'';
 for(const b of document.querySelectorAll('[data-tab]')){
   const v=b.dataset.tab;
   if(!v)continue;
   const n=counts[menus[v==='Holotype'?'type':'status'].get(v)];
   b.querySelector('b').textContent=fmt(n);b.disabled=!n&&b.getAttribute('aria-pressed')!=='true';
 }
}
function prepare(){
 ({strings:S,groups:G,taxa:T,rows}=db);
 quick=Object.fromEntries(Object.entries(db.labels).map(([k,v])=>[v,k]));
 reassessed=new Set(db.reassessed);
 byCat=new Map();
 rows.forEach((r,i)=>byCat.set(r[0],i));
 const a=db.stats;
 $('tabs').innerHTML=[['','All records',rows.length],['Update','Updates',a.status.Update],['Review','Review',a.status.Review],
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
 menu('prep','All preparations',Object.keys(a.preparations));
 menu('status','All outcomes',Object.keys(a.status));
 menu('type','All records',[['ornis','ORNIS Types'],['worksheet','Original Types worksheet'],['any','Any type entry'],['none','No type entry'],...Object.keys(a.typeEntries).sort()]);
 menu('change','All fields',Object.keys(a.flags));
 const pass=a.secondPass,sub=a.subspecies,skins=a.skinFollowup,recheck=a.skinRevisit,deep=a.skinDeep;
 $('researchSummary').textContent='The first comparison left 7,676 records in Review and 561 Unresolved. Follow-up research resolved '+fmt(pass.Resolved)+' records. Of the original 698 skins placed to species only, '+fmt(sub.skinResolved)+' now have a proposed subspecies and '+fmt(sub.skinSpeciesonly)+' remain at species rank. Of these, '+fmt(sub.monotypic)+' belong to a species for which AviList recognizes no subspecies. Of 465 additional skins, 324 were placed in the first pass and '+fmt(141-recheck.Hold)+' in the review of 141. The latest review of 79 added '+fmt((deep.Series||0)+deep.Population)+' placements based on population or series evidence and '+fmt(deep['Name mapping'])+' based on the recorded name alone. Name mappings carry forward identifications without independently verifying specimens. '+fmt(skins.Hold)+' skins still need evidence. ORNIS remains unchanged.';
 menu('link','All sources',[
   ['queue','Original queue'],['Resolved','Resolved in follow-up'],['Species only','Species only'],
   ['Hold','Held for evidence'],['pending','Awaiting follow-up'],
   ['skins465','Skin follow-up'],['skinsplaced','Skin placements'],['skins141','Review of 141 skins'],['skinnew','Placements from 141'],
   ['skinrecords','141 · series or locality'],['skinnames','141 · recorded name only'],
   ['skins79','Review of 79 skins'],['skinlatest','Placements from 79'],
   ['deeprecords','79 · series or locality'],['deepnames','79 · recorded name only'],['skinsheld','Skins held for evidence'],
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
 $('sheets').innerHTML='Original worksheet records · '+Object.entries(db.sheets).map(([k,ids])=>'<a href="#set='+k.toLowerCase()+'">'+k+' ('+fmt(ids.size)+')</a>').join(' · ')+
  ' · '+link('https://github.com/erl67/museum-collection-analysis/tree/main/AviList%20Taxonomy%20Review','Methods');
 $('scope').textContent=fmt(a.records)+' records · '+fmt(a.names)+' ORNIS name strings · '+fmt(a.decisions)+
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
   document.querySelectorAll('details.record').forEach(e=>{if(open)showDetail(e);e.open=open});
   $('expand').textContent=open?'Collapse page':'Expand page';
 };
 $('export').onclick=download;
 setupIndex();
 $('browser').hidden=false;$('loading').hidden=true;
 window.addEventListener('hashchange',restore);
 restore();
}
function forgetLink(){
 if(/^#(record|set|prep|research)=/.test(location.hash))history.replaceState(null,'',location.href.split('#')[0]);
 recordLink='';
}
function restore(){
 if(location.hash==='#sources'){
   if(!filtered)reset();
   requestAnimationFrame(()=>$('sources').scrollIntoView({block:'start'}));
   return;
 }
 const params=new URLSearchParams(location.hash.slice(1)),cat=params.get('record');
 reset(false);
 const sheet=Object.keys(db.sheets).find(k=>k.toLowerCase()===params.get('set'));
 if(params.get('set')==='ornis-types')$('type').value='ornis';
 else if(sheet==='Types')$('type').value='worksheet';
 else if(sheet)$('link').value='sheet'+sheet;
 else if(db.labels[params.get('prep')])$('prep').value=db.labels[params.get('prep')];
 else if(['subskins','subresolved','subopen','submono','submore','pendingreview','skins465','skinsplaced','skins141','skinnew','skinrecords','skinnames','skinsheld','skins79','skinlatest','deeprecords','deepnames','deeporigin','deeplimits','deepcheck'].includes(params.get('research')))$('link').value=params.get('research');
 else if(params.get('research')==='resolved')$('link').value='Resolved';
 if(cat){$('search').value=cat;recordLink=cat}
 apply(true);
 if(cat)requestAnimationFrame(()=>$('results').scrollIntoView({block:'start'}));
 else if(params.has('set')||params.has('prep')||params.has('research'))requestAnimationFrame(()=>document.querySelector('.filters').scrollIntoView({block:'start'}));
}
function reset(run=true){
 clearTimeout(queryTimer);
 for(const key of prefs)$(key).value='';
 $('search').value='';activeName='';sourceFilter=null;reverse=false;order='cat';
 $('extra').hidden=true;$('more').setAttribute('aria-expanded','false');
 lo=0;hi=last;undated=false;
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
 const hiddenN=prefs.slice(5).filter(id=>$(id).value).length;
 $('more').querySelector('span').textContent='More filters'+(hiddenN?' ('+hiddenN+')':'');
 const raw=$('search').value.trim();
 const cat=raw.toUpperCase().replace(/^CM\s+/,'').replace(/\s+/g,'');
 const single=/^[A-Z]+\d+$/.test(cat)&&byCat.has(cat);
 const terms=single||!raw?[]:norm(raw).split(/\s+/);
 if(terms.length&&!strings)makeSearch();
 document.querySelectorAll('[data-tab]').forEach(b=>{
   const v=b.dataset.tab;
   press(b,v==='Holotype'?type===v:v?status===v:!required&&!raw&&!sourceFilter&&!activeName&&lo===0&&hi===last&&!undated);
 });
 $('typeNote').hidden=!(type==='worksheet'||type==='ornis'||type==='Holotype'||prep==='Types');
 $('context').hidden=!activeName&&!sourceFilter;
 $('context').innerHTML=activeName?'ORNIS name · '+scientific(activeName)+' <button class="plain">Remove name filter ×</button>':'';
 if(sourceFilter)$('context').innerHTML='Source · '+esc(sourceFilter.label)+' <button class="plain">Remove source filter ×</button>';
 if(activeName||sourceFilter)$('context').querySelector('button').onclick=()=>{activeName='';sourceFilter=null;apply()};
 const can=G.map((g,j)=>{
   if((sourceFilter&&!sourceFilter.groups.has(j))||(activeName&&activeName!==g.n))return null;
   return terms.length?terms.filter(q=>!groupSearch[j].includes(q)):true;
 });
 const bins=new Uint32Array(bars.length);
 selection=[];nearbyCount=0;
 const start=single?byCat.get(cat):0,end=single?start+1:rows.length;
 for(let i=start;i<end;i++){
   const r=rows[i],match=can[r[1]];
   if(!match)continue;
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
   if(r[2])bins[r[2]===1560?0:1+Math.floor((r[2]-1840)/5)]++;
 }
 plot(bins);sortRows();updateTime();
}
function sortRows(){
 const keys={old:g=>g.n,new:g=>g.t||'~',family:g=>g.f+' '+g.n,status:g=>g.status};
 const key=keys[order];
 if(key){
   const sorted=unique(G.map(key)).sort(collator.compare);
   const rank=new Map(sorted.map((v,i)=>[v,i]));
   const scores=G.map(g=>rank.get(key(g))??sorted.length);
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
function listByTime(){
 const all=lo===0&&hi===last&&!undated;
 filtered=all?selection:selection.filter(i=>{
   const y=rows[i][2];return undated?!y:y>=years[lo]&&y<=years[hi];
 });
 refreshMenus(all);
 const names=new Set();
 for(const i of filtered)names.add(G[rows[i][1]].n);
 $('count').innerHTML='<b>'+fmt(filtered.length)+'</b> record'+(filtered.length===1?'':'s')+' · <span>'+fmt(names.size)+' ORNIS name'+(names.size===1?'':'s')+'</span>';
 $('empty').hidden=!!filtered.length;
 $('expand').disabled=$('export').disabled=!filtered.length;
 page=0;renderPage();
}
function renderPage(scroll=false){
 const start=page*per,stop=Math.min(start+per,filtered.length),total=Math.ceil(filtered.length/per);
 $('records').innerHTML=filtered.slice(start,stop).map(summary).join('');
 $('expand').textContent='Expand page';
 if(filtered.length===1){
   const el=$('records').firstElementChild;showDetail(el);el.open=true;$('expand').textContent='Collapse page';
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
   'ORNIS','Atlas','Egg slip','Taxidermy','Field notes','Date collected','County','Sex / age','Comparison method','Earlier affected row','Original queue outcome','Original queue candidate','Research result','AviList original name link','Additional Atlas link','Previous research result','Previous comparison','Previous reasoning','Subspecies evidence','Alternative description links','Initial hold reason','Recheck basis','Associated catalogue number','Recheck continent','Recheck accession','Recheck other numbers','Recheck hold reason','Latest basis','Evidence needed','Verbatim elevation','Catalogue field notes','Age comments','Reproductive condition','Disposition','T number','Catalogue remarks'];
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
         g.deepHold,g.deepBasis,g.need,...(g.deepSource||Array(7).fill(''))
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
