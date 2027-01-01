// Run via build.py. Self-contained worksheet blocks use only literal HYPERLINK
// arguments. Their rows can be placed in sequence without rewriting formulas.
import { Workbook, SpreadsheetFile, FileBlob } from '@oai/artifact-tool';
import fs from 'node:fs/promises';
const read = async file => JSON.parse(await fs.readFile(file, 'utf8'));
const [mode, block] = process.argv.slice(2);
import {followUp,current,display,selected} from './review_terms.mjs';
const independent=current||mode==='b034';
const byRank=independent||mode==='b033';
const families=byRank||mode==='b032';
const evidence=families||mode==='b031';
const wolves=evidence||mode==='b030';
const montana=wolves||mode==='b029';
const newApprovals=montana||mode==='b028';
const decisionRelease=newApprovals||mode==='b027';
const consolidated = mode==='consolidated'||decisionRelease;
const twentysixth = mode==='b026'||consolidated;
const twentyfifth = twentysixth || mode==='b025';
const twentyfourth = twentyfifth || mode==='b024';
const twentythird = twentyfourth || mode==='b023';
const twentysecond = twentythird || mode==='b022';
const twentyfirst = twentysecond || mode==='b021';
const twentieth = twentyfirst || mode==='b020';
const nineteenth = twentieth || mode==='b019';
const eighteenth = nineteenth || mode==='b018';
const seventeenth = eighteenth || mode==='b017';
const sixteenth = seventeenth || mode==='b016';
const fifteenth = sixteenth || mode==='b015';
const fourteenth = fifteenth || mode==='b014';
const thirteenth = fourteenth || mode==='b013';
const twelfth = thirteenth || mode==='b012';
const eleventh = twelfth || mode==='b011';
const tenth = eleventh || mode==='b010';
const ninth = tenth || mode==='b009';
const integrated = ninth || mode==='b008';
const decisionsTab = ninth?'Decisions':'Curator Review';
const work = followUp ? '.work/B036' : current ? '.work/B035' : independent ? '.work/B034' : byRank ? '.work/B033' : families ? '.work/B032' : evidence ? '.work/B031' : wolves ? '.work/B030' : montana ? '.work/B029' : newApprovals ? '.work/B028' : decisionRelease ? '.work/B027' : consolidated ? '.work/consolidated' : twentysixth ? '.work/B026/excel' : twentyfifth ? '.work/B025/excel' : twentyfourth ? '.work/B024/excel' : twentythird ? '.work/B023/excel' : twentysecond ? '.work/B022/excel' : twentyfirst ? '.work/B021/excel' : twentieth ? '.work/B020/excel' : nineteenth ? '.work/B019/excel' : eighteenth ? '.work/B018/excel' : seventeenth ? '.work/B017/excel' : sixteenth ? '.work/B016/excel' : fifteenth ? '.work/B015/excel' : fourteenth ? '.work/B014/excel' : thirteenth ? '.work/B013/excel' : twelfth ? '.work/B012/excel' : eleventh ? '.work/B011/excel' : tenth ? '.work/B010/excel' : ninth ? '.work/B009/excel' : integrated ? '.work/B008' : '.work';
const cfg = await read(work+'/workbook.json');
const m = await read('summary.json');
const wb = Workbook.create({defaultFont:'Arial'});
const dark='#263C4B', ink='#182B38', blue='#175A94', gold='#84550B', teal='#216762';
const col = n => n<1 ? '' : col(Math.floor((n-1)/26))+String.fromCharCode(65+(n-1)%26);
const font = (color=ink,bold=false,size=10)=>({name:'Arial',size,color,bold});
const linkFont = {...font(blue),underline:'single'};
const hyperlink = (url,label) => '=HYPERLINK("'+url.replaceAll('"','""')+'","'+label.replaceAll('"','""')+'")';
const title = s=>s[0].toUpperCase()+s.slice(1).replaceAll('_',' ');
const dim = (s,r,c,h,w)=>s.getRangeByIndexes(r,c,h,w);
const lead=['catalogue_link','verbatimScientificName','name_genus','name_epithet','museum_family','museum_order',
  'identificationQualifier','third_epithet','identification_id','typeStatus','name_form','scope_note','link_target',
  'higherClassification','taxonRank','scientificName','genus','specificEpithet','infraspecificEpithet','family',
  'order','class','specimen_id','source_row','catalogNumber','gbifID','occurrenceID','preparations','verbatimLocality',
  'formation','earliestEpochOrLowestSeries','recordedBy','verbatimEventDate'];
const ambLead=['catalogue_link','verbatimScientificName','reason','detail','higherClassification','class','scientificName',
    'preparations','identificationQualifier','candidate_id','specimen_id','source_row','catalogNumber','gbifID','occurrenceID','link_target'];
const reviewKeys=['verbatimScientificName','specimen_count','higherClassification','identificationQualifier','wiki_level',
  'identification_id',...cfg.research,'name_form','type_count','museum_order','museum_family','museum_label',
  'name_genus','name_epithet','third_epithet','wiki_query',...cfg.gbif, 'verbatimIdentification','verbatimTaxonRank',
  ...(cfg.extra??[])];
const fields = initial => [...initial,...cfg.header.filter(h=>!initial.includes(h)&&m.distinct[h]),
                                  ...cfg.header.filter(h=>!initial.includes(h)&&!m.distinct[h])];
const specKeys=fields(lead), ambKeys=fields(ambLead);
const active = specKeys.filter(k=>!cfg.header.includes(k)||m.distinct[k]).length;
if (specKeys.slice(active).some(k=>m.distinct[k])) throw Error('Nonempty field outside active range');
const reviewNames={verbatimScientificName:'Original scientific name',specimen_count:'Specimens',
  higherClassification:'Original classification',identificationQualifier:'Identification qualifier',
  wiki_level:'Wikipedia search',taxonRank:'GBIF rank',type_count:'Type records',scientificName:'GBIF scientific name',
  class:'GBIF class',genus:'GBIF genus',family:'GBIF family',order:'GBIF order',specificEpithet:'GBIF specific epithet',
  infraspecificEpithet:'GBIF infraspecific epithet',taxonKey:'GBIF taxon key',acceptedTaxonKey:'GBIF accepted taxon key',
  verbatimTaxonRank:'Verbatim taxon rank',verbatimIdentification:'Verbatim identification',doi:'DOI',
  nature_of_change:'Nature of taxonomic change',wiki_query:'Wikipedia query'};
const commonNames={catalogue_link:'Catalogue number',name_genus:'Genus in name',name_epithet:'Specific epithet in name',
  third_epithet:'Third epithet in name',scope_note:'Scope note',name_form:'Original name form',
  museum_order:'Museum order',museum_family:'Museum family',museum_label:'Final museum label',link_target:'Link opens',
  identification_id:'Identification ID',specimen_id:'Specimen ID',candidate_id:'Candidate ID',source_row:'Source row',
  detail:'Why it needs investigation',reason:'Reason code'};
const special={catalogue_link:16,verbatimScientificName:34, name_genus:22,name_epithet:23,third_epithet:22,
  identificationQualifier:23,higherClassification:53, museum_order:26,museum_family:28, typeStatus:15,
  identification_id:32, candidate_id:32,specimen_id:23,source_row:14, catalogNumber:19,gbifID:17,occurrenceID:37,
  scope_note:42,name_form:28,link_target:20,taxonRank:17,scientificName:54,specificEpithet:23,infraspecificEpithet:25,
  genus:23,family:25,order:22,class:17,preparations:64,verbatimLocality:59,recordedBy:34,detail:57,
  reason:22, specimen_count:14,type_count:14,wiki_level:18,wiki_query:35,doi:32, review_status:20, confidence:17,
  accepted_genus:23, accepted_family:27,accepted_order:24,taxonomic_status:25, supporting_publication:50,
  evidence_summary:64, conflicting_taxonomic_opinions:54,taxonomic_authority:38, museum_label:36,
  bibliographicCitation:74,references:72,issue:56,acceptedScientificName:51, accessRights:45,
  institutionID:35, datasetKey:43, higherGeography:48, nonTaxonomicIssue:55, taxonomicIssue:40,formation:38,
  modified:29,lastInterpreted:30,lastParsed:30,lastCrawled:30};
const width=k=>special[k] ?? (cfg.research.includes(k)?40: Math.min(47,Math.max(21,k.length+6)));
const lookup=new Map(cfg.review.map(v=>[v.identification_id,v]));
const proposedLabels={
  accepted_scientific_name:'Proposed scientific name',accepted_genus:'Proposed genus',
  accepted_family:'Proposed family',accepted_order:'Proposed order',taxonomic_status:'Proposed taxonomic status',
  review_status:'B008 research status',opinion_id:'Group opinion ID',proposal_scope:'Scope of group opinion',
  queue_position:'Queue position',checked_records:'Records checked individually',restricted_records:'Records with separate opinions'
};
const researchWidths={accepted_scientific_name:36,historical_names_and_synonyms:78,nature_of_change:48,
  supporting_publication:76,doi:47,additional_references:98,evidence_summary:90,conflicting_taxonomic_opinions:84,
  review_status:23,opinion_id:25,proposal_scope:83,queue_position:17,checked_records:21,restricted_records:23};
const sheet = (name,keys,tab,review=false,labels=null,widths=null)=>{
  const s=wb.worksheets.add(name);
  s.showGridLines=false; s.tabColor=tab;
  s.freezePanes.freezeRows(1); s.freezePanes.freezeColumns(2);
  const a=dim(s,0,0,1,keys.length);
  a.values=[labels??keys.map(k=>commonNames[k]??(review?((integrated&&proposedLabels[k])||reviewNames[k]||title(k)):k))];
  a.format={rowHeight:35,font:font('#FFFFFF',true),fill:dark,verticalAlignment:'center',
      horizontalAlignment:'center',wrapText:true};
  a.format.borders={insideVertical:{style:'thin',color:'#FFFFFF'}};
  keys.forEach((k,i)=>{dim(s,0,i,1,1).format.columnWidth=widths?.[i]??width(k);});
  return s;
};
function table(s,keys,n,name) {
  const t=s.tables.add('A1:'+col(keys.length)+(n+1),true,name);
  t.style='TableStyleLight1'; t.showBandedRows=false; t.showFilterButton=true;
}
function fillRecords(s,keys,rows,offset,amb=false) {
  const n=rows.length, start=offset+1, w=amb?keys.length:active;
  const a=dim(s,start,0,n,w);
  const data=rows.map(r=>{
    const id=lookup.get(r.identification_id);
    return keys.slice(0,w).map(k=>k==='link_target'?(r.atlas_layer?'Paleo Atlas':'GBIF fallback'):
      k==='catalogue_link'?null:(r[k]??id?.[k])||null);
  });
  for (const k of ['modified','lastParsed','lastCrawled','lastInterpreted','eventDate','verbatimEventDate']) {
    dim(s,start,keys.indexOf(k),n,1).setNumberFormat('@');
  }
  a.values=data;
  a.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:amb?64:36};
  const link=dim(s,start,0,n,1);
  link.formulas=rows.map(r=>[hyperlink(r.catalogue_url,r.catalogNumber)]);
  link.format.font=linkFont;
  link.format.horizontalAlignment='center';
  if(amb) {
    dim(s,start,2,n,1).format={font:font('#7D4D05',true),fill:'#FFF0CF',wrapText:true,verticalAlignment:'center'};
  } else {
    dim(s,start,8,n,1).format.font=font('#224D69');
    for (const [i,r] of rows.entries()) {
      const lines=Math.max(2,Math.ceil((r.preparations||'').length/50),Math.ceil((r.scientificName||'').length/43),
        Math.ceil((r.higherClassification||'').length/40),Math.ceil((r.verbatimLocality||'').length/44),
        Math.ceil((r.scope_note||'').length/31));
      if(lines>2) dim(s,start+i,0,1,1).format.rowHeight=lines*16+4;
    }
  }
}
const spec=sheet('Specimens',specKeys,dark);
if (mode==='block') {
  const payload=await read('.work/rows-'+block+'.json');
  fillRecords(spec,specKeys,payload.rows,0);
  wb.recalculate();
  const out=await SpreadsheetFile.exportXlsx(wb);
  await out.save('.work/part-'+block+'.xlsx');
} else if(mode==='test') {
  fillRecords(spec,specKeys,cfg.first,0);
  table(spec,specKeys,m.count.included,'CMspecimens');
  wb.recalculate();
  const out=await SpreadsheetFile.exportXlsx(wb);
  await out.save('.work/test-format.xlsx');
} else {
  await main();
}

