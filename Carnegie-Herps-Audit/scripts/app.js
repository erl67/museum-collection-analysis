const h=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;"),n=v=>v.toLocaleString('en-US');
const anchor=(u,t,c='')=>'<a class="'+c+'" href="'+h(u)+'" rel="noopener noreferrer" target="_blank">'+h(t)+'</a>',act=(key,text)=>'<button class="action" data-do="'+h(key)+'">'+h(text)+'</button>',sep='<span class="sep">·</span>',label=(k,v)=>'<div><span class="label">'+h(k)+'</span>'+h(v||'Not reported')+'</div>';
const pill=x=>'<span class="pill '+(x==='Partial'||x==='Strong candidate'?'amber':x==='Unresolved'?'grey':x==='Dataset-only'?'soft':'')+'">'+h(x)+'</span>';
function modal(k,v){$('dkey').textContent=k;$('details').innerHTML=v;if(!$('info').open)$('info').showModal();$('info').scrollTop=0;$('close').focus()}
const routes=['Reviewed works','Specimen evidence','GBIF research leads','Occurrence index'];
const options=(obj,map,first)=>{obj.innerHTML='<option value="">'+h(first)+'</option>'+map.map(([v,t])=>'<option value="'+h(v)+'">'+h(t)+'</option>').join('');obj.value='';obj.hidden=map.length===0};
const pairs=arr=>arr.map(x=>[x,x]);
const countWord=(v,a,b=a+'s')=>n(v)+' '+(v===1?a:b);
let creditScope='exact';
const definitions=[
 ['Complete','#186656','The work names Carnegie or clearly credits its collection for the documented use.'],
 ['Partial','#975322','The source gives some credit, but the institution or its contribution is unclear.'],
 ['Dataset-only','#66528a','Credit can be traced through a dataset or archive. Direct credit in the paper remains unverified.'],
 ['Unresolved','#546675','Available sources do not establish how Carnegie was credited.']
];
const $=s=>document.getElementById(s),D=JSON.parse($('data').textContent),A=D.papers,Q=D.queue,X=D.ix;
const first=2005,last=2026,limit=20,by=(l,k)=>Object.fromEntries(l.map(x=>[x[k],x])),P=by(A,'id'),G=by(Q,'id'),O=by(X,0);
prepareCollectionEvidence(A);
const E=A.flatMap(p=>p.evidence.map(e=>({...e,work:p.id}))),V=by(E,'id'),refs={};
for(let e of E)(refs[e.record]??=[]).push(e);

