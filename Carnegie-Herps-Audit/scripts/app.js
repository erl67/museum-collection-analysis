const h=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;"),n=v=>v.toLocaleString('en-US');
const anchor=(u,t,c='')=>'<a class="'+c+'" href="'+h(u)+'" rel="noopener noreferrer" target="_blank">'+h(t)+'</a>',act=(key,text)=>'<button class="action" data-do="'+h(key)+'">'+h(text)+'</button>',sep='<span class="sep">·</span>',label=(k,v)=>'<div><span class="label">'+h(k)+'</span>'+h(v||'Not reported')+'</div>';
const pill=x=>'<span class="pill '+(x==='Partial'||x==='Strong candidate'?'amber':x==='Unresolved'?'grey':x==='Dataset-only'?'soft':'')+'">'+h(x)+'</span>';
function modal(k,v){$('dkey').textContent=k;$('details').innerHTML=v;if(!$('info').open)$('info').showModal();$('info').scrollTop=0;$('close').focus()}
const routes=['Reviewed outputs','Specimen evidence','GBIF research leads','Occurrence index'];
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
const E=A.flatMap(p=>p.evidence.map(e=>({...e,work:p.id}))),V=by(E,'id'),refs={};
const ok=e=>e.status==='Confirmed'&&!['mention only','mention','download'].includes(e.use.toLowerCase());
for(let p of A){p.attrib=p.credit;p.howMany=p.evidence.filter(ok).length;p.scope=p.exact?'Articles with specimens':p.individual?'Other specimen works':p.contributor_only?'Contributor only':p.collection?'Collection use':p.evidence.some(e=>e.status==='Mention'||e.use==='Mention only')?'Mention only':'Under review'}
for(let e of E)(refs[e.record]??=[]).push(e);

