// Same reading and return behaviour as the VP mammal review. A source has one
// entry, even if a note and a name assessment cite different pages in it.
function bibliography(index,sources){
 const list=new Map(),esc=html;
 function cite(refs,topic){
  const here=new Map();
  for(const [key,locator] of Object.entries(refs||{})){
   // The guide identifies both collection snapshots once for the whole reader.
   if(key==='ipt'||key==='base21')continue;
   const [title,url,,accessed]=sources[key];
   const id=(key==='gr18'||key==='griff')?'griffin1916':url.replace(/#page=\d+$/i,'');
   if(!list.has(id))list.set(id,{n:list.size+1,title,notes:new Set(),urls:new Map(),dates:new Set()});
   const w=list.get(id);
   w.dates.add(accessed);
   if(!w.urls.has(url))w.urls.set(url,w.urls.size);
   if(!here.has(w))here.set(w,{places:new Set(),parts:new Set()});
   here.get(w).parts.add(w.urls.get(url));
   if(locator){w.notes.add(locator);here.get(w).places.add(locator)}
  }
  return [...here].map(([w,p])=>'<a class="cite" href="#ref-'+index+'-'+w.n+'" aria-expanded="false" aria-controls="ref-preview" aria-label="'+
   esc('Reference '+w.n+' · '+topic+' · '+w.title)+'" data-part="'+[...p.parts].join(' ')+'" data-topic="'+esc(topic)+'" data-where="'+
   esc([...p.places].join(' · '))+'">['+w.n+']</a>').join('');
 }
 function works(){
  if(!list.size)return '';
  return '<section class="works" aria-label="References"><div class="ref-head"><h3>References ('+list.size+')</h3></div><ol>'+[...list.values()].map(w=>{
    const match=w.title.match(/^(.{1,105}?\(\d{4}[a-z]?\))\.?\s+(.+)$/);
    const heading=match?.[1]||w.title;
    const links=[...w.urls].map(([url,j])=>{
     const page=url.match(/(?:#page=|\/page\/)(\d+)/);
     const label=page?'Page '+page[1]:url.includes('doi.org/')?'DOI':url.endsWith('.pdf')?'PDF':'Open source';
     return '<a href="'+esc(url)+'" data-loc="'+j+'" target="_blank" rel="noopener noreferrer" aria-label="'+esc(label+' · '+heading)+'">'+label+'</a>';
    }).join('');
    return '<li class="work" id="ref-'+index+'-'+w.n+'"><span class="refno">['+w.n+']</span><div><div class="refrow"><strong>'+esc(heading)+
     '</strong><button type="button" class="ref-back" hidden>↑ Back to text</button></div>'+
     (match?'<p class="work-title">'+esc(match[2])+'</p>':'')+'<div class="ref-links">'+links+'</div>'+
     '<details class="locators"><summary>Source notes</summary><ul>'+[...w.notes].map(n=>'<li>'+esc(n)+'</li>').join('')+
     '<li>Accessed '+esc([...w.dates].join(', '))+'</li></ul></details></div></li>';
  }).join('')+'</ol></section>';
 }
 return {cite,works};
}

// Delegate interactions to the list so opening a second record, paging or
// switching a grouped specimen cannot attach stale handlers to a citation.
function installReferenceReader(list){
 const tip=document.createElement('aside');
 tip.id='ref-preview';tip.hidden=true;tip.setAttribute('aria-label','Reference preview');
 document.body.append(tip);
 let source=null,timeout,returning=false,touch=false,pinned=false;
 const backTo=new WeakMap();
 const dest=a=>document.getElementById(a.hash.slice(1));
 const links=(a,li)=>a.dataset.part.split(' ').filter(Boolean).map(k=>li.querySelector('[data-loc="'+k+'"]')).filter(Boolean);
 function close(){
   clearTimeout(timeout);
   source?.setAttribute('aria-expanded','false');source=null;tip.hidden=true;pinned=false;
 }
 function later(){if(!pinned){clearTimeout(timeout);timeout=setTimeout(close,240)}}
 function move(){
   if(!source)return;
   if(!source.isConnected||!source.getClientRects().length){close();return}
   const r=source.getBoundingClientRect(),box=tip.getBoundingClientRect(),gap=10;
   if(r.bottom<0||r.top>innerHeight){close();return}
   const top=r.top-box.height-gap;
   tip.style.left=Math.max(gap,Math.min(r.left+r.width/2-box.width/2,innerWidth-box.width-gap))+'px';
   tip.style.top=Math.max(gap,top>=gap?top:Math.min(r.bottom+gap,innerHeight-box.height-gap))+'px';
 }
 function preview(a,pin=false){
   if(returning||!a)return;
   if(source===a){clearTimeout(timeout);pinned||=pin;return}
   close();const li=dest(a);if(!li)return;
   source=a;pinned=pin;
   const title=li.querySelector('.refrow strong').textContent;
   const full=li.querySelector('.work-title')?.textContent||'';
   const parts=links(a,li);
   tip.innerHTML='<button class="preview-close" aria-label="Close reference preview">×</button><strong>'+html(a.textContent+' '+title)+'</strong>'+
     (a.dataset.topic?'<div class="locator">'+html(a.dataset.topic)+'</div>':'')+
     '<p>'+html(a.dataset.where||full)+'</p><div class="ref-actions"><button type="button" class="ref-jump">See reference ↓</button>'+
     (parts.length?exactLink(parts[0].href,parts.length===1?'Open source ↗':'Open first page ↗'):'')+'</div>';
   a.setAttribute('aria-expanded','true');tip.hidden=false;move();
 }
 function restore(a,scroll=true){
   close();if(!a?.isConnected)return;
   returning=true;
   if(scroll){
     for(let n=a.parentElement;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;
     a.scrollIntoView({block:'center'});a.classList.add('returned');setTimeout(()=>a.classList.remove('returned'),1700);
   }
   a.focus({preventScroll:true});returning=false;
 }
 function clear(li){
   li.classList.remove('picked');
   for(const l of li.querySelectorAll('.current-page'))l.classList.remove('current-page');
   li.querySelector('.ref-back').hidden=true;
 }
 function jump(a){
   const li=dest(a);if(!li)return;
   close();li.closest('.works').querySelectorAll('.picked').forEach(clear);
   li.classList.add('picked');backTo.set(li,a);
   for(const u of links(a,li))u.classList.add('current-page');
   const back=li.querySelector('.ref-back');back.hidden=false;
   back.focus({preventScroll:true});li.scrollIntoView({block:'center'});
 }
 list.addEventListener('pointerover',e=>{if(e.pointerType==='mouse')preview(e.target.closest('.cite'))});
 list.addEventListener('pointerout',e=>{if(e.pointerType==='mouse'&&e.target.closest('.cite'))later()});
 list.addEventListener('click',e=>{
   const a=e.target.closest('.cite');
   if(a){
     e.preventDefault();
     if(e.detail&&(touch||e.pointerType==='touch'||matchMedia('(hover:none)').matches)&&!(pinned&&source===a))preview(a,true);
     else jump(a);
   }
   const back=e.target.closest('.ref-back');
   if(back){const li=back.closest('.work');clear(li);restore(backTo.get(li))}
 });
 tip.onpointerenter=()=>clearTimeout(timeout);
 tip.onpointerleave=e=>{if(e.pointerType==='mouse'&&!tip.matches(':focus-within'))later()};
 tip.onclick=e=>{
   if(e.target.closest('.ref-jump')&&source)jump(source);
   if(e.target.closest('.preview-close'))restore(source,false);
 };
 document.addEventListener('pointerdown',e=>{
   touch=['touch','pen'].includes(e.pointerType);
   if(source&&!tip.contains(e.target)&&e.target!==source)close();
 });
 document.addEventListener('focusin',e=>{
   if(e.target.matches('.cite')&&!touch)preview(e.target);
   else if(source&&!tip.contains(e.target)&&e.target!==source)close();
 });
 document.addEventListener('keydown',e=>{
   touch=false;
   if(e.key==='Escape'&&source){e.preventDefault();restore(source,false)}
 });
 window.addEventListener('resize',move);
 window.addEventListener('scroll',()=>{if(source){if(pinned)close();else move()}},{passive:true});
 list.addEventListener('toggle',e=>{if(source&&e.target.contains(source))move()},true);
 return close;
}
