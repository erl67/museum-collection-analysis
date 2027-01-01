// Use the same reviewed works as the first tab. GBIF leads have their own tab.
function plotReviewedYears(works) {
  const counts = Array(last - first + 1).fill(0);
  for (const paper of works) counts[Number(paper.year) - first]++;
  const peak = Math.max(1, ...counts);
  $('hist').innerHTML = counts.map((count, i) => {
    const year = first + i;
    const label = year + ' · ' + countWord(count, 'reviewed work');
    const height = count ? Math.max(3, Math.round(count * 30 / peak)) : 0;
    return '<button type="button" title="' + label + '" aria-label="Select ' + label +
      '" data-do="yr:' + year + '-' + year + '"><i style="height:' + height + 'px"></i></button>';
  }).join('');
  return counts;
}

function showReviewYears(works) {
  for (const [i, button] of Array.from($('hist').children).entries()) {
    const selected = first + i >= lo && first + i <= hi;
    button.classList.toggle('in', selected);
    button.setAttribute('aria-pressed', String(selected));
  }
  $('ylive').textContent = rangeLabel() + ' · ' + countWord(works.length, 'reviewed work') +
    ' · ' + countWord(works.filter(isSpecimenArticle).length, 'article') + ' with confirmed specimen use';
}

function describeAttribution(works, total, exact, grade) {
  $('gradeTotal').textContent = n(total) + ' of ' + countWord(works.length, 'reviewed work');
  const ungraded = works.length - total;
  const scope = exact ? 'Journal articles and museum serials with confirmed specimen use. ' :
    ungraded ? countWord(ungraded, 'work') + (ungraded === 1 ? ' has' : ' have') + ' no attribution grade. ' : '';
  const action = grade ? 'Filtering the list by ' + grade + '.' :
    total ? 'Select a grade to filter the list.' : 'No graded works in this group.';
  $('gradeCaption').textContent = scope + action;
}

// The year and attribution totals stay fixed when a search narrows the table.
function reviewedPageSummary(pageText, matches, total) {
  if (matches === total) return pageText;
  if (!matches) return '0 results from ' + countWord(total, 'reviewed work');
  if (matches <= limit) return n(matches) + ' of ' + countWord(total, 'reviewed work');
  return pageText + ' matches · ' + countWord(total, 'reviewed work') + ' in ' + rangeLabel();
}

// Counts describe the rows a choice would return, ignoring that field's
// current value. Keep the original option values for links and filtering.
const countFormat = new Intl.NumberFormat('en-US');
const countedLabel = (label, count) => label + ' (' + countFormat.format(count) + ')';

function menu(label, read, ordered) {
  return {
    label,
    matches(row, value) {
      const v = read(row);
      return Array.isArray(v) ? v.includes(value) : v === value;
    },
    entries(rows, credit, weights) {
      const counts = new Map();
      function add(key, amount) {
        if (key) counts.set(key, (counts.get(key) || 0) + amount);
      }
      if (this.credit) {
        // Several roles or variant spellings can represent one person on
        // the same study. Count that person once per eligible table row.
        const seen = new Set();
        for (const [paper, amount] of weights(rows)) {
          seen.clear();
          for (const role of paper.roles) {
            if (credit && !credit(role)) continue;
            const key = read(role);
            if (!seen.has(key)) add(key, amount);
            seen.add(key);
          }
        }
      } else {
        for (const row of rows) {
          const v = read(row);
          if (Array.isArray(v)) {
            for (let i = 0; i < v.length; i++) if (v.indexOf(v[i]) === i) add(v[i], 1);
          } else add(v, 1);
        }
      }
      const choices = ordered ? ordered.filter(([key]) => counts.has(key)) :
        pairs([...counts.keys()].sort((a,b) => a.localeCompare(b)));
      return choices.map(([key, text]) => [key, countedLabel(text, counts.get(key))]);
    }
  };
}

// Evaluate overlapping categories together in one pass over eligible rows.
function testMenu(label, tests) {
  const keys = Object.keys(tests), predicates = Object.values(tests);
  return {
    label,
    matches: (row, value) => tests[value](row),
    entries(rows) {
      const counts = Array(keys.length).fill(0);
      for (const row of rows) {
        for (let i = 0; i < predicates.length; i++) if (predicates[i](row)) counts[i]++;
      }
      return keys.flatMap((key, i) => counts[i] ? [[key, countedLabel(key, counts[i])]] : []);
    }
  };
}