const clean=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const unique=a=>[...new Set(a.filter(Boolean))],cond=t=>t?' · '+h(t):'',tag=k=>P[k]?P[k].authors.split(/,| and /)[0].split(' ').at(-1)+' ('+P[k].year+')':G[k].year;
const full=x=>x[3]||x[4]||'Identification unrecorded',num=g=>O[g]?O[g][1]:D.outside[g][1];
const gb=g=>'https://www.gbif.org/occurrence/'+g,atlas=g=>'https://cmbirds.org/atlas/?layer=herps-'+O[g][6]+'&record='+encodeURIComponent(O[g][1])+'&gbif='+g;
const catalogue=g=>specimenNav.link(g, O[g] ? atlas(g) : '');
const recordSources=g=>O[g]?'<p class="outlinks">'+anchor(gb(g),'GBIF '+g)+'</p>':'<p>'+h(D.outside[g][0])+' · Outside this Herps snapshot</p>';
const ixText=x=>clean([...x,D.aliases[x[0]],D.notes[x[0]],D.detail[x[0]],'CM '+x[1]].join(' '));
const cache=new Map(),sText=x=>{if(!cache.has(x))cache.set(x,Array.isArray(x)?ixText(x):clean(JSON.stringify(x)+' '+(x.work?P[x.work].title+' '+P[x.work].authors+' '+(O[x.record]?ixText(O[x.record]):''):x.evidence?x.evidence.map(z=>O[z.record]?ixText(O[z.record]):z.cat).join(' '):'')));return cache.get(x)};
const filters=['byStudy','staff','classify','extra','who','role','use','section'];
let mode=0,page=0,lo=first,hi=last,showAll=true,slice,filtered;
const rangeLabel=()=>lo===hi?String(lo):lo+'–'+hi,within=p=>p.year>=lo&&p.year<=hi;
const relevant=g=>unique((refs[g]||[]).map(e=>e.work)).filter(k=>within(P[k]));
const sections=p=>unique([...p.section.split('|').map(v=>v.trim()),...p.evidence.map(e=>e.section)]);
const uses=e=>e.use.split('|').map(t=>t.trim());
function credits(){
 const a=mode===0&&$('classify').value!=='Ungraded'?$('classify').value:'',exact=creditScope==='exact',works=slice[0],pool=works.filter(p=>(!exact||p.exact)&&p.credit!=='Ungraded'&&!p.contributor_only),total=pool.length;
  $('creditAll').setAttribute('aria-pressed',String(!exact));
 $('creditExact').setAttribute('aria-pressed',String(exact));
 $('gradeTotal').textContent=countWord(total,exact?'article or serial':'reviewed work',exact?'articles and serials':'reviewed works')+' · '+rangeLabel();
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
 $('gradeCaption').textContent=(a?'Filtering by '+a+'. ':total?'Select a segment or label to filter studies. ':'No graded works in this group. ')+(exact?'Articles and museum serials with confirmed specimens. ':'All graded works. ')+works.filter(p=>p.contributor_only).length+' contributor-only works excluded.'+(works.some(p=>!p.contributor_only&&p.credit==='Ungraded')?' Other ungraded works are excluded too.':'');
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
 for(const [i,b] of [...$('hist').children].entries())b.classList.toggle('in',first+i>=lo&&first+i<=hi);
 slice=[A.filter(within),E.filter(e=>within(P[e.work])),Q.filter(within),showAll?X:X.filter(x=>relevant(x[0]).length)];
 const c=slice[1].filter(ok),rec=unique(c.map(e=>e.record)),repeat=rec.filter(g=>refs[g].filter(e=>ok(e)&&within(P[e.work])).length>1),overlap=slice[0].filter(p=>G[p.id]).length;
 [$('mb'),$('me'),$('ma'),$('mq')].forEach((el,i)=>el.textContent=n([rec.length,c.length,slice[0].length,slice[2].length][i]));
 $('ylive').textContent=rangeLabel()+' · '+countWord(slice[0].filter(p=>p.individual).length,'work')+' with confirmed use · '+countWord(repeat.length,'record')+' used more than once · Partial coverage through 28 December 2026';
 document.querySelectorAll('.quick button').forEach(el=>el.classList.toggle('active',el.dataset.do==='yr:'+lo+'-'+hi));
 $('pairsGuide').hidden=!repeat.length;$('pairsLabel').textContent=countWord(repeat.length,'record')+' used in more than one work';
 $('repeat').innerHTML=repeat.sort((a,b)=>refs[b].length-refs[a].length).map(g=>'<div>'+catalogue(g)+'<br>'+refs[g].filter(e=>ok(e)&&within(P[e.work])).map(e=>act('e:'+e.id,tag(e.work))).join(' &nbsp; ')+'</div>').join('');
 try{let u=new URL(location.href);for(const [k,v] of [['from',lo],['to',hi]])if(showAll)u.searchParams.delete(k);else u.searchParams.set(k,v);history.replaceState(null,'',u.href)}catch{}
 syncTabs();studyFilter();render()
}
function studyFilter(){
 let keep=$('byStudy').value,L=mode===1?slice[0].filter(p=>p.evidence.length):mode===3?slice[0].filter(p=>p.evidence.some(e=>O[e.record])):[];
 options($('byStudy'),L.map(v=>[v.id,v.year+' · '+v.title.slice(0,72)]),'All studies');if(L.some(v=>v.id===keep))$('byStudy').value=keep
}
const opts=(id,v,title)=>options($(id),pairs(unique(v).sort((a,b)=>a.localeCompare(b))),title);
function change(m,k=''){
 mode=m;page=0;$('term').value='';$('order').value='';$('byStudy').value='';$('info').close();
 syncTabs();studyFilter();$('byStudy').value=k;
 const people=m<2?A.flatMap(w=>w.roles):[];
 options($('staff'),pairs(m<2?D.staff:[]),'All Carnegie contributors');
 options($('who'),pairs(m<2?D.names:[]),'All people');
 opts('role',people.map(r=>r.role),'All roles');opts('use',m<2?E.flatMap(uses):[],'All uses');
 opts('section',m===1?E.map(e=>e.section):m===0?A.flatMap(sections):[],'All animal groups');
 opts('classify',[A.map(p=>p.credit),E.map(e=>e.status),Q.map(q=>q.stage),X.map(x=>x[6])][m],['All attribution grades','All confidence levels','All review stages','All Atlas groups'][m]);
 opts('extra',[[...A.map(p=>p.scope),'Attribution still open'],['Discrepancy','Analysis','Outside snapshot','In snapshot'],Q.map(x=>x.group),['Holotype','Paratype','Syntype','Reviewed evidence','Repeat uses','Unmapped','No links']][m],['All types of evidence','All evidence notes','All associations','All records'][m]);
 $('order').querySelector('[value=cat]').disabled=m!==1&&m!==3;
 $('order').querySelector('[value=new]').disabled=$('order').querySelector('[value=old]').disabled=m===3;
 render()
}

