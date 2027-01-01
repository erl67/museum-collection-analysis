// Reader-only groups. Each array starts with the filter key. Leave the research
// identifiers, per-credit affiliation, source spellings and byline order intact.
const contributors=(()=>{
 const groups=/*NAME_GROUPS*/[];
 const key=new Map(), spellings=new Map();
 for(const group of groups){
  spellings.set(group[0],group);
  for(const name of group)key.set(name,group[0]);
 }
 const primary=name=>key.get(name)||name;
 const note=new Map([
  ['Allen Shaw','includes Alan Shaw']
 ]);
 const label=name=>note.has(name)?name+' ('+note.get(name)+')':name;
 const collator=new Intl.Collator('en',{sensitivity:'base',ignorePunctuation:true});
 const surnames=new Map();
 function family(name){
  if(!surnames.has(name)){
   const plain=name.replace(/,?\s+(?:Jr|Sr|II|III|IV)\.?$/i,'');
   const surname=plain.match(/(?:^|\s)((?:(?:van|von|de|del|den|der|da|dos|di|du|la|le)\s+)*\S+)$/i)[1];
   surnames.set(name,surname);
  }
  return surnames.get(name);
 }
 const compare=(a,b)=>collator.compare(family(a),family(b))||collator.compare(a,b)||a.localeCompare(b,'en');
 function grouped(rows){
  const byName=new Map();
  for(const row of rows){
   const name=primary(row.name);
   if(!byName.has(name))byName.set(name,[]);
   byName.get(name).push(row);
  }
  return [...byName].sort(([a],[b])=>compare(a,b));
 }
 // Sort the grouped roster once. A range change only tests membership.
 const menuNames=unique(A.flatMap(p=>p.roles.map(r=>primary(r.name)))).sort(compare);
 const entries=menuNames.map(name=>[name,label(name)]);
 const menus={staff:entries,people:entries,name:r=>primary(r.name)};
 // Search by either the display name or a spelling recorded in another study.
 function search(row){
  const paper=P[row.work||row.id];
  return paper?unique(creditView.rows(paper).flatMap(r=>spellings.get(primary(r.name))||[r.name])).join(' '):'';
 }
 function credits(p,creditRows=creditView.rows(p)){
  return grouped(creditRows).map(([name,rows])=>{
   // An ambiguous filter spelling does not change a study's attribution.
   const heading=note.has(name)&&rows.every(r=>r.name===rows[0].name)?rows[0].name:name;
   const parts=rows.map(r=>h(r.role)+cond(creditView.badge(r))+
    (r.printed_name ? cond('Printed as '+r.printed_name) : r.name===heading?'':cond('Listed as '+r.name))+
    '<small>'+anchor(r.url||p.url,r.at)+'</small>');
   return '<div class="study-person"><b>'+h(heading)+'</b><p>'+unique(parts).join('</p><p>')+'</p></div>';
  }).join('');
 }
 function roster(){
  const staff=new Set(D.staff.map(primary));
  const people=grouped(D.people).filter(([name])=>creditView.everyone||staff.has(name));
  $('personLabel').textContent='People and roles · '+people.length+' names with career sources';
  $('roster').innerHTML=people.map(([name,rows])=>{
   const items=rows.slice().sort((a,b)=>Number(b.name===name)-Number(a.name===name)).map(r=>
    '<p>'+h(r.section)+cond(r.kind)+(r.name===name?'':cond('Listed as '+r.name))+
    '<br>'+h(r.role)+cond(r.period||[r.start,r.end].filter(Boolean).join('–'))+
    '<small>'+anchor(r.url,r.locator)+'</small></p>');
   const more=items.length-1;
   return '<div><b>'+h(label(name))+'</b>'+items[0]+(more?'<details><summary>'+more+' more '+(more===1?'entry':'entries')+'</summary>'+items.slice(1).join('')+'</details>':'')+'</div>';
  }).join('');
 }
 return {menus,search,credits,roster};
})();
