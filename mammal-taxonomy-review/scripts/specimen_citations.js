// Each expanded record has an independent bibliography. Never use a specimen name
// or an author's surname as a work identifier. Links retain the source fragments.
function referenceList(i,display){
 const groups=[],keys=new Map(),marks=[];
 const compact=s=>String(s||'').replace(/\s+/g,' ').trim();
 const cleanURL=u=>/^https?:\/\//i.test(u)?u:'';
 const archive=u=>u.match(/^https?:\/\/(?:www\.)?archive\.org\/(?:details|download|stream)\/([^/?#]+)/i)?.[1];
 const aliases=new Map();
 function register(row){
   let [ref,role,url,loc,citation,doi]=row.length===3?[row[0],'',row[1],row[2],row[0],'']:row;
   if(ref==='CMVP-B004-R0009'&&url==='https://www.rhinoresourcecenter.com/pdf_files/133/1337506105.pdf')
     url='https://rhinoresourcecenter.com/library/references/the-evolution-of-perissodactyls/the-history-of-the-rhinocerotoidea/';
   if(ref==='CMVP-B007-R0088')citation='Carnegie Museum of Natural History, Vertebrate Paleontology. Original mammal catalogue and identification records.';
   url=cleanURL(url);doi=compact(doi).replace(/^https?:\/\/(?:dx\.)?doi\.org\//i,'');
   const doiURL=doi?'https://doi.org/'+doi:'';
   const label=display(citation)||display(ref)||'Catalogue record';
   const base=url.replace(/#(?:page=\d+|read|p\d+).*$/i,'');
   const ids=[doiURL,base].filter(Boolean).map(key=>key.replace(/^https?:\/\/(?:dx\.)?doi.org\/(.+)$/i,(_,d)=>'doi:'+d.toLowerCase()));
   // A bound volume is not necessarily one publication. Merge a scan with
   // its article only when the selected record supplies that identification.
   const vol=archive(url);
   if(vol&&/^(?:jstor-|annalsofcarnegie3819carn$|annualreports02instgoog$)/.test(vol))ids.push('ia:'+vol);
   if(/^CMVP-B\d+-R\d+$/.test(ref))ids.push(ref);
   if(label.length>55)ids.push('title:'+norm(label).replace(/\s/g,''));
   if(!ids.length)ids.push('text:'+norm(label));
   if(/^(?:https?:\/\/)?archive\.org\/download\/annalsofcarnegie12carn\/page\//.test(url)&&/Peterson.*1919/i.test(label))ids.push('peterson1919');
   const alias=aliases.get(url);
   if(alias)ids.unshift(alias);
   const existing=unique(ids.map(k=>keys.get(k)));
   let work=existing[0];
   // A later citation can bridge a scan and a DOI first encountered separately.
   for(const old of existing.slice(1)){
     for(const [name,entry] of keys)if(entry===old)keys.set(name,work);
     for(const [u,l] of old.links)if(!work.links.has(u))work.links.set(u,{idx:work.links.size,text:l.text});
     for(const name of ['variants','names'])for(const value of old[name])work[name].add(value);
     for(const [key,note] of old.notes)work.notes.set(key,note);
     if(old.title.length>work.title.length)work.title=old.title;
     if(old.heading)work.heading=old.heading;
     old.merged=work;
   }
   if(!work){
     work={num:groups.length+1,title:label,links:new Map(),notes:new Map(),names:new Set(),variants:new Set()};
     groups.push(work);
   }
   for(const key of ids)if(!keys.has(key))keys.set(key,work);
   const plain=compact(ref);
   const human=!/^(?:CMVP-|[a-z\d_]+$)/.test(plain)&&plain?display(plain):'';
   const author=label.match(/^(.{1,78}?)\s*[\[(]?((?:17|18|19|20)\d{2}[a-z]?)\b/);
   const headline=human|| (author?author[1].replace(/[,(. ]+$/,'')+', '+author[2]:'');
   if(headline)work.names.add(headline);
   if(label.length>work.title.length)work.title=label;
   work.variants.add(label);
   const locator=display(loc),detail=locator===label?'':locator;
   function add(u,caption){
     if(!u)return '';
     const page=u.match(/(?:#page=|\/page\/n?)(\d+)/i);
     const found=compact(caption).match(/(?:^|[, ·(])((?:pp?\.|pages?|figs?\.?|figure|table|plate)\s*[\dixvlc]+[a-z]?(?:[–-]\d+)?)/i);
     let text=u.includes('doi.org/')?'DOI':found?found[1]:page?'Scan '+page[1]:
       archive(u)?'Scanned volume':u.includes('vertnet.org')?'Dataset':u.includes('gbif.org')?'Occurrence':
       /^https?:\/\/(?:www\.)?jstor.org\/action/.test(u)?'Excerpt search':/\.pdf(?:$|[?#])/i.test(u)?'PDF':'Open source';
     if(!work.links.has(u))work.links.set(u,{idx:work.links.size,text});
     return work.links.get(u).idx;
   }
   const link=add(url||doiURL,human+' '+detail);
   if(doiURL&&doiURL!==url)add(doiURL,'DOI');
   const context=display(role);
   const note=detail||human&&human!==label&&human||'';
   if(note&&!work.notes.has(norm(note)))work.notes.set(norm(note),{note,link});
   return {work,url:url||doiURL,context,note};
 }
 function alias(key,urls){
    for(const u of urls)if(u)aliases.set(u,'known:'+key);
 }
 function markers(refs,topic=''){
   // Keep every locator, even when several pages in one paper support a claim.
   if(!refs?.length)return '';
   marks.push({entries:refs.map(register),topic});
   return '<!--cite:'+marks.length+'-->';
 }
 function finish(text){
   const ordered=[];
   function number(work){
     if(!work.order){ordered.push(work);work.order=ordered.length}
     return work.order;
   }
   const detail=text.replace(/<!--cite:(\d+)-->/g,(_,key)=>{
    const {entries,topic}=marks[key-1],byWork=new Map();
    for(const entry of entries){
      let w=entry.work;
      while(w.merged)w=w.merged;
      if(!byWork.has(w))byWork.set(w,[]);
      byWork.get(w).push(entry);
      number(w);
    }
    return [...byWork].sort(([a],[b])=>a.order-b.order).map(([w,items])=>{
      const n=w.order,id='ref-'+i+'-'+n;
      const target=unique(items.map(e=>e.url?String(w.links.get(e.url).idx):'')).join(' ');
      const where=unique(items.map(e=>e.note)).join(' · ');
      const use=topic||items[0].context;
      return '<a class="cite" href="#'+id+'" aria-expanded="false" aria-controls="ref-preview" aria-label="'+
        html('Reference '+n+' · '+w.title.slice(0,130)+(use?' · '+use:''))+'" data-part="'+html(target)+'" data-topic="'+html(use)+'" data-where="'+html(where)+'">['+n+']</a>';
    }).join('');
   });
   // A cited passage may be shared by two assessments whose prose is identical.
   for(const w of groups)if(!w.merged)number(w);
   if(!ordered.length)return detail;
   return detail+'<section class="works" aria-label="References"><div class="ref-head"><h3>References ('+ordered.length+')</h3></div><ol>'+ordered.map(w=>{
      const heading=w.heading||[...w.names].find(t=>/\d{4}/.test(t)&&t.length<84)||[...w.names].find(t=>t.length<80);
      const options=[...w.links.entries()],labels=new Map();
      const links=options.map(([url,l])=>{
        const copies=labels.get(l.text)||0;labels.set(l.text,copies+1);
        let caption=l.text;
        if(copies)caption+= ' ('+(copies+1)+')';
        return '<a href="'+html(url)+'" data-loc="'+l.idx+'" target="_blank" rel="noopener noreferrer" aria-label="'+html(caption+' · '+(heading||w.title.slice(0,100)))+'">'+html(caption)+'</a>';
      }).join('');
      const bodyTitle=heading&&/\d{4}/.test(heading)&&w.title.slice(0,110).includes(heading.match(/\d{4}/)[0])?
          w.title.replace(/^.{1,100}?\b(?:17|18|19|20)\d\d[a-z]?[)., ]+/, ''):w.title;
      const variants=[...w.variants].filter(t=>t!==w.title&&t!==heading&&t.length>55&&!w.title.includes(t));
      const notes=[...w.notes.values()].map(({note,link})=>'<li data-location="'+link+'">'+html(note)+'</li>');
      const more=variants.map(t=>'<li>'+html(t)+'</li>').concat(notes).join('');
      return '<li id="ref-'+i+'-'+w.order+'" class="work"><span class="refno">['+w.order+']</span><div><div class="refrow">'+
       '<strong>'+html(heading||w.title)+'</strong><button class="ref-back" hidden>↑ Back to text</button></div>'+
       (heading&&heading!==w.title&&bodyTitle?'<p class="work-title">'+html(bodyTitle)+'</p>':'')+
       (links?'<div class="ref-links">'+links+'</div>':'')+
       (more?'<details class="locators"><summary>Source notes</summary><ul>'+more+'</ul></details>':'')+'</div></li>';
     }).join('')+'</ol></section>';
 }
 function citedPage(label,title,links,url,where,why){
   const w=register([label,'',url,why,title,'']).work;
   w.heading=label;
   for(const [text,u]of links){
     register([label,'',u,'',title,'']);
     w.links.get(u).text=text;
   }
   return markers([[label,'',url,why,title,'']],where);
 }
 return {markers,finish,citedPage,alias};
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
