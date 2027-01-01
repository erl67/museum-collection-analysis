// The opening lookup has status and use. Resolve these before copying rows to
// the evidence tab so its filters, study details and export agree at every load.
const ok = e => e.status === 'Confirmed' && !['mention only','mention','download'].includes(e.use.toLowerCase());
function prepareCollectionEvidence(works) {
  for (const p of works) {
    for (const e of p.evidence) {
      // Some historical entries confirm the identifier of a passing mention.
      if (e.status === 'Confirmed' && /^(mention|mention only)$/i.test(e.use)) e.status = 'Mention';
    }
    p.attrib = p.credit;
    p.howMany = p.evidence.filter(ok).length;
    p.scope = p.expedition ? 'Expedition fieldwork' :
      p.later?.length && !p.individual ? 'Outside snapshot' :
      p.exact ? 'Articles with specimens' :
      p.individual ? 'Other specimen works' :
      p.contributor_only ? 'Contributor only' :
      p.collection ? 'Collection use' :
      p.evidence.some(e => e.status === 'Mention' || e.use === 'Mention only') ? 'Mention only' :
      'Unconfirmed use';
  }
}

// Contributor scope limits credits. A study without any visible credit still belongs
// to the register until a person or role is selected.
const creditView = (() => {
  const categories = /*ROLE_CATEGORIES*/{};
  const cmnh = r => r.cm && !r.uncertain;
  const groups = r => categories[r.role];
  let everyone = false;
  const visible = r => everyone || cmnh(r);
  const rows = p => p.roles.filter(visible);
  const picker = () => everyone ? 'who' : 'staff';
  const badge = r => r.uncertain ? 'Identity unverified' : cmnh(r) ? 'CMNH' : 'Other credit';

  function roleMenu() {
    // bindMenus supplies the number of matching rows for each paper. A combined
    // credit may contribute to several categories, each only once per paper.
    return {
      label:'All roles', credit:true,
      matches: (r, value) => visible(r) && groups(r).includes(value),
      entries(eligible, matches, weights) {
        const counts = new Map();
        for (const [paper, amount] of weights(eligible)) {
          const found = new Set();
          for (const r of paper.roles) {
            if (!visible(r) || (matches && !matches(r))) continue;
            for (const group of groups(r)) found.add(group);
          }
          for (const group of found) counts.set(group, (counts.get(group) || 0) + amount);
        }
        return [...counts.keys()].sort((a,b) => a.localeCompare(b))
          .map(key => [key, countedLabel(key, counts.get(key))]);
      }
    };
  }

  function personMenu({name,staff,people}) {
    const person = menu('Any contributor', r => visible(r) && !r.uncertain && name(r), everyone ? people : staff);
    return {...person, credit:true};
  }

  function menus(settings) {
    $('contributionFilters').hidden = mode > 1;
    if (mode > 1) return collectionMenus(settings);
    const {notes,sectionLabel} = settings;
    const works = mode === 0;
    $('order').querySelector('[value=cat]').disabled = works;
    $('order').querySelector('[value=new]').disabled = $('order').querySelector('[value=old]').disabled = false;
    bindMenus({
      ...(!works && {byStudy:menu('All studies', e => e.work, slice[0].map(p => [p.id,p.year+' · '+p.title.slice(0,72)]))}),
      [picker()]:personMenu(settings),
      classify:works ? menu('All attribution grades', p => p.credit) : menu('All confidence levels', e => e.status),
      extra:works ? menu('All evidence levels', p => p.later?.length && p.individual ? [p.scope, 'Outside snapshot'] : p.scope) : testMenu('All evidence notes', notes),
      role:roleMenu(),
      use:menu('All uses', works ? workUses : uses),
      section:menu(sectionLabel, works ? sections : e => e.section)
    }, works ? p => p : e => P[e.work]);
  }

  function setScope(all) {
    if (everyone === all) return;
    const person = $(picker()).value, role = $('role').value;
    everyone = all;
    $('cmnhOnly').setAttribute('aria-pressed', String(!all));
    $('allContributors').setAttribute('aria-pressed', String(all));
    cache.clear();
    renderRoster();
    if (mode < 2) {
      // Retain the other filters, then restore a still-compatible person and role.
      $('role').value = '';
      $(picker()).value = '';
      refreshYearFilters();
      menuRows();
      if (person) {
        $(picker()).value = person;
        menuRows();
      }
      if (role) $('role').value = role;
      render();
    }
  }

  function init() {
    document.getElementById('cmnhOnly').onclick = () => setScope(false);
    document.getElementById('allContributors').onclick = () => setScope(true);
    renderRoster();
  }

  // A local disclosure also works when a visitor arrives directly via ?study=.
  // It never changes the underlying table, address, selection or CSV.
  function study(p, all = everyone) {
    if (!p.roles.length) return '';
    const local = p.roles.filter(cmnh), other = p.roles.length - local.length;
    const credits = all ? p.roles : local;
    const button = other ? '<button type="button" class="action" data-credit-work="'+h(p.id)+
      '" aria-expanded="'+all+'" aria-controls="studyCredits">'+
      (all ? 'CMNH only' : 'Show all credits ('+n(p.roles.length)+')')+'</button>' : '';
    const note = !credits.length ? '<p class="muted">No CMNH contribution is documented in these credits.</p>' :
      all && other ? '<p class="muted">Other credits include contributions outside CMNH or without a verified CMNH connection.</p>' : '';
    return '<section class="study-credits"><div class="credit-heading"><h3>People and roles</h3>'+button+
      '</div><div id="studyCredits">'+note+studyCredits(p, credits)+'</div></section>';
  }
  document.addEventListener('click', e => {
    const button = e.target.closest('button[data-credit-work]');
    if (!button) return;
    const p = P[button.dataset.creditWork];
    button.closest('.study-credits').outerHTML = study(p, button.getAttribute('aria-expanded') !== 'true');
    document.querySelector('#details [data-credit-work]').focus({preventScroll:true});
  });

  const categoryText = p => unique(rows(p).flatMap(groups)).join(' | ');
  // Search the public study and its visible credits. Internal release flags,
  // previous grades and research follow-ups stay in the source register.
  const workFields = ['id','year','authors','title','doi','url','citation','online','issue','type',
    'section','taxon','summary','coverage','credit','credit_at','collection_note','scope',
    'sources','evidence','later'];
  const searchable = x => {
    if (!x.roles) return JSON.stringify(x);
    return JSON.stringify([...workFields.map(key => x[key]),rows(x)])+' '+categoryText(x);
  };
  return {menus,personMenu,roleMenu,init,picker,rows,badge,visible,cmnh,groups,study,categoryText,searchable,
    get everyone(){return everyone}, reset:() => setScope(false)};
})();
