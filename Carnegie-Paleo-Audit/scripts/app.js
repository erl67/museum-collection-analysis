const $=s=>document.getElementById(s),D=JSON.parse($('data').textContent),A=D.papers,Q=D.queue,X=D.ix;
const first=2005,last=2026,limit=20,by=(l,k)=>Object.fromEntries(l.map(x=>[x[k],x])),P=by(A,'id'),G=by(Q,'id'),O=by(X,0);
prepareCollectionEvidence(A);
const E=A.flatMap(p=>p.evidence.map(e=>({...e,work:p.id}))),V=by(E,'id'),refs={};
for(let e of E)(refs[e.record]??=[]).push(e);

const clean=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/\bcm(?:nh)?[\s:-]*(?:(?:vp|vertpaleo)[\s:-]*)?0*(\d+)\s*([a-z]\b)?/gi,' $1$2 ').trim();
const unique=a=>[...new Set(a.filter(Boolean))],cond=t=>t?' · '+h(t):'',tag=k=>P[k]?P[k].authors.split(/,| and /)[0].split(' ').at(-1)+' ('+P[k].year+')':G[k].year;
const full=x=>x[3]||x[4]||'Identification unrecorded',num=g=>O[g]?O[g][1]:D.outside[g][1];
const gb=g=>'https://www.gbif.org/occurrence/'+g,atlas=g=>'https://cmbirds.org/atlas/paleo?layer=paleontology-'+O[g][6]+'&record='+encodeURIComponent(O[g][1])+'&gbif='+g;
const catalogue=g=>specimenNav.link(g, O[g] ? atlas(g) : '');
const recordSources=g=>O[g]?'<p class="outlinks">'+anchor(gb(g),'GBIF '+g)+anchor(atlas(g),'Atlas')+'</p>':'<p>'+h(D.outside[g][0])+' · Outside the VP snapshot</p>';
const ixText=x=>clean([...x,D.aliases[x[0]],D.notes[x[0]],D.detail[x[0]],'CM '+x[1]].join(' '));
/*CONTRIBUTORS*/
const cache=new Map(),sText=x=>{if(!cache.has(x))cache.set(x,Array.isArray(x)?ixText(x):clean(creditView.searchable(x)+' '+contributors.search(x)+' '+(x.work?P[x.work].title+' '+P[x.work].authors+' '+(O[x.record]?ixText(O[x.record]):''):x.evidence?x.evidence.map(z=>O[z.record]?ixText(O[z.record]):z.cat).join(' '):'')));return cache.get(x)};
const filters=['byStudy','staff','classify','extra','who','role','use','section'];
let mode=0,page=0,lo=first,hi=last,showAll=true,slice,filtered;
const rangeLabel=()=>lo===hi?String(lo):lo+'–'+hi,within=p=>p.year>=lo&&p.year<=hi;
const relevant=g=>unique((refs[g]||[]).map(e=>e.work)).filter(k=>within(P[k]));
const sections=cachedValues(p=>[...p.section.split('|').map(v=>v.trim()),...p.evidence.map(e=>e.section)]);
const uses=e=>e.use.split('|').map(t=>t.trim());
const isSpecimenArticle=p=>p.exact;
function credits(){
 const a=mode===0&&$('classify').value!=='Contributor only'?$('classify').value:'',exact=creditScope==='exact',works=slice[0],pool=works.filter(p=>(!exact||isSpecimenArticle(p))&&p.credit!=='Contributor only'&&!p.contributor_only),total=pool.length;
 /*BAR*/
 $('examples').hidden=!showAll||!!a;
}
function syncTabs(){
 $('tabs').innerHTML=routes.map((x,i)=>'<button data-do="t:'+i+'" aria-current="'+(i===mode)+'">'+x+' &nbsp; '+n(slice[i].length)+'</button>').join('');
 $('intro').textContent=['Select a title for the publication or open study details for the evidence and credits. Table filters preserve the year totals above.','One row per work and record. Compare the printed number, source locator and catalogue entry. A confirmed illustration need not be a measurement.','We screened 318 GBIF associations. Four studies have separate Carnegie evidence or documented use of an input file. Three more report fossil data for matching groups. An occurrence in a download alone does not establish use.',showAll?'All VP records, including casts, fragments and repeated numbers. Search by GBIF key, catalogue, URN, taxon or known historical alias.':'Only occurrences with reviewed evidence in these years.'][mode];
}
function periods(a,b,trigger=''){
 lo=Math.max(first,Math.min(last,Math.round(+a)||first));hi=Math.max(first,Math.min(last,Math.round(+b)||last));
 if(lo>hi){if(trigger==='upper'||trigger==='ye')lo=hi;else hi=lo}
 showAll=lo===first&&hi===last;
 $('ys').value=$('lower').value=lo;$('ye').value=$('upper').value=hi;
 $('lower').style.zIndex=lo===hi&&hi===last?'3':'1';$('upper').style.zIndex='2';
 $('activeRange').style.left=(lo-first)*100/21+'%';$('activeRange').style.right=(last-hi)*100/21+'%';
 slice=collectionPeriod();
 const c=slice[1].filter(ok),rec=unique(c.map(e=>e.record)),repeat=rec.filter(g=>refs[g].filter(e=>ok(e)&&within(P[e.work])).length>1),overlap=slice[0].filter(p=>G[p.id]).length;
 [$('mb'),$('me'),$('ma'),$('mq')].forEach((el,i)=>el.textContent=n([rec.length,c.length,slice[0].length,slice[2].length][i]));
 showReviewYears(slice[0]);
 const inExport=rec.filter(g=>O[g]).length;
 const otherVP=rec.filter(g=>!O[g]&&D.outside[g][0]==='VP').length;
 const otherSections=rec.length-inExport-otherVP;
 $('methodsGuide').querySelector('.record-breakdown').textContent=
  rangeLabel()+' · '+countWord(rec.length,'distinct record')+'. '+
  n(inExport)+' in the VP catalogue export, '+n(otherVP)+' additional VP records and '+
  n(otherSections)+' from other museum sections. '+
  countWord(repeat.length,'record')+' used in multiple works. '+
  countWord(overlap,'reviewed work')+' also listed among GBIF research leads.';
 $('pairsGuide').hidden=!repeat.length;$('pairsLabel').textContent=countWord(repeat.length,'record')+' used in more than one work';
 renderRepeatUses(repeat);
 try{let u=new URL(location.href);for(const [k,v] of [['from',lo],['to',hi]])if(showAll)u.searchParams.delete(k);else u.searchParams.set(k,v);history.replaceState(null,'',u.href)}catch{}
 syncTabs();refreshYearFilters();render()
}
const evidenceNotes={
 'Discrepancy':e=>e.discrepancy,'Analysis':e=>e.analysis,
 'Outside snapshot':e=>!O[e.record],'In snapshot':e=>O[e.record]
};
const leadGroups=q=>[q.group,P[q.id]?'Reviewed too':'Fossil leads only'];
const recordFilters={
 'Holotype':x=>x[5]==='Holotype','Repeated number':x=>duplicate.has(x[1]),
 'Reviewed evidence':hasReviewedEvidence,'No links':x=>!hasReviewedEvidence(x)
};
function refreshYearFilters(){
 creditView.menus({...contributors.menus,sectionLabel:'All sections',
  notes:evidenceNotes,associations:leadGroups,records:recordFilters});
}
function change(m,k=''){
 const switched=mode!==m;
 mode=m;page=0;$('term').value='';$('order').value='';$('info').close();
 if(switched){syncTabs();refreshYearFilters()}
 menuRows({byStudy:k});
 render()
}
const duplicate=new Set(),seen=new Set();for(let x of X){if(seen.has(x[1]))duplicate.add(x[1]);seen.add(x[1])}
function render(reset=true){
 const rows=menuRows();
 credits();if(reset)page=0;
 const q=clean($('term').value),exact=$('term').value.trim().match(/^(?:CM(?:NH)?(?:[\s:-]*(?:VP|VertPaleo))?[\s:-]*)?(\d{1,9})(?:\s*([a-z]))?$/i);
 filtered=rows.filter(x=>{
  if(q){
   if(exact&&mode!==2){
    const id=(exact[1].replace(/^0+(?=\d)/,'')+(exact[2]||'')).toUpperCase();
    const hit=g=>[num(g),O[g]?.[2]?.split(':').at(-1)].some(t=>t&&t.replace(/\s/g,'').toUpperCase()===id);
    if(!(mode===3?hit(x[0]):mode===1?hit(x.record):x.evidence.some(e=>hit(e.record)))&&!(mode===0&&String(x.year)===q))return false
   }else if(!sText(x).includes(q))return false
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
const paperLink=p=>'<span class="ref">'+p.year+cond(p.section)+cond(p.type)+'</span><span class="title">'+anchor(p.url,p.title)+'</span><small>'+h(p.authors)+'</small>'+ (p.doi?'<small>'+anchor('https://doi.org/'+p.doi,p.doi)+'</small>':'');
const detailBtn=k=>act('p:'+k,'Study details →'),notice=e=>e.discrepancy?'<small class="warn">'+h(e.discrepancy)+'</small>':'';
function cells(x){
 if(mode===0)return [paperLink(x),h(x.summary)+'<small>'+h(x.credit_at)+'</small>',pill(x.credit)+'<br>'+h(x.scope)+'<p>'+detailBtn(x.id)+'</p>',(x.evidence.length?act('v:'+x.id,x.howMany+' confirmed'+(x.howMany<x.evidence.length?' · '+(x.evidence.length-x.howMany)+' other':'')):'No IDs verified')+'<div class="chips">'+x.evidence.slice(0,3).map(e=>catalogue(e.record)).join('')+'</div>'];
 if(mode===1)return [catalogue(x.record)+(O[x.record]?'<br><i>'+h(full(O[x.record]))+'</i>':'<small>'+h(D.outside[x.record][0])+' · Outside the VP snapshot</small>'),act('p:'+x.work,tag(x.work))+'<br>'+h(x.use)+'<small>'+anchor(x.url||P[x.work].url,x.at)+'</small>',h(x.why)+notice(x),pill(x.status)+'<br>'+act('e:'+x.id,'Compare →')];
 if(mode===2)return [paperLink(x),pill(x.group)+'<br>'+h(x.basis)+'<p>'+act('q:'+x.id,'Sources and methods →')+'</p>',h(x.stage)+(P[x.id]?'<p>'+detailBtn(x.id)+'</p>':'<small>Individual use unverified</small>')];
 const g=x[0];return [catalogue(g)+'<br><i>'+h(full(x))+'</i><small>'+h(x[6])+cond(x[5])+'</small>',anchor(gb(g),'GBIF '+g)+'<br>'+h(x[2])+'<small>'+h(D.aliases[g])+(D.aliases[g]&&D.notes[g]?' · ':'')+h(D.notes[g])+'</small>',h(x[4]||'Unclassified')+'<small>'+h(x[7])+cond(x[8])+'</small>',relevant(g).map(k=>'<div>'+(P[k]?act('p:'+k,tag(k)):'')+'</div>').join('')||'No link verified']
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
// Keep distinct supporting sources available without repeating edition history.
function attributionSources(p){
 const seen=new Set([p.url,...p.sources.map(s=>s.url)]),links=[];
 for(const [key,r] of Object.entries(p)){
  if(!/^(review\d+|followup|recheck)$/.test(key)||!r?.url||seen.has(r.url))continue;
  seen.add(r.url);
  links.push('<p>'+anchor(r.url,'Source '+(links.length+1))+cond(r.date)+'</p>');
 }
 return links.length?'<details><summary>Sources for institutional credit</summary>'+links.join('')+'</details>':'';
}
function study(p,restoring=false){
 if(!restoring)studyAddress(p.id);
 modal(p.year+' · '+p.taxon,'<h2 data-study-id="'+h(p.id)+'">'+h(p.title)+'</h2>'+(p.citation.includes(p.authors)?'':'<p>'+h(p.authors)+' ('+h(p.year)+')</p>')+'<p>'+h(p.citation)+'</p><p class="outlinks">'+anchor(p.url,'Primary source')+(p.doi?anchor('https://doi.org/'+p.doi,'DOI'):'')+ (G[p.id]?act('q:'+p.id,'GBIF trail'):'')+'</p><p>'+h(p.summary)+'</p><div class="grid">'+label('Institutional credit · '+p.credit,p.credit_at)+label('Coverage',p.coverage)+label('Online',p.online)+label('Issue',p.issue)+'</div>'+(p.collection_note?'<p>'+h(p.collection_note)+'</p>':'')+
 attributionSources(p)+
 (p.evidence.length?'<h3>Specimen evidence</h3>'+p.evidence.map(e=>'<p>'+catalogue(e.record)+sep+act('e:'+e.id,e.status+' · '+e.use)+'<small>'+anchor(e.url||p.url,e.at)+'</small></p>').join(''):'')+
 creditView.study(p)+
 (p.sources.length?'<h3>Additional sources</h3>'+p.sources.map(s=>'<p>'+anchor(s.url,s.kind||'Source')+cond(s.at)+cond(s.note)+'</p>').join(''):'')+
 specimenNav.share('study', '?study='+encodeURIComponent(p.id)))
}
function compare(e){
 let g=e.record,x=O[g];
 specimenNav.select(g,e.work);
 modal(e.status+' · '+tag(e.work),'<h2>'+catalogue(g)+'</h2><p>'+act('p:'+e.work,P[e.work].title)+'</p><div class="grid">'+label('As printed',e.printed)+label('Use',e.use)+(x?label('Catalogue identification',x[3])+label('GBIF interpretation',x[4])+label('Occurrence ID',x[2])+label('Type field',x[5]||'Blank')+label('Preparation',D.detail[g]?.[0])+label('GBIF identifier',g):'')+'</div><p>'+anchor(e.url||P[e.work].url,e.at)+'</p><p>'+h(e.why)+notice(e)+'</p><p>'+h(e.status!=='Confirmed'?'The link to this record is unconfirmed.':e.analysis?'Analytical use documented.':'No separate analytical claim.')+'</p><h3>Evidence for this record across all years</h3>'+refs[g].map(v=>'<p>'+act('e:'+v.id,tag(v.work)+' · '+v.use)+cond(v.status)+'</p>').join('')+specimenNav.related(g)+specimenNav.share('comparison',specimenNav.href(g,e.work)))
}
function inspected(q,k,d){
 const rec=q.inspection.find(t=>t[0]===k),checked=q.checked.find(t=>t[0]===d);
 if(!rec)return checked?' · Archive checked':'';
 const [,status,fmt,fields,bytes]=rec;
 const detail=q.archiveReview.find(x=>x[0]===k);
 const citation=detail?.[2]?'<small><b>Carnegie cited in archive</b> · '+h(detail[3])+' · citations.txt, line '+n(detail[2])+'</small>':detail&&fmt==='DWCA'?'<small>Carnegie is absent from the archive citation list and provider XML inventory.</small>':'';
 const inventory=detail?'<small>'+[detail[5]?n(detail[5])+' ZIP entries':'',detail[4]?n(detail[4])+' fields':'',detail[6]!=null?'Provider count differs from rows found':''].filter(Boolean).join(' · ')+'</small>':'';
 return '<small>'+anchor('https://api.gbif.org/v1/occurrence/download/'+k,status)+cond(fmt)+cond(bytes? n(bytes)+' bytes':'Size unreported')+cond(checked?n(checked[1])+' rows located':'')+cond(fields.replaceAll(' | ', ', '))+'</small>'+inventory+citation
}

function trail(q){
 if(studyId())studyAddress(null);

 modal('GBIF · '+q.year,paperLink(q)+'<p>'+pill(q.group)+'</p><p>'+h(q.basis)+'</p><p>'+h(q.note)+'</p>'+label('Index entries combined',q.versions)+(P[q.id]?detailBtn(q.id):'')+
 (q.proof.length?'<h3>Following the data</h3>'+q.proof.map(([stage,why,where,url],i)=>(i<q.before06&&q.proof.length>q.before06||i<q.priorChecks&&q.archiveReview.length?'<small>Earlier assessment · original file scope</small>':'')+'<p><b>'+h(stage)+'</b><br>'+h(why)+'<br>'+anchor(url,where)+'</p>').join(''):'')+
 (q.excluded?'<p><strong>'+n(q.excluded)+' of '+n(q.matched)+' matched rows ruled out for the use examined.</strong></p>':'')+

 (q.contributions.length?'<h3>CM VP contributions</h3>'+(q.pending?'<p>'+countWord(q.pending,'download')+' without a full row check, including any erased files.</p>':'')+q.contributions.map(([k,d,num])=>'<p>'+anchor('https://doi.org/'+d,d)+sep+n(num)+' CM VP '+(num===1?'record':'records')+sep+anchor('https://api.gbif.org/v1/occurrence/download/'+k+'/datasets?limit=1000','Dataset list')+inspected(q,k,d)+'</p>').join(''):'')+
 (q.downloads.length?'<details><summary>All associated keys ('+n(q.downloads.length)+')</summary><p>'+q.downloads.map(k=>anchor('https://api.gbif.org/v1/occurrence/download/'+k,k)).join(' · ')+'</p></details>':''))
}
function csv(){
 const data=filtered.map(x=>mode===0?{id:x.id,year:x.year,title:x.title,authors:x.authors,citation:x.citation,doi:x.doi,section:x.section,use:x.summary,status:x.scope,attribution:x.credit,credit_at:x.credit_at,role_categories:creditView.categoryText(x),roles:creditView.rows(x).map(v=>v.name+' – '+v.role).join(' | '),confirmed:x.evidence.filter(ok).map(e=>e.cat).join(' | '),url:x.url}:mode===1?{evidence:x.id,work:x.work,year:P[x.work].year,title:P[x.work].title,doi:P[x.work].doi,catalogue:x.cat,record:x.record,section:x.section,gbif:x.gbif||'',occurrenceID:O[x.record]?.[2]||'',printed:x.printed,locator:x.at,uses:x.use,analysis:x.analysis,status:x.status,reason:x.why,discrepancy:x.discrepancy,url:x.url||P[x.work].url}:mode===2?{...x,downloads:x.downloads.join(' | '),contributions:JSON.stringify(x.contributions),proof:JSON.stringify(x.proof),inspection:JSON.stringify(x.inspection),archiveReview:JSON.stringify(x.archiveReview),checked:JSON.stringify(x.checked)}:{gbifID:x[0],catalogNumber:x[1],occurrenceID:x[2],verbatim:x[3],scientificName:x[4],typeStatus:x[5],layer:x[6],classification:x[7],family:x[8],aliases:D.aliases[x[0]]||'',links:relevant(x[0]).join(' | '),gbif:gb(x[0]),atlas:atlas(x[0])});
 /*CSV*/
}
function reset(){creditView.reset();creditScope='exact';change(mode);periods(first,last)}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-do]');if(!b)return;
 const [k,v,offset]=b.dataset.do.split(':');

 if(k==='yr'){let [a,z]=v.split('-');periods(a,z);return}
 if(k==='scope'){creditScope=v;if(mode===0&&$('classify').value)$('extra').value=v==='exact'?'Articles with specimens':'';render();return}
 if(k==='credit'){
  const val=v==='clear'||(mode===0&&$('classify').value===v)?'':v;change(0);
  $('classify').value=val;$('extra').value=val&&creditScope==='exact'?'Articles with specimens':'';render();return
 }
 if(k==='p')return study(P[v]);if(k==='e')return compare(V[v]);if(k==='q')return trail(G[v]);
 if(k==='reset')return reset();
 if(k==='t'){change(+v);$('tabs').children[mode].focus({preventScroll:true})}
 if(k==='v')change(1,v);if(k==='i')change(3,v);
 if(k==='next'||k==='prev'){page+=k==='next'?1:-1;render(false)}
 $('interactive').scrollIntoView({block:'start'})
});
$('close').onclick=()=>$('info').close();$('clear').onclick=reset;$('download').onclick=csv;

for(const key of [...filters,'order'])$(key).onchange=()=>{if(key==='classify'&&mode===0)creditScope=$('extra').value==='Articles with specimens'?'exact':'all';render()};
$('term').oninput=()=>render();
for(const key of ['ys','ye','lower','upper'])$(key)[key.length===2?'onchange':'oninput']=()=>key==='ys'||key==='lower'?periods(+$(key).value,hi,key):periods(lo,+$(key).value,key);
$('rail').onclick=e=>{if(e.target!==$('rail'))return;const r=$('rail').getBoundingClientRect(),y=Math.round(first+21*(e.clientX-r.left-10)/(r.width-20));if(Math.abs(y-lo)<Math.abs(y-hi)||lo===hi&&y<lo)periods(y,hi,'lower');else periods(lo,y,'upper')};
plotReviewedYears(A);
function renderRoster(){contributors.roster()}
function studyCredits(p,rows){return contributors.credits(p,rows)}
creditView.init();
const specimenNav=literatureLinks({
 keys:[...Object.keys(O),...Object.keys(D.outside)],number:num,identity:g=>g,
 describe:g=>O[g]?full(O[g])+' · GBIF '+g:D.outside[g][0]+' · Outside the VP snapshot',
 comparisons:g=>refs[g]||[],workOf:e=>e.work,compare,returnToStudy:restoreStudy,
 overview(g,evidence){
  const x=O[g];
  const records=evidence.map(e=>'<p>'+act('p:'+e.work,P[e.work].year+' · '+P[e.work].title)
   +'<br>'+pill(e.status)+' '+act('e:'+e.id,'Compare →')+'</p>').join('');

  return recordSources(g)
    +(x?'<p><i>'+h(full(x))+'</i><br>'+h(x[2])+'<small>'+h(D.notes[g])+'</small></p>':'')
    +'<h3>Specimen evidence</h3>'+(records||'<p>No individual study evidence is recorded for this number in this review.</p>')
    ;
 }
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
