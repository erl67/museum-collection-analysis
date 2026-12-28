// Short, edited readings of particularly layered decisions. Their complete
// underlying assessments go through the same history renderer as every row.
// Key by occurrence (or by the original identification for the shared account).
function readingFor(sid,g,book,section,table,details,change,other,plate,grouped){
 const selected=g.id==='CMI-710874269726eb4ab2ea'?4:({
  'CMVP-1271940802':0,'CMVP-1271940756':1,'CMVP-1271931742':2,'CMVP-4455687151':3
 })[sid];
 if(selected==null)return '';
 const pub=n=>D.pubs['CMVP-'+n];
 const tr=n=>traceReview[n].refs;
 const da=tr('CMVP-1271940756'),pe=tr('CMVP-1271931742'),ko=tr('CMVP-4455687151');
 const cf=conflictReview['CMVP-1271931742'],fu=previous['CMVP-1271940802'].refs;
 const work=(label,title,...links)=>({label,title,links});
 const fromPub=(n,label,loc,...more)=>work(label,pub(n).citation,[loc,pub(n).url],...more);
 const sources={
   lucas:fromPub('B006-R3007','Lucas, Foss & Mihlbachler, 2004','Table 1 & discussion'),
   colbert:fromPub('B006-R3009','Colbert, 1938','DOI',['Scanned volume',fu[2][2]]),
   usgs:work('U.S. Geological Survey',fu[0][4],['p. 67',fu[0][2]]),
   emry:fromPub('B002-R2009','Emry, 1975','DOI',['Site photograph',fu[1][2]]),
   burger:fromPub('B002-R0011','Burger, 2026','DOI · p. 32'),
   dawson:work('Dawson, 1966',pub('B002-R0010').citation,...da.slice(0,4).map(([s,u])=>[s.split(', ')[1],u]),['DOI',pub('B002-R0010').url]),
   peterson:work('Peterson, 1920','Description of Diceratherium gregorii, American Museum skull AMNH 12933. DOI 10.5962/p.234838.',
      ['p. 399',pe[1][1]],['p. 417',pe[4][1]],['p. 421',pe[2][1]],['Fig. 12',pe[3][1]],['Plate LIX',cf.refs[1][1]]),
   report:work('Carnegie Institute, 1914','Carnegie Museum annual report, April 1913 to April 1914. Staff accessions and exchanges.',
      ['p. 132',pe[0][1]],['p. 140',cf.refs[3][1]]),
   korth:work('Korth, 2017',pub('B002-R0009').citation,...ko.slice(0,4).map(([,u],j)=>[['p. 61','Fig. 5','Table 9','Fig. 6'][j],u])),
   lydekker:fromPub('B006-R3050','Lydekker, 1885','pp. 63–64'),
   cm:work('Carnegie Museum of Natural History, 2024','Vertebrate Paleontology collection. VertNet release 4.5, 25 September 2024.',['Dataset',da[5][1]])
 };
 const cite=(key,idx,loc,why)=>{
   const {label,title,links}=sources[key];
   book.alias(key,links.map(pair=>pair[1]));
   return book.citedPage(label,title,links,links[idx][1],loc,why);
 };
 const p=t=>'<p>'+t+'</p>',note=t=>'<p class="note">'+t+'</p>';
 const next=t=>'<p class="next-step"><b>What would resolve this?</b> '+t+'</p>';
 const measure=cf.comparison;
 const group=selected===4?rows.filter(r=>G(r)===g).map(r=>({age:str(r,'epoch'),where:place(r).toLowerCase()})):[];
 switch(selected){
 case 0:
  return change('Choeropotamidae','Entelodontidae',
    p('Lucas and colleagues place <i>Brachyhyops</i> among the early entelodonts. That would change the family alone.'+cite('lucas',0,'Table 1 and discussion','The authors compare Brachyhyops with other early members of the family Entelodontidae.'))+
    note('<b>Why the older family appears.</b> Colbert tentatively used <b>Choeropotamidae</b>. It is still useful when searching older catalogues.'+cite('colbert',0,'Discussion of family placement','Colbert’s assignment was provisional. The alternative in the review concerns the family, with the same species name.'))) +
   section('Holotype','Specimen matches','green',
    p('Colbert describes CM 12048 as a nearly complete skull found half a mile north of Wagon Bed Springs. The number and skull agree with the catalogue.'+cite('colbert',1,'Type description and figures 2–4','The account connects this catalogue number with the skull from Beaver Divide.'))) +
   section('Rock unit','Interpretation supported','green',
    p('The best-supported source is the <b>upper part of the Big Sand Draw Sandstone Lentil</b>. The U.S. Geological Survey lists CM 12048 in this sandstone.'+cite('usgs',0,'Page 67 · Fossil locality 11','The entry for section 26 identifies CM 12048 and its rock unit.')+' Emry used a marked photograph of the discovery site to narrow it to the upper part.'+cite('emry',1,'Photograph of the discovery site','The marked location of the Brachyhyops skull places the find in the upper part of the sandstone.'))+
    note('<b>Why the records differed.</b> The catalogue says Wiggins. Colbert used “uppermost Uinta.”'+cite('colbert',1,'Horizon paragraph','This is the older wording for the rocks at the find site. The discrepancy concerned geology.')+' Both descriptions remain part of the record.')+
    note('<b>Nearby specimen.</b> '+other('12049')+' came from south of the springs. The interpretation above applies only to CM 12048.'+cite('emry',0,'Pages 14–15 · Protoreodon','Emry reports the collector’s description for the other skull, half a mile south of the springs.')));
 case 1:
  return change('Ischyromyidae','Eutypomyidae',
   p('Burger lists the genus <i>Janimus</i> in Eutypomyidae. The proposed family follows that classification.'+cite('burger',0,'Page 32 · Genus list','Burger groups Janimus with the Eutypomyidae. The list gives evidence for a family placement.'))) +
   section('Holotype','Specimen matches','green',
    p('Dawson identifies CM 12005 from Myton Pocket as the only known specimen of this species.'+cite('dawson',0,'Page 102 · Type description','The text below table 2 identifies CM 12005 as the sole specimen of this species and gives the locality.')+' Figures 4–6 show its right lower jaw with an incisor and two molars, matching the catalogue.'+cite('dawson',1,'Page 103 · Figures 4–6','These illustrations show the right lower jaw under number CM 12005.'))) +
   section('Tooth measurements','Number in doubt','gold',
    p('Table 2 labels the lower teeth <b>CM 9951</b>.'+cite('dawson',0,'Page 102 · Table 2','The number printed above the measurements differs from the type number immediately below the table.')+' Elsewhere Dawson shows that number on a left upper molar'+cite('dawson',2,'Page 109 · Figure 7','Dawson illustrates CM 9951 as a left upper molar.')+' from a different site near Randlett Point.'+cite('dawson',3,'Page 111 · Table 3 and description','CM 9951 appears with material from northeast of Randlett Point.'))+
    note('The table heading may be a printing error. The measurements remain unassigned.')+
    next('Check Dawson’s measurement notes or measure the jaw again.'));
 case 2:
  return section('Cast source','Strong lead, unconfirmed','gold',
   p('The cast may copy <b>AMNH 12933</b>, a skull at the American Museum of Natural History. W. K. Gregory found it in the Lower Rosebud beds of South Dakota in 1906. His name, the locality and the identification fit the Carnegie record.'+cite('peterson',2,'Pages 421–424 · Type skull','Peterson identifies Gregory as the finder and describes the locality, skull and dimensions.'))+
   plate('Compare the crushed snout and worn teeth with the cast.'+cite('peterson',3,'Page 423 · Figure 12','The top view and discussion show the crushing at the front of the skull.')+' The plate shows the American Museum fossil.'+cite('peterson',4,'Plate LIX · Figures 1–2','Side and underside views of the skull described by Peterson.'))+
   details('Measurements of the possible original',table(measure,'Published measurements of AMNH 12933')+note('Peterson measured the original skull. The Carnegie cast still needs to be measured.'+cite('peterson',2,'Pages 421–424 · Skull measurements','The skull length includes a restored portion of the snout.'))))+
   section('Accession 4985','Item list needed','gold',
   p('The 1914 report lists casts from the American Museum, Yale and Princeton together under Serafino Agostini. It gives no individual fossil numbers.'+cite('report',0,'Page 132 · Staff accessions','This entry connects Agostini and the three institutions with accession 4985. It does not name a skull.'))+
   note('The cast record is dated 1913. Peterson published the species name seven years later.'+cite('peterson',0,'Page 399 · Introduction','Peterson describes permission to study and name American Museum material. There is no cast transfer number.'))+
   details('Why neighboring numbers cannot identify a donor',p('The next cast, CM 3002, lacks a source credit. Peterson compared both Yale and American Museum specimens for that species.'+cite('peterson',1,'Page 417 · Diceratherium annectens','Peterson discusses Yale 10001 and 10004 alongside AMNH 7324.')+' A separate Yale exchange also included two casts without Carnegie numbers.'+cite('report',1,'Page 140 · Accession 4964','The Yale exchange is distinct from the entry for accession 4985.')))+
   next('Look for Gregory, Lower Rosebud or an unnamed skull in the accession list and preparation book. Check the cast base for the original number.'))+
   section('Name review','Unresolved','gold',p('Keep the recorded name until the original skull can be identified and its classification checked.'));
 case 3:
  return section('Tooth position','Lower molar favored','gold',
    p('The catalogue records a <b>right upper</b> first or second molar. Korth lists CM 91674 among three <b>lower</b> molars.'+cite('korth',2,'Pages 63–64 · Referred specimens','Three lower molars are listed for the large form. The catalogue and the paper disagree about jaw position.'))+
    p('Of 29 teeth listed as lower molars across three groups, all 13 marked “right” in the catalogue are recorded there as upper. That pattern suggests a recording problem.'+cite('korth',0,'Pages 61–64 · Tooth notation','The comparison uses Korth’s specimen lists. Uppercase M means an upper molar and lowercase m means a lower molar.')+cite('cm',0,'Catalogue comparison · 29 lower molars','The comparison groups catalogue entries by side and checks their tooth codes against the published lists.'))+
    details('Compare the 29 catalogue entries',table([['Side recorded','Teeth','Catalogue position'],['Right','13','13 upper'],['Left','10','8 lower, 1 upper, 1 unclear'],['Unspecified','6','6 lower']],'Catalogue position of published lower molars')+p('The right-side group also includes '+other('91677')+'.'))+
    next('Inspect the chewing surface, roots and label of CM 91674 before changing the jaw position.'))+
   section('Published figures','Individual tooth unclear','gold',
    p('Only CM 51746 is illustrated.'+cite('korth',1,'Page 62 · Figure 5N','The illustrated lower molar in panel N is CM 51746. It is one of the three specimens in the large form.')+' Table 9 gives pooled measurements'+cite('korth',2,'Page 63 · Table 9','The printed minimum length is larger than the maximum. A shift in the row labels could explain this.')+' and the three points in figure 6 lack specimen numbers.'+cite('korth',3,'Page 64 · Figure 6','The three points above the dividing line in the middle plot cannot be assigned to particular specimens.')))+
   section('Name review','Genus supported','green',p('The paper and catalogue agree on <i>Paradjidaumo</i> for this tooth. “Large” describes its size. Korth left the species unnamed.'+cite('korth',2,'Pages 63–64 · Paradjidaumo sp.','Korth distinguishes a large form without naming a species. This finding applies to the selected specimen.')));
 case 4:
  return section('Name review','Species needs review','gold',
   p('The same name appears on <b>38 catalogue records</b>. Lydekker documents the historical use of <i>commune</i> for French material.'+cite('lydekker',0,'Pages 63–64 · Historical names','Lydekker discusses Filhol’s names and the use of Plesiomeryx. This is evidence of historical usage only.')+' That history alone cannot establish that all 38 records represent one species.')+
   next('Compare associated teeth and check where each specimen was collected, especially the jaws and limb bones from Quercy.'))+
   section('Group comparison','38 separate records','grey',
   p('The catalogue spans three epochs and includes material from Quercy and Saint-Gérand-le-Puy.'+cite('cm',0,'2024 occurrence file · 38 records','Counts use the recorded name Cainotherium commune. The catalogue ages and material differ among individual records.'))+
   table(['Eocene','Oligocene','Miocene'].reduce((a,e)=>{const list=group.filter(r=>r.age.endsWith(e));return a.concat([[e,String(list.length),[...new Set(list.map(r=>r.where.includes('quercy')?'Quercy':'Saint-Gérand-le-Puy'))].join(' and ')]])},[['Recorded epoch','Records','Area']]),'Catalogue ages of the 38 records')+
   note('Some records include bones from several animals. The counts refer to catalogue records.'+(grouped?' Select a CM number to see its own material, locality and age.':'')));
 }
}