const clean=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const unique=a=>[...new Set(a.filter(Boolean))],cond=t=>t?' · '+h(t):'',tag=k=>P[k]?P[k].authors.split(/,| and /)[0].split(' ').at(-1)+' ('+P[k].year+')':G[k].year;
const full=x=>x[3]||x[4]||'Identification unrecorded',num=g=>O[g]?O[g][1]:D.outside[g][1];
const gb=g=>'https://www.gbif.org/occurrence/'+g,atlas=g=>'https://cmbirds.org/atlas/?layer=herps-'+O[g][6]+'&record='+encodeURIComponent(O[g][1])+'&gbif='+g;
const catalogue=g=>specimenNav.link(g, O[g] ? atlas(g) : '');
const recordSources=g=>O[g]?'<p class="outlinks">'+anchor(gb(g),'GBIF '+g)+'</p>':'<p>'+h(D.outside[g][0])+' · Outside this Herps snapshot</p>';
const ixText=x=>clean([...x,D.aliases[x[0]],D.notes[x[0]],D.detail[x[0]],'CM '+x[1]].join(' '));
const cache=new Map(),sText=x=>{if(!cache.has(x))cache.set(x,Array.isArray(x)?ixText(x):clean(creditView.searchable(x)+' '+(x.work?P[x.work].title+' '+P[x.work].authors+' '+(O[x.record]?ixText(O[x.record]):''):x.evidence?x.evidence.map(z=>O[z.record]?ixText(O[z.record]):z.cat).join(' '):'')));return cache.get(x)};
const filters=['byStudy','staff','classify','extra','who','role','use','section'];
let mode=0,page=0,lo=first,hi=last,showAll=true,slice,filtered;
const rangeLabel=()=>lo===hi?String(lo):lo+'–'+hi,within=p=>p.year>=lo&&p.year<=hi;
const relevant=g=>unique((refs[g]||[]).map(e=>e.work)).filter(k=>within(P[k]));
const sections=cachedValues(p=>[...p.section.split('|').map(v=>v.trim()),...p.evidence.map(e=>e.section)]);
const uses=e=>e.use.split('|').map(t=>t.trim());
const isSpecimenArticle=p=>p.exact;
function credits(){
 const a=mode===0&&$('classify').value!=='Contributor only'?$('classify').value:'',exact=creditScope==='exact',works=slice[0],pool=works.filter(p=>(!exact||isSpecimenArticle(p))&&p.credit!=='Contributor only'&&!p.contributor_only),total=pool.length;
  $('creditAll').setAttribute('aria-pressed',String(!exact));
 $('creditExact').setAttribute('aria-pressed',String(exact));
 describeAttribution(works,total,exact,a);
 let bars='',key='';
 for(const [name,color,desc] of definitions){
  let num=pool.filter(item=>item.attrib===name).length;
  if(exact&&name==='Unresolved'&&!num)continue;
  let pct=total?((num*100/total).toFixed(1).replace(/\.0$/,''))+'%':'—';
  let label=name+' · '+num+' of '+total+' · '+pct;
  let attrs='data-do="credit:'+name+'" style="--grade:'+color+';--wt:'+num+'" aria-pressed="'+(a===name)+'" aria-controls="table" aria-label="'+h('Filter by '+label+'. '+desc)+'" title="'+h(label+' — '+desc)+'"';
  if(num)bars+='<button '+attrs+'>'+num+'</button>';
  key+='<button '+attrs+(!num&&a!==name?' disabled':'')+'><i></i><b>'+name+'</b><span class="count">'+num+' · '+pct+'</span><small>'+desc+'</small></button>';
 }
 const focus=document.activeElement,old=focus?.dataset?.do,which=focus?.parentElement?.id;
 if($('gradeBar').innerHTML!==bars)$('gradeBar').innerHTML=bars;
 if($('gradeKey').innerHTML!==key)$('gradeKey').innerHTML=key;
 if(old&&old.startsWith('credit:')&&['gradeBar','gradeKey'].includes(which)&&!focus.isConnected)$(which).querySelector('[data-do="'+old+'"]')?.focus({preventScroll:true});
 $('creditClear').hidden=!a;

 $('examples').hidden=!showAll||!!a;
}
function syncTabs(){
 $('tabs').innerHTML=routes.map((x,i)=>'<button data-do="t:'+i+'" aria-current="'+(i===mode)+'">'+x+' &nbsp; '+n(slice[i].length)+'</button>').join('');
 $('intro').textContent=[
 'Choose a study for its sources, contributors and specimen evidence. Table filters leave the year totals unchanged.',
 'Each row pairs one work with one catalogue record. Compare the printed identifier with the catalogue, including possible conflicts.',
 'These studies cite downloads containing identified Carnegie records. The surviving files do not establish which records remained after filtering.',
 showAll?'All 170,040 CM Herps records, including lots and records without map positions. Search by catalogue number, occurrence ID, GBIF key or taxon.':'Only catalogue records with reviewed evidence in the selected publication years appear here. Choose All years for the full collection.'][mode];
}
function periods(a,b,trigger=''){
 lo=Math.max(first,Math.min(last,Math.round(+a)||first));hi=Math.max(first,Math.min(last,Math.round(+b)||last));
 if(lo>hi){if(trigger==='upper'||trigger==='ye')lo=hi;else hi=lo}
 showAll=lo===first&&hi===last;
 $('ys').value=$('lower').value=lo;$('ye').value=$('upper').value=hi;
 $('lower').style.zIndex=lo===hi&&hi===last?'3':'1';$('upper').style.zIndex='2';
 $('activeRange').style.left=(lo-first)*100/21+'%';$('activeRange').style.right=(last-hi)*100/21+'%';
 slice=collectionPeriod();
 const c=slice[1].filter(ok),rec=unique(c.map(e=>e.record)),repeat=rec.filter(g=>refs[g].filter(e=>ok(e)&&within(P[e.work])).length>1);
 [$('mb'),$('me'),$('ma'),$('mq')].forEach((el,i)=>el.textContent=n([rec.length,c.length,slice[0].length,slice[2].length][i]));
 showReviewYears(slice[0]);
 const plain=c.filter(e=>e.work!=='R149'),split=$('useBreakdown');
 split.hidden=plain.length===c.length;
 split.innerHTML=split.hidden?'':'<strong>'+act('p:R149','Bionomia')+'</strong> contributes '+n(c.length-plain.length)+' links through collector and determiner attributions. Other works account for '+act('plain',countWord(plain.length,'confirmed link'))+' to '+countWord(unique(plain.map(e=>e.record)).length,'distinct record')+'.';
 document.querySelectorAll('.quick button').forEach(el=>el.classList.toggle('active',el.dataset.do==='yr:'+lo+'-'+hi));
 $('pairsGuide').hidden=!repeat.length;$('pairsLabel').textContent=countWord(repeat.length,'record')+' used in more than one work';
 renderRepeatUses(repeat);
 try{let u=new URL(location.href);for(const [k,v] of [['from',lo],['to',hi]])if(showAll)u.searchParams.delete(k);else u.searchParams.set(k,v);history.replaceState(null,'',u.href)}catch{}
 syncTabs();refreshYearFilters();render()
}
// Keep the register's surname order and its exclusions for uncertain names.
const contributorMenus={staff:pairs(D.staff),people:pairs(D.names),name:r=>r.name};
const evidenceNotes={
 'Discrepancy':e=>e.discrepancy,'Analysis':e=>e.analysis,
 'Exclude Bionomia':e=>e.work!=='R149','Confirmed uses outside Bionomia':e=>ok(e)&&e.work!=='R149',
 ...(Object.keys(D.outside).length?{'Outside snapshot':e=>!O[e.record],'In snapshot':e=>O[e.record]}:{})
};
const leadGroups=q=>[q.group];
function repeatedUse(x){
 const linked=refs[x[0]];
 if(!linked||linked.length<2)return false;
 let count=0;
 for(const e of linked)if(ok(e)&&within(P[e.work])&&++count===2)return true;
 return false;
}
const recordFilters={
 'Holotype':x=>x[5]==='Holotype','Paratype':x=>x[5]==='Paratype','Syntype':x=>x[5]==='Syntype',
 'Reviewed evidence':hasReviewedEvidence,'Repeat uses':repeatedUse,
 'Unmapped':x=>!x[9],'No links':x=>!hasReviewedEvidence(x)
};
function refreshYearFilters(){
 creditView.menus({...contributorMenus,sectionLabel:'All animal groups',
  notes:evidenceNotes,associations:leadGroups,records:recordFilters});
}
function change(m,k=''){
 const switched=mode!==m;
 mode=m;page=0;$('term').value='';$('order').value='';$('info').close();
 if(switched){syncTabs();refreshYearFilters()}
 menuRows({byStudy:k});
 render()
}

