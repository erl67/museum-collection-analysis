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
