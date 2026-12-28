// Embedded in each review. Only catalogue identifiers go into a specimen URL.
function specimenLinks({keys, number, identity, describe, show, reset, birds=false, indexRows}) {
  const compact = value => String(value).toUpperCase().replace(/\s+/g,'').replace(/^([A-Z]*)0+(?=\d)/,'$1');
  // The literature index flags refer to the embedded rows before any sorting or filtering.
  const relatedKeys = new Set(reviewTarget.matches);
  if (reviewTarget.index) {
    if (reviewTarget.index.length !== indexRows?.length) throw new Error('Mismatched review index');
    indexRows.forEach((row,i)=>{
      if (reviewTarget.index[i]==='1') relatedKeys.add(birds ? row[reviewTarget.column] : row[0]+'/'+compact(row[1]));
    });
  }
  function related(key) {
    const cat=birds ? String(number(key)) : compact(number(key));
    const gbif=identity?.(key);
    if (!relatedKeys.has(birds ? cat : gbif+'/'+cat)) return '';
    // The common home link resolves to the current site root, including /birds/
    // on the parent domain, and to the public home from a downloaded reader.
    const home=document.querySelector('#about .projects-home')?.href;
    if (!home) return '';
    const url=new URL(reviewTarget.path,home);
    url.searchParams.set('record',cat);
    if (!birds) url.searchParams.set('gbif',gbif);
    return '<div class="review-links"><a href="'+url.href.replaceAll('&','&amp;')
      +'" target="_blank" rel="noopener noreferrer">'+reviewTarget.label+'</a></div>';
  }
  const fields = ['record','specimen','catalog','catalogue','cat','cm'];
  const repeated = new Set();
  if (identity) {
    const seen = new Set();
    for (const key of keys) {
      const cat = compact(number(key));
      if (seen.has(cat)) repeated.add(cat);
      seen.add(cat);
    }
  }
  function parameters(key, work) {
    const cat = compact(number(key));
    const p = new URLSearchParams({record:cat});
    if (identity && repeated.has(cat)) {
      const id = identity(key);
      p.set(/^\d+$/.test(id) ? 'gbif' : 'id', id);
    }
    if (work) p.set('work', work);
    return p;
  }
  function href(key, work) {
    const p = parameters(key, work);
    const here = new URLSearchParams(location.search);
    for (const field of ['from','to']) if (/^\d{4}$/.test(here.get(field))) p.set(field,here.get(field));
    return '?' + p;
  }
  // URLSearchParams decodes both ?CM%2037 and ?CM+37. Ignore unrelated query flags.
  function bare(p) {
    for (const [k,v] of p) {
      if (!v && /^(?:cm(?:nh)?[\s:-]*)?(?:(?:vp|vertpaleo)[\s:-]*)?[a-z]?\s*\d+[a-z]?$/i.test(k)) return k;
    }
  }
  function current() {
    const p = new URLSearchParams(location.search);
    if (location.hash.startsWith('#specimen=')) return new URLSearchParams(location.hash.slice(1));
    return p;
  }
  function address(params, push=false) {
    const u = new URL(location.href), p = u.searchParams;
    const old = bare(p);
    if (old) p.delete(old);
    for (const field of [...fields,'gbif','id','work']) p.delete(field);
    if (params) {
      p.delete('study');
      for (const [field,value] of params) p.set(field,value);
      u.hash = '';
    } else if (u.hash.startsWith('#specimen=')) u.hash = '';
    if (location.href === u.href) return;
    const method = push ? 'pushState' : 'replaceState';
    try { history[method](null,'',u.href) }
    catch {
      // Browsers can restrict changes to the query portion of a file URL.
      if (location.protocol === 'file:') {
        const hash = params ? '#' + String(params).replace(/^record=/,'specimen=') : '';
        history[method](null,'',location.href.split('#')[0] + hash);
      }
    }
  }

  let active=false, restoring=false, picker;
  function select(key, work, push=true) {
    if (restoring) return;
    active=true;
    address(parameters(key,work),push);
  }
  function clear() {
    if (restoring || !active) return;
    active=false;
    address(null);
  }
  function choose(matches) {
    const dialog=document.createElement('dialog');
    dialog.className='specimen-picker';
    dialog.setAttribute('aria-labelledby','specimen-picker-title');
    const title=document.createElement('h2');
    title.id='specimen-picker-title';
    title.textContent=matches.length?'Choose a specimen':'Specimen not found';
    const note=document.createElement('p');
    note.textContent=matches.length?'More than one record matches this number. Select the one you want to share.':
      'This review has no record matching that link. Check the catalogue number'+(birds?' and its letter prefix':'')+'.';
    dialog.append(title,note);
    for (const key of matches) {
      const a=document.createElement('a');
      a.href=href(key);
      a.textContent='CM '+number(key)+' · '+describe(key);
      a.addEventListener('click',e=>{
        if (e.ctrlKey||e.shiftKey||e.metaKey||e.altKey) return;
        e.preventDefault();
        picker=null;
        dialog.close();
        select(key);
        read();
      });
      dialog.append(a);
    }
    const close=document.createElement('button');
    close.textContent='Close';
    close.onclick=()=>dialog.close();
    dialog.append(close);
    dialog.addEventListener('close',()=>{
      if (picker===dialog) { picker=null; clear() }
      dialog.remove();
    });
    document.body.append(dialog);
    picker=dialog;
    dialog.showModal();
  }
  function read() {
    const p=current(), shortcut=bare(p);
    let raw=fields.map(k=>p.get(k)).find(v=>v!==null) ?? shortcut;
    let id=p.get('gbif') || p.get('id');
    if (raw==null && !p.has('gbif')) return false;
    raw=String(raw??'').trim();
    if (identity && /^CMVP-\d{8,}$/i.test(raw)) {
      id=raw.slice(5);
      raw='';
    }
    const cat=compact(raw.replace(/^CM(?:NH)?[\s:-]*/i,'').replace(/^(VP|VERTPALEO)[\s:-]*/i,''));
    const numericBird=birds && /^\d+$/.test(cat);
    const matches=[];
    if ((cat || id) && cat.length<=32) {
      for (const key of keys) {
        if (id && (!identity || identity(key)!==id)) continue;
        const actual=compact(number(key));
        if (!cat || actual===cat || (numericBird && actual.replace(/^[A-Z]+/,'')===cat)) matches.push(key);
      }
    }
    active=restoring=true;
    try {
      if (matches.length===1) {
        const key=matches[0],work=p.get('work');
        const selected=show(key,work);
        address(parameters(key, selected ? work : null));
      } else choose(matches);
    } finally { restoring=false }
    return true;
  }
  if (typeof window!=='undefined') window.addEventListener('popstate',()=>{
    if (picker) { const previous=picker;picker=null;previous.close() }
    if (location.hash && !location.hash.startsWith('#specimen=')) {
      if (active) clear();
      return; // Existing review sections and historical record hashes have their own handlers.
    }
    if (!read() && active) { active=false; reset() }
  });
  return {href,select,clear,read,related};
}
