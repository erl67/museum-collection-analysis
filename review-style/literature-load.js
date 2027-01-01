// The manifest is local to this page. Only the works and navigation data are
// required for year totals, filters, credit menus and the first results page.
const Literature = (() => {
  'use strict';
  const inventory = JSON.parse(document.getElementById('literature-files').textContent);
  const {files, count} = inventory;
  const status = document.getElementById('reader-status');
  const label = status.querySelector('span'), retry = status.querySelector('button');
  const loaded = new Set(), pending = new Map();
  const names = prefix => Object.keys(files).filter(k => k.startsWith(prefix)).map(k => k.slice(0,-8));
  const evidence = names('evidence-'), occurrences = names('occurrences-');
  const details = [...evidence, 'records'];
  const catalogue = ['records', ...occurrences];
  const state = {count, related:i => lookup.target.index[i] === '1'};
  let data, lookup, birds, fullRows, ready = false, action = 0;
  let searchedWorks = false, searchedIndex = false, waitingForSearch = false;
  const studies = new Map();

  function address(file) {
    return 'reader/' + file + '?v=' + files[file].slice(0,16);
  }
  function show(text, resume) {
    const dialog = document.getElementById('info');
    (dialog?.open ? dialog : document.body).append(status);
    label.textContent = text;
    retry.hidden = !resume;
    retry.onclick = resume || null;
    status.hidden = false;
  }
  function failed(resume) {
    show('Could not load this part of the review. Check your connection or refresh the page.', resume);
  }
  async function read(key) {
    const file = key + '.json.gz';
    const result = await fetch(address(file), {credentials:'omit', referrerPolicy:'no-referrer'});
    if (!result.ok) throw Error('Unavailable reader file ' + file);
    let bytes = new Uint8Array(await result.arrayBuffer());
    // Some hosts already decode .gz through Content-Encoding.
    if (bytes[0] === 31 && bytes[1] === 139) {
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      bytes = new Uint8Array(await new Response(stream).arrayBuffer());
    }
    if (crypto.subtle) {
      const hash = new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
      const hex = Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('');
      if (hex !== files[file]) throw Error('Stale reader file ' + file);
    }
    return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
  }
  function setup() {
    birds = !!data.birds;
    state.data = data;
    state.target = {...lookup.target};
    fullRows = new Array(count);
    if (birds) {
      const cat = data.fields.indexOf('catalog'), layer = data.fields.indexOf('layer');
      data.ix = lookup.rows.map(([id,value])=>{
        const row = [];
        row[cat] = id;
        row[layer] = value;
        return row;
      });
      for (const [catalog,layer] of Object.entries(lookup.birds))
        data.birds[catalog] = {layer, atlas:'../../atlas/?layer='+layer+'&record='+catalog};
      data.links = lookup.links.map(([output,catalog,confidence])=>({output,catalog,confidence}));
      delete lookup.links;
      delete lookup.birds;
    } else {
      state.target.index = lookup.rows.map(([pos])=>lookup.target.index[pos]).join('');
      data.ix = lookup.rows.map(([,id,cat,layer])=>[id,cat,,,,,layer]);
      data.papers.forEach((paper,i)=>{
        studies.set(paper.id, 'evidence-'+lookup.parts[i]);
        paper.evidence = lookup.evidence[i].map(([id,record,status,use,section,cat])=>({id,record,status,use,section,cat}));
      });
      delete lookup.evidence;
    }
    delete lookup.rows;
  }
  function attach(key, part) {
    if (key.startsWith('evidence-')) {
      if (birds) {
        // Keep existing row identities (relation lists, filters and CSV order).
        part.forEach((row,i)=>Object.assign(data.links[i],row));
      } else {
        for (const [index, fields] of part) {
          Object.assign(data.papers[index],fields);
          if (ready) for (const e of fields.evidence) {
            // Preserve the lookup's distinction between mentions and confirmed use.
            const entry = V[e.id];
            e.status = entry.status;
            Object.assign(entry,e);
          }
        }
      }
    } else {
      for (const [i,row] of part.rows) fullRows[i] = row;
      if (key === 'records') {
        if (birds) Object.assign(data.birds,part.birds);
        else {
          data.aliases = part.aliases;
          data.detail = part.detail;
          data.ix = part.rows.map(([,row])=>row);
          if (ready) {
            for (const row of data.ix) O[row[0]] = row;
            X.length = 0;
            for (const row of data.ix) X.push(row);
            data.ix = X;
          }
        }
      }
    }
  }
  function fetchPart(key) {
    if (loaded.has(key)) return;
    if (!pending.has(key)) {
      const job = read(key).then(part=>{
        attach(key,part);
        loaded.add(key);
      }).finally(()=>pending.delete(key));
      pending.set(key,job);
    }
    return pending.get(key);
  }
  async function requireParts(keys) {
    await Promise.all(keys.map(fetchPart));
    if (fullRows && catalogue.every(key=>loaded.has(key))) {
      if (fullRows.includes(undefined)) throw Error('Incomplete occurrence index');
      if (ready) {
        if (birds) {
          fullRows.forEach((row,i)=>Object.assign(X[i],birdRow(row)));
        } else {
          const extra = [];
          fullRows.forEach((row,i)=>{ if (!O[row[0]]) extra.push([i,row]); });
          state.addOccurrences(extra);
          X.length = 0;
          for (const row of fullRows) X.push(row);
          // In a narrow year range only cited rows are eligible.
          slice[3] = collectionPeriod()[3];
        }
      }
      data.ix = fullRows;
      state.target.index = lookup.target.index;
      fullRows = null;
    }
  }
  // Do not replay an obsolete query or click after a newer action. A failed
  // response is never counted as loaded and can be retried without navigating.
  function wait(keys, text, next) {
    const ticket = ++action;
    if (keys.every(k=>loaded.has(k))) {
      status.hidden = true;
      return false;
    }
    show(text);
    const retryLoad = ()=>{ if (!wait(keys,text,next)) next(); };
    requireParts(keys).then(()=>{
      if (ticket !== action) return;
      status.hidden = true;
      next();
    },()=>{ if (ticket === action) failed(retryLoad); });
    return true;
  }
  state.waitForSearch = () => {
    const query = document.getElementById('term').value.trim();
    const needed = mode < 2 ? details : birds ? catalogue : [];
    if (query && wait(needed, 'Loading searchable records…', ()=>render())) {
      waitingForSearch = true;
      document.getElementById('download').disabled = true;
      document.getElementById('table').setAttribute('aria-busy','true');
      return true;
    }
    if (waitingForSearch) {
      waitingForSearch = false;
      document.getElementById('table').removeAttribute('aria-busy');
      if (!query) { ++action; status.hidden = true; }
    }
    if (!query) return false;
    if (birds && mode < 2 && !searchedWorks) {
      indexBirdSearch();
      searchedWorks = true;
    }
    if (birds && mode >= 2 && !searchedIndex) {
      indexBirdOccurrences();
      searchedIndex = true;
    }
    return false;
  };
  function studyParts(id) {
    return studies.has(id) ? [studies.get(id)] : [];
  }
  function specimenParts(id) {
    const linked = birds ? !!data.birds[id] : !!data.outside[id] || data.ix.some(r=>r[0]===id);
    return linked ? details : [...details, ...occurrences];
  }
  function onClick(event) {
    if (!ready || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const button = event.target.closest('[data-do],[data-specimen],#study-index a[href^="?study="]');
    if (!button) return;
    // Let a pending search finish before acting on a row from the old result.
    if (waitingForSearch && button.closest('#table,#topNav,#bottomNav')) {
      event.preventDefault();
      event.stopImmediatePropagation();
      return;
    }
    const [kind,id] = (button.dataset.do||'').split(':');
    let needed = [];
    if (button.hasAttribute('data-specimen')) needed = specimenParts(button.dataset.specimen);
    else if (kind === 'p') needed = studyParts(id);
    else if (!kind) needed = studyParts(new URL(button.href).searchParams.get('study'));
    else if (kind === 'v' || kind === 'plain' || kind === 'e' || kind === 't' && id === '1') needed = details;
    else if (kind === 'g' || kind === 'i' || kind === 't' && id === '3') needed = catalogue;
    if (wait(needed, 'Loading review details…', ()=>{
      if (button.isConnected) button.click();
    })) {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
  }
  function initialParts() {
    const params = new URLSearchParams(/^#(study|specimen)=/.test(location.hash) ? location.hash.slice(1) : location.search);
    const raw = ['record','specimen','catalog','catalogue','cat','cm'].find(k=>params.has(k));
    const bare = [...params].find(([k,v])=>!v && /\d/.test(k))?.[0];
    if (raw || bare || params.has('gbif')) {
      const cat = (params.get(raw)||bare||'').replace(/^CM(?:NH)?[\s:-]*(?:(?:VP|VERTPALEO|HERPS?)[\s:-]*)?/i,'').toUpperCase();
      const key = params.get('gbif') || params.get('id');
      if (birds) return /^[A-Z]/.test(cat) ? specimenParts(cat) : [...details, ...occurrences];
      if (key) return specimenParts(key);
      if (data.ix.some(r=>r[1]===cat) || Object.values(data.outside).some(r=>r[1]===cat)) return details;
      return [...details, ...occurrences];
    }
    return studyParts(params.get('study'));
  }
  function historyChange(event) {
    if (!ready) return;
    // Back can restore a different study after a hard reload cleared the cache.
    const url = location.href;
    if (wait(initialParts(), 'Loading review details…', () => {
      if (location.href === url) window.dispatchEvent(new PopStateEvent('popstate',{state:event.state}));
    })) event.stopImmediatePropagation();
  }
  async function start() {
    show('Loading reviewed works…');
    try {
      [data,lookup] = await Promise.all([read('works'),read('lookup')]);
      setup();
      await requireParts(initialParts());
      const app = document.createElement('script');
      app.src = address('app.js');
      app.integrity = 'sha256-'+btoa(String.fromCharCode(...files['app.js'].match(/../g).map(x=>parseInt(x,16))));
      app.onload = () => {
        if (!document.body.classList.contains('active')) return failed(()=>location.reload());
        ready = true;
        document.getElementById('guide-open').disabled = false;
        status.hidden = true;
        document.dispatchEvent(new Event('literature-ready'));
      };
      app.onerror = () => failed(()=>location.reload());
      window.addEventListener('click',onClick,true);
      window.addEventListener('popstate',historyChange,true);
      document.body.append(app);
    } catch {
      failed(()=>location.reload());
    }
  }
  queueMicrotask(start);
  return state;
})();
