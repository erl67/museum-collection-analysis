function start(D){
 const qs=(s,p=document)=>Array.from(p.querySelectorAll(s));
 const tabs=qs('[data-view]'), quick=qs('[data-quick]'), sorters=qs('[data-sort]');
 const lists={type:'All',status:'All reviews',changeLevel:'All levels',material:'All materials',filter:'All findings',evidence:'All evidence',class:'All classes',order:'All orders',family:'All families',genus:'All genera',country:'All countries',region:'All regions',rank:'All ranks',qualifier:'All qualifiers'};
 const keys=Object.keys(lists), types=['Holotype','Syntype','Paratype','No type flag'], order=['Class','Order','Family','Genus','Species','Subspecies','Multiple ranks','None'];
 const pretty=x=>x&&x===x.toUpperCase()?x[0]+x.slice(1).toLowerCase():x;
 const groups=D.groups.map((d,i)=>({...d,i,name:pretty(d.scientificName)||'Unidentified',rank:d.taxonRank||'Not recorded',
   qualifier:d.identificationQualifier||d.scientificName?.match(/\b(?:cf|aff|sensu)\b\.?|\?/i)?.[0]?.toLowerCase()||'None'}));
 const partner=new Set(reviewTarget.matches);
 document.querySelector('[data-quick="literature"]').hidden=!partner.size;
 const records=[],catalog=new Map(),allYears=new Set();
 for(const a of D.rows){
  const r={};
  for(let j=0;j<a.length;j++)r[D.keys[j]]=a[j];
  const g=groups[r.g],basis=r.portion===2?g.subset:r.portion?g.portion:g,note=D.notes[r.gbif],op=note?.specific||basis.op;
  r.note=note;r.op=op;r.name=g.name;
  r.ranks=note?.specific?note.ranks:basis.ranks;
  r.changes=note?.specific?note.changes:basis.changes;
  if(r.ranks&&op.status!=='Proposed change')r.changes=r.ranks.pairs;
  r.levels=Object.keys(r.changes); r.change=r.levels.join(', ');
  if(r.levels.length>1)r.levels.push('Multiple ranks');
  if(!r.levels.length)r.levels.push('None');
  r.type=r.type||'No type flag'; r.status=op?.status||'Unreviewed';
  r.result=note?.kind||r.sourceFlag||r.status;
  r.evidence=note?(r.type==='No type flag'?'Individual record':'Type record'):op?'Name assessment':'Awaiting review';
  r.conflict=!!(op?.alternative||/conflict|Unflagged|Transfer to check/.test(r.result));
  r.i=records.length;
  r.views=[true,r.type!=='No type flag',r.status==='Proposed change',r.conflict,r.status==='Unresolved',r.status==='Unreviewed'];
  r.quick=[!!note,/^Unflagged/.test(r.result)||r.sourceFlag==='Later type lead',r.status==='Needs review',r.levels.length>1,!!r.previous,partner.has(r.gbif+'/'+r.cat)];
  r.facets=[r.type,r.status,r.levels,r.material,r.result,r.evidence,g.class||'Not recorded',g.order||'Not recorded',g.family||'Not recorded',g.genus||'Not recorded',r.country||'Not recorded',r.region||'Not recorded',g.rank,g.qualifier];
  if(r.year)allYears.add(r.year);
  if(!catalog.has(r.cat))catalog.set(r.cat,[]);
  catalog.get(r.cat).push(r.i);
  records.push(r);
 }
 D.rows=null;
 const years=[...allYears].sort((a,b)=>a-b),last=years.length-1;
 const groupOrder=groups.map(g=>g.i).sort((i,j)=>cmp(groups[i].name,groups[j].name));
 const idx=records.map(r=>r.i), menu=keys.map(()=>new Set());
 for(const r of records)for(let j=0;j<keys.length;j++){
  if(j===2)r.levels.forEach(v=>menu[j].add(v));else menu[j].add(r.facets[j]);
 }
 const options=menu.map((values,j)=>j===0?types:j===2?order.filter(v=>values.has(v)):[...values].sort(cmp));
 const size=50;
 let view=0,subset=-1,currentGroup=-1,lo=0,hi=last,time='all',matched=[],displayed=[],page=0,
    sort='cat',sign=1,yearCounts,groupCounts,selected=null,timer,filterTimer,collapsed=true;
 const chosen=(b,yes)=>b.setAttribute('aria-pressed',String(yes));
 const searchIndex=new Array(records.length);
 const home=document.querySelector('#about .projects-home').href;
 const atlas=r=>{
  const u=new URL('atlas/herps',home);
  u.search=new URLSearchParams({layer:'herps-'+r.layer,record:r.cat});return u.href;
 };
 function search(text){
  const raw=norm(text),exact=raw.replace(/^cm(?:nh)?[\s:-]*(?:herps?[\s:-]*)?/,'').toUpperCase();
  if(!raw)return ()=>true;
  if(catalog.has(exact))return r=>r.cat===exact;
  // Preserve repeated epithets in trinomials and the relationship between a field prefix and number.
  if(/^([a-z.]+) +[0-9]+[a-z]?$/.test(raw))return r=>[r.field,r.other].some(v=>norm(v)===raw);
  const phrase=raw.match(/^"(.+)"$/);
  const parts=phrase?[phrase[1]]:raw.split(' ');
  return r=>{
   const g=groups[r.g];
   const full=searchIndex[r.i]??=norm([r.cat,r.gbif,r.name,g.family,g.order,g.genus,r.country,r.region,r.field,r.other,r.collector,r.previous,r.laterName,r.gbifName,r.gbifAccepted,r.op?.name,r.ranks?.reason,...Object.values(r.changes).flat(),r.op?.history,r.note?.original,r.note?.text].join(' '));
   return parts.every(w=>full.includes(w));
  };
 }
 const opt=(v,label,selected=false)=>'<option value="'+html(v)+'"'+(selected?' selected':'')+'>'+html(label)+'</option>';
 function refresh(){
  clearTimeout(filterTimer);clearTimeout(timer);
  const wanted=keys.map(k=>$(k).value),active=wanted.map((v,i)=>v?i:-1).filter(i=>i>=0);
  const counts=keys.map(()=>new Map()),tabCounts=tabs.map(()=>0),subCounts=quick.map(()=>0);
  groupCounts=new Uint32Array(groups.length);yearCounts=new Map();
  const fits=search($('search').value);
  let all=0,undated=0,levelTotal=0;
  matched=[];
  for(const r of records){
   if((shared&&!shared.has(r.i))||!fits(r))continue;
   // A record failing exactly one selection can still contribute to its own menu.
   let fail=-1;
   for(const i of active){
    if(i===2?r.levels.includes(wanted[i]):r.facets[i]===wanted[i])continue;
    if(fail!==-1){fail=-2;break} fail=i;
   }
   if(fail===-2)continue;
   const groupOK=currentGroup<0||r.g===currentGroup;
   const timeOK=time==='all'||(time==='unknown'?!r.year:r.year>=years[lo]&&r.year<=years[hi]);
   const subOK=subset<0||r.quick[subset];
   if(fail===-1){
    if(groupOK&&timeOK&&subOK)for(let i=0;i<tabs.length;i++)if(r.views[i])tabCounts[i]++;
    if(!r.views[view])continue;
    if(groupOK&&timeOK)for(let i=0;i<quick.length;i++)if(r.quick[i])subCounts[i]++;
    if(!subOK)continue;
    if(groupOK){all++;if(r.year)yearCounts.set(r.year,(yearCounts.get(r.year)||0)+1);else undated++}
    if(timeOK)groupCounts[r.g]++;
    if(groupOK&&timeOK)matched.push(r.i);
   }
   if(!groupOK||!timeOK||!subOK||!r.views[view])continue;
   for(let j=fail<0?0:fail;j<(fail<0?keys.length:fail+1);j++){
    const m=counts[j],v=r.facets[j];
    if(j===2){levelTotal++;for(const part of v)m.set(part,(m.get(part)||0)+1)}else m.set(v,(m.get(v)||0)+1);
   }
  }
  tabs.forEach((b,i)=>{chosen(b,i===view);b.querySelector('b').textContent='('+num(tabCounts[i])+')'});
  quick.forEach((b,i)=>{chosen(b,i===subset);b.dataset.label??=b.textContent;b.textContent=b.dataset.label+' ('+num(subCounts[i])+')'});
  keys.forEach((k,j)=>{
   const n=matched.length;
   const total=!wanted[j]?n:[...counts[j].values()].reduce((s,v)=>s+v,0);
   $(k).innerHTML=opt('',lists[k]+' ('+num(j===2?levelTotal:total)+')')+options[j].map(v=>opt(v,v+' ('+num(counts[j].get(v)||0)+')',v===wanted[j])).join('');
   $(k).classList.toggle('used',!!wanted[j]);
  });
  $('groupValue').textContent=currentGroup<0?'All groups ('+num(groupCounts.filter(Boolean).length)+')':groups[currentGroup].name+' ('+num(groupCounts[currentGroup])+')';
  $('group').classList.toggle('used',currentGroup>=0);
  $('allTime').textContent='All time ('+num(all)+')';$('unknown').textContent='Undated ('+num(undated)+')';
  drawTime();reorder();
 }
 function drawTime(){
  chosen($('allTime'),time==='all');chosen($('unknown'),time==='unknown');
  for(const [id,v] of [['lower',lo],['upper',hi]]){
   $(id).max=last;$(id).value=v;$(id).setAttribute('aria-valuetext',years[v]);
  }
  $('lower').style.zIndex=lo===last?2:0;
  $('from').innerHTML=$('to').innerHTML=years.map((y,i)=>opt(i,y+' ('+num(yearCounts.get(y)||0)+')')).join('');
  $('from').value=lo;$('to').value=hi;
  $('activeRange').style.cssText='left:'+100*lo/last+'%;right:'+100*(last-hi)/last+'%';
  const bins=[],n=window.innerWidth<630?7:14;
  for(let j=0;j<n;j++){
   const start=Math.floor(j*years.length/n),end=Math.floor((j+1)*years.length/n)-1;
   bins.push([start,end,years.slice(start,end+1).reduce((s,y)=>s+(yearCounts.get(y)||0),0)]);
  }
  const max=Math.max(1,...bins.map(b=>b[2]));
  $('histogram').innerHTML=bins.map(([i,j,c],k)=>{
   const label=years[i]+'–'+years[j]+', '+num(c)+' records';
   return '<button class="'+(time==='unknown'||i>hi||j<lo?'out':'')+'" title="'+label+'" aria-label="'+label+'" data-a="'+i+'" data-b="'+j+'" style="left:'+100*(k+.5)/n+'%;--bar:'+100/n+'%;--size:'+(c?Math.max(4,c*71/max):0)+'%"><i data-n="'+num(c)+'"></i></button>';
  }).join('');
  $('ticks').innerHTML=bins.map(([i],k)=>'<span style="left:'+100*(k+.5)/n+'%">'+years[i]+'</span>').join('');
 }
 function setTime(a,v){
  if(a){lo=v;hi=Math.max(v,hi)}else{hi=v;lo=Math.min(lo,v)}
  time='range';drawTime();clearTimeout(timer);timer=setTimeout(changed,100);
 }
 function reorder(anchor=null){
  collapsed=$('consolidate').checked;
  const joined=new Map(), seen=new Set();
  displayed=[];
  for(const i of matched){
   const r=records[i];seen.add(r.g);
   let entry=collapsed?joined.get(r.cmp):null;
   if(entry){entry.items.push(i);if(entry.material!==r.material)entry.material='Various';continue}
   entry={i,items:[i],material:r.material};displayed.push(entry);if(collapsed)joined.set(r.cmp,entry);
  }
  function field(a){
   const r=records[a.i];
   if(sort==='cat')return a.i;
   if(sort==='material')return a.material;
   return r[sort]||groups[r.g][sort]||'';
  }
  if(sort==='cat'){if(sign<0)displayed.reverse()}
  else displayed.sort((a,b)=>sign*cmp(field(a),field(b))||a.i-b.i);
  $('count').innerHTML='<b>'+many(matched.length,'record')+'</b> · '+(collapsed?many(displayed.length,'comparison')+' · ':'')+'<span>'+many(seen.size,'identification group')+'</span>';
  page=anchor==null?0:Math.max(0,Math.floor(displayed.findIndex(a=>a.items.includes(anchor))/size));
  render(anchor);
 }
 function changed(){shared=null;nav.clear();selected=null;refresh()}
 function reset(show=true){
  shared=null;
  clearTimeout(timer);clearTimeout(filterTimer);
  keys.forEach(k=>$(k).value='');$('search').value='';lo=0;hi=last;time='all';view=0;subset=-1;currentGroup=-1;
  sort='cat';sign=1;$('consolidate').checked=true;selected=null;more(false);
  if(show)changed();
 }
 function more(show){$('extra').hidden=!show;$('more').setAttribute('aria-expanded',show)}
 function chooser(){
  const keyword=norm($('groupSearch').value);
  let n=0,buttons=optButton(-1,'All groups','',groupCounts.reduce((a,b)=>a+b,0));
  function optButton(i,title,hint,count){
   return '<button data-g="'+i+'" aria-pressed="'+(currentGroup===i)+'"><b>'+num(count)+'</b>'+html(title)+'<small>'+html(hint)+'</small></button>';
  }
  for(const i of groupOrder){
   if(!groupCounts[i]&&currentGroup!==i)continue;
   const g=groups[i],hint=[g.family,g.rank,g.qualifier==='None'?'':g.qualifier,g.infraspecificEpithet,g.scientificNameAuthorship].filter(Boolean).join(' · ');
   if(keyword&&!norm(g.name+' '+hint).includes(keyword))continue;
   n++;buttons+=optButton(i,g.scientificName||'Unidentified',hint,groupCounts[i]);
  }
  $('groupTotal').textContent=many(n,'group');$('choices').innerHTML=buttons;
 }

 function listOf(obj){
  return '<dl>'+Object.entries(obj).filter(([k,v])=>v).map(([k,v])=>'<dt>'+html(k)+'</dt><dd>'+html(v)+'</dd>').join('')+'</dl>';
 }
 function museumFields(obj){
  return '<dl>'+Object.entries(obj).filter(([,v])=>v).map(([k,v])=>
   '<div'+(v.length>17?' class="wide"':'')+'><dt>'+html(k)+'</dt><dd>'+html(v)+'</dd></div>'
  ).join('')+'</dl>';
 }
 function changes(r){
  const op=r.op,g=groups[r.g];
  if(!r.change)return '';
  const pairs=Object.entries(r.changes).map(([label,[from,to]])=>'<dt>'+html(label)+'</dt><dd>'+html(from)+' <span class="arrow">→</span> <strong>'+html(to)+'</strong></dd>').join('');
  const name=!op.name||g.name===op.name?'':'<p>'+html(g.name)+' → <strong>'+html(op.name)+'</strong></p>';
  return '<div class="change-note"><h3>'+(r.status!=='Proposed change'?'Proposed ranks only':r.note?.specific?'This record only':'Proposed change')+'</h3>'+name+'<dl>'+pairs+'</dl></div>';
 }
 const dismissReference=installReferenceReader($('list'));
 function report(r,book){
  const g=groups[r.g],o=r.op,n=r.note;
  const tone={'Proposed change':'green','Needs review':'amber','Unresolved':'red','No change':'blue'}[r.status]||'gray';
  const prior=[],seen=new Set();
  function once(text){
   if(!text)return '';
   const key=norm(text);
   if(seen.has(key))return '';
   seen.add(key);return html(text);
  }
  function background(label,text,refs){
   const body=once(text);
   if(body)prior.push('<div class="finding"><h3>'+label+'</h3><p>'+body+book.cite(refs,label)+'</p></div>');
  }
  let block='<section class="report findings"><div class="q"><h3>Name review</h3><span class="chip '+tone+'">'+html(r.status)+'</span>'+
    (o?'<small>'+html(o.confidence)+' confidence</small>':'')+'</div>'+changes(r);
  if(n){
    const refs=Object.fromEntries(Object.entries(n.refs).filter(([k,l])=>!n.specific?.why||n.specific.refs[k]!==l));
    block+='<div class="box new-note"><h3>'+html(n.kind)+'</h3>'+(n.original?'<p><b>Original type name</b> · '+html(n.original)+'</p>':'')+
     '<p>'+once(n.text)+book.cite(refs,n.kind)+'</p></div>';
  }
  if(r.sourceFlag&&!n)block+='<div class="box specific"><h3>'+html(r.sourceFlag)+'</h3><p>'+(r.sourceFlag==='Later type lead'?'The later publisher record adds a possible designation. Check the original series.':'Check this record against the original register.')+'</p></div>';
  if(o){
   if(r.ranks){
    const z=r.ranks;
    if(z.reason&&z.reason!==o.why)block+='<p>'+once(z.reason)+book.cite(z.refs,'Rank assessment')+'</p>';
    block+='<details class="history"><summary>Rank assessment · '+html(z.confidence)+' confidence</summary>'+listOf(z.states)+'</details>';
   }
   if(o.why)block+='<p>'+once(o.why)+book.cite(o.refs,'Name review')+'</p>'+listOf({'Name author':o.author});
   if(r.portion)background('Other records under this name',g.op.why,g.op.refs);
   if(n?.specific)background('Other records under this name',g.op.why,g.op.refs);
   background('Earlier usage',o.history);
   background('Other treatment',o.alternative);
   if(['Needs review','Unresolved'].includes(o.status)){
    const limit=once(o.limit);
    if(limit)block+='<p><b>Next check</b> · '+limit+'</p>';
   }else background('Scope and next check',o.limit);
  }
  if(prior.length)block+='<details class="history"><summary>Research history and scope</summary>'+prior.join('')+'</details>';
  if(n?.related&&catalog.get(n.related)?.length===1){
   const i=catalog.get(n.related)[0];block+='<div class="see-also"><b>Related record</b> <a href="'+html(nav.href(i))+'" data-jump="'+i+'">CM '+html(n.related)+'</a></div>';
  }
  return block+'</section>';
 }
function linkFooter(href,kind,atlas=''){
 return '<div class="rowfoot'+(kind==='group'?' group-footer':'')+'"><a href="'+html(href)+'">Link to '+kind+'</a>'+
   '<span aria-hidden="true">·</span><button type="button" class="copy-url">Copy link</button>'+atlas+'</div>';
}
 const shareNote=document.createElement('div');
 shareNote.className='share-note';shareNote.setAttribute('role','status');document.body.append(shareNote);
 let shareTimer;
 $('list').addEventListener('click',async e=>{
   const button=e.target.closest('button.copy-url');
   if(!button)return;
   const link=button.closest('.rowfoot').querySelector('a');
   const home=location.protocol==='file:'?'https://cmbirds.org/research/herps/taxonomy/':location.origin+location.pathname;
   const url=new URL(link.getAttribute('href'),home);
   try{
     await navigator.clipboard.writeText(url.href);
     clearTimeout(shareTimer);
     shareNote.textContent=url.hash?'Group link copied':'Record link copied';
     shareTimer=setTimeout(()=>shareNote.textContent='',2000);
   }catch{
     window.prompt('Copy this link',url.href);
   }
 });

 // A full comparison needs only one catalogue number. Preserve the exact
 // members when a search or filter has narrowed it.
 const comparisons=new Map();
 for(const r of records){
  if(!comparisons.has(r.cmp))comparisons.set(r.cmp,[]);
  comparisons.get(r.cmp).push(r.i);
 }
 function groupLink(items){
  const full=comparisons.get(records[items[0]].cmp);
  return '#comparison='+(items.length===full.length?[items[0]]:items).map(i=>encodeURIComponent(records[i].cat)).join(',');
 }
 let shared=null;
 function readGroup(){
  if(!location.hash.startsWith('#comparison='))return false;
  let ids;
  try{ids=location.hash.slice(12).split(',').map(c=>catalog.get(decodeURIComponent(c))?.[0])}
  catch{return false}
  const first=records[ids[0]];
  if(!first||ids.some(i=>records[i]?.cmp!==first.cmp))return false;
  if(ids.length===1)ids=comparisons.get(first.cmp);
  if(ids.length<2||new Set(ids).size!==ids.length)return false;
  reset(false);shared=new Set(ids);refresh();render(ids[0]);return true;
 }
 function details(i,items,grouped){
  const r=records[i],g=groups[r.g],book=bibliography(i,D.sources);
  const link='<a class="outlink globe" title="Herps Atlas" aria-label="Open CM '+html(r.cat)+' in the Herps Atlas" target="_blank" rel="noopener noreferrer" href="'+html(atlas(r))+'">%ATLASICON%</a>';
  const gbif=exactLink('https://www.gbif.org/occurrence/'+r.gbif,'GBIF occurrence ↗','occurrence');
  const member=items.length>1?'<div class="member-entry"><h3>Choose a catalogue number</h3><input class="find-number" aria-label="Find in this comparison" type="search" placeholder="'+num(items.length)+' records"><select class="member" aria-label="Catalogue number in this comparison">'+opt('','Group · '+many(items.length,'record'),grouped)+items.map(j=>opt(j,'CM '+records[j].cat,!grouped&&j===i)).join('')+'</select></div>':'';
  return '<div class="comparison-grid"><section class="entry">'+member+(grouped?'':'<div class="museum"><div class="sidehead"><h3>Museum record</h3><span>2026</span></div>'+
    museumFields({'Identification':g.scientificName||'Not supplied','Qualifier':g.identificationQualifier,'Rank':g.taxonRank,'Classification':g.higherClassification,
      'Authorship as filed':g.scientificNameAuthorship,'Previous name':r.previous,'Type status':r.type,'Collected':r.date||r.year||'Undated','Place':[r.region,r.country].filter(Boolean).join(', '),
      'Collector':r.collector,'Field number':r.field,'Other number':r.other,'Count as filed':r.count,'Sex':r.sex,'Life stage':r.stage,'Preparation':r.prep||'Unspecified'})+
    '<button class="plain relatives" data-group="'+r.g+'">All records under this identification ('+num(g.n)+')</button></div>'+
    '<div class="museum"><div class="sidehead"><h3>GBIF interpretation</h3></div>'+museumFields({'Name matched':r.gbifName,'Accepted name':r.gbifAccepted!==r.gbifName?r.gbifAccepted:'','Rank':r.gbifRank,'Classification':[r.gbifClass,r.gbifOrder,r.gbifFamily].filter(Boolean).join(' · ')})+gbif+'</div>'+
    '<div class="museum"><div class="sidehead"><h3>Later CM release</h3><span>18 Dec 2026</span></div><p>'+html(r.laterName||'No name supplied')+'</p></div>')+'</section>'+report(r,book)+'</div>'+book.works()+
    (grouped?linkFooter(groupLink(items),'group'):linkFooter(nav.href(i),'record',link)+nav.related(i));
 }
 const entry=d=>displayed[Number(d.dataset.slot)];
 function member(d,i,chosen=false){
  dismissReference();
  const a=entry(d);
  const grouped=a.items.length>1&&!chosen;
  d.dataset.index=i;
  if(a.items.length>1){
   d.querySelector('.cat').innerHTML=grouped?many(a.items.length,'record')+'<small>CM '+html(records[i].cat)+' …</small>':'CM '+html(records[i].cat)+'<small>'+many(a.items.length,'record')+'</small>';
  }
  d.querySelector('.details').innerHTML=details(i,a.items,grouped);
  const box=d.querySelector('.find-number');
  if(box){
   const sel=d.querySelector('.member');
   box.oninput=()=>{const value=norm(box.value).replace(/^cm\s*/,'');sel.innerHTML=(value?'':opt('','Group · '+many(a.items.length,'record'),grouped))+a.items.filter(j=>norm(records[j].cat).includes(value)).map(j=>opt(j,'CM '+records[j].cat,!grouped&&j===i)).join('');sel.size=Math.min(5,Math.max(2,sel.length))};
   box.onkeydown=e=>{if(e.key==='Enter'&&sel.length)choose(sel.options[0].value)};
   const choose=value=>{
    if(value===''){member(d,a.i);openGroup(a.items)}
    else{selected=+value;member(d,selected,true);nav.select(selected)}
    d.querySelector('.member').focus()};
   sel.onchange=()=>choose(sel.value);
  }
 }
 function render(anchor=null){
  dismissReference();
  $('expand').textContent='Expand page';
  const start=page*size,end=Math.min(displayed.length,start+size),pages=Math.ceil(displayed.length/size);
  const pager=pages?'<span class="range">'+num(start+1)+'–'+num(end)+' of '+num(displayed.length)+'</span><button aria-label="Previous page" data-page="-1" '+(page?'':'disabled')+'>‹</button><select aria-label="Page">'+Array.from({length:pages},(_,j)=>opt(j,'Page '+num(j+1),j===page)).join('')+'</select><button aria-label="Next page" data-page="1" '+(page+1>=pages?'disabled':'')+'>›</button>':'';
  $('navTop').innerHTML=$('navBottom').innerHTML=pager;
  $('empty').hidden=!!pages;
  for(const b of sorters){b.dataset.label??=b.textContent;const on=b.dataset.sort===sort;chosen(b,on);b.textContent=b.dataset.label+(on?(sign>0?' ↑':' ↓'):'')}
  $('list').innerHTML=displayed.slice(start,end).map((a,n)=>{
   const i=anchor!==null&&a.items.includes(anchor)?anchor:a.i;
   const r=records[i],g=groups[r.g],multi=a.items.length>1;
   const color=r.conflict?'red':r.status==='Proposed change'?'green':r.status==='Needs review'?'amber':r.status==='Unresolved'?'red':r.status==='No change'?'blue':'';
   const cat=multi?many(a.items.length,'record')+'<small>CM '+html(r.cat)+' …</small>':'CM '+html(r.cat)+(r.type==='No type flag'?'':'<em>'+r.type+'</em>');
   const original='<span class="taxon-name">'+html(r.name)+'</span>'+(g.identificationQualifier&&!norm(r.name).includes(norm(g.identificationQualifier).replace(/\.$/,''))?' <small>· '+html(g.identificationQualifier)+'</small>':'');
   return '<details class="record '+color+'" data-comparison="'+r.cmp+'" data-slot="'+(start+n)+'" data-index="'+i+'"><summary><span class="cat">'+cat+'</span><span class="taxon">'+original+'</span><span class="family">'+html(g.family||'—')+'</span><span class="order">'+html(g.order||'—')+'</span><span class="age">'+html(a.material)+'</span><span class="badges"><span class="chip '+(color||'gray')+'">'+html(r.result)+'</span></span><span class="change-level '+(r.change?'':'empty')+'"><b>Proposed change</b>'+html(r.change||'—')+'</span></summary><div class="details"></div></details>';
  }).join('');
  if(anchor!==null){
   const d=$('list').querySelector('[data-index="'+anchor+'"]');
   if(d){member(d,anchor);d.open=true;d.scrollIntoView({block:'start'});if(document.activeElement!==document.body)d.querySelector('summary').focus({preventScroll:true})}
  }
 }
 const nav=specimenLinks({keys:idx,number:i=>records[i].cat,identity:i=>records[i].gbif,describe:i=>records[i].name+' · '+(records[i].year||'undated'),
  show(i){reset(false);$('search').value='CM '+records[i].cat;selected=i;refresh();render(i);return true},reset(){reset(false);refresh()}});
 $('list').addEventListener('toggle',e=>{
  const d=e.target;if(!d.matches('details.record'))return;
  if(!d.open)dismissReference();
  if(d.open&&!d.querySelector('.details').firstChild)member(d,+d.dataset.index);
  if(!d.open){
   d.querySelector('.details').replaceChildren();
   const a=entry(d);
   if(a.items.length>1)d.querySelector('.cat').innerHTML=many(a.items.length,'record')+'<small>CM '+html(records[d.dataset.index].cat)+' …</small>';
  }
 },true);
 const clearRecord=nav.clear;
 nav.clear=()=>{
  clearRecord();
  if(location.hash.startsWith('#comparison='))history.replaceState(null,'',location.href.split('#')[0]);
 };
 function openGroup(items,push=true){
  selected=null;
  const url=new URL(location.href);url.search='';url.hash=groupLink(items);
  if(location.href===url.href)return;
  try{history[push?'pushState':'replaceState'](null,'',url.href)}
  catch(error){
   if(location.protocol!=='file:')throw error;
   history[push?'pushState':'replaceState'](null,'',url.hash);
  }
 }
 bindSpecimenRows($('list'),d=>d,{
  select(d,work,push){
   if(d.querySelector('.group-footer'))openGroup(entry(d).items,push);
   else nav.select(selected=+d.dataset.index,work,push);
  },clear:nav.clear
 });
 window.addEventListener('popstate',()=>{
  if(!readGroup()&&shared&&!location.search&&!location.hash)reset();
 });
 $('list').onclick=e=>{
  const a=e.target.closest('[data-jump]'),b=e.target.closest('[data-group]');
  if(a&&!e.ctrlKey&&!e.metaKey){e.preventDefault();nav.select(+a.dataset.jump);nav.read()}
  if(b){reset(false);currentGroup=+b.dataset.group;more(true);changed();$('results').scrollIntoView()}
 };
 function turn(n){nav.clear();selected=null;page=n;render();$('results').scrollIntoView()}
 for(const node of [$('navTop'),$('navBottom')]){
  node.onchange=e=>turn(+e.target.value);node.onclick=e=>{if(e.target.matches('button'))turn(page+Number(e.target.dataset.page))};
 }
 $('expand').onclick=()=>{
  const open=$('expand').textContent==='Expand page';qs('details.record').forEach(d=>d.open=open);
  $('expand').textContent=open?'Collapse page':'Expand page';
 };
 $('back').onclick=()=>{$('search').focus();window.scrollTo(0,0)};
 $('consolidate').onchange=()=>{nav.clear();selected=null;reorder()};
 $('more').onclick=()=>more($('extra').hidden);
 $('clear').onclick=$('emptyReset').onclick=()=>reset();
 tabs.forEach((b,i)=>b.onclick=()=>{view=i;subset=-1;changed()});
 quick.forEach((b,i)=>b.onclick=()=>{subset=subset===i?-1:i;changed()});
 sorters.forEach(b=>b.onclick=()=>{sign=sort===b.dataset.sort?-sign:1;sort=b.dataset.sort;nav.clear();reorder()});
 keys.forEach(k=>$(k).onchange=changed);
 $('search').oninput=()=>{clearTimeout(filterTimer);filterTimer=setTimeout(changed,180)};
 $('search').onkeydown=e=>{if(e.key==='Enter')changed()};
 $('group').addEventListener('click',()=>{$('groupSearch').value='';chooser()});
 $('groupSearch').oninput=chooser;
 $('choices').onclick=e=>{const b=e.target.closest('button');if(b){currentGroup=+b.dataset.g;$('chooser').close();changed()}};
 $('lower').oninput=$('from').onchange=e=>setTime(true,+e.target.value);
 $('upper').oninput=$('to').onchange=e=>setTime(false,+e.target.value);
 $('histogram').onclick=e=>{const b=e.target.closest('button');if(b){lo=+b.dataset.a;hi=+b.dataset.b;time='range';changed()}};
 $('unknown').onclick=()=>{time=time==='unknown'?'all':'unknown';lo=0;hi=last;changed()};
 $('allTime').onclick=()=>{time='all';lo=0;hi=last;changed()};
 window.addEventListener('resize',()=>{if(yearCounts)drawTime()});
 $('reader').hidden=false;$('loading').hidden=true;
 if(!readGroup()&&!nav.read())refresh();
}
load().then(start).catch(e=>{$('loading').hidden=false;$('loading').textContent='The catalogue could not open. '+e.message;console.error(e)});
