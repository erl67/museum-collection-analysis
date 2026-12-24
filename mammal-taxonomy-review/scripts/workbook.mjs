// Run via build.py. Self-contained worksheet blocks use only literal HYPERLINK
// arguments. Their rows can be placed in sequence without rewriting formulas.
import { Workbook, SpreadsheetFile, FileBlob } from '@oai/artifact-tool';
import fs from 'node:fs/promises';
const read = async file => JSON.parse(await fs.readFile(file, 'utf8'));
const cfg = await read('.work/workbook.json');
const m = await read('summary.json');
const [mode, block] = process.argv.slice(2);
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
  'name_genus','name_epithet','third_epithet','wiki_query',...cfg.gbif, 'verbatimIdentification','verbatimTaxonRank'];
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
const sheet = (name,keys,tab,review=false)=>{
  const s=wb.worksheets.add(name);
  s.showGridLines=false; s.tabColor=tab;
  s.freezePanes.freezeRows(1); s.freezePanes.freezeColumns(2);
  const a=dim(s,0,0,1,keys.length);
  a.values=[keys.map(k=>commonNames[k]??(review?(reviewNames[k]??title(k)):k))];
  a.format={rowHeight:35,font:font('#FFFFFF',true),fill:dark,verticalAlignment:'center',
      horizontalAlignment:'center',wrapText:true};
  a.format.borders={insideVertical:{style:'thin',color:'#FFFFFF'}};
  keys.forEach((k,i)=>{dim(s,0,i,1,1).format.columnWidth=width(k);});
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
  const set=(ref,value)=>{const a=s.getRange(ref); if(typeof value==='string'&&value.startsWith('='))a.formulas=[[value]];
                           else a.values=[[value]];};
  const reg=(where)=>s.getRange(where);
  reg('B2:H54').format={font:font(),verticalAlignment:'center',rowHeight:18};
  [2,33,15,18,3,34,15,18].forEach((wid,i)=>dim(s,0,i,1,1).format.columnWidth=wid);
  reg('A1').format.rowHeight=6;
  set('B2','Carnegie Museum of Natural History    /    Vertebrate Paleontology mammal taxonomy review');
  reg('B2:H2').format.font=font(dark,true,14); reg('B2:H2').format.rowHeight=29;
  reg('B2:H2').format.borders={bottom:{style:'thin',color:'#9BB6C5'}};
  set('B3','Summary'); reg('B3').format.font=font('#526573',true);
  set('C3','Phase 1     '+m.source_file+'     Catalogue records, including lots and casts');
  reg('C3').format.font=font('#526573'); reg('B4').format.rowHeight=6;
  function heading(row,one,two){
    set('A'+row,'x'); reg('A'+row).format.font=font('#AAC2CC');
    for(const [begin,data] of [[1,one],[5,two]]) {
      const header=dim(s,row-1,begin,1,3);
      header.values=[data]; header.format={fill:dark,font:font('#FFFFFF',true),horizontalAlignment:'center',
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
  heading(38,['Catalogue destinations','Records','Share'],['Wikipedia searches','Count','Level']);
  [['Paleo Atlas',m.count.included-m.atlas_cases['(blank)']],['GBIF duplicate fallback',m.atlas_cases['(blank)']],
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
    ['Catalogue numbers','The first column opens the Atlas card. For 18 unlisted records it opens GBIF. Column M identifies the destination.'],
    ['Research','Use the identification ID across sheets. The teal headers mark the blank research fields. Searches are for orientation.'],
    ['Source','Carnegie Museums, CM Vertebrate Paleontology Collection, GBIF dataset 10.15468/hw4khc.']
  ];
  notes.forEach(([k,v],i)=>{const j=46+i;set('B'+j,k);reg('B'+j).format.font=font('#224D69',true);set('C'+j,v);});
  set('C53',hyperlink('https://doi.org/10.15468/hw4khc',notes.at(-1)[1]));reg('C53').format.font=linkFont;
  reg('B46:H53').format.rowHeight=21;
}
async function main() {
  fillRecords(spec,specKeys,cfg.first,0);
  table(spec,specKeys,m.count.included,'CMspecimens');
  const n=m.count.included+1;
  spec.getRange('A2:A'+n).conditionalFormats.addCustom('=$M2="GBIF fallback"',{fill:'#FFF0CF',font:{color:'#7D4D05',bold:true}});
  spec.getRange('M2:M'+n).conditionalFormats.addCustom('=$M2="GBIF fallback"',{fill:'#FFF0CF',font:{color:'#7D4D05',bold:true}});
  spec.getRange('L2:L'+n).conditionalFormats.addCustom('=$L2<>""',{fill:'#FFF0CF',font:{color:'#7D4D05'}});
  const review=sheet('Taxonomy Review',reviewKeys,teal,true);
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
  makeSummary(summary);
  await fs.writeFile('workbook_columns.json',JSON.stringify({specKeys,ambKeys,reviewKeys},null,2)+'\n');
  wb.recalculate();
  console.log('Summary values',JSON.stringify(summary.getRange('B6:D11').values),
    JSON.stringify(summary.getRange('B25:H25').values));
  const out=await SpreadsheetFile.exportXlsx(wb);
  await out.save('.work/layout.xlsx');
  const check=await SpreadsheetFile.importXlsx(await FileBlob.load('.work/layout.xlsx'));
  for(const [s,r] of [['Specimens','A1:H8'],['Taxonomy Review','A1:G7'],['Ambiguous Records','A1:F6'],
      ['Summary','A1:H25'],['Summary','A26:H53']]){
    const snap=await check.inspect({kind:'table',range:"'"+s+"'!"+r,include:'values,formulas',tableMaxRows:3,tableMaxCols:6,maxChars:500});
    console.log(s,r,snap.ndjson);
    const png=await check.render({sheetName:s,range:r,scale:1,format:'png'});
    await fs.writeFile('.work/'+s.replaceAll(' ','')+r.split(':')[0]+'.png',new Uint8Array(await png.arrayBuffer()));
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
}