const allYearPeople = new Map();
function showMenu(id, field, entries, total, value, unrestricted) {
  const label = countedLabel(field.label, total);
  const previous = $(id);
  let select = previous;
  if (total !== field.total || entries.length !== field.shown.length ||
      entries.some(([key,text], i) => key !== field.shown[i][0] || text !== field.shown[i][1])) {
    if (id === 'who') {
      // Build long lists off the page. Only a complete roster can be reused
      // across changes of year, tab or filter.
      const full = showAll && unrestricted;
      const saved = full && allYearPeople.get(mode);
      select = saved || previous.cloneNode(false);
      if (!saved) {
        options(select, entries, label);
        if (full) allYearPeople.set(mode, select);
      }
      if (previous !== select) {
        select.onchange = previous.onchange;
        previous.replaceWith(select);
      }
    } else {
      options(select, entries, label);
    }
    field.shown = entries;
    field.total = total;
    // These controls change meaning on each tab.
    if (id === 'classify' || id === 'extra') select.setAttribute('aria-label', field.label);
    select.hidden = false;
    select.disabled = !entries.length;
  }
  if (select.value !== value) select.value = value;
}

let menuRows;
function bindMenus(fields, paperOf) {
  const rows = slice[mode], ids = Object.keys(fields);
  for (const id of ['byStudy','staff','who','role','use','section','workType']) {
    if (!fields[id] && $(id)) {
      $(id).hidden = true;
      $(id).value = '';
    }
  }
  let selected, matches;
  // A name, Carnegie affiliation and role must belong to the same credit.
  function credits(active) {
    const keys = active.filter(id => fields[id].credit);
    return keys.length ? r => keys.every(id => fields[id].matches(r, selected[id])) : null;
  }
  function matching(active) {
    if (!active.length) return rows;
    const ordinary = active.filter(id => !fields[id].credit), credit = credits(active);
    return rows.filter(row => ordinary.every(id => fields[id].matches(row, selected[id])) &&
      (!credit || paperOf(row).roles.some(credit)));
  }
  menuRows = preset => {
    // Search, sorting and pagination reuse the last dropdown result.
    if (!preset && selected && ids.every(id => selected[id] === $(id).value)) return matches;
    selected = Object.fromEntries(ids.map(id => [id, preset ? preset[id] || '' : $(id).value]));
    let active = ids.filter(id => selected[id]);
    matches = matching(active);
    if (!matches.length && active.length) {
      // A new date range can retain two options individually but lose their
      // intersection. Keep compatible choices in menu order, starting with study.
      const kept = [];
      for (const id of active) {
        if (matching([...kept, id]).length) kept.push(id);
        else selected[id] = '';
      }
      active = kept;
      matches = matching(active);
    }
    // Share the paper totals between contributor, person and role menus.
    // Each paper has weight one on Reviewed works and its matching row count
    // on Specimen evidence. Discard these maps after this dropdown change.
    const paperTotals = new Map();
    function weights(eligible) {
      if (!paperTotals.has(eligible)) {
        const totals = new Map();
        for (const row of eligible) {
          const paper = paperOf(row);
          totals.set(paper, (totals.get(paper) || 0) + 1);
        }
        paperTotals.set(eligible, totals);
      }
      return paperTotals.get(eligible);
    }
    for (const id of ids) {
      // Ignore this menu's own choice so it stays possible to switch it.
      const field = fields[id], others = active.filter(key => key !== id);
      const eligible = selected[id] ? matching(others) : matches;
      // The fields belong to this tab and date range. Reuse their full
      // counts on reset without rescanning the catalogue.
      const entries = !others.length && field.all ? field.all :
        field.entries(eligible, field.credit && credits(others), weights);
      if (!others.length) field.all = entries;
      showMenu(id, field, entries, eligible.length, selected[id], !others.length);
    }
    return matches;
  };
}

// Paleo and Herps use the same evidence, contributor and occurrence controls.
// Keep catalogue order without traversing every record's history on each input.
function collectionPeriod() {
  if (showAll) return [A, E, Q, X];
  const evidence = E.filter(e => within(P[e.work]));
  const records = new Set(evidence.map(e => e.record));
  return [A.filter(within), evidence, Q.filter(within), X.filter(x => records.has(x[0]))];
}

// In a restricted period, collectionPeriod already excludes unlinked
// occurrences. For all years the reference lookup covers the full register.
const hasReviewedEvidence = x => !!refs[x[0]]?.length;

// Reuse the largest repeat-use list on reset, just as for the people menu.
let allYearRepeats;
function renderRepeatUses(repeat) {
  const box = $('repeat');
  if (showAll && allYearRepeats) {
    if (box !== allYearRepeats) box.replaceWith(allYearRepeats);
    return;
  }
  const next = box.cloneNode(false);
  next.innerHTML = repeat.sort((a,b) => refs[b].length - refs[a].length).map(g => {
    const links = refs[g].filter(e => ok(e) && within(P[e.work])).map(e => act('e:'+e.id,tag(e.work)));
    return '<div>' + catalogue(g) + '<br>' + links.join(' &nbsp; ') + '</div>';
  }).join('');
  box.replaceWith(next);
  if (showAll) allYearRepeats = next;
}

