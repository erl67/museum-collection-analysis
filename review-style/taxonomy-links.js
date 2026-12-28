// Native details toggles are asynchronous. Only a clicked record summary
// (including keyboard activation) represents a choice, never "Expand page".
function bindSpecimenRows(list, row, links) {
  const clicked=new WeakSet();
  list.addEventListener('click',event=>{
    const summary=event.target.closest('details.record > summary');
    if (summary) clicked.add(summary.parentElement);
  });
  list.addEventListener('toggle',event=>{
    const d=event.target;
    if (!clicked.delete(d) || !d.isConnected) return;
    if (d.open) links.select(row(d));
    else {
      const remaining=list.querySelectorAll('details.record[open]');
      if (remaining.length===1) links.select(row(remaining[0]),null,false);
      else links.clear();
    }
  },true);
  document.getElementById('expand').addEventListener('click',links.clear);
}
