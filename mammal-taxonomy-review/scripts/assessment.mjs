// Independent decision support only. Run after scripts/assess_proposals.py.
import fs from 'node:fs/promises';
import {Workbook, SpreadsheetFile, FileBlob} from '@oai/artifact-tool';
const dir='.work/triage', dest=dir+'/CM_Mammal_Proposal_Assessment.xlsx';
const data=JSON.parse(await fs.readFile(dir+'/data.json','utf8'));
const book=Workbook.create({defaultFont:'Arial'});
const ink='#203846', navy='#193748', teal='#146961', label='#365567', sand='#FCF4DF', mint='#DFF2E9', red='#FAEAE3';
const colours={'Recommend approval':[mint,'#115E4D'],'Check first':[sand,'#784A09'],'Hold as written':[red,'#923813']};
const font=(size=10,color=ink,bold=false)=>({name:'Arial',size,color,bold});
const col=i=>String.fromCharCode(65+i);
const overview=book.worksheets.add('Assessment');
const sheets={
 Proposals:{
 h:['Source row','Recommendation','Original identification','Records','Start here','Change level','Recorded value','Proposed value','Why','Scope or next check','Question','Applies to','Holotypes','Restricted records','Alternatives','Main source','Decision cell in original','Decision on file','Identification ID','Proposal ID'],
 w:[10,21,30,10,13,17,29,30,42,42,26,16,12,13,13,13,25,15,32,23],href:15,stat:1,base:71,paint:teal},
 Evidence:{
 h:['Source row','Identification','Recommendation','Evidence from name review','Main publication','Where to look','Main source','Alternative treatment on file','Earlier confidence','Example in original','Proposal ID'],
 w:[10,28,21,71,56,50,13,58,24,22,24],href:6,stat:2,base:94,paint:'#406178'},
 Cases:{
 h:['Source row','Catalogue','Question','Finding on file','Evidence for this specimen','Recommendation on name','Limit or next check for this row','Reader','GBIF ID','Proposal ID'],
 w:[10,16,23,21,70,21,44,14,18,23],href:7,stat:5,base:80,paint:'#945022'},
 Specimens:{
 h:['Catalogue','Source row','Recommendation','Original identification','Change level','Proposed value','Applies to','Type label','Also in Cases','Reader','GBIF ID','Comparison in original','Proposal ID'],
 w:[15,10,21,32,20,37,16,15,26,12,17,23,23],href:9,stat:2,base:35,paint:'#406178'},
 Sources:{
 h:['Source row','Identification','Role','Publication or dataset','Locator and limitations','Source','Proposal ID'],
 w:[10,29,16,69,64,14,24],href:5,base:62,paint:'#406178'},
 Checks:{
 h:['Question','Source rows','Evidence checked','Reference','What the source establishes','Source'],
 w:[25,27,22,42,65,13],href:5,base:69,paint:teal}
};
const previews={Assessment:'A1:G32',Proposals:'A1:J6',Evidence:'A1:G4',Cases:'A1:H5',Specimens:'A1:K9',Sources:'A1:F6',Checks:'A1:F6'};
const width=(s,widths)=>widths.forEach((n,i)=>s.getRange(col(i)+'1').format.columnWidth=n);
const header=(r,fill=navy)=>r.format={fill,font:font(10,'#FFFFFF',true),rowHeight:35,wrapText:true,verticalAlignment:'center',horizontalAlignment:'center'};
function link(u,caption){
 if(!u)return '="Local record"';
 if(!/^https?:\/\//.test(u)||u.length>255||u.includes('"'))throw new Error('Source URL '+u);
 return '=HYPERLINK("'+u+'","'+caption+'")';
}
function lines(x,w){
 let l=0;
 const limit=Math.floor(w*.94);
 for(const p of String(x??'').split('\n')){
  let n=0;l++;
  for(const t of p.split(' ')){
   if(t.length+n>limit){l+=Math.max(1,Math.floor((n?0:t.length)/limit));n=t.length%limit+1}
   else n+=t.length+1;
  }
 }
 return l;
}
for(const [key,c] of Object.entries(sheets)){
 const s=book.worksheets.add(key), rows=data[key], n=rows.length, m=c.h.length;
 s.showGridLines=false;s.tabColor=c.paint;
 const head=s.getRangeByIndexes(0,0,1,m);
 head.values=[c.h];
 const b=s.getRangeByIndexes(1,0,n,m);
 b.values=rows.map(row=>row.map((x,i)=>i===c.href?'':x));
 const target=s.getRangeByIndexes(1,c.href,n,1);
 target.formulas=rows.map(row=>[link(row[c.href],['Cases','Specimens'].includes(key)?'Record':'Open')]);
 const tb=s.tables.add('A1:'+col(m-1)+(n+1),true,'CM'+key);
 tb.style='TableStyleLight1';tb.showFilterButton=true;tb.showBandedRows=false;
 b.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:c.base,fill:'#FFFFFF'};
 width(s,c.w);
 header(head);
 if(key==='Proposals'){
  header(s.getRange('G1'),label);header(s.getRange('H1'),teal);header(s.getRange('E1'),teal);
  header(s.getRange('I1:J1'),'#375A6D');
  s.getRange('H2:H611').format.fill='#EDF7F4';
  s.getRange('H2:H611').format.font=font(10,'#105C55',true);
  s.getRange('E2:E611').format.font=font(10,teal,true);s.getRange('E2:E611').format.horizontalAlignment='center';
  for(const r of ['D2:D611','M2:O611']){s.getRange(r).format.horizontalAlignment='center';s.getRange(r).setNumberFormat('#,##0');}
 }else if(key==='Checks'){
  s.getRange('E2:E'+(n+1)).format.fill='#F0F8F6';
 }else if(key==='Evidence'||key==='Cases'||key==='Sources'){
  s.getRangeByIndexes(1,key==='Evidence'?3:4,n,1).format.fill='#F0F6F8';
 }
 const left=s.getRangeByIndexes(1,0,n,1);
 left.format.fill='#E8F0F4';left.format.font=font(10,navy,true);left.format.horizontalAlignment='center';
 target.format.font={...font(10,'#125D92',true),underline:'single'};target.format.horizontalAlignment='center';
 const fmtRuns=(fn,paint)=>{
   for(let k=0;k<n;){let j=k+1, v=fn(rows[k]);while(j<n&&fn(rows[j])===v)j++;paint(k+1,j-k,v);k=j;}
 };
 if(c.stat!==undefined)fmtRuns(row=>row[c.stat],(start,count,v)=>{
   const r=s.getRangeByIndexes(start,c.stat,count,1),[bg,fg]=colours[v];
   r.format.fill=bg;r.format.font=font(10,fg,true);r.format.horizontalAlignment='center';
 });
 fmtRuns(row=>Math.max(c.base,10+15*Math.max(...row.map((x,i)=>i===c.href?1:lines(x,c.w[i])))),(start,count,h)=>{
  if(h!==c.base)s.getRangeByIndexes(start,0,count,1).format.rowHeight=Math.min(405,h);
 });
 s.freezePanes.freezeRows(1);s.freezePanes.freezeColumns(2);
 console.log(key,n);
}
const s=overview;
s.showGridLines=false;s.tabColor=navy;
const base=s.getRange('A1:G32');
base.format={fill:'#FFFFFF',font:font(10),wrapText:true,rowHeight:26,verticalAlignment:'center'};
width(s,[30,12,13,12,13,13,66]);
const band=(addr,v,bg=navy,fg='#FFFFFF',size=11,height=27,bold=true)=>{
 const b=s.getRange(addr);b.merge();s.getRange(addr.split(':')[0]).values=[[v]];
 b.format={fill:bg,font:font(size,fg,bold),verticalAlignment:'center',rowHeight:height,wrapText:true,horizontalAlignment:'left'};
};
const block=(cell,val)=>{s.getRange(cell).values=[[val]]};
const formula=(cell,val)=>{s.getRange(cell).formulas=[['='+val]]};
band('A1:G1','Mammal taxonomy   /   Evidence for approval',navy,'#FFFFFF',17,37);
band('A2:G2','Carnegie Museum   ·   Vertebrate Paleontology   /   2024 catalogue   ·   Consolidated review   /   Advisory assessment only','#EBF1F4',navy,10,26);
band('A3:G3','Each proposal covers only the ranks shown. Preserve the original name, type flags, preparation, locality and age. All decisions remain with you.','#FFFFFF',ink,10,31,false);
s.getRange('A4:G4').values=[['Recommendation','Proposals','Records','Group rows','Single rows','Holotypes','How to use the recommendation']];
header(s.getRange('A4:G4'),label);
const decisions=Object.keys(colours);
const rationale=[
 'The evidence supports the specified change under the cited treatment. Referred material can still need examination.',
 'Resolve a competing treatment, label reading or referral before deciding. Look at the evidence and the specific check.',
 'The row combines questions, exceeds the evidence or leaves a rank open. Split the decision or clarify the scope first.'
];
const ref=(c)=>'Proposals!$'+c+'$2:$'+c+'$611';
for(const [j,v] of decisions.entries()){
 const r=j+5;
 block('A'+r,v);block('G'+r,rationale[j]);
 const reg=s.getRange('A'+r+':F'+r),[bg,fg]=colours[v];reg.format.fill=bg;reg.format.font=font(10,fg,true);
 s.getRange('A'+r).format.rowHeight=45;
 formula('B'+r,'COUNTIF('+ref('B')+',$A'+r+')');
 formula('C'+r,'SUMIF('+ref('B')+',$A'+r+','+ref('D')+')');
 formula('D'+r,'COUNTIFS('+ref('B')+',$A'+r+','+ref('L')+',"Group")');
 formula('E'+r,'B'+r+'-D'+r);
 formula('F'+r,'SUMIF('+ref('B')+',$A'+r+','+ref('M')+')');
}
block('A8','All proposals');block('G8','Group rows apply to one identification. Single rows apply to one specimen. Each record is counted once.');
for(const c of 'BCDEF')formula(c+'8','SUM('+c+'5:'+c+'7)');
s.getRange('A8:G8').format.fill='#E2ECF0';s.getRange('A8:G8').format.font=font(10,navy,true);s.getRange('A8').format.rowHeight=39;
s.getRange('B5:F8').setNumberFormat('#,##0');s.getRange('B5:F8').format.horizontalAlignment='center';
band('A9:G9','First set   /   Filter the Start here column on Proposals. These five questions are included in Recommend approval.',teal, '#FFFFFF',11,32);
s.getRange('A10:G10').values=[['Question','Proposals','Records','Source rows','','','What to decide']];
s.getRange('D10:F10').merge();header(s.getRange('A10:G10'),label);
const selections=[
 ['Apheliscidae family','Adopt the family for the listed genera. Row 384 also withdraws an order and is excluded.'],
 ['Herpetotheriid family','Retain each species and qualifier. Place these Herpetotherium and Copedelphys names in Herpetotheriidae.'],
 ['Altasciurus relictus','The published synonymy supports the new genus. It does not verify the identity of every Badwater tooth.'],
 ['Diacodexeidae spelling','The revision uses this family spelling. Keep the gazini synonymy separate.'],
 ['Heliscomys family','The paper establishing Heliscomyidae includes Heliscomys. Leave comparisons and open identifications unchanged.'],
 ['Mioclaenid family','Compare Mioclaenidae with placement as a subfamily of Hyopsodontidae. Make one consistent rank choice.'],
 ['Paradjidaumo synonymy','Check the minor and hypsodus types against the variation reported for trilophus. Both type numbers match.'],
 ['Spurimus family','Resolve the family using molar characters and the three named types before including the open records.'],
 ['Haplomylus ranks','Consider Apheliscidae independently of the proposal to leave order open.'],
 ['Montanacastor scope','Five figured teeth support the genus. Obtain the full specimen list before extending it to the other nine.'],
 ['Oreodont outlier','CM 92180 has a Permian entry. Check its label and field lot before changing the family across all five records.']
];
for(const [i,[topic,scope]] of selections.entries()){
 const r=(i<5?11:13)+i,subset=data.Proposals.filter(z=>z[10]===topic);
 if(!subset.length||new Set(subset.map(z=>z[1])).size!==1)throw new Error(topic);
 const [bg,fg]=colours[subset[0][1]];
 block('A'+r,topic);s.getRange('A'+r).format.fill=bg;s.getRange('A'+r).format.font=font(10,fg,true);
 formula('B'+r,'COUNTIF('+ref('K')+',$A'+r+')');
 formula('C'+r,'SUMIF('+ref('K')+',$A'+r+','+ref('D')+')');
 band('D'+r+':F'+r,subset.map(u=>u[0]).join(', '),i%2?'#F0F5F7':'#FFFFFF',ink,10,41,false);
 block('G'+r,scope);
 if(i%2)s.getRange('G'+r).format.fill='#F0F5F7';
}
block('A16','First set total');formula('B16','COUNTIF('+ref('E')+',"First set")');formula('C16','SUMIF('+ref('E')+',"First set",'+ref('D')+')');
band('D16:G16','One rank per proposal. No holotypes, separate cases or recorded alternative opinions in this set.',mint,'#115E4D',10,34,true);
s.getRange('A16:C16').format.fill=mint;s.getRange('A16:C16').format.font=font(10,teal,true);
band('A17:G17','What to examine next   /   Selected questions from Check first and Hold as written',label);
s.getRange('B11:C23').setNumberFormat('#,##0');s.getRange('B11:C23').format.horizontalAlignment='center';s.getRange('B11:C23').format.font=font(10,ink,true);
band('A24:G24','How to read this file',navy);
const notes=[
 ['Proposals','Filter by recommendation, level or question. Source row always means the row in Proposed changes in the original consolidated workbook, even after sorting.'],
 ['Evidence','The name summary and earlier confidence describe the saved research. See Cases for later specimen findings. These can resolve a type detail while leaving a name in dispute.'],
 ['Cases','Holotypes, restricted opinions and selected specimen questions can share a record. An agreement about a specimen does not settle its classification.'],
 ['Specimens','Each affected record appears once, with the catalogue number, GBIF ID and online reader link. The source row ties all tabs to the same proposal.'],
 ['Sources and Checks','Sources lists saved name references, including alternatives. Checks identifies targeted publication checks for this assessment. The remaining papers were assessed from the saved evidence.'],
 ['Decision scope','A group decision applies to a name as recorded, including cf., sp. or other limits. It does not confirm each fossil or alter a specimen-only opinion.'],
 ['Audit trail','The original decision cell and stable ID are on Proposals. No entry in this file writes to the original workbook, database or site.'],
 ['Source release','CM_Mammal_Taxonomy_Review_B026_Consolidated.xlsx   ·   Proposed changes, rows 2–611   ·   Mammal specimen reader and research opinions.']
];
notes.forEach(([a,b],j)=>{
 const r=25+j;block('A'+r,a);s.getRange('A'+r).format.font=font(10,navy,true);s.getRange('A'+r).format.fill='#E8F0F4';
 band('B'+r+':G'+r,b,j%2?'#F4F7F9':'#FFFFFF',ink,10,36,false);
});
s.freezePanes.freezeRows(4);
book.recalculate();
const xlsx=await SpreadsheetFile.exportXlsx(book);
await xlsx.save(dest);
console.log('Saved',dest);
const reloaded=await SpreadsheetFile.importXlsx(await FileBlob.load(dest));
for(const [name,range]of Object.entries(previews)){
 const sh=reloaded.worksheets.getItem(name);
 const result=await reloaded.inspect({kind:'region',sheetId:name,range,include:'values,formulas',maxChars:1500,tableMaxRows:4,tableMaxCols:8});
 await fs.writeFile(dir+'/'+name+'.txt',result.ndjson||JSON.stringify(result));
 const png=await reloaded.render({sheetName:name,range,format:'png',scale:1});
 await fs.writeFile(dir+'/'+name+'.png',new Uint8Array(await png.arrayBuffer()));
}
console.log('All sheets reopened and rendered.');