function render(reset=true){
 const rows=menuRows();
 credits();if(reset)page=0;
 const raw=$('term').value.trim(),q=clean(raw);
 const id=raw.match(/^(?:CM(?:NH)?(?:[\s:-]*Herps)?[\s:-]*)?([PRS]?\d{1,9}[A-Za-z]?)$/i)?.[1]?.toUpperCase();
 const hit=g=>num(g)===id||g===raw;
 filtered=rows.filter(x=>{
   if(q){
     if(id&&mode!==2){
       if(!(mode===3?hit(x[0]):mode===1?hit(x.record):x.id===id||x.evidence.some(e=>hit(e.record))||x.later?.some(e=>e.cat===id||e.gbif===raw))&&!(mode===0&&String(x.year)===q))return false
     }else if(!sText(x).includes(q))return false;
   }
  return true;
 });
 sortPublications(filtered,x=>mode===1?P[x.work]:x);
 if($('order').value==='cat')filtered.sort((a,b)=>String(mode===1?a.cat:a[1]).localeCompare(mode===1?b.cat:b[1],'en',{numeric:true}));
 let z=filtered.length,off=page*limit,sub=filtered.slice(off,off+limit),msg=z?n(off+1)+'–'+n(off+sub.length)+' of '+n(z):'0 results';
 if(mode===1)msg+=' · '+n(unique(filtered.filter(ok).map(e=>e.record)).length)+' distinct confirmed records';
 if(mode===0)msg=reviewedPageSummary(msg,z,slice[0].length);
 $('summary').textContent=msg;$('download').disabled=!z;
 let pg=z>limit?'<button data-do="prev" '+(!page?'disabled':'')+'>← Previous</button> <button data-do="next" '+(off+limit>=z?'disabled':'')+'>Next →</button>':'';
 $('topNav').innerHTML=$('bottomNav').innerHTML=pg;$('bottomText').textContent=pg?msg:'';
 let heads=[['Study / publication','Use and evidence','Institutional credit','Specimen links'],['Voucher / taxon','Evidence and source','Comparison','Status'],['Citation','Why this study is shown','Evidence'],['Catalogue / taxon','Source identifiers','GBIF interpretation','Related works']][mode],widths=[[32,33,17,18],[23,26,34,17],[43,37,20],[25,26,25,24]][mode];
 $('table').innerHTML=z?'<table><colgroup>'+widths.map(p=>'<col style="width:'+p+'%">').join('')+'</colgroup><thead><tr>'+heads.map(t=>'<th scope="col">'+t+'</th>').join('')+'</tr></thead><tbody>'+sub.map(x=>'<tr>'+cells(x).map((v,i)=>'<td data-label="'+h(heads[i])+'">'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>':'<div class="empty">No matches in this view for '+rangeLabel()+'. '+act('reset','Reset filters')+'</div>'
}
const paperLink=(p,inside=false)=>'<span class="ref">'+h(p.id)+' · '+p.year+cond(p.section)+cond(p.type)+'</span><span class="title">'+(inside?anchor(p.url,p.title):'<a href="'+(P[p.id]?'?study='+h(p.id):'#info')+'" data-do="'+(P[p.id]?'p:':'q:')+h(p.id)+'">'+h(p.title)+'</a>')+'</span><small>'+h(p.authors)+'</small>';
const detailBtn=k=>act('p:'+k,'Study details →'),notice=e=>e.discrepancy?'<small class="warn">'+h(e.discrepancy)+'</small>':'';
function cells(x){
 if(mode===0)return [paperLink(x),h(x.summary)+'<small>'+h(x.credit_at)+'</small>',pill(x.credit)+'<br>'+h(x.scope)+'<p>'+detailBtn(x.id)+'</p>',(x.later?act('p:'+x.id,countWord(x.later.length,'use')+' outside snapshot')+'<br>':'')+(x.evidence.length?act('v:'+x.id,countWord(x.howMany,'confirmed use')+(x.howMany<x.evidence.length?' · '+(x.evidence.length-x.howMany)+' other':'')) :x.later?'':'No IDs verified')+'<div class="chips">'+x.evidence.slice(0,3).map(e=>catalogue(e.record)).join('')+'</div>'];
 if(mode===1)return [catalogue(x.record)+(O[x.record]?'<br><i>'+h(full(O[x.record]))+'</i>':'<small>'+h(D.outside[x.record][0])+' · Outside this Herps snapshot</small>'),act('p:'+x.work,tag(x.work))+'<br>'+h(x.use.replaceAll('|',' · '))+'<small>'+h(x.at)+'</small>',h(x.why)+notice(x),pill(x.status)+'<br>'+act('e:'+x.id,'Compare →')];
 if(mode===2)return [paperLink(x),pill(x.group)+'<br>'+h(x.basis)+'<p>'+act('q:'+x.id,'Sources and methods →')+'</p>',h(x.stage)+(P[x.id]?'<p>'+detailBtn(x.id)+'</p>':'<small>Individual use unverified</small>')];
 const g=x[0];return [catalogue(g)+'<br><i>'+h(full(x))+'</i><small>'+h(x[6])+cond(x[5])+'</small>','GBIF '+h(g)+'<br>'+h(x[2])+'<small>'+h(D.aliases[g])+(D.aliases[g]&&D.notes[g]?' · ':'')+h(D.notes[g])+'</small>',h(x[4]||'Unclassified')+'<small>'+h(x[7])+cond(x[8])+'</small>',relevant(g).map(k=>'<div>'+(P[k]?act('p:'+k,tag(k)):'')+'</div>').join('')||'No link verified']
}
// Study URLs use the stable work id, independently of the visible table and year filters.
function studyId(){
 if(location.hash.startsWith('#specimen='))return null;
 return new URLSearchParams(location.hash.startsWith('#study=')?location.hash.slice(1):location.search).get('study');
}
function studyAddress(id){
 const u=new URL(location.href), method=id?'pushState':'replaceState';
 if(id)u.searchParams.set('study',id);else u.searchParams.delete('study');
 if(id||u.hash.startsWith('#study='))u.hash='';
 if(u.href===location.href)return;
 try{history[method](null,'',u.href)}
 catch(error){
  if(location.protocol!=='file:')throw error;
  // Some browsers restrict query updates on a local file.
  history[method](null,'',location.href.split('#')[0]+(id?'#study='+encodeURIComponent(id):location.search.includes('study=')?'#study=':''));
 }
}
function restoreStudy(){
 const id=studyId();
 if(!id)return false;
 if(Object.hasOwn(P,id))study(P[id],true);
 else modal('Study not found','<h2 data-study-id="">Study not found</h2><p>Check the study link or search the reviewed works in this edition.</p>');
 return true;
}
// One visible credit per person. The individual role rows still drive filtering.
function creditsByPerson(p,credits){
 const grouped=new Map();
 for(const r of credits){
   if(!grouped.has(r.name))grouped.set(r.name,[]);
   grouped.get(r.name).push(r);
 }
 return Array.from(grouped,([name,rows])=>{
   return {name,rows};
 });
}
function studyCredits(p,credits){
 return creditsByPerson(p,credits).map(({name,rows})=>{
   const parts=rows.map(r=>h(r.role)+cond(creditView.badge(r))+
       '<small>'+anchor(r.url||p.url,r.at)+'</small>');
   return '<div class="study-person"><b>'+h(name)+'</b><p>'+unique(parts).join('</p><p>')+'</p></div>';
 }).join('');
}
function laterRecords(p){
 if(!p.later)return '';
 return '<h3>Outside the December 7 snapshot</h3><p>Later museum records identify these vouchers. They are counted separately from the catalogue totals.</p>'+
 p.later.map(e=>'<p class="later-record"><b>CM '+h(e.cat)+'</b> · <i>'+h(e.taxon)+'</i><br>'+h(e.use)+'. '+h(e.why)+
 '<small>'+h(e.at)+' · Printed as '+h(e.printed)+'</small>'+anchor(gb(e.gbif),'GBIF '+e.gbif)+
 (e.accession?sep+anchor('https://www.ncbi.nlm.nih.gov/nuccore/'+e.accession,'GenBank '+e.accession):'')+'</p>').join('');
}
function study(p,restoring=false){
 if(!restoring)studyAddress(p.id);
 modal(p.id+' · '+p.year+' · '+p.taxon,'<h2 data-study-id="'+h(p.id)+'">'+h(p.title)+'</h2>'+(p.citation.includes(p.authors)||p.citation.includes(p.title)?'':'<p>'+h(p.authors)+' ('+h(p.year)+')</p>')+'<p>'+h(p.citation)+'</p><p class="outlinks">'+anchor(p.url,'Primary source')+(p.doi?anchor('https://doi.org/'+p.doi,'DOI'):'')+ (G[p.id]?act('q:'+p.id,'GBIF trail'):'')+'</p><p>'+h(p.summary)+'</p><div class="grid">'+label('Institutional credit · '+p.credit,p.credit_at)+label('Coverage',p.coverage)+label('Online',p.online)+label('Issue',p.issue)+'</div>'+(p.collection_note?'<p>'+h(p.collection_note)+'</p>':'')+
 (p.evidence.length>1000?'<h3>Specimen evidence</h3><p>'+act('v:'+p.id,'Browse all '+n(p.evidence.length)+' records')+' in the searchable evidence table or download the filtered CSV.</p>':p.evidence.length?'<h3>Specimen evidence</h3>'+p.evidence.map(e=>'<p>'+catalogue(e.record)+sep+act('e:'+e.id,e.status+' · '+e.use.replaceAll('|',' · '))+'<small>'+anchor(e.url||p.url,e.at)+'</small></p>').join(''):'')+
 laterRecords(p)+
 creditView.study(p)+
 (p.sources.length?'<h3>Additional sources</h3>'+p.sources.map(s=>'<p>'+anchor(s.url,s.kind||'Source')+cond(s.at)+cond(s.note)+'</p>').join(''):'')+
 specimenNav.share('study', '?study='+encodeURIComponent(p.id)))
}
function compare(e){
 let g=e.record,x=O[g];
 specimenNav.select(g,e.work);
 modal(e.status+' · '+tag(e.work),'<h2>'+catalogue(g)+'</h2><p>'+act('p:'+e.work,P[e.work].title)+'</p><div class="grid">'+label('As printed',e.printed)+label('Use',e.use.replaceAll('|',' · '))+(x?label('Catalogue identification',x[3])+label('GBIF interpretation',x[4])+label('Occurrence ID',x[2])+label('Type field',x[5]||'Blank')+label('Preparation',D.detail[g]?.[0])+label('Catalogue count',D.detail[g]?.[1])+label('GBIF identifier',g):'')+'</div><p>'+anchor(e.url||P[e.work].url,e.at)+'</p><p>'+h(e.why)+notice(e)+(e.support?' '+anchor(e.support.url,e.support.label):'')+'</p><p>'+h(e.status==='Mention'?(e.work==='R95'?'Archive listing only. Excluded from confirmed use totals.':'Citation only. Excluded from confirmed use totals.'):e.status!=='Confirmed'?'The link to this record is unconfirmed.':e.analysis?'Analytical use documented.':'No separate analytical claim.')+'</p><h3>Evidence for this record across all years</h3>'+refs[g].map(v=>'<p>'+act('e:'+v.id,tag(v.work)+' · '+v.use.replaceAll('|',' · '))+cond(v.status)+'</p>').join('')+(x?'<p>'+anchor(gb(g),'GBIF '+g)+'</p>':'')+specimenNav.related(g)+specimenNav.share('comparison',specimenNav.href(g,e.work)))
}
function trail(q){
 if(studyId())studyAddress(null);
 modal(q.id+' · GBIF · '+q.year,paperLink(q,true)+'<p>'+h(q.basis)+'</p>'+q.proof.map(([stage,why,where,url])=>'<h3>'+h(stage)+'</h3><p>'+h(why)+'</p>'+anchor(url,where)).join(''));
}
function csv(){
 const data=filtered.map(x=>mode===0?{id:x.id,year:x.year,title:x.title,authors:x.authors,citation:x.citation,doi:x.doi,section:x.section,use:x.summary,status:x.scope,attribution:x.credit,credit_at:x.credit_at,confirmed:x.howMany,outside_snapshot_uses:x.later?.length||0,outside_snapshot_evidence:(x.later||[]).map(e=>[e.printed,e.taxon,e.use,e.at,e.why,gb(e.gbif),e.accession].filter(Boolean).join(' · ')).join(' | '),role_categories:creditView.categoryText(x),people:creditsByPerson(x,creditView.rows(x)).map(r=>r.name+' ('+unique(r.rows.map(v=>v.role)).join(' · ')+')').join(' | ')}:
 mode===1?{id:x.id,work:x.work,year:P[x.work].year,record:x.record,catalogue:x.cat,printed:x.printed,source:x.url||P[x.work].url,locator:x.at,use:x.use,confidence:x.status,confirmed_use:ok(x)?'Yes':'No',basis:x.why,discrepancy:x.discrepancy}:
 mode===2?{id:x.id,year:x.year,title:x.title,authors:x.authors,doi:x.doi,stage:x.stage,reason:x.basis,trail:x.proof.map(t=>t.join(' · ')).join(' | ')}:
 {gbif:x[0],catalogue:x[1],occurrence:x[2],identification:x[3],gbif_name:x[4],type:x[5],linked_number:D.aliases[x[0]]||'',layer:x[6],class:x[7],family:x[8],mapped:x[9]?'Yes':'No',works:relevant(x[0]).join(' | ')});
  if(!data.length)return;
 const cols=Object.keys(data[0]),field=v=>{let t=String(v??'');return '"'+(/^[=+@\-\t\r]/.test(t)?"'":'')+t.replaceAll('"','""')+'"'};
 const body=[cols.join(','),...data.map(r=>cols.map(c=>field(r[c])).join(','))].join('\r\n');
 const u=URL.createObjectURL(new Blob(['\ufeff',body],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a');a.href=u;a.download='Carnegie_Herps_'+routes[mode].replaceAll(' ','_')+'_'+lo+'-'+hi+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),5000);
}
function reset(){creditView.reset();creditScope='exact';change(mode);periods(first,last)}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-do]');if(!b)return;if(b.tagName==='A'){if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault()}
 const [k,v,offset]=b.dataset.do.split(':');

 if(k==='yr'){let [a,z]=v.split('-');periods(a,z);return}
 if(k==='scope'){creditScope=v;if(mode===0&&$('classify').value)$('extra').value=v==='exact'?'Articles with specimens':'';render();return}
 if(k==='credit'){
  const val=v==='clear'||(mode===0&&$('classify').value===v)?'':v;change(0);
  $('classify').value=val;$('extra').value=val&&creditScope==='exact'?'Articles with specimens':'';render();return
 }
 if(k==='p')return study(P[v]);if(k==='e')return compare(V[v]);if(k==='q')return trail(G[v]);
 if(k==='reset')return reset();
 if(k==='person'){
   const name=D.people[Number(v)].name;
   creditScope='exact';change(0);periods(first,last);
   $(creditView.picker()).value=name;render();$(creditView.picker()).focus({preventScroll:true});
 }
 if(k==='t'){change(+v);$('tabs').children[mode].focus({preventScroll:true})}
 if(k==='plain'){change(1);$('extra').value='Confirmed uses outside Bionomia';render();$('extra').focus()}
 if(k==='v'){change(1,v);$('byStudy').focus()}if(k==='i')change(3,v);
 if(k==='next'||k==='prev'){page+=k==='next'?1:-1;render(false)}
 $('interactive').scrollIntoView({block:'start'})
});
$('close').onclick=()=>$('info').close();$('clear').onclick=reset;$('download').onclick=csv;

for(const key of [...filters,'order'])$(key).onchange=()=>{if(key==='classify'&&mode===0)creditScope=$('extra').value==='Articles with specimens'?'exact':'all';render()};
$('term').oninput=()=>render();
for(const key of ['ys','ye','lower','upper'])$(key)[key.length===2?'onchange':'oninput']=()=>key==='ys'||key==='lower'?periods(+$(key).value,hi,key):periods(lo,+$(key).value,key);
$('rail').onclick=e=>{if(e.target!==$('rail'))return;const r=$('rail').getBoundingClientRect(),y=Math.round(first+21*(e.clientX-r.left-10)/(r.width-20));if(Math.abs(y-lo)<Math.abs(y-hi)||lo===hi&&y<lo)periods(y,hi,'lower');else periods(lo,y,'upper')};
plotReviewedYears(A);
function renderRoster(){
 const roster=D.people.filter(r=>creditView.everyone||D.staff.includes(r.name));
 $('personLabel').textContent='People and roles · '+roster.length+' people with dated sources';
 $('roster').innerHTML=roster.map(r=>{
 const i=D.people.indexOf(r);
 const count=A.filter(p=>p.roles.some(x=>creditView.visible(x)&&x.name===r.name)).length;
 const button=count?' &nbsp; <button type="button" class="action" data-do="person:'+i+'" aria-label="Show '+countWord(count,'work')+' for '+h(r.name)+'">'+countWord(count,'work')+'</button>':'';
 return '<div><b>'+h(r.name)+'</b>'+button+'<p>'+h(r.role)+'</p><small>'+
    r.sources.map(x=>anchor(x.url,x.locator)+cond(x.period)).join('<br>')+'</small></div>';
}).join('');
}
creditView.init();
const specimenNav=literatureLinks({
 keys:[...Object.keys(O),...Object.keys(D.outside)],number:num,identity:g=>g,
 describe:g=>O[g]?full(O[g])+' · GBIF '+g:D.outside[g][0]+' · Outside this Herps snapshot',
 comparisons:g=>refs[g]||[],workOf:e=>e.work,compare,returnToStudy:restoreStudy,
 overview(g,evidence){
  const x=O[g];
  const records=evidence.map(e=>'<p>'+act('p:'+e.work,P[e.work].year+' · '+P[e.work].title)
   +'<br>'+pill(e.status)+' '+h(e.use.replaceAll('|',' · '))+' · '+act('e:'+e.id,'Compare →')+'</p>').join('');

  return recordSources(g)
    +(x?'<p><i>'+h(full(x))+'</i><br>'+h(x[2])+'<small>'+h(x[5]||'No type designation')+cond(x[6])+cond(x[9]?'':'Unmapped')+cond(D.notes[g])+cond(D.aliases[g]?'Linked catalogue or field number · '+D.aliases[g]:'')+cond(D.detail[g]?.[0])+cond(D.detail[g]?.[1]?'Catalogue count '+D.detail[g][1]:'')+'</small></p>':'')
    +'<h3>Specimen evidence</h3>'+(records||'<p>No individual study evidence is recorded for this number in this review.</p>')
    ;
 }
});
window.addEventListener('popstate',()=>{
 const p=new URLSearchParams(location.search);
 const a=Number(p.get('from'))||first,b=Number(p.get('to'))||last;
 if(lo!==a||hi!==b)periods(a,b);
});
let params=new URLSearchParams(location.search),min=+params.get('from')||first,max=+params.get('to')||last;
periods(Math.min(min,max),Math.max(min,max));
$('static').remove();document.body.classList.add('active');
for(const el of document.querySelectorAll('#examples [data-catalogue]'))el.innerHTML=catalogue(el.dataset.catalogue);
$('info').addEventListener('close',()=>{if(!$('info').open&&studyId())studyAddress(null)});
window.addEventListener('popstate',()=>{
 const visible=$('info').open&&$('details').querySelector('[data-study-id]');
 if(studyId()){
  if(!visible||visible.dataset.studyId!==studyId())restoreStudy();
 }else if(visible)$('info').close();
});
if(!specimenNav.read())restoreStudy();