function collectionMenus({staff, people, name, sectionLabel, notes, associations, records}) {
  $('order').querySelector('[value=cat]').disabled = mode !== 1 && mode !== 3;
  $('order').querySelector('[value=new]').disabled = $('order').querySelector('[value=old]').disabled = mode === 3;
  const studies = () => slice[0].map(p => [p.id, p.year + ' · ' + p.title.slice(0,72)]);
  if (mode === 3) {
    bindMenus({
      byStudy: menu('All studies', x => refs[x[0]] ? relevant(x[0]) : null, studies()),
      classify: menu('All Atlas groups', x => x[6]),
      extra: testMenu('All records', records)
    });
  } else if (mode === 2) {
    bindMenus({
      classify: menu('All review stages', q => q.stage),
      extra: menu('All associations', associations)
    });
  } else {
    const works = mode === 0;
    bindMenus({
      ...(!works && {byStudy: menu('All studies', e => e.work, studies())}),
      staff: {...menu('All Carnegie contributors', r => r.cm && name(r), staff), credit:true},
      classify: works ? menu('All attribution grades', p => p.credit) : menu('All confidence levels', e => e.status),
      extra: works ? menu('All evidence levels', p => p.scope) : testMenu('All evidence notes', notes),
      who: {...menu('All people', name, people), credit:true},
      role: {...menu('All roles', r => r.role), credit:true},
      use: menu('All uses', works ? workUses : uses),
      section: menu(sectionLabel, works ? sections : e => e.section)
    }, works ? p => p : e => P[e.work]);
  }
}

// Each work contributes the same use and section choices across many periods.
// Long evidence lists (including the attribution dataset) need only one pass.
function cachedValues(values) {
  const cache = new WeakMap();
  return paper => {
    if (!cache.has(paper)) cache.set(paper, [...new Set(values(paper))]);
    return cache.get(paper);
  };
}
const workUses = cachedValues(p => p.evidence.concat(p.later || []).flatMap(uses));

// Publication years are authoritative. Ignore earlier online dates, later
// issue years, catalogue dates and check dates. Never invent a missing month.
const publicationDates = new WeakMap();
const monthNames = 'January February March April May June July August September October November December'.split(' ');
function publicationDate(paper) {
  if (publicationDates.has(paper)) return publicationDates.get(paper);
  let stamp = 0;
  for (const text of [paper.issue, paper.online, paper.journal]) {
    if (!text) continue;
    const iso = text.match(/^(\d{4})-(\d{2})(?:-(\d{2}))?$/);
    const named = text.match(/^(\d{4}) ([A-Z][a-z]{2})$/);
    if (iso && +iso[1] === +paper.year) {
      stamp = +iso[2] * 100 + Number(iso[3] || 0);
    } else if (named && +named[1] === +paper.year) {
      stamp = (monthNames.findIndex(m => m.startsWith(named[2])) + 1) * 100;
    } else if (text === paper.journal) {
      // Birds has some explicit publication dates in the citation only.
      for (const match of text.matchAll(/\b(?:(\d{1,2}) )?([A-Z][a-z]+) (\d{4})\b/g)) {
        const month = monthNames.indexOf(match[2]) + 1;
        if (month && +match[3] === +paper.year) {
          stamp = month * 100 + Number(match[1] || 0);
          break;
        }
      }
    }
    if (stamp) break;
  }
  publicationDates.set(paper, stamp);
  return stamp;
}

const titleOrder = new Intl.Collator('en', {numeric:true, sensitivity:'base'});
function sortPublications(rows, workOf) {
  const order = $('order').value, note = $('sortNote');
  note.hidden = mode === 3 || (order !== 'old' && order !== 'new');
  if (note.hidden) {
    note.textContent = '';
    return;
  }
  const direction = order === 'old' ? 1 : -1;
  note.textContent = 'Within each year, dated works come first. Ties and year-only works are sorted by title ' +
    (direction === 1 ? 'A–Z.' : 'Z–A.');
  rows.sort((x,y) => {
    const a = workOf(x), b = workOf(y);
    if (a === b) return 0; // Preserve evidence order within a study.
    const years = a.year - b.year;
    if (years) return direction * years;
    const da = publicationDate(a), db = publicationDate(b);
    if (!da || !db) {
      if (da) return -1;
      if (db) return 1;
    }
    return direction * (da - db || titleOrder.compare(a.title,b.title) || titleOrder.compare(a.id,b.id));
  });
}
