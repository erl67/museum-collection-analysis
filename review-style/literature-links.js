// Keep the active study, table filters and date range underneath the dialog.
// Catalogue numbers open this reader. Only the adjacent arrow exits to Atlas.
function literatureLinks({keys, number, identity, describe, birds, overview, comparisons, workOf, compare, returnToStudy}) {
  const info=$('info');
  const routes=specimenLinks({
    keys, number, identity, describe, birds, indexRows:D.ix,
    show(key, work) {
      const evidence=comparisons(key);
      const item=work && evidence.find(e=>workOf(e)===work);
      if (item) { compare(item); return true }
      modal('Specimen review', '<h2>CM '+h(number(key))+'</h2>'+overview(key,evidence)
        +routes.related(key)+share('specimen',routes.href(key)));
    },
    reset() {
      if (!returnToStudy?.()) info.close();
    }
  });
  // A shared link must work outside the reader, including when copied from a file.
  function share(kind,query) {
    const home=location.hostname==='ericlaslo.com' ? 'https://ericlaslo.com/birds/' : 'https://cmbirds.org/';
    const url=new URL(query,home+(birds?'research/literature/':'research/vp/literature/'));
    for (const name of ['from','to']) url.searchParams.delete(name);
    return '<div class="review-share"><button type="button" data-copy-review="'+h(url.href)+'">'
      +'<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>'
      +'Copy '+h(kind)+' link</button><span role="status"></span></div>';
  }
  async function copy(button) {
    const url=button.dataset.copyReview, box=button.parentElement, status=box.querySelector('[role="status"]');
    box.querySelector('input')?.remove();
    status.textContent='';
    try {
      await navigator.clipboard.writeText(url);
      status.textContent='Link copied';
    } catch {
      if (!box.isConnected) return;
      const field=document.createElement('input');
      field.type='text';
      field.readOnly=true;
      field.value=url;
      field.setAttribute('aria-label','Link to share');
      status.textContent='Copy the selected link below.';
      box.append(field);
      field.focus();
      field.select();
    }
  }
  if (typeof window!=='undefined') {
    $('study-index').addEventListener('click', event => {
      const link = event.target.closest('a[href^="?study="]');
      if (!link || event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
      event.preventDefault();
      const id = new URL(link.href).searchParams.get('study');
      if (birds) selectStudy(id);
      else study(P[id]);
    });
    info.addEventListener('close',()=>{ if (!info.open) routes.clear() });
    document.addEventListener('click',event=>{
      if (event.ctrlKey||event.shiftKey||event.metaKey||event.altKey) return;
      const button=event.target.closest('button[data-copy-review]');
      if (button) { copy(button); return }
      const link=event.target.closest('a[data-specimen]');
      if (link) {
        event.preventDefault();
        const key=link.dataset.specimen;
        routes.select(key);
        routes.read();
      } else if (event.target.closest('[data-do^="p:"],[data-do^="q:"]')) routes.clear();
    },true);
  }
  return {
    read:routes.read, select:routes.select, related:routes.related,
    href:routes.href, share,
    link(key,atlas) {
      const label='CM'+h(number(key)), hint='Open '+label+' in the Collection Atlas';
      const jump=atlas ? anchor(atlas,'↗').replace('<a ','<a data-atlas title="'+hint+'" aria-label="'+hint+' (opens in a new tab)" ') : '';
      return '<span class="specimen-pair"><a class="num specimen-route" href="'+h(routes.href(key))+'" data-specimen="'+h(key)
        +'" aria-label="'+label+' specimen review">'+label+'</a>'+jump+'</span>';
    }
  };
}