// The summary links to the included groups. CSV-derived metadata and the full
// screening ledger supply independent controls for counts outside the detail tabs.
function makeSummary(s) {
  s.showGridLines=false; s.tabColor='#224D69'; s.freezePanes.freezeRows(3);
  const set=(ref,value)=>{value=display(value);const a=s.getRange(ref); if(typeof value==='string'&&value.startsWith('='))a.formulas=[[value]];
                           else a.values=[[value]];};
  const reg=(where)=>s.getRange(where);
  reg('B2:H54').format={font:font(),verticalAlignment:'center',rowHeight:18};
  [2,33,15,18,3,34,15,18].forEach((wid,i)=>dim(s,0,i,1,1).format.columnWidth=wid);
  reg('A1').format.rowHeight=6;
  set('B2','Carnegie Museum of Natural History    /    Vertebrate Paleontology mammal taxonomy review');
  reg('B2:H2').format.font=font(dark,true,14); reg('B2:H2').format.rowHeight=29;
  reg('B2:H2').format.borders={bottom:{style:'thin',color:'#9BB6C5'}};
  set('B3','Summary'); reg('B3').format.font=font('#526573',true);
  set('C3',followUp?'31 Dec 2026     Specimen follow-ups for 299 records and new advice on 11 pending proposals. See Finding details.':independent?'31 Dec 2026     Independent assessment of 92 rank proposals and six priority changes. All remain pending.':byRank?'29 Dec 2026     Rank review of 2,024 groups. All 92 new suggestions remain pending. See Consolidated findings.':families?'28 Dec 2026     Four family changes approved for 136 records. Six priority proposals remain open for 160 records.':evidence?'28 Dec 2026     Ten proposals reviewed for 296 records. No new approvals. See Review guide and Proposed changes.':wolves?'28 Dec 2026     See Review guide for 50 approvals including 37 dire wolves. CM 2505 remains open.':montana?'27 Dec 2026     See Review guide for 49 approvals including the 62 Montana records. CM 51890 stays separate.':newApprovals?'27 Dec 2026     See Review guide for 48 approved changes and 12 proposals examined further. Catalogue entries remain as recorded.':decisionRelease?'27 Dec 2026     See Review guide for 38 approved changes and eight taxonomic questions. Catalogue entries remain as recorded.':twentysixth?'27 Dec 2026     See Teeth and Casts for six checks and a type citation. Summary starts at row 386. All decisions remain pending.':twentyfifth?'27 Dec 2026     See Conflict Review for eight disputed identifications and two cast leads. Summary starts at row 371.':twentyfourth?'27 Dec 2026     Family Review and Family Specimens cover 66 groups and 784 records. See row 346.':twentythird?'27 Dec 2026     Cast Sources covers 6 replicas. See row 333 for the evidence and how to read the name fields.':twentysecond?'27 Dec 2026     See Specimen Evidence for 7 checks and Change Levels for 605 proposals. Counts start at row 315.':twentyfirst?'27 Dec 2026     Specimen Tests covers 10 records. See row 293 for results and the new CM 11748 comparison. All decisions are pending.':twentieth?'27 Dec 2026     Evidence Follow-up covers 10 records. See row 278 for counts. All decisions are pending.':nineteenth?'26 Dec 2026     See Detailed Review for 50 specimen checks. Summary starts at row 261. All decisions are pending.':eighteenth?'26 Dec 2026     See Specimen Rechecks and Verdigre Evidence. Decisions are pending. Current totals start at row 235.':seventeenth?'26 Dec 2026     Further Evidence and Verdigre Age start at Summary row 212. All proposals await approval.':sixteenth?'26 Dec 2026     Priority Records and Unresolved Names start at Summary row 191. All proposals await approval.':fifteenth?'26 Dec 2026     Publication Checks and Other Specimens start at Summary row 158. All decisions are pending.':fourteenth?'26 Dec 2026     See Source Review for 28 findings and Summary row 142 for totals. Every proposal awaits approval.':
           thirteenth?'26 Dec 2026     See Evidence Review for 41 reassessments and Summary row 127 for totals. All proposals await approval.':
           twelfth?'26 Dec 2026     See Literature Review for the 64 latest findings. Totals start at row 112. All proposals await approval.':
      eleventh?'CMVP-B011     26 Dec 2026     See Type Follow-up for the 95 checks and seven additional records. Totals start at row 96.':
      tenth?'CMVP-B010     26 Dec 2026     Holotype, age and related records start at row 70.':
      ninth?'CMVP-B009     26 Dec 2026     See Holotype Review for findings and row 70 for totals.':
      integrated?'CMVP-B008     25 Dec 2026     See row 55 for research totals and Curator Review for decisions.':
      'Phase 1     '+m.source_file+'     Catalogue records, including lots and casts');
  reg('C3').format.font=font('#526573'); reg('B4').format.rowHeight=6;
  function heading(row,one,two){
    set('A'+row,'x'); reg('A'+row).format.font=font('#AAC2CC');
    for(const [begin,data] of [[1,one],[5,two]]) {
      const header=dim(s,row-1,begin,1,3);
      header.values=[data.map(display)]; header.format={fill:dark,font:font('#FFFFFF',true),horizontalAlignment:'center',
        verticalAlignment:'center',rowHeight:23};
      header.format.borders={insideVertical:{color:'#FFFFFF',style:'thin'}};
      dim(s,row-1,begin,1,1).format.horizontalAlignment='left';
    }
  }
  function total(where){reg(where).format.fill='#E7EFF5';reg(where).format.font=font('#224D69',true);}
  function counts(row,last) {
    for(const [left,right] of [['C','D'],['G','H']]){
      const rr=reg(left+row+':'+right+last);
      rr.setNumberFormat('#,##0');rr.format.horizontalAlignment='right';
    }
  }
  const ref=(k)=>{const c=col(reviewKeys.indexOf(k)+1);return "'Taxonomy Review'!$"+c+"$2:$"+c+"$"+(m.unique_identifications+1);};
  const ab=(k)=>{const c=col(ambKeys.indexOf(k)+1);return "'Ambiguous Records'!$"+c+"$2:$"+c+"$"+(m.count.ambiguous+1);};
  heading(5,['Screening outcome','Records','Share'],['Included set','Count','Unit']);
  const top=[['Whole source',Number(m.source_rows),'Original identifications','=COUNTA('+ref('identification_id')+')','groups'],
    ['Included','=SUM('+ref('specimen_count')+')','Distinct nonblank names',m.distinct_names,'name strings'],
    ['Ambiguous','=COUNTA('+ab('specimen_id')+')','Distinct catalogue numbers',m.distinct_catalogues,'numbers'],
    ['Excluded',m.count.excluded,'Holotypes','=SUM('+ref('type_count')+')','records'],
    ['Accounted for','=SUM(C7:C9)','Original fields',m.source_columns,'columns'],
    ['Difference','=C6-C10','GBIF class blank',m.blank.class,'records']];
  top.forEach(([a,b,c,d,e],i)=>{let j=i+6;set('B'+j,a);set('C'+j,b);if(j<11)set('D'+j,'=C'+j+'/$C$6');
    set('F'+j,c);set('G'+j,d);set('H'+j,e);});
  counts(6,11);reg('D6:D10').setNumberFormat('0.00%');reg('H6:H11').format.font=font('#526573');
  total('B10:D10');total('F6:H6');
  reg('C11').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
  heading(13,['GBIF taxonRank','Specimens','Identifications'],['Original name form','Specimens','Identifications']);
  const ranks=['SUBSPECIES','SPECIES','SUBGENUS','GENUS','SUBFAMILY','FAMILY','ORDER','INFRACLASS','SUBCLASS','CLASS','(blank)'];
  const forms=['Trinomial form','Binomial form','Genus only','Genus with notation','Alternatives','Uncertain combination',
              'Family form','Other higher name','Class','No name'];
  function byField(keys,field,[name,amt,num]) {
    keys.forEach((label,i)=>{
      const r=14+i;
      set(name+r,label);
      if(label==='(blank)') {
        set(amt+r,m.rank_specimens[label]);set(num+r,'=COUNTBLANK('+ref(field)+')');
      }else{
        set(amt+r,'=SUMIFS('+ref('specimen_count')+','+ref(field)+','+name+r+')');
        set(num+r,'=COUNTIFS('+ref(field)+','+name+r+')');
      }
    });
    set(name+25,'Total');
    for(const c of [amt,num])set(c+25,'=SUM('+c+'14:'+c+'24)');
  }
  byField(ranks,'taxonRank','BCD');byField(forms,'name_form','FGH');counts(14,25);
  total('B25:D25');total('F25:H25');
  heading(27,['Ambiguous records','Records','Reason code'],['Missing source values','Blank','Populated']);
  const why=[['Indeterminate museum class','indet'],['Questioned Mammalia','questioned'],['Broad tetrapod label','tetrapod'],
    ['Other broad or missing class','broad'],['Mammalia vs. another class','class_conflict'],['Mixed or associated lots','mixed'],
    ['GBIF Mammalia vs. other class','reverse_conflict']];
  const empty=['verbatimScientificName','genus','specificEpithet','infraspecificEpithet','family','order','class','identificationQualifier','taxonRank'];
  if(m.reasons.ambiguous.mention)why.push(['Other mammal reference','mention']);
  why.forEach(([label,key],i)=>{const r=i+28;set('B'+r,label);set('C'+r,'=COUNTIFS('+ab('reason')+',D'+r+')');set('D'+r,key);});
  empty.forEach((k,i)=>{const r=i+28;set('F'+r,k);set('G'+r,m.blank[k]);set('H'+r,'=$C$7-G'+r);});
  const whyTotal=28+why.length;
  set('B'+whyTotal,'Total');set('C'+whyTotal,'=SUM(C28:C'+(whyTotal-1)+')');counts(28,36);total('B'+whyTotal+':D'+whyTotal);
  reg('D28:D34').format.font=font('#7D4D05');reg('D28:D34').format.fill='#FFF0CF';
  heading(38,[twentyfourth?'Original links':'Catalogue destinations','Records','Share'],['Wikipedia searches','Count','Level']);
  [['Paleo Atlas',m.count.included-m.atlas_cases['(blank)']],[twentyfourth?'Original GBIF links':'GBIF duplicate fallback',m.atlas_cases['(blank)']],
    ['Total','=SUM(C39:C40)']].forEach(([a,b],i)=>{const j=i+39;set('B'+j,a);set('C'+j,b);set('D'+j,'=C'+j+'/$C$7');});
  [['Species','Binomial'],['Genus','Genus'],['Higher','Higher name'],['Name','Full label'],['(blank)','No name']].forEach(([k,l],i)=>{
    set('F'+(39+i),k==='(blank)'?'No search':k+' search');set('G'+(39+i),m.links[k]);set('H'+(39+i),l);});
  counts(39,43);reg('D39:D41').setNumberFormat('0.00%');total('B41:D41');reg('H39:H43').format.font=font('#526573');
  reg('B45:H45').format={fill:dark,font:font('#FFFFFF',true),rowHeight:23,verticalAlignment:'center'};
  set('A45','x');reg('A45').format.font=font('#AAC2CC');set('B45','Extraction and interpretation');
  const notes=[
    ['Inclusion','The museum class is MAMMALIA and the GBIF class is Mammalia or blank. Each occurrence counts once.'],
    ['Uncertainty','Conflicting, qualified, mixed and broad class labels stay on Ambiguous Records. See the reason beside each row.'],
    ['Identification ID','Exact name, classification, qualifier, verbatim identification and verbatim rank define a group.'],
    ['Name form','The wording of the recorded name can differ from the GBIF rank. Neither column assigns a revised name.'],
    ['Source fields','Specimens keeps all 231 fields. Blank values stay blank. The museum order and family come from higherClassification.'],
    ['Catalogue numbers',twentyfourth?'Specimens preserves the original links. Atlas Links opens 19 records sharing 12 numbers. All records have cards.':'The first column opens the Atlas card. For 18 unlisted records it opens GBIF. Column M identifies the destination.'],
    ['Research',integrated?'Taxonomy Review shows proposed treatments in G–U. Match records by identification ID and decisions by opinion ID.':
        'Use the identification ID across sheets. The teal headers mark the blank research fields. Searches are for orientation.'],
    ['Source','Carnegie Museums, CM Vertebrate Paleontology Collection, GBIF dataset 10.15468/hw4khc.']
  ];
  notes.forEach(([k,v],i)=>{const j=46+i;set('B'+j,k);reg('B'+j).format.font=font('#224D69',true);set('C'+j,v);});
  set('C53',hyperlink('https://doi.org/10.15468/hw4khc',notes.at(-1)[1]));reg('C53').format.font=linkFont;
  reg('B46:H53').format.rowHeight=21;
  if(integrated) {
    reg('B55:H68').format={font:font(),verticalAlignment:'center',rowHeight:20};
    heading(55,['B008 group assessment','Groups','Records'],[ninth?'Decision':'Curator decision','Groups','All opinions']);
    const opinions=k=>"'"+decisionsTab+"'!$"+k+"$2:$"+k+"$"+(cfg.choices.length+1);
    ['Proposed change','Needs review','Unresolved','No change'].forEach((label,i)=>{
      const r=56+i;
      set('B'+r,label);
      set('C'+r,'=COUNTIF('+ref('review_status')+',B'+r+')');
      set('D'+r,'=SUMIF('+ref('review_status')+',B'+r+','+ref('specimen_count')+')');
      set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
      set('G'+r,'=COUNTIFS('+opinions('D')+',F'+r+','+opinions('F')+',"Group")');
      set('H'+r,'=COUNTIF('+opinions('D')+',F'+r+')');
    });
    set('B60','Total');set('F60','Total');
    for(const letter of 'CDGH')set(letter+'60','=SUM('+letter+'56:'+letter+'59)');
    set('B61','Records checked individually');set('D61','=SUM('+ref('checked_records')+')');
    set('F61','Blank or invalid decisions');set('G61','=G6-G60');set('H61','=COUNTA('+opinions('U')+')-H60');
    reg('G61:H61').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,
      format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
    counts(56,61);total('B60:D60');total('F60:H60');
    set('A63','x');reg('A63').format.font=font('#AAC2CC');
    reg('B63:H63').format={fill:teal,font:font('#FFFFFF',true),rowHeight:23,verticalAlignment:'center'};
    set('B63',ninth?'Review decisions':'Curator review');
    const guide=[
      ['Queue',decisionsTab+' lists open cases first. Filter column C for Proposed change or sort column G by queue position.'],
      ['Decisions','Select a decision in D and add notes in E. Each decision covers only that opinion. Original names stay intact.'],
      ['Scope','All opinions include alternatives and specimen-specific findings. Columns P and W identify restricted records.'],
      ['Evidence','A blank proposed name can reflect uncertainty. Read the scope and evidence in S and T before deciding.'],
      ['Source',tenth?'Holotype Review covers every flag. Age Review and Related Records have separate decisions in column D.':
        ninth?'Holotype Review adds B009 findings for 175 groups. Each decision there covers one flagged specimen.':
        'CMVP-B008 includes all eight research batches. Excel records decisions separately from the SQLite database.']
    ];
    guide.forEach(([label,note],i)=>{set('B'+(i+64),label);reg('B'+(i+64)).format.font=font('#224D69',true);set('C'+(i+64),note);});
    if(ninth){
      reg('B70:H77').format={font:font(),verticalAlignment:'center',rowHeight:21};
      heading(70,[tenth?'Holotype finding':'B009 finding','Records','Share'],[tenth?'Holotype decision':'B009 decision','Records','Share']);
      const range=k=>"'Holotype Review'!$"+k+"$2:$"+k+"$"+(cfg.holotypes.length+1);
      ['Agreement','Partial match','Discrepancy','Needs review'].forEach((label,i)=>{
        const r=71+i;
        set('B'+r,label);set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
        set('C'+r,'=COUNTIF('+range('C')+',B'+r+')');
        set('G'+r,'=COUNTIF('+range('D')+',F'+r+')');
        for(const [out,src] of [['D','C'],['H','G']])set(out+r,'='+src+r+'/COUNTA('+range('W')+')');
      });
      set('B75','Total findings');set('F75','Recorded decisions');
      for(const c of 'CDGH')set(c+'75','=SUM('+c+'71:'+c+'74)');
      total('B75:D75');total('F75:H75');
      for(const c of 'DH')reg(c+'71:'+c+'75').setNumberFormat('0.0%');
      set('B76','Scope');set('C76','Agreement describes a documentary match. Needs review means the type evidence remains insufficient.');
      set('B77','Approval');set('C77','A decision in this file leaves museum taxonomy and the SQLite research records unchanged.');
      if(tenth){
        reg('B78:H95').format={font:font(),verticalAlignment:'center',rowHeight:21};
        function totals(row,name,count,label,states){
          heading(row,[label,'Records','Share'],[name+' decisions','Records','Share']);
          const refs=k=>"'"+name+"'!$"+k+"$2:$"+k+"$"+(count+1);
          const end=row+states.length+1, denominator='COUNTA('+refs('A')+')';
          for(const [i,state] of states.entries()){
            const r=row+1+i;
            set('B'+r,state);set('C'+r,'=COUNTIF('+refs('C')+',B'+r+')');
            set('D'+r,'=C'+r+'/'+denominator);
            const key=['Pending','Approved','Declined','Deferred'][i];
            set('F'+r,key||'Blank or invalid');
            set('G'+r,key?'=COUNTIF('+refs('D')+',F'+r+')':'='+denominator+'-SUM(G'+(row+1)+':G'+(r-1)+')');
            set('H'+r,'=G'+r+'/'+denominator);
          }
          set('B'+end,'Total findings');set('F'+end,'Total records');
          for(const c of 'CDGH')set(c+end,'=SUM('+c+(row+1)+':'+c+(end-1)+')');
          total('B'+end+':D'+end);total('F'+end+':H'+end);
          counts(row+1,end);
          for(const c of 'DH')reg(c+(row+1)+':'+c+end).setNumberFormat('0.0%');
          reg('G'+(end-1)).conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
        }
        totals(78,'Age Review',cfg.ages.length,'Age finding',['Restore wording','Keep alternatives','Check interval','Check identity','Keep period']);
        set('B85','Original age conflicts');set('F85','Additional age checks');
        set('C85',"=COUNTIF('Age Review'!$F$2:$F$331,\"Original 95\")");
        set('G85',"=COUNTIF('Age Review'!$F$2:$F$331,\"Other checks\")");
        set('B86','Original 95');set('C86','Carnegie gives Turolian in 90 records and two alternatives in five. GBIF displays Turonian in all 95.');
        totals(87,'Related Records',cfg.companions.length,'Related finding',['Possible paratype','Number conflict','Site conflict','Caption conflict','Historical wording']);
        set('B94','B009 holotypes');set('F94','B010 holotypes');
        for(const [k,id] of [['C94','B009'],['G94','B010']])set(k,"=COUNTIF('Holotype Review'!$AD$2:$AD$337,\""+id+"\")");
        set('B95','Coverage');set('C95','The same specimen can have separate age and type findings. Count it once when comparing specimens.');
        if(eleventh){
          reg('B96:H111').format={font:font(),verticalAlignment:'center',rowHeight:21};
          const outcomes=['Supported','Index match','Partial','Still open'];
          const scope=['Discrepancy','Needs review','Possible paratype','Additional paratype'];
          const cols=['C','D','F','G'];
          const ref=c=>"'Type Follow-up'!$"+c+"$2:$"+c+"$"+(cfg.followups.length+1);
          heading(96,['Original 95 checks','Records','Share'],['All follow-up decisions','Records','Share']);
          heading(103,['Previous finding','Supported','Index match'],['Partial','Still open','Total']);
          for(const [i,value] of scope.entries()){
            const r=104+i;
            set('B'+r,value);
            for(const c of cols)set(c+r,'=COUNTIFS('+ref('F')+',$B'+r+','+ref('C')+','+c+'$103)');
            set('H'+r,'=SUM(C'+r+':D'+r+',F'+r+':G'+r+')');
          }
          set('B108','All follow-up records');
          for(const c of [...cols,'H'])set(c+'108','=SUM('+c+'104:'+c+'107)');
          for(const [i,value] of outcomes.entries()){
            const r=97+i,c=cols[i];
            set('B'+r,value);set('C'+r,'=SUM('+c+'104:'+c+'106)');set('D'+r,'=C'+r+'/$C$101');
            set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
            set('G'+r,'=COUNTIF('+ref('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$101');
          }
          set('B101','Requested records');set('C101','=SUM(H104:H106)');set('D101','=SUM(D97:D100)');
          set('F101','All decision fields');set('G101','=COUNTA('+ref('U')+')');set('H101','=SUM(H97:H100)');
          set('B102','Additional records');set('C102','=H107');set('F102','Blank or invalid decisions');
          set('G102','=G101-SUM(G97:G100)');
          reg('G102').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
          counts(97,101);
          for(const c of 'DH')reg(c+'97:'+c+'101').setNumberFormat('0.0%');
          for(const area of ['B101:D101','F101:H101','B108:H108'])total(area);
          set('B109','How to read the findings');set('C109','Supported means the cited evidence answers the specific question. It does not grant approval.');
          set('B110','Index match');set('C110','A numbered Paleobiology Database entry agrees. The original type paragraph still needs checking.');
          set('B111','Decisions');set('C111',twelfth?'These are earlier assessments. Type Follow-up columns AA and AB identify the updated findings.':
            'Use column D on Type Follow-up for the new proposal. Earlier decisions and museum records stay separate.');
          if(twelfth){
            reg('B112:H126').format={font:font(),verticalAlignment:'center',rowHeight:21};
            const ref=c=>"'Literature Review'!$"+c+"$2:$"+c+"$"+(cfg.literature.length+1);
            heading(112,['Literature review','Records','Share'],['Literature decisions','Records','Share']);
            heading(119,['Previous finding','Supported','Index match'],['Partial','Still open','Total']);
            for(const [i,value] of outcomes.slice(1).entries()){
              const r=120+i;
              set('B'+r,value);
              for(const c of cols)set(c+r,'=COUNTIFS('+ref('F')+',$B'+r+','+ref('C')+','+c+'$119)');
              set('H'+r,'=SUM(C'+r+':D'+r+',F'+r+':G'+r+')');
            }
            set('B123','All reassessed records');
            for(const c of [...cols,'H'])set(c+'123','=SUM('+c+'120:'+c+'122)');
            for(const [i,value] of outcomes.entries()){
              const r=113+i;
              set('B'+r,value);set('C'+r,'='+cols[i]+'123');set('D'+r,'=C'+r+'/$C$117');
              set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
              set('G'+r,'=COUNTIF('+ref('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$117');
            }
            set('B117','Reassessed records');set('C117','=SUM(C113:C116)');set('D117','=SUM(D113:D116)');
            set('F117','All decision fields');set('G117','=COUNTA('+ref('U')+')');set('H117','=SUM(H113:H116)');
            set('B118','Prior result by current finding');set('F118','Blank or invalid decisions');set('G118','=G117-SUM(G113:G116)');
            reg('G118').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
            counts(113,117);
            for(const c of 'DH')reg(c+'113:'+c+'117').setNumberFormat('0.0%');
            for(const area of ['B117:D117','F117:H117','B123:H123'])total(area);
            set('B124','Original descriptions');set('C124',thirteenth?'The first literature assessment identified 14 of the 22 index matches in published accounts. See the newer findings below.':'All 22 index matches have a publication. The text names 14 types. Eight still need the original designation checked.');
            set('B125','Coverage');set('C125',fifteenth?'Follow the finding IDs through the later sheets. Current counts are in row 171.':fourteenth?'Literature Review AA and AB link to Evidence Review. See Source Review for the 28 most recent assessments.':thirteenth?'Earlier results for 64 of the original 95 questions. Literature Review columns AA and AB link to the latest findings.':'These 64 are part of the original 95. Across all 95, 54 have support, 8 rely on an index, 28 are partial and 5 remain open.');
            set('B126','Approval');set('C126',fourteenth?'Each assessment has separate decision fields. Reviewing a source does not approve a change.':thirteenth?'Use Evidence Review for the 41 questions reassessed below. Older decision fields remain separate.':'Use Literature Review columns D and E for decisions and notes. Earlier findings and original catalogue data stay separate.');
          }
          if(thirteenth){
            reg('B127:H141').format={font:font(),verticalAlignment:'center',rowHeight:21};
            const ref=c=>"'Evidence Review'!$"+c+"$2:$"+c+"$"+(cfg.evidence.length+1);
            heading(127,['Evidence review','Records','Share'],['Evidence decisions','Records','Share']);
            heading(134,['Previous finding','Supported','Index match'],['Partial','Still open','Total']);
            for(const [i,value] of outcomes.slice(1).entries()){
              const r=135+i;
              set('B'+r,value);
              for(const c of cols)set(c+r,'=COUNTIFS('+ref('F')+',$B'+r+','+ref('C')+','+c+'$134)');
              set('H'+r,'=SUM(C'+r+':D'+r+',F'+r+':G'+r+')');
            }
            set('B138','All reassessed records');
            for(const c of [...cols,'H'])set(c+'138','=SUM('+c+'135:'+c+'137)');
            for(const [i,value] of outcomes.entries()){
              const r=128+i;
              set('B'+r,value);set('C'+r,'='+cols[i]+'138');set('D'+r,'=C'+r+'/$C$132');
              set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
              set('G'+r,'=COUNTIF('+ref('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$132');
            }
            set('B132','Reassessed records');set('C132','=SUM(C128:C131)');set('D132','=SUM(D128:D131)');
            set('F132','All decision fields');set('G132','=COUNTA('+ref('U')+')');set('H132','=SUM(H128:H131)');
            set('B133','Prior result by current finding');set('F133','Blank or invalid decisions');set('G133','=G132-SUM(G128:G131)');
            reg('G133').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
            counts(128,132);
            for(const c of 'DH')reg(c+'128:'+c+'132').setNumberFormat('0.0%');
            for(const area of ['B132:D132','F132:H132','B138:H138'])total(area);
            set('B139','Original descriptions');set('C139',fourteenth?'This assessment identified the type on the first page of one paper. See Source Review for the next seven checks.':'One more type was verified on the first page of its paper. Seven numbers still rely on indexes across four papers.');
            set('B140',fourteenth?'Earlier totals':'All 95 questions');set('C140',fourteenth?'Of 95 questions, 67 had support at this point. The remaining 28 are reassessed below.':'67 have support, 7 rely on an index, 17 are partial and 4 remain open. Support applies to the question asked.');
            set('B141','Approval');set('C141',fourteenth?'Columns AB and AC in Evidence Review point to later findings. Earlier decisions are kept separately.':'Record decisions and notes in Evidence Review D and E. Filter column AA for the next check. Catalogue entries are unchanged.');
          }
          if(fourteenth){
            reg('B142:H157').format={font:font(),verticalAlignment:'center',rowHeight:21};
            const ref=c=>"'Source Review'!$"+c+"$2:$"+c+"$"+(cfg.rechecks.length+1);
            heading(142,['Source review','Records','Share'],['Source decisions','Records','Share']);
            heading(149,['Previous finding','Supported','Index match'],['Partial','Still open','Total']);
            for(const [i,value] of outcomes.slice(1).entries()){
              const r=150+i;
              set('B'+r,value);
              for(const c of cols)set(c+r,'=COUNTIFS('+ref('F')+',$B'+r+','+ref('C')+','+c+'$149)');
              set('H'+r,'=SUM(C'+r+':D'+r+',F'+r+':G'+r+')');
            }
            set('B153','All reassessed records');
            for(const c of [...cols,'H'])set(c+'153','=SUM('+c+'150:'+c+'152)');
            for(const [i,value] of outcomes.entries()){
              const r=143+i;
              set('B'+r,value);set('C'+r,'='+cols[i]+'153');set('D'+r,'=C'+r+'/$C$147');
              set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
              set('G'+r,'=COUNTIF('+ref('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$147');
            }
            set('B147','Reassessed records');set('C147','=SUM(C143:C146)');set('D147','=SUM(D143:D146)');
            set('F147','All decision fields');set('G147','=COUNTA('+ref('U')+')');set('H147','=SUM(H143:H146)');
            set('B148','Prior result by current finding');set('F148','Blank or invalid decisions');set('G148','=G147-SUM(G143:G146)');
            reg('G148').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
            counts(143,147);
            for(const c of 'DH')reg(c+'143:'+c+'147').setNumberFormat('0.0%');
            for(const area of ['B147:D147','F147:H147','B153:H153'])total(area);
            heading(154,[fifteenth?'Earlier findings':'Latest findings','Supported','Index match'],['Partial','Still open','Total']);
            set('B155','Original 95 questions');
            set('C155','=SUM(C97,C113,C128,C143)');
            for(const c of 'DFG')set(c+'155','='+c+'153');
            set('H155','=SUM(C155:D155,F155:G155)');
            total('B155:H155');
            set('B156','Original descriptions');set('C156',fifteenth?'Two complete papers now confirm five numbers. The original account for CM 89403 remains unavailable.':'An excerpt names CM 9918. Six designations across three papers still need the original text. Full copies of all four remain unavailable.');
            set('B157','Approval');set('C157',fifteenth?'Columns AB and AC in Source Review point to Publication Checks. Earlier evidence and decisions are retained.':'Use Source Review columns D and E for decisions and notes. Filter AA for the next check. No catalogue changes have been made.');
          }
          if(fifteenth){
            reg('B158:H173').format={font:font(),verticalAlignment:'center',rowHeight:21};
            const ref=c=>"'Publication Checks'!$"+c+"$2:$"+c+"$"+(cfg.publications.length+1);
            heading(158,['Publication checks','Records','Share'],['Approval status','Records','Share']);
            heading(165,['Previous finding','Supported','Index match'],['Partial','Still open','Total']);
            for(const [i,value] of outcomes.slice(1).entries()){
              const r=166+i;
              set('B'+r,value);
              for(const c of cols)set(c+r,'=COUNTIFS('+ref('F')+',$B'+r+','+ref('C')+','+c+'$165)');
              set('H'+r,'=SUM(C'+r+':D'+r+',F'+r+':G'+r+')');
            }
            set('B169','All reassessed records');
            for(const c of [...cols,'H'])set(c+'169','=SUM('+c+'166:'+c+'168)');
            for(const [i,value] of outcomes.entries()){
              const r=159+i;
              set('B'+r,value);set('C'+r,'='+cols[i]+'169');set('D'+r,'=C'+r+'/$C$163');
              set('F'+r,['Pending','Approved','Declined','Deferred'][i]);
              set('G'+r,'=COUNTIF('+ref('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$163');
            }
            set('B163','Reassessed records');set('C163','=SUM(C159:C162)');set('D163','=SUM(D159:D162)');
            set('F163','All decision fields');set('G163','=COUNTA('+ref('U')+')');set('H163','=SUM(H159:H162)');
            set('B164','Prior result by current finding');set('F164','Blank or invalid decisions');set('G164','=G163-SUM(G159:G162)');
            reg('G164').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}}});
            counts(159,163);
            for(const c of 'DH')reg(c+'159:'+c+'163').setNumberFormat('0.0%');
            for(const area of ['B163:D163','F163:H163','B169:H169'])total(area);
            heading(170,['Latest findings','Supported','Index match'],['Partial','Still open','Total']);
            set('B171','Original 95 questions');
            set('C171','=SUM(C155,C159)');
            for(const c of 'DFG')set(c+'171','='+c+'169');
            set('H171','=SUM(C171:D171,F171:G171)');
            total('B171:H171');
            set('B172','Scope');set('C172','Supported answers apply only to the question shown. D and E on both new sheets hold decisions and notes.');
            reg('B173:H190').format={font:font(),verticalAlignment:'center',rowHeight:21};
            const other=c=>"'Other Specimens'!$"+c+"$2:$"+c+"$"+(cfg.otherRecords.length+1);
            heading(173,['Other specimens','Records','Share'],['Approval status','Records','Share']);
            cfg.reasons.forEach((v,i)=>{
              const r=i+174;
              set('B'+r,v);set('C'+r,'=COUNTIF('+other('C')+',B'+r+')');set('D'+r,'=C'+r+'/$C$187');
            });
            ['Pending','Approved','Declined','Deferred'].forEach((v,i)=>{
              const r=i+174;
              set('F'+r,v);set('G'+r,'=COUNTIF('+other('D')+',F'+r+')');set('H'+r,'=G'+r+'/$G$178');
            });
            set('F178','All decision fields');set('G178','=COUNTA('+other('U')+')');set('H178','=SUM(H174:H177)');
            set('F179','Blank or invalid decisions');set('G179','=G178-SUM(G174:G177)');
            set('F181','Blank type field');set('G181','=C7-C75');
            set('F182','Prior type questions');set('G182',55);
            set('F183','Other records screened');set('G183','=G181-G182');
            set('F184','With specific checks');set('G184','=G178');
            set('F185',sixteenth?'Initial screen only':'Screen only');set('G185','=G183-G184');
            set('B187','Selected checks');set('C187','=SUM(C174:C186)');set('D187','=SUM(D174:D186)');
            reg('D174:D187').setNumberFormat('0.0%');reg('H174:H178').setNumberFormat('0.0%');
            reg('G181:G185').setNumberFormat('#,##0');
            for(const a of ['F178:H178','B187:D187','F183:H183'])total(a);
            set('B188','What was compared');set('C188','578 records have numbers in published lists. Of the other 148, 41 Badwater records are absent from the list checked.');
            set('B189','Reading the results');set('C189','A listed number is a lead. Verify name, anatomy and locality before applying any identification or type designation.');
            set('B190','Original records');set('C190','Use the specimen ID to join records. A blank type field can include casts or records mentioned in a type description.');
            if(sixteenth){
              reg('B191:H209').format={font:font(),verticalAlignment:'center',rowHeight:21};
              function findings(n,sheet,count,col,labels){
                const a=c=>"'"+sheet+"'!$"+c+"$2:$"+c+"$"+(count+1);
                heading(n,[sheet,'Records','Share'],['Approval status','Records','Share']);
                const totalRow=n+labels.length+1;
                labels.forEach((v,i)=>{
                  const r=n+1+i;
                  set('B'+r,v);set('C'+r,'=COUNTIF('+a(col)+',B'+r+')');set('D'+r,'=C'+r+'/$C$'+totalRow);
                });
                ['Pending','Approved','Declined','Deferred'].forEach((v,i)=>{
                  const r=n+1+i;
                  set('F'+r,v);set('G'+r,'=COUNTIF('+a('D')+',F'+r+')');set('H'+r,'=G'+r+'/C'+totalRow);
                });
                set('B'+totalRow,'Records checked');set('C'+totalRow,'=COUNTA('+a('U')+')');
                set('D'+totalRow,'=SUM(D'+(n+1)+':D'+(totalRow-1)+')');
                set('F'+(n+5),'Blank or invalid decisions');set('G'+(n+5),'=C'+totalRow+'-SUM(G'+(n+1)+':G'+(n+4)+')');
                for(const c of ['D','H'])reg(c+(n+1)+':'+c+totalRow).setNumberFormat('0.0%');
                total('B'+totalRow+':D'+totalRow);
              }
              findings(191,'Priority Records',cfg.priority.length,'C',['Supported','Likely','Partial']);
              set('B197','Previous checks');set('C197','These nine are included in Other Specimens. Column V links each new assessment to its earlier finding ID.');
              findings(198,'Unresolved Names',cfg.unresolved.length,'F',['Numbered account','Published context','Catalogue comparison']);
              set('B203','Identification groups');set('C203',new Set(cfg.unresolved.map(r=>r[23])).size);
              set('B205','Unique records checked');set('C205','=G184+C202');
              set('B206','General screen only');set('C206','=G183-C205');
              reg('C205:C206').setNumberFormat('#,##0');
              set('B207','Reading the evidence');set('C207','A numbered account can disagree with the catalogue. Site, cast and comparison studies give context only.');
              set('B208','Pending decisions');set('C208','Use D for a decision and E for notes. Each decision applies to one proposal. No original identification changes.');
              set('B209','Earlier name studies');set('C209','These citations carry forward the group research. Use the specimen checks to decide which evidence applies.');
              reg('B210:H211').format={font:font(),verticalAlignment:'center',rowHeight:21};
              set('B210','Synonym proposal');set('C210','Filter Unresolved Names column C for Synonym proposal. The four rows concern one name and leave each fossil unresolved.');
              set('B211','Conflicting accounts');set('C211','Filter column C for Conflicting accounts to see ten numbered records with differing descriptions or identifications.');
              if(seventeenth){
                reg('B212:H234').format={font:font(),verticalAlignment:'center',rowHeight:21};
                findings(212,'Further Evidence',cfg.further.length,'AD',['Account','Vole','Comparison']);
                set('B217','Identification groups');set('C217',new Set(cfg.further.map(r=>r[23])).size);
                set('B218','Evidence by specimen');set('C218','Column AD separates ten conflicting accounts, four voles and the earlier catalogue comparisons. V links the prior finding.');
                set('B219','Vole comparisons');set('C219','The four identifications remain open. The earlier synonym proposal concerns the history of the name alone.');
                findings(220,'Verdigre Age',cfg.verdigre.length,'C',['Numbered specimen','Anatomy conflict','Field series']);
                set('B225','Identification groups');set('C225',new Set(cfg.verdigre.map(r=>r[23])).size);
                set('B226','Age decisions only');set('C226','Compare columns AE to AJ. Middle Miocene is a proposal for field 30/66. Original ages and the time slider stay unchanged.');
                set('B227','Two jaw discrepancies');set('C227','Check sides for CM 18877 and 18878 and tooth positions for CM 18877. These are independent of the proposed age.');
                heading(228,['Earlier comparisons','Records','Share'],['Both worksheets','Records','']);
                for(const [i,label] of ['Numbered account','Published context','Catalogue comparison'].entries()){
                  const r=229+i;
                  set('B'+r,label);set('C'+r,"=COUNTIF('Further Evidence'!$F$2:$F$"+(cfg.further.length+1)+",B"+r+")");
                  set('D'+r,'=C'+r+'/$C$232');
                }
                set('B232','Checks repeated');set('C232','=SUM(C229:C231)');set('D232','=SUM(D229:D231)');
                reg('D229:D232').setNumberFormat('0.0%');total('B232:D232');
                const ids=new Set(cfg.further.map(r=>r[22]));
                set('F229','Separate decisions');set('G229','=C216+C224');
                set('F230','On both sheets');set('G230',cfg.verdigre.filter(r=>ids.has(r[22])).length);
                set('F231','Distinct specimens');set('G231','=G229-G230');
                set('F232','Awaiting approval');set('G232','=G213+G221');total('F232:G232');
                set('B233','How to read the counts');set('C233','Rows 229–232 update the 471 comparisons in row 201. Published context can be a site entry or a different specimen.');
                set('B234','Approval');set('C234','Enter decisions in D and notes in E. Every decision applies to one finding. The original catalogue remains intact.');
                if(eighteenth){
                  reg('B235:H259').format={font:font(),verticalAlignment:'center',rowHeight:21};
                  findings(235,'Specimen Rechecks',cfg.reinvestigated.length,'F',['Open conflict','Possible cast source','Published context','Catalogue comparison']);
                  set('B241','Identification groups');set('C241',new Set(cfg.reinvestigated.map(r=>r[23])).size);
                  set('B242','Cast sources');set('C242','See AE–AH for three possible originals. The five in row 254 include two earlier Paris comparisons. AI–AK show the export history.');
                  findings(243,'Verdigre Evidence',cfg.quarry.length,'C',['Numbered specimen','Anatomy conflict','Field series']);
                  set('B248','Identification groups');set('C248',new Set(cfg.quarry.map(r=>r[23])).size);
                  set('B249','Nine published numbers');set('C249','Five beavers and four canids. CM 18877 and 18878 disagree on anatomy. The side of CM 19678 is more specific in print.');
                  set('B250','Age only');set('C250','These 130 also appear in Verdigre Age. AR–AU compare quarry names only. AV–AW explain the competing Miocene ages.');
                  heading(251,[twentyfirst?'Earlier name evidence':'Current name evidence','Records','Share'],[twentyfirst?'Earlier review':'Latest review','Count','']);
                  for(const [i,[label,f]] of [['Numbered account','=C199+C229'],['Published context','=C200+C230+C238+C237-C254'],
                      ['Possible cast source',"=C237+COUNTIF('Further Evidence'!$C$2:$C$486,\"Possible cast source\")"],['Catalogue comparison','=C239']].entries()){
                    const r=252+i;
                    set('B'+r,label);set('C'+r,f);set('D'+r,'=C'+r+'/$C$256');
                  }
                  set('B256','Unresolved names');set('C256','=SUM(C252:C255)');set('D256','=SUM(D252:D255)');
                  reg('D252:D256').setNumberFormat('0.0%');total('B256:D256');
                  set('F252','Distinct records');set('G252','=C240+C247');
                  set('F253','Pending');set('G253','=G236+G244');
                  set('F254','Cited at Verdigre');set('G254','=C244+C245');
                  set('F255','Catalogue follow-up');set('G255','=SUM(C237:C239)');
                  set('F256','Identification groups');set('G256','=C241+C248');total('F256:G256');
                  set('B257','Evidence limits');set('C257','A locality, similar fossil or possible model is a comparison. The open conflicts on CM 408 and 35839 remain among the 50 cited numbers.');
                  set('B258','Where to decide');set('C258',nineteenth?'Use D and E on Specimen Rechecks and Verdigre Evidence. Each decision applies only to the action in I.':'Use D and E on the last two sheets. V links the earlier finding. Each decision applies only to the action in I.');
                  set('B259','Original values');set('C259','Age decisions are independent of names and anatomy. No original value changes in this workbook.');
                  if(nineteenth){
                    set('B260','Reading the detail');set('C260','See H–J for the evidence, proposal and next check. N–P explain the question. K–M and AE–AM give sources and page numbers.');
                    reg('B260:H277').format={font:font(),verticalAlignment:'center',rowHeight:21};
                    findings(261,'Detailed Review',cfg.detailed.length,'F',['Pronghorn','Cranioceras','Procamelus','Beaver jaws','Catalogue only']);
                    set('F267','Identification groups');set('G267',new Set(cfg.detailed.map(r=>r[23])).size);
                    total('F267:G267');
                    for(const [i,[label,note]] of [
                      ['Decision scope','Use D for your decision and E for notes. It applies only to the proposal in I. No decision changes the original data.'],
                      ['Pronghorn','Cosoryx furcatus is supported as a name. The 37 records still need specimen checks. CM 19507 alone lists 43 horn cores.'],
                      ['Cranioceras','Two tentative identifications can be compared with Procranioceras skinneri. The possible milk tooth has no species name.'],
                      ['Procamelus','The published size comparison uses lower third molars. All three records describe upper teeth. The new synonym is indexed only.'],
                      ['Beaver jaws','Swapping CM 18877 and 18878 would leave both tooth sequences wrong. Neither side has been verified.'],
                      ['Catalogue only','Three casts, a toothless jaw and a jaw from Lagny still lack independent matches. Column J lists the next check for each.'],
                      ['How to count','These 50 records already occur in earlier sheets. The 45 Verdigre checks leave the age proposals independent.'],
                      ['GBIF comparison','AP opens the published data and AQ the processed record. AR and AS show the GBIF Backbone and Catalogue of Life matches.'],
                      ['Name matching','AX and AY flag matches at a broader rank than the published name. No public specimen photos were attached to these 50 records.'],
                      ['Additional sources','AZ–BI link to the original illustrations and explain the authorship differences. These name comparisons add no decisions.']
                    ].entries()){set('B'+(268+i),label);set('C'+(268+i),note);}
                    if(twentieth){
                      reg('B278:H292').format={font:font(),verticalAlignment:'center',rowHeight:21};
                      findings(278,'Evidence Follow-up',cfg.focused.length,'F',['Camel teeth','Beaver jaws','Catalogue only']);
                      set('B283','Identification groups');set('C283',new Set(cfg.focused.map(r=>r[23])).size);
                      for(const [i,[label,note]] of [
                        ['Scope','These 10 are among the 50 above. Each proposed action in I has its own decision in D and space for notes in E.'],
                        ['Procamelus','Chapter 2 confirms that the book treats P. grandis as P. occidentalis. Chapter 9 could not be read in full.'],
                        ['Tooth positions','The new name applies to a tentative site comparison. All three records are upper teeth. The indexed size tests use lower teeth.'],
                        ['Beaver jaws','None of 24 assignments fits both sides and teeth. Check CM 18877 for an empty third molar socket. See AE–AG.'],
                        ['CM 11748','The family fields differ across seven Amphicyon records. A 1928 gift would rule out a skull from a quarry discovered later.'],
                        ['CM 29216','Eumys is a label to check at Flats. The toothless jaw is still recorded at family level.'],
                        ['CM 46622 and 46623','The name has no match in the two lists checked. Each tooth cast still needs a model number.'],
                        ['CM 47626','Field codes support two distinct localities. The Lagny family identification is still uncertain.'],
                        ['Sources and keys','Sources are in K–M, AE–AG and AN–AO. V links to the previous finding and W identifies the specimen.']
                      ].entries()){set('B'+(284+i),label);set('C'+(284+i),note);}
                      if(twentyfirst){
                        reg('B293:H307').format={font:font(),verticalAlignment:'center',rowHeight:21};
                        findings(293,'Specimen Tests',cfg.tests.length,'F',['Camel teeth','Beaver jaws','Catalogue only']);
                        set('B298','Identification groups');set('C298',new Set(cfg.tests.map(r=>r[23])).size);
                        for(const [i,[label,note]] of [
                          ['Scope','The same ten records have new evidence. D records your decision on the note in I only. All earlier proposals remain separate.'],
                          ['CM 11748','Compare the skull cast with AMNH 18253, a canid. Hold the family question open until the cast can be traced.'],
                          ['Chapter 9','The full text was unavailable. Six Barstovian comparisons come from Brown and Cherry counties. None is from Verdigre.'],
                          ['Upper teeth','CM 19620 and 19621 both list a right P3. Treat the two rows separately. CM 19622 lacks a side and position.'],
                          ['Beaver jaws','Reversing every side breaks two agreements. Even reversing only the disputed pair leaves the CM 18877 molar positions open.'],
                          ['CM 29216','Colorado comparison records include three cricetid genera. Check the label before interpreting ELIMYS.'],
                          ['CM 46622 and 46623','First molars performed best in a two-species study. Check tooth position before comparing the casts.'],
                          ['CM 47626','The underscore is also used alongside explicit left and right marks. Preserve the gap until the register is checked.'],
                          ['Sources and keys','K–M, AE–AG and AN–AO link to the sources. U identifies this note, V the previous finding and W the specimen.']
                        ].entries()){set('B'+(299+i),label);set('C'+(299+i),note);}
                        reg('B308:H314').format={font:font(),verticalAlignment:'center',rowHeight:21};
                        heading(308,['Current name evidence','Records','Share'],['Five original records','Records','Share']);
                        set('F309','Possible cast source');
                        set('G309',"=COUNTIF('Specimen Tests'!$C$2:$C$11,F309)");
                        set('F310','Catalogue only');set('G310','=C296-G309');
                        set('F311','Follow-up set');set('G311','=SUM(G309:G310)');
                        for(const r of [309,310,311])set('H'+r,'=G'+r+'/$C$296');
                        reg('H309:H311').setNumberFormat('0.0%');total('F311:H311');
                        for(const [i,[label,f]] of [['Numbered account','=C252'],['Published context','=C253'],
                            ['Possible cast source','=C254+G309'],['Catalogue comparison','=C255-G309']].entries()){
                          const r=309+i;
                          set('B'+r,label);set('C'+r,f);set('D'+r,'=C'+r+'/$C$313');
                        }
                        set('B313','Unresolved names');set('C313','=SUM(C309:C312)');set('D313','=SUM(D309:D312)');
                        reg('D309:D313').setNumberFormat('0.0%');total('B313:D313');
                        set('B314','What changed');set('C314','CM 11748 has a possible model. All five follow-up records still lack a confirmed match. The six cast leads remain provisional.');
                        if(twentysecond){
                          if(twentyfourth){
                            if(twentyfifth){
                              set('B370','Current name proposals');
                              set('C370','Five specimens in Family review have new proposals. Three appear on Family Specimens and two on Conflict Review.');
                              reg('B370').format.font=font('#224D69',true);
                              reg('C370').format.font=font();
                              reg('B370:H370').format.rowHeight=22;
                              reg('B371:H385').format={font:font(),verticalAlignment:'center',rowHeight:22};
                              findings(371,'Conflict Review',cfg.reassessment.length,'C',cfg.reassessmentResults);
                              for(const [i,[label,note]] of [
                                ['Scope','These ten records are part of Family Specimens. Its eight conflicts and two cast leads are the starting set.'],
                                ['New proposals','CM 29005 and 15799 are the only new name decisions. Both add a genus and species within Omomyidae.'],
                                ['Tooth position','CM 15799 keeps its recorded tooth position. The published tables disagree about four upper molars.'],
                                ['Published referrals','CM 9580, 38682 and 91654 have stronger support. Earlier name decisions remain separate.'],
                                ['Open questions','Compare CM 38674 with 38647 and 38675. Check upper or lower for CM 91674 and 91677 separately.'],
                                ['Cast models','The museum lists casts under 4985 without specimen numbers. Neither possible source is confirmed.'],
                                ['What D decides','Read scope in F. Only the two names in H are proposed here. The other eight decisions cover evidence alone.'],
                                ['Earlier decisions','Match Conflict Review column Y to Decisions column U. Those earlier decisions remain separate and pending.']
                              ].entries()){set('B'+(378+i),label);set('C'+(378+i),note);reg('B'+(378+i)).format.font=font('#224D69',true);}
                              if(twentysixth){
                                reg('B386:H401').format={font:font(),verticalAlignment:'center',rowHeight:22};
                                findings(386,'Teeth and Casts',cfg.traces.length,'C',cfg.traceResults);
                                for(const [i,[label,note]] of [
                                  ['Scope','Seven records in six identification groups. Column D on Teeth and Casts covers the evidence note alone.'],
                                  ['CM 15799','The same four teeth switch molar positions between papers. The earlier name proposal stays separate.'],
                                  ['CM 38674','The catalogue sequence supports the printed number. Compare three milk teeth before changing a label.'],
                                  ['CM 91674 and 91677','All 13 right teeth in the published lower set are coded upper. Both specimens need a physical check.'],
                                  ['CM 3000 and 3001','Accession 4985 lists three museums together. Neither original is linked by number in the report.'],
                                  ['CM 12005','The type description agrees. The family is a separate proposal. Check the number in Dawson’s table 2.'],
                                  ['Finding the sources','Compare the evidence in AA with links in AB through AG. AH gives pages and figure numbers.'],
                                  ['Earlier decisions','X links to V on Conflict Review, or W on Holotype Review for CM 12005. No new name changes here.']
                                ].entries()){set('B'+(394+i),label);set('C'+(394+i),note);reg('B'+(394+i)).format.font=font('#224D69',true);}
                              }
                            }
                            reg('B346:H369').format={font:font(),verticalAlignment:'center',rowHeight:22};
                            findings(346,'Family Review',cfg.familyGroups.length,'C',cfg.familyCategories);
                            set('C346','Groups');set('G346','Groups');set('B351','Groups checked');
                            findings(353,'Family Specimens',cfg.familyRows.length,'C',cfg.familyResults);
                            set('B361','Numbers in print');set('C361',"=SUM('Family Review'!J2:J67)");
                            set('B362','New name proposals');set('C362',"=SUM('Family Review'!K2:K67)");
                            set('B363','Shared-number records');set('C363',"=COUNTA('Atlas Links'!G2:G20)");
                            for(const [i,[label,note]] of [
                              ['Rhinoceros records','CM 26 and 30 are separate teeth. CM 12017 lacks its snout. No group name change is proposed.'],
                              ['Three heel bones','CM 34803 has a genus proposal. CM 34804 and 34805 have genus and species proposals. See Family Specimens G–H.'],
                              ['What D decides','Read the scope in F first. The three name proposals are separate. All other decisions concern evidence notes.'],
                              ['Reading the numbers','27 records have individual citations and 17 fall in a printed range. These 44 include eight conflicts.'],
                              ['Earlier findings','The 11 earlier specimen opinions have separate decisions. Family Specimens lists their IDs in column Y.'],
                              ['Current map links','Atlas Links covers 18 restored records and the CM 1159 holotype. All 66,463 records now have cards.']
                            ].entries()){set('B'+(364+i),label);set('C'+(364+i),note);reg('B'+(364+i)).format.font=font('#224D69',true);}
                          }
                          if(twentythird){
                            reg('B333:H345').format={font:font(),verticalAlignment:'center',rowHeight:22};
                            findings(333,'Cast Sources',cfg.casts.length,'C',['Strong lead','Possible lead']);
                            reg('H334:H337').setNumberFormat('0.0%');
                            set('B337','Identification groups');set('C337',new Set(cfg.casts.map(r=>r[23])).size);
                            set('B338','Confirmed sources');set('C338',"=COUNTIF('Cast Sources'!$C$2:$C$7,\"Confirmed\")");
                            for(const [i,[key,note]] of [
                              ['Strong lead','A distinctive tooth pattern or a close match in the field records supports a particular comparison.'],
                              ['Possible lead','The name and general anatomy fit, but more than one skull could fit the description.'],
                              ['Confirmation','No transfer record or mark on a cast links it directly to a numbered original.'],
                              ['Decision scope','A decision on Cast Sources concerns one evidence note. It leaves the name and type fields unchanged.'],
                              ['Name review','Use Change Levels to see the 605 groups with proposed changes. Other name fields can repeat an existing family.'],
                              ['CM 26, 30 and 12017','Rhinocerotidae is already recorded. The genus and species need review. No replacement name is proposed.'],
                              ['Evidence','CM 26 and 30 are molars. CM 12017 lacks the snout. The records do not describe the front teeth.']
                            ].entries()){set('B'+(339+i),key);set('C'+(339+i),note);reg('B'+(339+i)).format.font=font('#224D69',true);}
                          }
                          reg('B315:H332').format={font:font(),verticalAlignment:'center',rowHeight:21};
                          findings(315,'Specimen Evidence',cfg.investigations.length,'F',['Beaver jaws','Possible cast source','Catalogue only']);
                          set('B320','Identification groups');set('C320',new Set(cfg.investigations.map(r=>r[23])).size);
                          reg('H316:H319').setNumberFormat('0.0%');
                          set('B321','CM 11748');set('C321','AMNH 18253 remains a possible model. The donor, year and published skull do not confirm the cast.');
                          heading(322,['Change level','Groups','Specimens'],['Change level','Groups','Specimens']);
                          Object.entries(cfg.levelCounts).forEach(([key,[groups,n]],i)=>{
                            const row=323+i%5;
                            set((i<5?'B':'F')+row,key);set((i<5?'C':'G')+row,groups);set((i<5?'D':'H')+row,n);
                          });
                          set('B328','Distinct proposals');set('C328',"=COUNTA('Change Levels'!$Q$2:$Q$606)");
                          set('D328',"=SUM('Change Levels'!$C$2:$C$606)");counts(323,328);total('B328:D328');
                          for(const [i,[key,note]] of [
                            ['How to filter','On Change Levels, filter a rank column to exclude blanks. A group can appear at several ranks.'],
                            ['Species','Species compares the epithet, the second word. A change of genus alone stays under Genus.'],
                            ['Scope','These are group proposals. Check specimen exceptions and retained uncertainty before deciding.'],
                            ['Decisions','Use Decisions for proposals. Specimen Evidence records a separate decision about each note.']
                          ].entries()){set('B'+(329+i),key);set('C'+(329+i),note);reg('B'+(329+i)).format.font=font('#224D69',true);}
                        }

                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
function sizeResearchRows(s,rows,widths) {
  // Wrap narratives and long comma-separated lists, keeping the records sortable.
  for(const [i,row] of rows.entries()){
    let lines=2;
    for(const [j,v] of row.entries()){
      if(typeof v!=='string'||v.length<widths[j]*0.65)continue;
      const limit=Math.floor(widths[j]*0.82);
      let n=0;
      for(const para of v.split('\n')){
        let pos=0;
        n++;
        for(const word of para.split(' ')){
          if(pos&&pos+word.length>limit){n++;pos=0;}
          pos+=word.length+1;
          if(pos>limit+1){n+=Math.floor((pos-1)/limit);pos=(pos-1)%limit+1;}
        }
      }
      lines=Math.max(n,lines);
    }
    dim(s,i+1,0,1,1).format.rowHeight=Math.min(400,lines*14+10);
  }
}
function doiLinks(s,j,rows){
  for(const [i,v] of rows.entries()){
    if(!v)continue;
    if(!/^10\.\d{4,9}\/[^\s]+$/.test(v))throw Error('Unexpected DOI '+v);
    const cell=dim(s,i+1,j,1,1);
    cell.formulas=[[hyperlink('https://doi.org/'+v,v)]];
    cell.format.font=linkFont;
  }
}
function markOutcomes(range){
  for(const [text,fill,color] of [['Proposed change','#D7EAF7','#154867'],['Needs review','#FFF0CF','#754511'],
     ['Unresolved','#FCE4DD','#863C2B'],['No change','#E1F1E9','#215840']]){
    range.conditionalFormats.add('cellIs',{operator:'equal',formula:'"'+text+'"',format:{fill,font:{bold:true,color}}});
  }
}
function makeDecisions(){
  const labels=['Original scientific name','Proposed scientific name','B008 research status','Curator decision',
    'Curator notes','Opinion scope','Queue position','Review priority','Identification qualifier',
    'Museum family','Proposed family','Museum order','Proposed order','Records in group','Holotypes in group',
    'Restricted catalogue numbers','Nature of change','Confidence','Scope of opinion','Evidence summary',
    'Opinion ID','Identification ID','Restricted specimen IDs','Conflicting opinion IDs','Primary reference ID',
    'Supporting publication','DOI','Research date','Proposed genus','Proposed taxonomic status','Taxonomic authority'];
  const widths=[31,33,22,20,34,20,16,33,23,25,25,23,23,16,17,65,46,17,96,92,25,32,96,32,25,78,47,19,24,32,37];
  const rows=cfg.choices, keys=cfg.decisions,n=rows.length;
  if(keys.length!==labels.length||keys.length!==widths.length)throw Error('Opinion column count');
  if(ninth){labels[3]='Decision';labels[4]='Notes';}
  const s=sheet(decisionsTab,keys,gold,false,labels,widths);
  const data=dim(s,1,0,n,keys.length);
  data.values=rows;
  data.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:38};
  dim(s,0,1,1,2).format.fill=teal;dim(s,0,3,1,2).format.fill=gold;
  dim(s,0,5,1,3).format.fill='#425D70';
  dim(s,1,1,n,1).format.fill='#F1F8F6';
  dim(s,1,3,n,2).format.fill='#FFF5DE';
  dim(s,1,3,n,2).format.font=font('#754511');
  if(decisionRelease)rows.forEach((r,i)=>{
    if(r[3]===selected||(montana&&i===182))dim(s,i+1,0,1,1).format.rowHeight=montana&&i===5099?235:88;
  });
  const decision=dim(s,1,3,n,1);
  decision.format.horizontalAlignment='center';
  decision.dataValidation={rule:{type:'list',values:['Pending',selected,'Declined','Deferred']}};
  for(const [value,fill,color] of [[selected,'#D8F0E3','#175B3C'],['Declined','#FCE4DD','#863C2B'],
       ['Deferred','#E6EAF3','#43527B']]){
    decision.conditionalFormats.add('cellIs',{operator:'equal',formula:'"'+value+'"',format:{fill,font:{bold:true,color}}});
  }
  decision.conditionalFormats.addCustom('=AND($D2<>"Pending",$D2<>"'+selected+'",$D2<>"Declined",$D2<>"Deferred")',
      {fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}});
  for(const j of [6,13,14]){
    const v=dim(s,1,j,n,1);v.setNumberFormat('#,##0');v.format.horizontalAlignment='center';
  }
  const dates=dim(s,1,27,n,1);
  dates.values=rows.map(r=>[Date.parse(r[27]+'T00:00:00Z')/86400000+25569]);
  dates.setNumberFormat('yyyy-mm-dd');
  markOutcomes(dim(s,1,2,n,1));
  sizeResearchRows(s,rows,widths);
  doiLinks(s,26,rows.map(r=>r[26]));
  table(s,keys,n,'CMopinions');
}
function makeHolotypes(){
  const labels=['Catalogue · Atlas','Original scientific name','B009 finding','Decision','Notes','Evidence',
    'Proposed follow-up','Source link','Second source','Source location','Preparation','Locality',
    'Formation','Member','Earliest epoch','Field number','Museum family','Museum order','Queue position',
    'B008 status','Original type flag','Evidence checked','Finding ID','Specimen ID','Identification ID',
    'Group opinion ID','Related specimen IDs','Main citation','Second citation'];
  const widths=[18,32,21,17,26,74,56,24,24,45,40,43,21,20,21,18,25,23,14,20,16,28,23,23,33,24,32,66,66];
  const rows=cfg.holotypes,n=rows.length;
  if(tenth){labels[2]='Holotype finding';labels[0]='Catalogue';labels.push('Review batch');widths.push(16);}
  if(eleventh){labels.push('Follow-up result','Follow-up ID');widths.push(21,25);}
  if(n!==(tenth?336:179)||rows.some(r=>r.length!==widths.length)||widths.length!==labels.length)throw Error('Holotype scope');
  const s=sheet('Holotype Review',labels,teal,false,labels,widths);
  const body=dim(s,1,0,n,labels.length);
  body.values=rows;
  body.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:62};
  dim(s,0,2,1,8).format.fill=teal;
  dim(s,0,3,1,2).format.fill=gold;
  dim(s,0,22,1,7).format.fill='#425D70';
  dim(s,1,3,n,2).format.fill='#FFF5DE';
  dim(s,1,3,n,2).format.font=font('#754511');
  dim(s,1,5,n,2).format.fill='#F1F8F6';
  dim(s,1,2,n,2).format.horizontalAlignment='center';
  const decision=dim(s,1,3,n,1);
  decision.dataValidation={rule:{type:'list',values:['Pending',selected,'Declined','Deferred']}};
  decision.conditionalFormats.addCustom('=AND($D2<>"Pending",$D2<>"'+selected+'",$D2<>"Declined",$D2<>"Deferred")',
      {fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}});
  const colors={'Agreement':['#E1F1E9','#215840'],'Needs review':['#D7EAF7','#154867'],
    'Partial match':['#FFF0CF','#754511'],'Discrepancy':['#FCE4DD','#863C2B']};
  for(const [i,r] of rows.entries()){
    const [fill,color]=colors[r[2]];
    const state=dim(s,i+1,2,1,1);state.format.fill=fill;state.format.font=font(color,true);
    for(const [j,url] of Object.entries(cfg.urls[i])){
      const cell=dim(s,i+1,Number(j),1,1);
      cell.formulas=[[hyperlink(url,r[j])]];cell.format.font=linkFont;
    }
  }
  sizeResearchRows(s,rows,widths);
  table(s,labels,n,'CMholotypes');
}
function supplementary(name,tableName,rows,links,labels,widths){
  if(twelfth&&name==='Type Follow-up'){labels.push(thirteenth?'Literature finding':'Latest finding','Literature ID');widths.push(21,25);}
  if(thirteenth&&name==='Literature Review'){labels.push(fourteenth?'Evidence finding':'Latest finding','Evidence ID');widths.push(21,25);}
  if(name==='Evidence Review'||name==='Source Review'||name==='Publication Checks'){labels.push('Next check');widths.push(30);}
  if(fourteenth&&name==='Evidence Review'){labels.push(fifteenth?'Source finding':'Latest finding','Source review ID');widths.push(23,28);}
  if(fifteenth&&name==='Source Review'){labels.push('Latest finding','Publication check ID');widths.push(23,28);}
  if(eleventh&&name==='Related Records'){labels.push('Follow-up result','Follow-up ID');widths.push(21,25);}
  if(labels.length!==widths.length||rows.some(r=>r.length!==labels.length))throw Error('Width '+name);
  const n=rows.length,s=sheet(name,labels,teal,false,labels,widths);
  const area=dim(s,1,0,n,labels.length);
  area.values=rows;
  area.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:58};
  dim(s,0,2,1,1).format.fill=teal;
  dim(s,0,3,1,2).format.fill=gold;
  dim(s,1,3,n,2).format.fill='#FFF5DE';
  dim(s,1,3,n,2).format.font=font('#754511');
  dim(s,1,2,n,2).format.horizontalAlignment='center';
  const isTypeStudy=name==='Type Follow-up'||name==='Literature Review'||name==='Evidence Review'||name==='Source Review'||name==='Publication Checks'||name==='Other Specimens'||name==='Priority Records'||name==='Unresolved Names'||name==='Further Evidence'||name==='Verdigre Age'||name==='Specimen Rechecks'||name==='Verdigre Evidence'||name==='Detailed Review'||name==='Evidence Follow-up'||name==='Specimen Tests'||(name==='Specimen Evidence'||name==='Cast Sources');
  const at=name==='Age Review'?10:isTypeStudy?7:6;
  dim(s,0,at,1,2).format.fill=teal;
  dim(s,1,at,n,2).format.fill='#F1F8F6';
  const d=dim(s,1,3,n,1);
  d.dataValidation={rule:{type:'list',values:['Pending',selected,'Declined','Deferred']}};
  d.conditionalFormats.addCustom('=AND($D2<>"Pending",$D2<>"'+selected+'",$D2<>"Declined",$D2<>"Deferred")',
      {fill:'#FCE0DF',font:{color:'#8F2D2A',bold:true}});
  for(const [i,row] of rows.entries()){
    const state=dim(s,i+1,2,1,1);
    const urgent=/conflict|identity|still open/i.test(row[2]);
    state.format.font=font(urgent?'#863C2B':teal,true);
    state.format.fill=urgent?'#FCE4DD':'#E6F3F0';
    if(isTypeStudy){
      const colors={'Likely':['#E4EFF6','#214760'],'Partial':['#FFF0CF','#754511'],'Index match':['#DFEAF5','#204A70']};
      if(name==='Specimen Rechecks')Object.assign(colors,{'Possible cast source':['#E4EFF6','#214760'],'No external match':['#FFF0CF','#754511']});
      if(name==='Detailed Review'&&row[2]!=='Name proposal'&&row[2]!=='Anatomy conflict')colors[row[2]]=['#FFF0CF','#754511'];
      if((name==='Evidence Follow-up'||name==='Specimen Tests'||(name==='Specimen Evidence'||name==='Cast Sources'))&&!urgent)colors[row[2]]=row[2]==='Family supported'?['#E6F3F0',teal]:['#FFF0CF','#754511'];
      if(name==='Cast Sources'&&row[2]==='Strong lead')colors[row[2]]=['#E4EFF6','#214760'];
      const pair=colors[row[2]];
      if(pair){state.format.fill=pair[0];state.format.font=font(pair[1],true);}
    }
    for(const [j,url] of Object.entries(links[i])){
      const cell=dim(s,i+1,Number(j),1,1);
      cell.formulas=[[hyperlink(url,row[j])]];cell.format.font=linkFont;
    }
  }
  sizeResearchRows(s,rows,widths);table(s,labels,n,tableName);
}
async function main() {
  fillRecords(spec,specKeys,cfg.first,0);
  table(spec,specKeys,m.count.included,'CMspecimens');
  const views=consolidated?await import('./review_sheets.mjs'):null;
  if(views)views.reserve(wb);
  const n=m.count.included+1;
  spec.getRange('A2:A'+n).conditionalFormats.addCustom('=$M2="GBIF fallback"',{fill:'#FFF0CF',font:{color:'#7D4D05',bold:true}});
  spec.getRange('M2:M'+n).conditionalFormats.addCustom('=$M2="GBIF fallback"',{fill:'#FFF0CF',font:{color:'#7D4D05',bold:true}});
  spec.getRange('L2:L'+n).conditionalFormats.addCustom('=$L2<>""',{fill:'#FFF0CF',font:{color:'#7D4D05'}});
  const widths=integrated?reviewKeys.map(k=>researchWidths[k]??width(k)):null;
  const review=sheet('Taxonomy Review',reviewKeys,teal,true,null,widths);
  const num=cfg.review.length, range=dim(review,1,0,num,reviewKeys.length);
  range.values=cfg.review.map(r=>reviewKeys.map(k=>k==='wiki_level'||r[k]===''?null:r[k]));
  range.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:40};
  for (const k of ['specimen_count','type_count']){
    const vals=dim(review,1,reviewKeys.indexOf(k),num,1);
    vals.setNumberFormat('#,##0'); vals.format.horizontalAlignment='center';
  }
  const w=dim(review,1,4,num,1);
  w.formulas=cfg.review.map(r=>[r.wiki_url?hyperlink(r.wiki_url,r.wiki_level+' search'):null]);
  w.format.font=linkFont; w.format.horizontalAlignment='center';
  dim(review,1,5,num,1).format.font=font('#224D69');
  dim(review,0,6,1,cfg.research.length).format.fill=teal;
  dim(review,1,6,num,cfg.research.length).format.fill='#F1F8F6';
  dim(review,0,21,1,reviewKeys.length-21).format.fill='#425D70';
  if(integrated){
    dim(review,0,42,1,cfg.extra.length).format.fill=teal;
    dim(review,1,42,num,cfg.extra.length).format.fill='#F1F8F6';
    dim(review,1,44,num,3).setNumberFormat('#,##0');
    markOutcomes(dim(review,1,20,num,1));
    sizeResearchRows(review,cfg.review.map(r=>reviewKeys.map(k=>r[k])),widths);
    doiLinks(review,15,cfg.review.map(r=>r.doi));
  }
  table(review,reviewKeys,num,'CMidentifications');
  const amb=sheet('Ambiguous Records',ambKeys,gold);
  fillRecords(amb,ambKeys,cfg.ambiguous,0,true);
  dim(amb,0,2,1,2).format.fill=gold;
  cfg.ambiguous.forEach((r,i)=>{
    const lines=Math.ceil(r.preparations.length/51);
    if(lines>3)dim(amb,i+1,0,1,1).format.rowHeight=lines*16+10;
  });
  table(amb,ambKeys,cfg.ambiguous.length,'CMcandidates');
  const summary=wb.worksheets.add('Summary');
  if(integrated)makeDecisions();
  if(ninth)makeHolotypes();
  if(tenth){
    supplementary('Age Review','CMages',cfg.ages,cfg.agesLinks,
      ['Catalogue','Original scientific name','Age finding','Decision','Notes','Scope','GBIF epoch','GBIF stage','Museum epoch','Museum age or stage','Proposal','Evidence','Limits','Locality','Formation','GBIF period','Museum period','Publisher','Comparison','Time scale','Regional source','Comparison citation','Occurrence ID','Finding ID','Specimen ID','Identification ID','Group opinion ID','GBIF era','Museum era','Type label'],
      [16,31,23,18,26,19,19,17,23,33,53,69,32,40,22,19,21,18,19,17,18,54,32,30,22,31,24,17,17,17]);
    supplementary('Related Records','CMrelated',cfg.companions,cfg.companionsLinks,
      ['Catalogue','Original scientific name','Related finding','Decision','Notes','Holotype','Evidence','Proposed follow-up','Preparation','Locality','Original type flag','Source','Source location','Citation','Finding ID','Specimen ID','Identification ID','Holotype specimen ID'],
      [16,30,23,18,26,19,59,56,40,42,21,25,48,56,31,22,31,25]);
  }
  if(eleventh){
    const study=(update=false,evidence=false,source=false,latest=false)=>supplementary(latest?'Publication Checks':source?'Source Review':evidence?'Evidence Review':update?'Literature Review':'Type Follow-up',latest?'CMpublications':source?'CMsources':evidence?'CMevidence':update?'CMliterature':'CMfollowups',
      latest?cfg.publications:source?cfg.rechecks:evidence?cfg.evidence:update?cfg.literature:cfg.followups,latest?cfg.publicationLinks:source?cfg.recheckLinks:evidence?cfg.evidenceLinks:update?cfg.literatureLinks:cfg.followupLinks,
      ['Catalogue','Original scientific name',source&&fifteenth&&!latest?'Source finding':evidence&&fourteenth&&!source?'Evidence finding':update&&thirteenth&&!evidence?'Literature finding':update?'Current finding':'Follow-up result','Decision','Notes','Previous finding','Question','What the evidence supports','Proposed action','Evidence checked',
       'Source 1','Source 2','Source 3','Citation and location 1','Citation and location 2','Citation and location 3','Related records','Preparation','Locality','Original type flag',
       latest?'Publication check ID':source?'Source review ID':evidence?'Evidence ID':update?'Literature ID':'Follow-up ID',update?'Prior finding ID':'Earlier or parent finding ID','Specimen ID','Identification ID','Group opinion ID','Related specimen IDs'],
      [16,31,20,18,26,24,34,71,59,31,24,24,24,62,62,62,35,47,39,19,24,27,23,32,25,43]);
    study();
    if(twelfth)study(true);
    if(thirteenth)study(true,true);
    if(fourteenth)study(true,true,true);
    if(fifteenth){
      study(true,true,true,true);
      supplementary('Other Specimens','CMotherRecords',cfg.otherRecords,cfg.otherLinks,
        ['Catalogue','Original scientific name','Check','Decision','Notes','Published name','Published material','Evidence or screening reason','Proposed action','Earlier name review',
         'Source 1','Source 2','Source 3','Source location 1','Source location 2','Source location 3','Related records','Original preparation','Recorded locality','Field number','Finding ID','Occurrence ID','Specimen ID','Identification ID','Group opinion ID','Related specimen IDs'],
        [16,32,26,18,28,35,29,71,57,25,31,31,31,51,51,51,31,49,46,24,26,35,24,32,25,43]);
      if(sixteenth){
        for(const [title,key] of [['Priority Records','priority'],['Unresolved Names','unresolved'],...(seventeenth?[['Further Evidence','further'],['Verdigre Age','verdigre']]:[]),
                ...(eighteenth?[['Specimen Rechecks','reinvestigated'],['Verdigre Evidence','quarry']]:[])]){
          const names=key==='further'||key==='reinvestigated', geo=key==='verdigre'||key==='quarry';
          const printed=key==='reinvestigated'||key==='quarry';
          supplementary(title,'CM'+key,cfg[key],cfg[key+'Links'],
           ['Catalogue','Original scientific name','Finding','Decision','Notes','Evidence level',key==='priority'?'Question':'Published usage or issue','Evidence and limits','Proposed action','Next check',
            'Source 1','Source 2','Source 3','Source location 1','Source location 2','Source location 3','Compare records','Original preparation','Recorded locality','Field number','Finding ID','Earlier finding ID','Specimen ID','Identification ID','Group opinion ID','Related specimen IDs','Original classification','Original qualifier','Occurrence ID',
            ...(names?['Review scope']:geo?['Review scope','Original epoch','Publisher epoch','Publisher age','Proposed epoch','Proposed age','Recorded formation']:[]),
            ...(printed?['Published number or figure','Published name only','Published material','Comparison with catalogue','First matching export','Occurrence ID in first match','Catalogue history']:[]),
            ...(key==='quarry'?['Quarry index number','Name in site report','PBDB name for site','Index relationship','Other age reference','Competing age evidence']:[])],
           [16,32,28,17,26,27,38,70,62,25,33,33,33,61,56,56,33,48,47,25,28,28,25,32,25,48,51,26,37,...(names?[24]:geo?[18,21,24,22,23,22,25]:[]),...(printed?[30,34,49,36,24,42,60]:[]),...(key==='quarry'?[23,32,32,28,26,59]:[])]);
          if(printed){
            const s=wb.worksheets.getItem(title), offset=geo?36:30;
            dim(s,0,offset,1,4).format.fill='#315974';
            dim(s,0,offset+4,1,3).format.fill='#495A56';
            dim(s,1,offset+4,cfg[key].length,3).format.fill='#F3F6F5';
            dim(s,1,offset,cfg[key].length,4).format.fill='#EFF5FA';
            if(geo){
              dim(s,1,30,cfg[key].length,3).format.fill='#F5F3EF';
              dim(s,1,33,cfg[key].length,2).format.fill='#FFF5DE';
              dim(s,0,33,1,2).format.fill=gold;
              dim(s,0,43,1,4).format.fill='#315974';
              dim(s,1,43,cfg[key].length,4).format.fill='#EFF5FA';
              dim(s,0,47,1,2).format.fill='#744732';
              dim(s,1,47,cfg[key].length,2).format.fill='#F9F3EF';
            }
          }
        }
      }
    }
  }
  if(nineteenth){
    supplementary('Detailed Review','CMdetailed',cfg.detailed,cfg.detailedLinks,
      ['Catalogue','Original scientific name','Finding','Decision','Notes','Review set','Material or issue','Specimen evidence','Proposed action','Next check',
       'Source 1','Source 2','Source 3','Scientific context','Evidence limits','Question','Compare records','Original preparation','Recorded locality','Field number',
       'Finding ID','Earlier finding ID','Specimen ID','Identification ID','Group opinion ID','Related specimen IDs','Original classification','Original qualifier','Occurrence ID','Scope of decision',
       'Source 4','Source 5','Source 6','Source location 1','Source location 2','Source location 3','Source location 4','Source location 5','Source location 6','PBDB opinion numbers','Quarry index number',
       'Published name in GBIF','GBIF Backbone match','GBIF Backbone accepted','Catalogue of Life match','Reading the two lists','Media count','Backbone rank','Catalogue of Life rank','Backbone broader rank','Catalogue of Life broader rank',
       'Name reference 1','Name reference 2','Name reference 3','Name reference 4','Name reference 5','Name source detail 1','Name source detail 2','Name source detail 3','Name source detail 4','Name source detail 5'],
      [16,32,26,17,26,23,27,63,52,58,30,29,29,72,52,36,36,48,47,24,28,28,25,32,25,48,51,26,37,27,30,27,27,58,58,58,58,58,58,36,25,
       32,39,39,36,72,17,20,24,25,28,28,28,28,28,28,58,58,58,58,58]);
    const s=wb.worksheets.getItem('Detailed Review');
    dim(s,0,9,1,1).format.fill=teal;
    dim(s,0,13,1,3).format.fill='#315974';
    dim(s,1,13,cfg.detailed.length,3).format.fill='#EFF5FA';
    dim(s,1,17,cfg.detailed.length,3).format.fill='#F5F3EF';
    dim(s,0,41,1,10).format.fill='#315974';
    dim(s,1,41,cfg.detailed.length,10).format.fill='#EFF5FA';
    dim(s,0,51,1,10).format.fill='#495A56';
    dim(s,0,29,1,1).format.fill=gold;
    dim(s,1,29,cfg.detailed.length,1).format.fill='#FFF5DE';
  }
  const comparisons=[];
  if(twentieth)comparisons.push(['Evidence Follow-up','CMfocused',cfg.focused,cfg.focusedLinks]);
  if(twentyfirst)comparisons.push(['Specimen Tests','CMtests',cfg.tests,cfg.testsLinks]);
  if(twentysecond)comparisons.push(['Specimen Evidence','CMinvestigations',cfg.investigations,cfg.investigationsLinks]);
  function addComparison([tab,tableName,items,links]){
    supplementary(tab,tableName,items,links,
      ['Catalogue','Original scientific name','Finding','Decision','Notes','Review set','Material or issue','Specimen evidence','Proposed action','Next check',
       'Source 1','Source 2','Source 3','Context','Limits of the evidence','Question','Compare records','Original preparation','Recorded locality','Field number',
       'Finding ID','Earlier finding ID','Specimen ID','Identification ID','Group opinion ID','Related specimen IDs','Original classification','Original qualifier','Occurrence ID','Scope of decision',
       'Source 4','Source 5','Source 6','Source location 1','Source location 2','Source location 3','Source location 4','Source location 5','Source location 6',
       'Source 7','Source 8','Source location 7','Source location 8'],
      [16,30,24,17,24,21,32,55,44,53,29,27,28,65,52,38,38,46,44,22,28,28,25,32,25,51,52,26,37,25,28,28,28,52,52,52,52,52,52,28,28,52,52]);
    const s=wb.worksheets.getItem(tab),n=items.length;
    dim(s,0,9,1,1).format.fill=teal;
    dim(s,0,13,1,3).format.fill='#315974';
    dim(s,1,13,n,3).format.fill='#EFF5FA';
    dim(s,1,17,n,3).format.fill='#F5F3EF';
    dim(s,0,29,1,1).format.fill=gold;
    dim(s,1,29,n,1).format.fill='#FFF5DE';
  }
  comparisons.forEach(addComparison);
  if(twentysecond){
    const labels=['Original name','Change level','Specimens','Proposed name','Recorded → proposed','Original qualifier','Scope',
      ...Object.keys(cfg.levelCounts).slice(0,9),'Nature of proposal','Identification ID','Group opinion ID'];
    const widths=[31,25,14,32,53,23,21,32,36,31,36,37,36,35,38,36,50,32,26];
    const rows=cfg.levelRows,n=rows.length,s=sheet('Change Levels',labels,teal,false,labels,widths);
    const region=dim(s,1,0,n,labels.length);
    region.values=rows;
    region.format={font:font(),verticalAlignment:'center',wrapText:true};
    dim(s,1,0,n,1).format.fill='#F5F3EF';
    dim(s,0,1,1,1).format.fill=gold;dim(s,1,1,n,1).format.fill='#FFF5DE';
    dim(s,1,1,n,1).format.font=font('#754511',true);
    dim(s,0,3,1,2).format.fill=teal;dim(s,1,3,n,2).format.fill='#F1F8F6';
    dim(s,1,2,n,1).setNumberFormat('#,##0');
    dim(s,0,7,1,6).format.fill=teal;dim(s,0,13,1,4).format.fill='#315974';
    dim(s,1,7,n,6).format.fill='#F1F8F6';dim(s,1,13,n,4).format.fill='#EFF5FA';
    dim(s,1,17,n,2).format.font=font('#526573');
    sizeResearchRows(s,rows,widths);table(s,labels,n,'CMchangelevels');
  }
  if(twentythird)addComparison(['Cast Sources','CMcastSources',cfg.casts,cfg.castsLinks]);
  if(twentyfourth){
    supplementary('Family Review','CMfamilyGroups',cfg.familyGroups,cfg.familyGroupsLinks,
      ['Original scientific name','Specimens','Finding','Decision','Notes','Original family','Conclusion','Evidence and limits','Next check',
       'Numbers in print','New proposals','Prior status','Original qualifier','Original order','Original classification','Decision scope',
       'Source 1','Source 2','Source 3','Identification ID','Group check ID','Group opinion ID','Source location 1','Source location 2','Source location 3','Catalogue numbers'],
      [30,14,24,17,24,21,44,70,49,15,14,18,23,20,45,23,30,30,30,31,30,25,54,54,54,76]);
    supplementary('Family Specimens','CMfamilyRows',cfg.familyRows,cfg.familyRowsLinks,
      ['Catalogue','Original scientific name','Finding','Decision','Notes','Decision scope','Change level','Proposed name','Evidence and limits',
       'Next check','Basis','Source','Source location','Possible cast model','Original preparation','Recorded locality','Recorded formation',
       'Original qualifier','Type label','Specimen ID','Specimen check ID','Identification ID','Group check ID','Group opinion ID',
       'Earlier specimen opinion','Occurrence ID','Original classification','Field number'],
      [15,30,26,17,23,24,20,28,61,48,22,29,54,19,42,42,26,21,18,25,24,31,30,23,26,38,45,22]);
    for(const [name,rows] of [['Family Review',cfg.familyGroups],['Family Specimens',cfg.familyRows]]){
      const sh=wb.worksheets.getItem(name);
      dim(sh,0,8,1,1).format.fill=teal;
      dim(sh,1,8,rows.length,1).format.fill='#F1F8F6';
      if(name==='Family Specimens'){
        dim(sh,1,14,rows.length,5).format.fill='#F5F3EF';
        for(const [i,r] of rows.entries())if(r[7]){
          dim(sh,i+1,5,1,3).format.fill='#DAF1E6';
          dim(sh,i+1,5,1,3).format.font=font('#145743',true);
        }
      }else dim(sh,1,11,rows.length,4).format.fill='#F5F3EF';
    }
    const titles=['Catalogue','GBIF ID','Atlas category','Original scientific name','Type label','Original preparation','Specimen ID'];
    const w=[15,19,21,32,20,55,27], cards=cfg.sharedCards;
    const sh=sheet('Atlas Links',titles,teal,false,titles,w);
    const data=cards.map(r=>r.slice(0,7));
    const area=dim(sh,1,0,data.length,7);
    area.values=data;area.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:44};
    const links=dim(sh,1,0,data.length,1);
    links.formulas=cards.map(r=>[hyperlink(r[7],r[0])]);links.format.font=linkFont;
    sizeResearchRows(sh,data,w);table(sh,titles,data.length,'CMsharedCards');
  }
  if(twentyfifth){
    const values=cfg.reassessment;
    supplementary('Conflict Review','CMconflicts',values,cfg.reassessmentLinks,
      ['Catalogue','Original scientific name','Finding','Decision','Notes','Decision scope','Change level','Proposed name',
       'Conclusion','Evidence','Limits and conflicts','Next check','Earlier proposed name','Possible cast model','Confidence',
       'Original preparation','Recorded locality','Recorded formation','Original qualifier','Type label',
       'Specimen ID','Review ID','Identification ID','Family specimen check','Earlier specimen opinion','Occurrence ID','Original classification',
       'Field number','Historical name','Species authority','Comparison','Source 1','Source 2','Source 3','Source 4','Source 5','Source 6','Source locations'],
      [15,28,25,17,22,23,21,28,45,66,66,53,28,20,25,41,43,23,18,16,25,24,32,26,26,34,49,16,29,25,71,32,32,32,32,32,32,95]);
    const sh=wb.worksheets.getItem('Conflict Review');
    dim(sh,1,15,values.length,5).format.fill='#F5F3EF';
    dim(sh,1,8,values.length,1).format.fill='#ECF4F8';
    dim(sh,1,12,values.length,2).format.fill='#F4F0FA';
    for(const [i,row] of values.entries()){
      if(row[7]){
        dim(sh,i+1,5,1,3).format.fill='#DAF1E6';
        dim(sh,i+1,5,1,3).format.font=font('#145743',true);
      }else if(['Tooth position','Number check','Cast lead'].includes(row[2])){
        dim(sh,i+1,2,1,1).format.fill='#FFF0CF';
        dim(sh,i+1,2,1,1).format.font=font('#754511',true);
      }
    }
  }
  if(twentysixth){
    const values=cfg.traces;
    supplementary('Teeth and Casts','CMtraces',values,cfg.traceLinks,
      ['Catalogue','Original scientific name','Finding','Decision','Notes','Decision scope','Conclusion','Evidence','Limits and conflicts',
       'Next check','Confidence','Earlier proposed name','Possible cast model','Earlier finding','Original preparation','Recorded locality',
       'Recorded formation','Original qualifier','Type label','Field number','Specimen ID','Evidence ID','Identification ID',
       'Earlier review ID','Occurrence ID','Original classification','Comparison','Source 1','Source 2','Source 3','Source 4','Source 5','Source 6','Source locations'],
      [15,28,23,17,22,23,47,68,68,58,27,29,23,22,42,44,22,19,17,17,25,24,32,26,36,49,87,32,32,32,32,32,32,100]);
    const sh=wb.worksheets.getItem('Teeth and Casts');
    dim(sh,1,0,values.length,34).format.rowHeight=205;
    dim(sh,1,14,values.length,6).format.fill='#F5F3EF';
    dim(sh,1,11,values.length,3).format.fill='#F4F0FA';
    dim(sh,1,26,values.length,1).format.fill='#ECF4F8';
  }
  makeSummary(summary);
  if(views)await views.populate({wb,work,read,dim,table,font,hyperlink,linkFont,dark,blue,teal,ink,gold});
  await fs.writeFile(integrated?work+'/columns.json':'workbook_columns.json',
      JSON.stringify({specKeys,ambKeys,reviewKeys,decisionKeys:cfg.decisions},null,2)+'\n');
  wb.recalculate();
  console.log('Summary values',JSON.stringify(summary.getRange('B6:D11').values),
    JSON.stringify(summary.getRange('B25:H25').values));
  if(views){
    globalThis.gc?.();
    console.log('Exporting checked layout',new Date().toISOString());
    await views.checkBeforeExport(wb);
  }
  const out=await SpreadsheetFile.exportXlsx(wb);
  if(views){
    globalThis.gc?.();
    console.log('Saving checked layout',new Date().toISOString());
  }
  await out.save(work+'/layout.xlsx');
  if(views)return console.log('Review layout saved. Run the independent reopen checks before assembly.');
  const check=await SpreadsheetFile.importXlsx(await FileBlob.load(work+'/layout.xlsx'));
  for(const [s,r] of [['Specimens','A1:H8'],['Taxonomy Review','A1:G7'],['Ambiguous Records','A1:F6'],
      ['Summary','A1:H25'],['Summary','A26:H53'],...(integrated?[['Summary','A54:H68'],[decisionsTab,'A1:H5'],
       ['Taxonomy Review','G1:K6'],['Taxonomy Review','R1:U5'],[decisionsTab,'S1:U3']]:[]),
      ...(ninth?[['Summary','A70:H77'],['Holotype Review','A1:G5']]:[]),
      ...(tenth?[['Summary','A78:H95'],['Holotype Review','A181:G185'],['Age Review','A1:J4'],['Age Review','K1:N4'],['Related Records','A1:H4']]:[]),
      ...(eleventh?[['Summary','A96:H111'],['Type Follow-up','A1:I5'],['Type Follow-up','G59:L62'],['Type Follow-up','F93:I97'],['Type Follow-up','J1:P4'],['Holotype Review','AD1:AF6'],['Related Records','R1:T6']]:[]),
      ...(twelfth?[['Summary','A112:H126'],['Literature Review','A1:I5'],['Literature Review','J1:P5'],['Type Follow-up','Y1:AB4']]:[]),
      ...(thirteenth?[['Summary','A127:H141'],['Evidence Review','A1:I5'],['Evidence Review','J1:P4'],['Evidence Review','U1:AA3'],['Literature Review','Y1:AB4']]:[]),
      ...(twentysixth?[['Summary','A386:H401'],['Teeth and Casts','A1:G4'],['Teeth and Casts','G1:J4'],
        ['Teeth and Casts','G5:J8'],['Teeth and Casts','AA1:AC4'],['Teeth and Casts','AG1:AH4']]:[]),
      ...(twentyfifth?[['Summary','A371:H385'],['Conflict Review','A1:I4'],['Conflict Review','I1:L4'],
        ['Conflict Review','A6:I9'],['Conflict Review','I10:O11'],['Conflict Review','AE1:AH4']]:[]),
      ...(twentyfourth?[['Summary','A346:H369'],['Family Review','A1:I4'],['Family Specimens','A1:J4'],
        ['Family Specimens','A'+(cfg.familyRows.findIndex(r=>r[7])+2)+':J'+(cfg.familyRows.findIndex(r=>r[7])+4)],['Atlas Links','A1:G9']]:[]),
      ...(twentythird?[['Summary','A333:H345'],['Cast Sources','A1:J4'],['Cast Sources','A5:J7'],
        ['Cast Sources','K1:P4'],['Cast Sources','Q1:AA4'],['Cast Sources','AE2:AQ3']]:[]),
      ...(twentysecond?[['Summary','A315:H332'],['Specimen Evidence','A1:J4'],['Specimen Evidence','A5:J8'],
          ['Specimen Evidence','K1:P4'],['Specimen Evidence','AE3:AQ4'],['Change Levels','A1:G11'],['Change Levels','H1:M11'],
          ['Change Levels','N1:S11']]:[]),
      ...(twentyfirst?[['Summary','A293:H307'],['Summary','A308:H314'],['Specimen Tests','A1:J4'],['Specimen Tests','A5:J7'],['Specimen Tests','A8:J11'],
        ['Specimen Tests','K1:P4'],['Specimen Tests','Q5:AB7'],['Specimen Tests','AE1:AM4'],['Specimen Tests','AN1:AQ6']]:[]),
      ...(twentieth?[['Summary','A278:H292'],['Evidence Follow-up','A1:J4'],['Evidence Follow-up','A5:J7'],['Evidence Follow-up','A8:J11'],
        ['Evidence Follow-up','K1:P4'],['Evidence Follow-up','AE1:AM4'],['Evidence Follow-up','AN1:AQ4'],['Evidence Follow-up','AE5:AM6'],['Evidence Follow-up','Q8:AB11']]:[]),
      ...(nineteenth?[['Summary','A260:H277'],['Detailed Review','AP1:AU4'],['Detailed Review','AP43:AU46'],['Detailed Review','AV39:BD45'],['Detailed Review','A1:J5'],['Detailed Review','K1:P4'],
        ['Detailed Review','A39:J46'],['Detailed Review','AE1:AI5']]:[]),
      ...(eighteenth?[['Summary','A235:H259'],['Specimen Rechecks','A1:I5'],['Specimen Rechecks','J1:P4'],
        ['Specimen Rechecks','AE1:AH6'],['Specimen Rechecks','AI1:AK4'],['Verdigre Evidence','A1:I5'],['Verdigre Evidence','AE1:AN5'],['Verdigre Evidence','AO1:AQ4'],['Verdigre Evidence','AR1:AW4']]:[]),
      ...(seventeenth?[['Summary','A212:H234'],['Further Evidence','A1:I5'],['Further Evidence','J1:P4'],
        ['Verdigre Age','A1:I5'],['Verdigre Age','AD1:AJ5']]:[]),
      ...(sixteenth?[['Summary','A191:H211'],['Priority Records','A1:I5'],['Unresolved Names','A1:I5'],['Unresolved Names','J1:P4']]:[]),
      ...(fifteenth?[['Summary','A158:H172'],['Summary','A173:H190'],['Publication Checks','A1:I5'],['Publication Checks','K1:P4'],['Other Specimens','A1:I5'],['Other Specimens','J1:P4']]:[]),
      ...(fourteenth?[['Summary','A142:H157'],['Source Review','A1:I5'],['Source Review','J1:P4'],['Source Review','U1:AA4'],['Evidence Review','AA1:AC6']]:[])]){
    if(twentysixth&&process.argv.includes('--current-previews')&&!(s==='Teeth and Casts'||s==='Summary'&&r==='A386:H401'))continue;
    if(!twentysixth&&twentyfifth&&process.argv.includes('--current-previews')&&!(s==='Conflict Review'||s==='Summary'&&['A371:H385','A26:H53'].includes(r)))continue;
    if(!twentyfifth&&twentyfourth&&process.argv.includes('--current-previews')&&!(['Atlas Links','Family Review','Family Specimens'].includes(s)||s==='Summary'&&['A346:H369','A26:H53'].includes(r)))continue;
    const snap=await check.inspect({kind:'table',range:"'"+s+"'!"+r,include:'values,formulas',tableMaxRows:3,tableMaxCols:6,maxChars:500});
    console.log(s,r,snap.ndjson);
    const png=await check.render({sheetName:s,range:r,scale:1,format:'png'});
    await fs.writeFile(work+'/'+s.replaceAll(' ','')+r.split(':')[0]+'.png',new Uint8Array(await png.arrayBuffer()));
  }
  const errors=await check.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',
    options:{useRegex:true,maxResults:8},maxChars:500});
  console.log(errors.ndjson);
  // Exercise the live totals on the in-memory reimport, without changing the output.
  const b=check.worksheets.getItem('Taxonomy Review').getRange('B2');
  const v=b.values[0][0];
  b.values=[[v+1]];check.recalculate();
  const total=check.worksheets.getItem('Summary').getRange('C7').values[0][0];
  if(total!==m.count.included+1)throw Error('Summary formula recalculation failed');
  console.log('Recalculation verified',total);
  if(integrated){
    b.values=[[v]];
    const d=check.worksheets.getItem(decisionsTab).getRange('D2');
    const summary=check.worksheets.getItem('Summary');
    for(const [choice,expected] of [['Approved',[4127,5098,1,1,0]],['Invalid',[4127,5098,0,0,1]],
        ['Pending',[4128,5099,0,0,0]]]){
      d.values=[[choice]];check.recalculate();
      const got=['G56','H56','G57','H57','H61'].map(k=>summary.getRange(k).values[0][0]);
      if(JSON.stringify(got)!==JSON.stringify(expected))throw Error('Decision checks '+choice+JSON.stringify(got));
    }
    if(ninth){
      const h=check.worksheets.getItem('Holotype Review').getRange('D2');
      for(const [v,expected] of [['Deferred',cfg.holotypes.length-1],['Pending',cfg.holotypes.length]]){
        h.values=[[v]];check.recalculate();
        if(summary.getRange('G71').values[0][0]!==expected||summary.getRange('H56').values[0][0]!==5099)
          throw Error('Independent holotype decision totals');
      }
    }
    if(tenth)for(const [name,n,at] of [['Age Review',330,79],['Related Records',10,88],['Holotype Review',336,71]]){
       const cell=check.worksheets.getItem(name).getRange('D'+(n+1));
       for(const choice of ['Approved','Pending']){
         cell.values=[[choice]];check.recalculate();
         const delta=choice==='Approved'?1:0;
         if(summary.getRange('G'+at).values[0][0]!==n-delta||summary.getRange('G'+(at+1)).values[0][0]!==delta||
            summary.getRange('H56').values[0][0]!==5099)throw Error('Decision test '+name);
       }
    }
    console.log('Decision totals verified after temporary changes on the reopened test copy');
    if(eleventh){
      const list=check.worksheets.getItem('Type Follow-up'),val=k=>summary.getRange(k).values[0][0];
      if(val('C101')!==95||val('G101')!==102||val('H108')!==102||val('C97')!==31)throw Error('Scope counts');
      for(const [addr,choice,count,invalid] of [['D2','Approved',101,0],['D103','Invalid',101,1],['D55','Declined',101,0]]){
        const cell=list.getRange(addr);cell.values=[[choice]];check.recalculate();
        if(val('G97')!==count||val('G102')!==invalid||val('G71')!==336||val('G88')!==10)throw Error('Follow-up decision '+addr);
        cell.values=[['Pending']];check.recalculate();
      }
      console.log('Follow-up formulas and decision independence verified');
      if(twelfth){
        if(val('C113')!==23||val('C120')!==14||val('D120')!==8||val('G122')!==5||val('H123')!==64)throw Error('Literature totals');
        const cell=check.worksheets.getItem('Literature Review').getRange('D2');
        for(const choice of ['Approved','Invalid','Pending']){
          cell.values=[[choice]];check.recalculate();
          if(val('G113')!==(choice==='Pending'?64:63)||val('G114')!==Number(choice==='Approved')||
             val('G118')!==Number(choice==='Invalid')||val('G97')!==102||val('G71')!==336)throw Error('Independent literature decision');
        }
        console.log('Literature summary, decisions and earlier totals verified');
      }
      if(thirteenth){
        if(val('C128')!==13||val('C135')!==1||val('D135')!==7||val('G137')!==4||val('H138')!==41)throw Error('Evidence totals');
        const cell=check.worksheets.getItem('Evidence Review').getRange('D2');
        for(const choice of ['Approved','Invalid','Pending']){
          cell.values=[[choice]];check.recalculate();
          if(val('G128')!==(choice==='Pending'?41:40)||val('G129')!==Number(choice==='Approved')||
             val('G133')!==Number(choice==='Invalid')||val('G113')!==64||val('G97')!==102||val('G71')!==336)throw Error('Independent evidence decision');
        }
        console.log('Evidence summary, decisions and earlier totals verified');
      }
      if(fourteenth){
        if(val('C143')!==6||val('C150')!==1||val('D150')!==6||val('G152')!==1||val('H153')!==28||
           val('C155')!==73||val('D155')!==6||val('F155')!==15||val('G155')!==1||val('H155')!==95)throw Error('Source totals');
        const cell=check.worksheets.getItem('Source Review').getRange('D2');
        for(const choice of ['Approved','Invalid','Pending']){
          cell.values=[[choice]];check.recalculate();
          if(val('G143')!==(choice==='Pending'?28:27)||val('G144')!==Number(choice==='Approved')||
             val('G148')!==Number(choice==='Invalid')||val('G128')!==41||val('G113')!==64||val('G97')!==102||val('G71')!==336)
            throw Error('Independent source decision');
        }
        console.log('Source review, decisions and all 95 findings verified');
      }
      if(twentysixth){
        for(const [a,n] of Object.entries({C387:1,C388:1,C389:2,C390:1,C391:1,C392:1,C393:7,G387:7,G388:0,G391:0}))
          if(val(a)!==n)throw Error('Teeth and Casts '+a+' '+val(a));
      }
      if(twentyfifth){
        for(const [a,n] of Object.entries({C372:2,C373:3,C374:1,C375:2,C376:2,C377:10,G372:10,G373:0,G376:0}))
          if(val(a)!==n)throw Error('Conflict review '+a+' '+val(a));
      }
      if(twentyfourth){
        for(const [a,n] of Object.entries({C347:13,C351:66,G347:66,C354:3,C355:33,C356:8,G354:784,C360:784,C361:44,C362:3,C363:19}))
          if(val(a)!==n)throw Error('Family review '+a+' '+val(a));
      }
      if(twentythird){
        for(const [a,n] of Object.entries({C334:4,C335:2,C336:6,C337:5,C338:0,G334:6,G338:0}))
          if(val(a)!==n)throw Error('Cast review '+a+' '+val(a));
      }
      if(twentysecond){
        for(const [a,n] of Object.entries({C316:2,C317:1,C318:4,C319:7,C328:605,D328:5678,G316:7,G320:0}))
          if(val(a)!==n)throw Error('Change levels or evidence count '+a+' '+val(a));
      }
      if(twentyfirst){
        for(const [a,n] of Object.entries({C309:50,C310:693,C311:6,C312:4,C313:753,G309:1,G310:4,G311:5}))
          if(val(a)!==n)throw Error('Evidence distribution '+a);
      }
      if(fifteenth){
        for(const [address,wanted] of Object.entries({C159:9,C166:5,D166:1,F168:1,H169:22,C171:82,D171:1,F171:12,G171:0,H171:95,C187:726,G178:726,G181:66127,G183:66072,G185:65346}))
          if(val(address)!==wanted)throw Error(address+' expected '+wanted+' got '+val(address));
        for(const [sheet,pending,approved,bad,n] of [['Publication Checks','G159','G160','G164',22],['Other Specimens','G174','G175','G179',726],...(sixteenth?[['Priority Records','G192','G193','G196',9],['Unresolved Names','G199','G200','G203',753]]:[]),...(seventeenth?[['Further Evidence','G213','G214','G217',485],['Verdigre Age','G221','G222','G225',130]]:[]),
          ...(twentysixth?[['Teeth and Casts','G387','G388','G391',7]]:[]),
          ...(twentyfifth?[['Conflict Review','G372','G373','G376',10]]:[]),
          ...(twentyfourth?[['Family Review','G347','G348','G351',66],['Family Specimens','G354','G355','G358',784]]:[]),
          ...(twentythird?[['Cast Sources','G334','G335','G338',6]]:[]),
          ...(twentysecond?[['Specimen Evidence','G316','G317','G320',7]]:[]),
          ...(twentyfirst?[['Specimen Tests','G294','G295','G298',10]]:[]),
          ...(twentieth?[['Evidence Follow-up','G279','G280','G283',10]]:[]),
          ...(nineteenth?[['Detailed Review','G262','G263','G266',50]]:[]),
          ...(eighteenth?[['Specimen Rechecks','G236','G237','G240',73],['Verdigre Evidence','G244','G245','G248',130]]:[])]){

          const c=check.worksheets.getItem(sheet).getRange('D2');
          for(const choice of ['Approved','Invalid','Pending']){
            c.values=[[choice]];check.recalculate();
            if(val(pending)!==(choice==='Pending'?n:n-1)||val(approved)!==Number(choice==='Approved')||
                val(bad)!==Number(choice==='Invalid')||val('G143')!==28||val('H171')!==95||
                (sheet==='Cast Sources'&&val('G316')!==7)||
                (sheet==='Specimen Tests'&&val('G279')!==10)||
                (sheet==='Evidence Follow-up'&&val('G262')!==50))throw Error('Independent check '+sheet);
          }
        }
        console.log('New summaries and independent approval controls verified');
      }
    }
  }
}