function render(reset=true){
 credits();if(reset)page=0;
 const [k,staff,a,b,who,role,use,sec]=filters.map(f=>$(f).value),raw=$('term').value.trim(),q=clean(raw);
 const id=raw.match(/^(?:CM(?:NH)?(?:[\s:-]*Herps)?[\s:-]*)?([PRS]?\d{1,9}[A-Za-z]?)$/i)?.[1]?.toUpperCase();
 const hit=g=>num(g)===id||g===raw;
 filtered=slice[mode].filter(x=>{
   if(q){
     if(id&&mode!==2){
       if(!(mode===3?hit(x[0]):mode===1?hit(x.record):x.id===id||x.evidence.some(e=>hit(e.record)))&&!(mode===0&&String(x.year)===q))return false
     }else if(!sText(x).includes(q))return false;
   }
   if(mode===3){
     const g=x[0],active=()=>refs[g]?.filter(e=>within(P[e.work]))||[];
     return (!k||relevant(g).includes(k))&&(!a||x[6]===a)&&(!b||b===x[5]||b==='Unmapped'&&!x[9]||b==='Reviewed evidence'&&active().length||b==='Repeat uses'&&active().filter(ok).length>1||b==='No links'&&!active().length)
   }
   if(mode===2)return (!a||a===x.stage)&&(!b||x.group===b);
  let p=mode===0?x:P[x.work];
  if(sec&&!(mode===1?x.section===sec:sections(p).includes(sec))||(staff||role||who)&&!p.roles.some(r=>(!staff||(r.cm&&staff===r.name))&&(!role||r.role===role)&&(!who||r.name===who)))return false;
  if(use&&!(mode===1?[x]:p.evidence).some(e=>uses(e).includes(use)))return false;
  if(mode===0)return (!a||x.credit===a)&&(!b||b===p.scope||b==='Attribution still open'&&['Partial','Dataset-only','Unresolved'].includes(p.credit));
  return (!k||x.work===k)&&(!a||x.status===a)&&(!b||(b==='Discrepancy'?x.discrepancy:b==='Analysis'?x.analysis:b==='Outside snapshot'?!O[x.record]:O[x.record]))
 });
 const order=$('order').value,yr=x=>x.year||P[x.work].year;
 if(order==='cat')filtered.sort((a,b)=>String(mode===1?a.cat:a[1]).localeCompare(mode===1?b.cat:b[1],'en',{numeric:true}));else if(order)filtered.sort((a,b)=>(order==='new'?-1:1)*(yr(a)-yr(b)));
 let z=filtered.length,off=page*limit,sub=filtered.slice(off,off+limit),msg=z?n(off+1)+'–'+n(off+sub.length)+' of '+n(z):'0 results';
 if(mode===1)msg+=' · '+n(unique(filtered.filter(ok).map(e=>e.record)).length)+' distinct confirmed records';
 $('summary').textContent=msg;$('download').disabled=!z;
 let pg=z>limit?'<button data-do="prev" '+(!page?'disabled':'')+'>← Previous</button> <button data-do="next" '+(off+limit>=z?'disabled':'')+'>Next →</button>':'';
 $('topNav').innerHTML=$('bottomNav').innerHTML=pg;$('bottomText').textContent=pg?msg:'';
 let heads=[['Study / publication','Use and evidence','Institutional credit','Specimen links'],['Voucher / taxon','Evidence and source','Comparison','Status'],['Citation','Why this study is shown','Evidence'],['Catalogue / taxon','Source identifiers','GBIF interpretation','Related works']][mode],widths=[[32,33,17,18],[23,26,34,17],[43,37,20],[25,26,25,24]][mode];
 $('table').innerHTML=z?'<table><colgroup>'+widths.map(p=>'<col style="width:'+p+'%">').join('')+'</colgroup><thead><tr>'+heads.map(t=>'<th scope="col">'+t+'</th>').join('')+'</tr></thead><tbody>'+sub.map(x=>'<tr>'+cells(x).map((v,i)=>'<td data-label="'+h(heads[i])+'">'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>':'<div class="empty">No matches in this view for '+rangeLabel()+'. '+act('reset','Reset filters')+'</div>'
}
const paperLink=(p,inside=false)=>'<span class="ref">'+h(p.id)+' · '+p.year+cond(p.section)+cond(p.type)+'</span><span class="title">'+(inside?anchor(p.url,p.title):'<a href="'+(P[p.id]?'?study='+h(p.id):'#info')+'" data-do="'+(P[p.id]?'p:':'q:')+h(p.id)+'">'+h(p.title)+'</a>')+'</span><small>'+h(p.authors)+'</small>';
const detailBtn=k=>act('p:'+k,'Study details →'),notice=e=>e.discrepancy?'<small class="warn">'+h(e.discrepancy)+'</small>':'';
function cells(x){
 if(mode===0)return [paperLink(x),h(x.summary)+'<small>'+h(x.credit_at)+'</small>',pill(x.credit)+'<br>'+h(x.scope)+'<p>'+detailBtn(x.id)+'</p>',(x.evidence.length?act('v:'+x.id,x.howMany+' confirmed uses'+(x.howMany<x.evidence.length?' · '+(x.evidence.length-x.howMany)+' other':'')):'No IDs verified')+'<div class="chips">'+x.evidence.slice(0,3).map(e=>catalogue(e.record)).join('')+'</div>'];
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
function creditsByPerson(p){
 const grouped=new Map();
 for(const r of p.roles){
   if(!grouped.has(r.name))grouped.set(r.name,[]);
   grouped.get(r.name).push(r);
 }
 return Array.from(grouped,([name,rows])=>{
   const roles=unique(rows.map(r=>r.role));
   const combined=roles.some(v=>v!=='Author'&&/\b(?:co)?author\b/i.test(v));
   const description=roles.filter(v=>v!=='Author'||!combined).join(' · ');
   const sources=unique(rows.map(r=>anchor(r.url||p.url,r.at))).join(sep);
   const affiliation=rows.some(r=>r.uncertain)?'Carnegie · Identity unverified':rows.some(r=>r.cm)?'Carnegie':'';
   return {name,description,sources,affiliation};
 });
}
function study(p,restoring=false){
 if(!restoring)studyAddress(p.id);
 modal(p.id+' · '+p.year+' · '+p.taxon,'<h2 data-study-id="'+h(p.id)+'">'+h(p.title)+'</h2>'+(p.citation.includes(p.authors)||p.citation.includes(p.title)?'':'<p>'+h(p.authors)+' ('+h(p.year)+')</p>')+'<p>'+h(p.citation)+'</p><p class="outlinks">'+anchor(p.url,'Primary source')+(p.doi?anchor('https://doi.org/'+p.doi,'DOI'):'')+ (G[p.id]?act('q:'+p.id,'GBIF trail'):'')+'</p><p>'+h(p.summary)+'</p><div class="grid">'+label('Institutional credit · '+p.credit,p.credit_at)+label('Coverage',p.coverage)+label('Online',p.online)+label('Issue',p.issue)+'</div>'+(p.collection_note?'<p>'+h(p.collection_note)+'</p>':'')+
 (p.evidence.length?'<h3>Specimen evidence</h3>'+p.evidence.map(e=>'<p>'+catalogue(e.record)+sep+act('e:'+e.id,e.status+' · '+e.use.replaceAll('|',' · '))+'<small>'+anchor(e.url||p.url,e.at)+'</small></p>').join(''):'')+
 (p.roles.length?'<h3>People and roles</h3>'+creditsByPerson(p).map(r=>'<p class="study-person"><b>'+h(r.name)+'</b>'+cond(r.description)+cond(r.affiliation)+'<small>'+r.sources+'</small></p>').join(''):'')+
 (p.sources.length?'<h3>Additional sources</h3>'+p.sources.map(s=>'<p>'+anchor(s.url,s.kind||'Source')+cond(s.at)+cond(s.note)+'</p>').join(''):'')+
 specimenNav.share('study', '?study='+encodeURIComponent(p.id)))
}
function compare(e){
 let g=e.record,x=O[g];
 specimenNav.select(g,e.work);
 modal(e.status+' · '+tag(e.work),'<h2>'+catalogue(g)+'</h2><p>'+act('p:'+e.work,P[e.work].title)+'</p><div class="grid">'+label('As printed',e.printed)+label('Use',e.use.replaceAll('|',' · '))+(x?label('Catalogue identification',x[3])+label('GBIF interpretation',x[4])+label('Occurrence ID',x[2])+label('Type field',x[5]||'Blank')+label('Preparation',D.detail[g]?.[0])+label('Catalogue count',D.detail[g]?.[1])+label('GBIF identifier',g):'')+'</div><p>'+anchor(e.url||P[e.work].url,e.at)+'</p><p>'+h(e.why)+notice(e)+(e.support?' '+anchor(e.support.url,e.support.label):'')+'</p><p>'+h(e.status!=='Confirmed'?'The link to this record is unconfirmed.':e.use==='Mention only'?(e.work==='R95'?'Archive listing only. Excluded from confirmed use totals.':'Citation only. Excluded from confirmed use totals.'):e.analysis?'Analytical use documented.':'No separate analytical claim.')+'</p><h3>Evidence for this record across all years</h3>'+refs[g].map(v=>'<p>'+act('e:'+v.id,tag(v.work)+' · '+v.use.replaceAll('|',' · '))+cond(v.status)+'</p>').join('')+(x?'<p>'+anchor(gb(g),'GBIF '+g)+'</p>':'')+specimenNav.related(g)+specimenNav.share('comparison',specimenNav.href(g,e.work)))
}
function trail(q){
 if(studyId())studyAddress(null);
 modal(q.id+' · GBIF · '+q.year,paperLink(q,true)+'<p>'+h(q.basis)+'</p>'+q.proof.map(([stage,why,where,url])=>'<h3>'+h(stage)+'</h3><p>'+h(why)+'</p>'+anchor(url,where)).join(''));
}
function csv(){
 const data=filtered.map(x=>mode===0?{id:x.id,year:x.year,title:x.title,authors:x.authors,citation:x.citation,doi:x.doi,section:x.section,use:x.summary,status:x.scope,attribution:x.credit,credit_at:x.credit_at,confirmed:x.howMany,people:creditsByPerson(x).map(r=>r.name+' ('+r.description+')').join(' | ')}:
 mode===1?{id:x.id,work:x.work,year:P[x.work].year,record:x.record,catalogue:x.cat,printed:x.printed,source:x.url||P[x.work].url,locator:x.at,use:x.use,confidence:x.status,confirmed_use:ok(x)?'Yes':'No',basis:x.why,discrepancy:x.discrepancy}:
 mode===2?{id:x.id,year:x.year,title:x.title,authors:x.authors,doi:x.doi,stage:x.stage,reason:x.basis,trail:x.proof.map(t=>t.join(' · ')).join(' | ')}:
 {gbif:x[0],catalogue:x[1],occurrence:x[2],identification:x[3],gbif_name:x[4],type:x[5],linked_number:D.aliases[x[0]]||'',layer:x[6],class:x[7],family:x[8],mapped:x[9]?'Yes':'No',works:relevant(x[0]).join(' | ')});
  if(!data.length)return;
 const cols=Object.keys(data[0]),field=v=>{let t=String(v??'');return '"'+(/^[=+@\-\t\r]/.test(t)?"'":'')+t.replaceAll('"','""')+'"'};
 const body=[cols.join(','),...data.map(r=>cols.map(c=>field(r[c])).join(','))].join('\r\n');
 const u=URL.createObjectURL(new Blob(['\ufeff',body],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a');a.href=u;a.download='Carnegie_Herps_'+routes[mode].replaceAll(' ','_')+'_'+lo+'-'+hi+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),5000);
}
function reset(){creditScope='exact';change(mode);periods(first,last)}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-do]');if(!b)return;if(b.tagName==='A'){if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault()}
 const [k,v,offset]=b.dataset.do.split(':');

 if(k==='yr'){let [a,z]=v.split('-');periods(a,z);if(!slice[mode].length&&slice[2].length)change(2);return}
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
   $('who').value=name;render();$('who').focus({preventScroll:true});
 }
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
function plotYears(){
const series=$('series').value;
$('seriesHint').textContent=series==='works'?'Select a bar to explore one year.':'Leads indicate possible data use. Select a bar to explore a year.';
$('hist').innerHTML=D.annual.map(v=>{const msg=v.year+' · '+countWord(v.combined,'work')+' · '+v.works+' reviewed · '+v.gbif_leads+' GBIF leads';return '<button type="button" title="'+msg+'" aria-label="Select '+msg+'" data-do="yr:'+v.year+'-'+v.year+'"><i style="height:'+Math.max(3,Math.round(v[series]*30/Math.max(1,...D.annual.map(o=>o[series]))))+'px"></i></button>'}).join('');
for(const [i,b] of [...$('hist').children].entries())b.classList.toggle('in',first+i>=lo&&first+i<=hi)
}
$('series').addEventListener('change',plotYears);plotYears();
$('personLabel').textContent='People and roles · '+D.people.length+' people with dated sources';
$('roster').innerHTML=D.people.map((r,i)=>{
 const count=A.filter(p=>p.roles.some(x=>x.name===r.name)).length;
 const button=count?' &nbsp; <button type="button" class="action" data-do="person:'+i+'" aria-label="Show '+countWord(count,'work')+' for '+h(r.name)+'">'+countWord(count,'work')+'</button>':'';
 return '<div><b>'+h(r.name)+'</b>'+button+'<p>'+h(r.role)+'</p><small>'+
    r.sources.map(x=>anchor(x.url,x.locator)+cond(x.period)).join('<br>')+'</small></div>';
}).join('');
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
periods(Math.min(min,max),Math.max(min,max));change(slice[0].length||!slice[2].length?0:2);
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


