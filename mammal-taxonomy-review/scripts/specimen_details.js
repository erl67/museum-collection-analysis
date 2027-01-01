// Record data stays in the original arrays. Only reader labels and narrative
// references are expanded here, never the immutable catalogue fields.
function publicText(text){
 return findingText(text)
  .replace(/\b(?:type search|individual record check)\.\s*/i,'')
  .replace(/(?:\s*\()?CMVP-(\d+)\)?/g,(_,key)=>{
   const r=rows[ids.get('cmvp-'+key)];
   return r?' CM '+r[K.cat]:'';
  })
  .replace(/CM\s*(\d+)\s*[,.(·]?\s*(?:holotype\s+)?CM\s*\1\b/gi,(m,n)=>m.includes('holotype')?'Holotype CM '+n:'CM '+n)
  .replace(/CM\s+(\d+)\s+\(\s*\)/g,'CM $1')
  .replace(/\s+([,.;])/g,'$1')
  .replace(/CMI-[0-9a-f]+/gi,'this identification group')
  .replace(/CMVP-[\w-]+/g,'this record')
  .replace(/(?:\s*[·|]\s*)?pending approval\.?/gi,'')
  .replace(/\s{2,}/g,' ').trim();
}
function plainMaterial(value){
 // Only a complete, explicit terminal flag is a cast designation. Preserve
 // ambiguous letters, teeth, counts and sides. Never expand anatomy codes.
 const flag=value.match(/(?:^|;)cast: (YES|NO)$/);
 const material=flag?value.slice(0,flag.index):value;
 const clean=/^[A-Z ,&]+$/.test(material)&&!/\b[A-Z]\b/.test(material)?
   material.slice(0,1)+material.slice(1).toLowerCase():material;
 return [clean,flag?(flag[1]==='YES'?'Cast':'Not a cast'):''].filter(Boolean).join(' · ');
}
function museumFields(i,exact=false){
 const r=rows[i],g=G(r),t=museum(i);
 const geo=['era','period','epoch','stage'].map(k=>str(r,k)).filter(Boolean).join(' · ');
 const friendly=s=>!exact&&s&&s===s.toUpperCase()&&!/[\d/]/.test(s)?
   s.replace(/\b[A-Z]{3,}\b/g,w=>/^(USA|MNH|EXCH|UCMP|CMNH|AMNH|USNM|USGS|BLM|UCLA|UCM|YPM|FMNH)$/.test(w)?w:title(w)).replace(/^NO Data$/,'No Data'):s;
 const locality=exact?place(r):place(r).split(' | ').reverse().map(friendly).join(', ');
 const classification=exact?g.classification:g.classification.split(' | ').map(s=>/^[A-Z]{4,}$/.test(s)?title(s):s).join(' · ');
 const items=[
   ['Original name',g.name||no,true],['Qualifier',g.qualifier],['Classification',classification,true],['Identification',g.wording,true],['Rank',g.rank],
   ['Type label',str(r,'type')||no],[exact?'Preparation':'Material',exact?prep(r)||no:plainMaterial(prep(r))||no,true],
   ['Locality',locality||no,true],['GBIF age',geo||no,true],
   ['Museum epoch',friendly(t[2])],['Museum age or stage',friendly(t[3])],['Rock group',friendly(str(r,'rock'))],
   ['Formation',friendly(str(r,'formation'))],['Member',friendly(str(r,'member'))],['Bed',friendly(str(r,'bed'))],
   ['Field number',str(r,'field')],['Catalogue credit',friendly(str(r,'person'))],['Collected',str(r,'date')||str(r,'event')||r[K.year]||''],
   ['Identified by',str(r,'identified')],['Identified on',str(r,'dateId')],['Identification notes',str(r,'idNote')],['Record notes',str(r,'note')],['Scope',str(r,'scope')]
 ];
 return items.filter(([,v])=>v!==null&&v!==undefined&&v!=='').map(([k,v,wide])=>
   '<div'+(wide||String(v).length>18?' class="wide"':'')+'><dt>'+html(k)+'</dt><dd>'+html(v)+'</dd></div>').join('');
}
function museumEntry(i){
 const r=rows[i],g=G(r);
 return '<div class="museum"><div class="sidehead"><h3>Museum record</h3><span>2024</span></div>'+
   '<dl>'+museumFields(i)+'</dl>'+
   (r[K.warning]?'<p class="hint">The slider uses the GBIF epoch. The museum and GBIF age fields differ.</p>':'')+
   '<button type="button" class="plain wording" data-wording="'+i+'">Show exact wording</button>'+
   (g.n>1?'<button type="button" class="plain relatives" data-gi="'+r[K.gid]+'">View group · '+many(g.n,'record')+'</button>':'')+'</div>';
}
$('list').addEventListener('click',e=>{
 const button=e.target.closest('[data-wording]');
 if(!button)return;
 const box=button.closest('.museum'),exact=box.toggleAttribute('data-exact');
 box.querySelector('dl').innerHTML=museumFields(+button.dataset.wording,exact);
 button.textContent=exact?'Show formatted record':'Show exact wording';
});
function linkFooter(href,kind,atlas=''){
 return '<div class="rowfoot'+(kind==='group'?' group-footer':'')+'"><a href="'+html(href)+'">Link to '+kind+'</a>'+
   '<span aria-hidden="true">·</span><button type="button" class="copy-url">Copy link</button>'+atlas+'</div>';
}
function recordLinks(i){
 const r=rows[i];
 const url=location.protocol==='file:'?r[K.url]:r[K.url].replace('https://cmbirds.org/atlas/','../../../atlas/');
 return linkFooter(specimenNav.href(r),'record',mapLink(url))+specimenNav.related(r);
}
function detail(i){
 const r=rows[i],g=G(r),sid=r[K.sid],cat=r[K.cat],list=members.get(i),notes=individual[sid]||{};
 const book=referenceList(i,publicText),txt=s=>html(publicText(s));
 const main=opinions[g.opinion],f=followups[sid],family=familyStudy.groups[g.id],individualFamily=familyStudy.records[sid];
 const conflict=conflictReview[sid],trace=traceReview[sid],cast=castSources[sid],current=currentFamily[sid];
 const head=[],history=[],related=new Set(),seen=new Set();
 const mark=(refs,heading)=>book.markers(refs,heading);
 const refsFor=o=>o.refs.map(([key,role,loc])=>{
   const p=D.pubs[key];return [key,role,p.url,loc,p.citation,p.doi];
 });
 const one=(value,cls='',marks='',lead='')=>{
    const text=publicText(value),key=norm(text).replace(/[.\s]+$/,'');
    if(!key||seen.has(key))return '';
    seen.add(key);
    return '<p'+(cls?' class="'+cls+'"':'')+'>'+(lead?'<b>'+html(lead)+'</b> ':'')+html(text)+marks+'</p>';
 };
 const table=(data,caption)=>{
   const [columns,...values]=data;
   return '<table><caption>'+txt(caption)+'</caption><thead><tr>'+columns.map(x=>'<th scope="col">'+txt(x)+'</th>').join('')+
    '</tr></thead><tbody>'+values.map(([name,...cells])=>'<tr'+(name===cat||name==='CM '+cat?' class="here"':'')+'><th scope="row">'+txt(name)+'</th>'+
       cells.map(v=>'<td>'+txt(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 };
 const tone=v=>/^(Preferred change|Agreement|Specimen matches|Supported|No change|Published referral|Numbered specimen|Keep period|Family supported)$/.test(v)?'green':
   /^(Proposed change|Name proposal|Synonym proposal|Restore wording)$/.test(v)?'blue':'gold';
 const section=(title,status,style,body,confidence='',cls='',attrs='')=>body?
   '<section class="finding '+cls+'" '+attrs+'><div class="q"><h3>'+html(title)+'</h3>'+
   (status?'<span class="tag '+(style||tone(status))+'">'+txt(status)+'</span>':'')+
   (confidence?'<small>'+txt(confidence)+'</small>':'')+'</div>'+body+'</section>':'';
 const add=(earlier,...args)=>(earlier?history:head).push(section(...args));
 const rankBox=changesList=>'<dl class="change-note">'+changesList.map(([rank,[old,after]])=>
    '<div><dt>'+html(rank)+'</dt><dd><span><small>Recorded</small>'+html(old||no)+'</span><i aria-hidden="true">→</i>'+
    '<span><small>'+(g.preferred?'Preferred':'Proposed')+'</small><strong>'+html(after)+'</strong></span></dd></div>').join('')+'</dl>';
 const change=(old,to,text)=>section('Name review','Proposed change','blue',rankBox([['Family',[old,to]]])+text,main.confidence+' confidence');
 const connect=x=>{for(const id of x?.related||[])if(id!==sid)related.add(id)};
 const specimenLink=id=>{
   const row=rows[ids.get(id.toLowerCase())];
   return '<a href="#'+html(id)+'" title="'+html([original(G(row)),prep(row),place(row)].filter(Boolean).join(' · '))+'">CM '+html(row[K.cat])+'</a>';
 };
 function plate(src,heading,caption,captionHTML=''){
   return '<details class="skull-plate"><summary><img src="'+src+'" alt=""><span><strong>'+html(heading)+'</strong>'+
     '<small>Published illustration · Unconfirmed match</small><b><span>View the illustration</span><span>Close the illustration</span></b></span></summary>'+
     '<figure><img src="'+src+'" alt="'+html(caption)+'"><figcaption>'+html(caption)+captionHTML+'</figcaption></figure></details>';
 }
 const conflictPlate=(caption='')=>plate('data:image/jpeg;base64,'+conflict.plate,'Possible original · '+conflict.model,conflict.caption,caption?' '+caption:'');
 const reading=readingFor(sid,g,book,section,table,fold,change,n=>specimenLink({'12049':'CMVP-1271940812','91677':'CMVP-4455687134'}[n]),conflictPlate,!!list);
 if(reading)head.push(reading);
 const special=!!reading;
 // A specimen opinion or a published identification does not silently replace
 // a group proposal. Only the recorded change index supplies group ranks.
 const rankRows=rankList(g).map(rank=>[rank,changes[g.id][rank]]);
 const scope=g.n>1?'Shared name review · '+many(g.n,'record'):'Name review';
 const audit=g.audit,checks=openTopics(g,sid);
 const priorAdvice=D.independentReview[g.id], revised=D.caseAdvice[g.id], follow=D.caseReview[sid];
 const independent=revised||priorAdvice, account=D.numberReview[sid];
 const reassessed=independent?.scope==='Priority';
 const reviewed=audit?.rank, status=reviewed?'Proposed change':g.status;
 const studyMarks=audit?.refs.length?mark(audit.refs,'Rank assessment'):'';
 const topics=checks.length?'<p class="open-topics"><b>Check'+(g.n>1&&!g.preferenceHeld?' in this group':'')+'</b> · '+html(checks.join(' · '))+'</p>':'';
 const rankNote=one(audit?.note,'note',reviewed?'':studyMarks);
 const rankEvidence=reviewed?one(audit.reason,'',studyMarks):'';
 const trail=audit?fold('Review by rank','<dl class="level-grid">'+Object.entries(audit.assessment).map(([k,v])=>'<dt>'+html(k)+'</dt><dd>'+html(v)+'</dd>').join('')+'</dl><p class="note">“Same in review” means the existing assessment used the same name. “Recorded only” means the assessment gave no independent confirmation. A comparison is a lead to check.</p>'):'';
 const guidance=(o,early=false)=>{
    const different=unique([o.name,o.genus,o.family,o.ord].filter(value=>value&&
      ![g.name,g.label,g.family,g.ord].some(v=>norm(v)===norm(value))));
    return (different.length&&early?'<p class="opinion-values"><b>Placement considered</b> '+different.map(txt).join(' · ')+'</p>':'')+
     one(o.authority,'note','','Authority')+one(o.standing,'note','','Assessment')+one(o.change,'note','','Scope')+one(o.limits,'note')+
     (early&&o.confidence?'<p class="note">Confidence · '+txt(o.confidence)+'</p>':'');
 };
 const groupRefs=refsFor(main);
 const review=g.preferenceHeld?D.intermediateQuestions[g.id]:D.priorityReview[g.id];
 const newMarks=review?mark(review.refs,'Name review'):'';
 const mainMarks=mark(groupRefs,review?'Earlier name assessment':'Name review');
 const suppressGroup=special||!!family;
 if(suppressGroup&&audit)add(false,'Review by rank',g.status,'',topics+rankNote+trail,'','rank-study');
 const typeChecked=cases[sid]&&(cases[sid].result==='Agreement'||f?.result==='Supported');
 const stale=typeChecked&&/(?:remain(?:s)? unchecked|not (?:yet )?(?:checked|traced|examined|verified|consulted)|check (?:the )?(?:original|type number|type description)|verify (?:the )?(?:type|number|description|formation))/i.test(main.evidence);
 const mainClaim=one(main.evidence,'',mainMarks);
 if(!suppressGroup){
   const held=D.separateCheck[sid];
   let body=(rankRows.length?rankBox(rankRows):'')+(review?
     (held?one(held,'next-step','','Specimen exception'):'')+
     one(review.text,'',newMarks,(reassessed?'Earlier evidence · ':'')+review.result+' ·')+(!reassessed?one(held?'Check the crown against figure 5M, the roots and the original label before changing the species or tooth code.':review.action,'next-step','',g.preferred?'Scope and limits':'Recommendation'):'') :stale?
     '<p>'+txt(main.standing)+'. '+txt(main.change)+'.'+mainMarks+'</p>':mainClaim);
   if(audit||held){
     if(reviewed){
       body=rankBox(rankRows)+rankEvidence+topics+rankNote;
       add(true,'Earlier name assessment',g.status,'grey',mainClaim,main.confidence+' confidence','name-study');
     }else body=topics+rankNote+body;
     body+=trail;
   }
   const assessment=D.priorAssessments[g.id];
   if(assessment&&!held)add(true,'Earlier recommendation',assessment.result,'grey',
      one(assessment.text,'',mark(assessment.refs,'Earlier recommendation'))+one(assessment.action,'next-step','','Suggested at that time'),'','name-study');
   const priorReview=D.lastQuestions[g.id];
   if(priorReview&&!held)add(true,'Previous assessment',priorReview.result,'grey',
      one(priorReview.text,'',mark(priorReview.refs,'Previous assessment'))+one(priorReview.action,'next-step','','Earlier recommendation'),'','name-study');
   const recent=D.recentQuestions[g.id];
   if(recent&&!held)add(true,'Prior findings',recent.result,'grey',
      one(recent.text,'',mark(recent.refs,'Prior findings'))+one(recent.action,'next-step','','Earlier recommendation'),'','name-study');
   const interim=D.intermediateQuestions[g.id];
   if(interim&&!held)add(true,'Earlier comparison',interim.result,'grey',
      one(interim.text,'',mark(interim.refs,'Earlier comparison'))+one(interim.action,'next-step','','Earlier recommendation'),'','name-study');
   const earlier=D.previousQuestions[g.id];
   if(earlier)add(true,'Previous comparison',earlier.result,'grey',
      one(earlier.text,'',mark(earlier.refs,'Previous comparison'))+one(earlier.action,'next-step','','Earlier recommendation'),'','name-study');
   if(!reviewed&&(stale||review))add(true,'Earlier name assessment',main.standing,'grey',mainClaim,'','name-study');
   const revised=!reviewed&&rankRows.some(([key])=>['Genus','Species','Subspecies'].includes(key))&&main.name&&norm(main.name)!==norm(g.name);
   if(revised&&main.name.includes(' '))body='<p class="proposed-taxon"><b>'+(held?'Group proposal only':g.preferred?'Preferred name':'Proposed name')+'</b> <i>'+txt(main.name)+'</i></p>'+body;
   const historyNote=one(g.history,'note','','Name history');
   const extra=guidance(main,!rankRows.length);
   body+=(g.preferred?'<p class="note">This review favors the change at the '+txt(rankRows[0][0].toLowerCase())+' level only. The museum record and any qualifiers are unchanged.</p>':'')+
         (g.subset?'<p class="note">Only the 62 listed Montana specimens are included.</p>':g.n>1&&!held?'<p class="note">Applies to the identification shared by '+many(g.n,'record')+'.</p>':'')+
         fold('Scope and name history',historyNote+extra);
   add(false,'Name review',status,'',body,reviewed?audit.confidence+' confidence for '+audit.rank.toLowerCase()+' only · '+g.status+' overall':review?review.title:main.confidence?main.confidence+' confidence':'','name-study');
 }else{
   add(true,scope,g.status,'',mainClaim+one(g.history,'note','','Name history')+guidance(main,false),main.confidence+' confidence','name-study');
 }
 if(revised&&priorAdvice)add(true,'Previous rank recommendation',priorAdvice.rating,'grey',
   one(priorAdvice.text,'',mark(priorAdvice.refs,'Previous rank recommendation'))+
   one(priorAdvice.action,'next-step','','Earlier check'),priorAdvice.confidence+' confidence','earlier-study');
 if(independent){
   const x=independent, current=x.scope==='Rank only'||x.scope==='Earlier proposal'||reassessed;
   if(reassessed)add(true,'Earlier recommendation for this proposal',review.title,'grey',
      one(review.action,'next-step',mark(review.refs,'Earlier recommendation for this proposal'),'Previous advice'),'','earlier-study');
   add(false,current?'Independent recommendation':'Further name research',x.rating,x.rating==='Recommend adoption'?'blue':'gold',
     one(x.text,'',mark(x.refs,current?'Independent recommendation':'Further name research'))+
     one(x.action,'next-step','',current?'Scope and limits':'Next check'),
     current?x.confidence+' confidence · Pending · '+many(g.n,'record'):'Group evidence','assessment-study');
 }
 if(account)add(false,'Published number',account.result,'',one(account.text,'',mark(account.refs,'Published number'))+
    one(account.action,'next-step','','Next check'),'CM '+cat+' only','number-study');
 if(follow)add(false,'Specimen follow-up',follow.result,'',one(follow.text,'',mark(follow.refs,'Specimen follow-up'))+
    one(follow.action,'next-step','','Scope and next check'),'CM '+cat+' only','follow-study');
 const specific=D.recordChecks[sid];
 if(specific)add(false,'Specimen comparison',specific.result,'',one(specific.text,'',mark(specific.refs,'Specimen comparison'))+
     one(specific.action,'next-step','','Next check'),'','record-study');
 const earlierCheck=D.previousRecords[sid];
 if(earlierCheck)add(true,'Earlier specimen comparison',earlierCheck.result,'grey',
     one(earlierCheck.text,'',mark(earlierCheck.refs,'Earlier specimen comparison'))+
     one(earlierCheck.action,'next-step','','Earlier recommendation'),'','record-study');
 const noteRefs=(op,label,alternative)=>{
   const o=opinions[op],citations=mark(refsFor(o),label);
   const vs=alternative?main:{name:g.name,family:g.family,ord:g.ord,genus:g.label};
   const values=[['Family','family'],['Order','ord'],['Genus','genus'],['Name','name']].filter(([,k])=>o[k]&&norm(o[k])!==norm(vs[k]));
   const diff=values.map(([l,k])=>'<b>'+l+'</b> '+txt(o[k])).join(' · ');
   const finding=one(o.evidence,'',citations);
   return (diff?'<p class="opinion-values">'+diff+(finding?'':citations)+'</p>':'')+finding+guidance(o,false)+
     (o.confidence?'<p class="note">Confidence · '+txt(o.confidence)+'</p>':'');
 };
 for(const op of notes.limited||[]){
   const limited=noteRefs(op,'Individual assessment',false);
   add(special||!!conflict||!!trace||!!current?.proposed,'Individual assessment','Specimen only','grey',limited,'','specific-opinion');
 }
 const viewpoints=one(g.conflicts,'note')+g.alt.map(op=>noteRefs(op,'Alternative interpretation',true)).join('');
 if(viewpoints)add(true,'Other interpretations','','',viewpoints,'','alternatives');
 const t=notes.check;
 if(t){
   const relatedRefs=[];
   for(const line of (t.locators||'').split(' | ').filter(Boolean)){
     const m=line.match(/^(CMVP-B\d+-R\d+)\s+(.*)$/s),pub=m&&D.pubs[m[1]];
     if(pub)relatedRefs.push([m[1],'Comparison',pub.url,m[2],pub.citation,pub.doi]);
     else if(line)history.push(one(line,'note'));
   }
   const evidence=one(t.comparison,'',mark(relatedRefs,t.kind))+one(t.usages,'note')+one(t.limits,'note');
   add(true,t.kind,'','',''+evidence);
 }
 const basis=one(notes.basis,'',mainMarks);
 if(basis)add(!!(special||t||family||cases[sid]||f||screen.matches[sid]||currentNames[sid]||detailed[sid]),'Specimen notes','','',basis);

 // A later finding supersedes the display of the *same question* only.
 // Name, type and geological comparisons remain independent.
 if(family){
   const x=individualFamily;
   const primary=x?.position?family.refs.slice(x.position-1,x.position):[];
   const targeted=x?one(x.detail,'',mark(primary,'Individual comparison')):'';
   const rhino=g.id==='CMI-f7e52270e1e71404bafc';
   const dental=rhino?mark([['Schultz (2009)',D.pubs['CMVP-B004-R0034'].url+'#page=4','Anterior teeth and the distinction between the two genera.']],'Dental comparison'):'';
   let body=(x?.proposed?rankBox([[x.level==='Genus'?'Genus':'Genus and species',[original(g),x.proposed]]]):'')+
    (x?.model?'<p><strong>Possible original</strong> · '+txt(x.model)+' · Unconfirmed</p>':'')+
    '<p class="family-context"><b>'+txt(family.title)+'</b>'+mark(family.refs,'Group comparison')+'</p>'+targeted+
    one(family.reason,rhino?'rhino-context':'note',dental)+one(x?.need||family.need,'next-step','','Next check')+
    (x?fold('Group scope',one(family.need,'note')+one(x.basis,'note','','Evidence')):'');
   add(special||!!conflict,'Name review',x?.proposed?'Proposed change':x?.result||'Needs review','',body,
     x?.proposed?'This specimen only':family.category,'family-study');
 }
 function recent(x,isTrace){
   if(!x)return;
   const earlier=special||!isTrace&&!!trace&&!x.proposed;
   let b=(x.proposed?rankBox([['Genus and species',[original(g),x.proposed]]])+one(x.authority,'note','','Authority')+
       one(x.historic,'note','','Historical name'):'')+
     (x.prior_name?'<p class="note"><b>Earlier proposal</b> · <i>'+txt(x.prior_name)+'</i></p>':'')+
     one(x.title,'headline')+one(x.evidence,'',mark(x.refs,x.result))+
     one(x.limitation,'note')+one(x.need,'next-step','','Next check')+
     (x.plate&&!(special&&cat==='3001')?conflictPlate():'')+
     fold('Comparison for CM '+cat,table(x.comparison,'CM '+cat+' · '+x.result));
   add(earlier,x.proposed?'Name review':x.result,x.proposed?'Proposed change':x.confidence,'',b,x.proposed?'This specimen only · '+x.confidence:'',isTrace?'trace-study':'conflict-study');
 }
 recent(conflict,false);recent(trace,true);
 function comparison(x,heading,earlier,cls){
   if(!x)return;
   connect(x);
   const task=x.topic||'';
   const search=excerptSearch.get(x.refs[0]?.[2]);
   const excerpt=search?'<p class="note">Only a public excerpt was checked.'+
     mark([['JSTOR search',search[1],'Search for '+search[0]+'. The visible excerpt may vary.']],'Excerpt search')+'</p>':'';
   const finding=one(x.finding,'',mark(x.refs,task||heading));
   const body=(task?'<p class="headline">'+txt(task)+'</p>':'')+finding+excerpt+
     (x.result==='Index match'?'<p class="note">The Paleobiology Database is an index. The original description still needs checking.</p>':'')+
     one(x.follow,'note','',earlier?'Earlier recommendation':'Implication')+
     one(x.need,'next-step','','Next check')+one(x.notes,'note')+one(x.method,'note','','Method');
   const status=x.result==='Agreement'?'Specimen matches':x.result;
   add(earlier,heading,status,'',body,'',cls,'data-finding="'+html(x.id)+'"');
 }
 for(let step=f;step;step=step.previous){
   comparison(step,step===f?'Type follow-up':'Earlier type follow-up',special||step!==f,'follow-report');
 }
 comparison(cases[sid],'Holotype',special||!!f||!!trace&&trace.result==='Type citation','type-study');
 comparison(ages[sid],'Age review',false,'age-study');
 comparison(companions[sid],'Related record',!!f,'companion-study');

 function archiveInfo(x){
   const archive=catalogueHistory[sid],site=siteContext[sid];
   if(!archive||!(x===verdigre[sid]||x===reinvestigated[sid]))return '';
   let extra=fold('Catalogue history · '+archive[0].slice(0,4)+'–2024',
    '<div class="catalogue-history"><p>'+txt(archive[3])+mark([['Carnegie catalogue · '+archive[0],archive[1],archive[3]]],'First matching export')+'</p>'+
    '<p>First matching export · '+txt(archive[0])+'</p><p>Occurrence ID · '+html(archive[2])+'</p>'+
    (archive[2]!==exportIds[sid]?'<p>2024 occurrence ID · '+html(exportIds[sid])+'</p>':'')+'</div>');
   if(x!==verdigre[sid])return extra;
   if(site)extra+=fold('Quarry index · '+site[0]+(site[3]?' · Name differs':''),
     '<div class="index-entry"><p>Reported at this site · <i>'+txt(site[1])+'</i></p><p>Indexed under · <i>'+txt(site[2])+'</i>'+
     mark([['Paleobiology Database · Verdigre Quarry',site[4],site[0]]],'Quarry index')+'</p>'+
     (site[3]?'<p>'+(site[3]==='recombined as'?'The index places this species in a different genus.':'The index groups these names together. Other authors have separated them.')+'</p>':'')+
     '<p>This comparison concerns the site. Keep the original identification and any uncertainty on this specimen.</p></div>');
   const context=[['Korth on beavers',quarrySources[0],''],['Tedford and colleagues on canids',quarrySources[1],''],
      ['Pronghorn study',ageCaveat[1],''],['Original quarry report',quarrySources[2],'']];
   return extra+fold('Why the age still needs review','<div class="age-caveat"><p>'+txt(ageCaveat[3])+mark(context,'Quarry chronology')+'</p></div>');
 }
 function published(p){
   const wider=flag=>flag==='Yes'?' · broader rank':'';
   return fold('Published record and name matches','<div class="public-check">'+
     '<p><b>Carnegie supplied</b> · '+txt(p.published)+mark([['Published data',p.verbatim,'Original wording supplied by Carnegie.']],'Original identification')+'</p>'+
     '<p><b>GBIF Backbone</b> · '+txt(p.parsed)+(p.parsed!==p.backbone?' · listed under '+txt(p.backbone):'')+wider(p.gbHigher)+
     mark([['GBIF name matches',p.url,'Occurrence record and name matches.']],'Name matches')+'</p>'+
     '<p><b>Catalogue of Life</b> · '+txt(p.col)+wider(p.colHigher)+'</p><p>'+txt(p.note)+mark(p.links,'Further comparisons')+'</p>'+
     '<p class="note">No specimen image accompanied the public record. Name matches cannot verify the specimen.</p></div>');
 }
 function study(x,heading,earlier,cls,attr){
   if(!x)return;
   connect(x);
   const refs=x.refs||[],witness=printed[x.id],test=x===tests[sid];
   const topic=x.topic?(!x.scope&&!x.prior&&x.level==='Numbered account'?'Published as ':'')+x.topic:[x.published,x.part].filter(Boolean).join(' · ');
   const labels=unique([x.material,x.scope!=='Age'&&x.scope,x.qualifier]).filter(t=>t&&t!==x.result&&t!==topic);
   let body=one(topic,'headline')+(labels.length?one(labels.join(' · '),'note'):'');
   if(witness)body+='<div class="print-match"><h4>'+(witness[3]==='Possible model'?'Possible original for the cast':'Published account')+'</h4>'+
     '<p><strong>'+txt(witness[0])+'</strong> · <i>'+txt(witness[1])+'</i></p><p>'+txt(witness[2])+'</p><p>'+txt(witness[3])+'</p></div>';
   const citations=mark(refs,heading);
   const claim=one(x.finding,'',citations);
   body+=claim+one(x.context,'note',claim?'':citations);
   if(x===cast){
     if(x.case==='hayden'){
       body+=plate('data:image/webp;base64,'+D.leidyPlate,'Hayden’s skull · ANSP 10656',
        'Joseph Leidy (1869), plate XIII, figures 1–3. The large drawing shows the left side. The Carnegie record describes a right jaw. Other figures show different specimens. Internet Archive scan.');
     }
     if(x.case==='palate')body+='<p>Compare the tooth rows in the lower view.'+mark(refs.slice(0,1),'Published drawing')+'</p>';
     const cmp=D.castComparisons[x.case].map(([name,detail,description])=>[name+(detail?' · '+detail:''),description]);
     body+=fold('Compare the evidence ('+cmp.length+')',dl(cmp));
   }
   if(test||x===focused[sid]){
     const [caption,fields,values,note]=(test?testTables:comparisons)[x.case];
     if(test&&x.case==='frick')body+=plate('data:image/webp;base64,'+D.publishedSkull,'Possible model · AMNH 18253',
        'W. D. Matthew (1924), Third contribution to the Snake Creek fauna, p. 97, figure 17. Bulletin of the American Museum of Natural History 50. Internet Archive scan. No photograph of CM 11748 was available for comparison. Do not measure from this image.');
     body+=fold(caption,table([fields,...values],caption)+one(note,'note')+
       (!test&&x.case==='camel'?one(D.camelRegion,'note','','Regional comparison'):''));
   }
   body+=one(x.follow,'implication','',earlier?'Earlier recommendation':'Implication')+one(x.need,'next-step','','Next check')+
       one(x.limit,'note')+archiveInfo(x);
   if(x===detailed[sid]){
     body+=published(publicNames[sid])+(x.opinions.length?'<p class="note">Paleobiology Database opinions · '+html(x.opinions.join(', '))+'</p>':'');
   }
   if(!body)body='<p>'+txt(x.level||x.result)+citations+'</p>';
   if(!body.includes('<!--cite:')&&citations)body+='<p class="note">Evidence '+citations+'</p>';
   add(earlier,heading,x.result,'',body,x===cast?'Unconfirmed':'',cls,'data-'+attr+'="'+html(x.id)+'"');
 }
 const detailedWork=[cast,investigations[sid],tests[sid],focused[sid],detailed[sid]].filter(Boolean);
 const latest=detailedWork[0];
 const nameFinding=currentNames[sid];
 study(cast,'Cast source',false,'cast-source','evidence');
 study(investigations[sid],'Specimen findings',latest!==investigations[sid],'evidence-note','evidence');
 study(tests[sid],'Specimen comparison',latest!==tests[sid],'test-study','study');
 study(focused[sid],'Published comparison',latest!==focused[sid],'focus-study','study');
 study(detailed[sid],'Detailed comparison',latest!==detailed[sid],'detail-study','detail');
 for(const x of [nameFinding,further[sid],revisit[sid]].filter((x,i,arr)=>x&&arr.indexOf(x)===i)){
   const earlier=x!==nameFinding||!!latest&&!(x.level==='Numbered account'&&latest.scope==='Age');
   const context=x.scope==='Comparison'?'Catalogue comparison':x.level==='Open conflict'?'Conflicting accounts':x.prior?'Priority finding':x.level;
   study(x,context,earlier,x===nameFinding?'revisit':'previous-record','new');
 }
 study(verdigre[sid],'Verdigre age review',false,'quarry-age','new');
 study(previousQuarry[sid],'Earlier quarry comparison',true,'previous-record','new');
 study(screen.matches[sid],'Specimen check',!!nameFinding||!!latest,'check-entry','check');
 for(const k of comparedBy.get(sid)||[])related.add(k);
 for(const x of mentions.get(sid)||[])related.add(x.sid);
 if(special&&cat==='12048')related.delete('CMVP-1271940812');
 if(special&&cat==='91674')related.delete('CMVP-4455687134');
 const prior=history.filter(Boolean).join('');
 const selected=location.hash.slice(1).toLowerCase(),q=norm(query);
 const earlier=prior&&[selected,q].some(k=>k&&k!==sid.toLowerCase()&&prior.includes('="'+k.toUpperCase()+'"'));
 const relatedList=[...related].filter(k=>k!==sid&&ids.has(k.toLowerCase()));
 const cross=relatedList.length?'<div class="see-also"><b>Related records</b> '+relatedList.map(specimenLink).join(' · ')+'</div>':'';
 const left=list?memberList(list):'<div class="entry">'+museumEntry(i)+'</div>';
 return book.finish('<div class="comparison-grid">'+left+'<div class="findings">'+head.join('')+
   (prior?'<details class="history" '+(earlier?'open':'')+'><summary>Research history and scope</summary>'+
     '<p class="history-guide">These notes document how the conclusions developed. Earlier recommendations may have been revisited.</p>'+prior+'</details>':'')+
    cross+'</div></div>')+(list?linkFooter(groupLink(list),'group'):recordLinks(i));
}
