// Only reviewed works receive credits. Keep them out of generic object
// spreads in downloads and search, which must honor the active scope.
const unique = values => [...new Set(values.filter(Boolean))];
const cache = new Map();
const birdContributors = (() => {
  const index = /*BIRD_CREDITS*/{};
  for (const p of A) Object.defineProperty(p,'roles',{value:index[p.id]});
  const surname = name => name.replace(/,?\s+(?:Jr|Sr|II|III|IV)\.?$/i,'').split(' ').at(-1);
  const names = unique(A.flatMap(p=>p.roles.filter(r=>!r.uncertain).map(r=>r.name)))
    .sort((a,b)=>surname(a).localeCompare(surname(b),'en') || a.localeCompare(b,'en'));
  const entries = names.map(name=>[name,name]);
  return {staff:entries,people:entries,name:r=>r.name};
})();

function renderRoster() {
  // Only the documented profiles have career material. Other contributors
  // are linked to their individual sources in the study dialog.
  const count = unique(A.flatMap(p=>creditView.rows(p).filter(r=>!r.uncertain).map(r=>r.name))).length;
  $('personLabel').textContent = 'People and roles · '+n(count)+' contributors';
  $('profileNote').textContent = 'The profiles below cover '+$('roster').childElementCount+
    ' people with dated sources. Use the contributor filters to find individual works and credits.';
}

function studyCredits(p, rows) {
  const grouped = new Map();
  for (const r of rows) {
    if (!grouped.has(r.name)) grouped.set(r.name,[]);
    grouped.get(r.name).push(r);
  }
  const note = rows.length === p.roles.length && hasOutsideNote(p)
    ? '<p>'+h(p.ack)+'</p>' : '';
  return note + [...grouped].map(([name,credits])=>{
    const items = credits.map(r=>'<p>'+h(r.role)+' · '+creditView.badge(r)+
      (r.printed?' · Listed as '+h(r.printed):'')+'<small>'+
      anchor(p.publication,r.byline?'Published byline':'Study source')+'</small></p>');
    return '<div class="study-person"><b>'+h(name)+'</b>'+items.join('')+'</div>';
  }).join('');
}

function hasOutsideNote(p) {
  return p.roles.some(r=>!r.byline && !creditView.cmnh(r) && p.ack.includes(r.name.split(' ').at(-1)));
}

function creditNote(p) {
  if (!hasOutsideNote(p) || creditView.everyone) return p.ack;
  const shown = creditView.rows(p).filter(r=>!r.byline);
  return shown.map(r=>r.name+' · '+r.role).join(' | ');
}

function creditFields(p) {
  const rows = creditView.rows(p);
  return {
    people:unique(rows.map(r=>r.name)).join(' | '),
    roles:rows.map(r=>r.name+' – '+r.role).join(' | '),
    role_categories:creditView.categoryText(p)
  };
}

// The full-text index is built lazily. Only the short credit portion needs
// to change on a scope switch, including searches on specimen evidence.
function creditSearch(p) {
  if (!cache.has(p)) cache.set(p,norm([creditNote(p),...Object.values(creditFields(p))].join(' ')));
  return cache.get(p);
}
