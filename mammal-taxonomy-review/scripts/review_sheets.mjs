// Additional views in workbook.mjs. Keep Specimens first and the existing
// decision sheets authoritative. Navigation matches the keys after sorting.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const guide='Review guide', comparisons='Consolidated findings', proposals='Proposed changes',
      details='Finding details', refs='References', finder='Specimen finder';
import {followUp,current,display,selected} from './review_terms.mjs';
const independent=current||process.argv.some(a=>a==='b034'||a==='--b034');
const byRank=independent||process.argv.some(a=>a==='b033'||a==='--b033');
const families=byRank||process.argv.some(a=>a==='b032'||a==='--b032');
const evidence=families||process.argv.some(a=>a==='b031'||a==='--b031');
const wolves=evidence||process.argv.some(a=>a==='b030'||a==='--b030');
const montana=wolves||process.argv.some(a=>a==='b029'||a==='--b029');
const fresh=montana||process.argv.includes('b028')||process.argv.includes('--b028');
const updated=fresh||process.argv.includes('b027')||process.argv.includes('--b027');
const releaseTotals=followUp?[66463,8136,702,7684,648]:independent?[66463,7940,702,7684,648]:byRank?[66463,7383,702,7684,648]:families?[66463,7383,610,5682,556]:wolves?[66463,7383,610,5682,560]:montana?[66463,7381,610,5682,561]:updated?[66463,7375,610,5683,fresh?562:572]:[66463,7374,610,5683,610];
const tabs=[guide,comparisons,proposals,details,refs,finder];
export function reserve(wb){
  for(const label of tabs)wb.worksheets.add(label);
}
const q=s=>'"'+String(s).replaceAll('"','""')+'"';
const letters=n=>String.fromCharCode(n+65);
const log=message=>console.log(new Date().toISOString(),message, Math.round(process.memoryUsage().rss/1e6)+' MB');
const sourceRange=(sheet,col,n)=>"'"+sheet+"'!$"+col+"$2:$"+col+"$"+n;
const findRow=(expr,sheet,n,col='A')=>'MATCH('+expr+','+sourceRange(sheet,col,n)+',0)';
const jump=(sheet,col,match,text)=>'=HYPERLINK(' + q("#'"+sheet+"'!"+col)+'&('+match+'+1),'+q(text)+')';
const lengths={};
const measures=(matrix,widths,minimum)=>{
  // Excel's row height limit is 409.5 pt. Leave space for long words,
  // explicit line breaks and native filter fonts.
  const lines=(s,w)=>String(s).split('\n').reduce((sum,line)=>{
    let n=1,used=0;
    for(const word of line.split(' ')){
      if(used&&used+word.length+1>w){n++;used=0}
      if(word.length>w){n+=Math.floor(word.length/w);used=word.length%w}
      else used+=word.length+1;
    }
    return sum+n;
  },0);
  return matrix.map(r=>{
    let n=1;
    for(let j=0;j<r.length;j++)if(r[j]){
      const v=Array.isArray(r[j])?r[j][0]:r[j];
      n=Math.max(n,lines(v,Math.max(7,Math.floor(widths[j]*.89)-2)));
    }
    return Math.min(405,Math.max(minimum,n*15+9));
  });
};
export async function populate({wb,work,read,dim,table,font,hyperlink,linkFont,dark,blue,teal,ink,gold}){
  const {index,proposals:changes,details:questions,refs:works,finder:records,owners}=await read(work+'/tables.json');
  // Resolve moved rows by key after a sort. Avoid a scan of the entire
  // reference list for each citation in ordinary catalogue order.
  const starts=new Map();
  for(const [name,rows,col] of [[comparisons,index,0],[details,questions,0],[refs,works,0],[proposals,changes,14]]){
    const map=new Map();starts.set(name,map);
    rows.forEach((r,i)=>{if(!map.has(r[col]))map.set(r[col],i+2)});
  }
  const position=(tab,expr,key,size,col='A',r=starts.get(tab).get(key))=>{
    assert.ok(r);
    return "IF('"+tab+"'!$"+col+'$'+r+'='+expr+','+(r-1)+','+findRow(expr,tab,size,col)+')';
  };
  const sheet=name=>wb.worksheets.getItem(name);
  const warm='#FAF7F0',tint='#E6F1FC',green='#ECF6F2',muted='#435F68',paper='#F3F7F9';
  const link={...linkFont,bold:true};
  const body=(s,j,n)=>dim(s,1,j,n,1);
  const ownerMatch=(id,expr)=>{
    const owner=owners[id];
    const key=owner.sheet;
    return [key,position(key,expr,id,lengths[key],owner.column,owner.row)];
  };
  for(const val of Object.values(owners))lengths[val.sheet]=Math.max(lengths[val.sheet]||0,val.row);
  const grid=(name,tab,rows,headers,widths,tableName,minHeight,style,transform)=>{
    log('Writing '+name);
    assert.equal(headers.length,widths.length);
    const s=sheet(name),n=rows.length,w=headers.length;
    s.showGridLines=false;s.tabColor=tab;
    s.freezePanes.freezeRows(1);s.freezePanes.freezeColumns(2);
    const head=dim(s,0,0,1,w);
    head.values=[headers];
    let rg=dim(s,1,0,n,w);
    rg.format={font:font(),verticalAlignment:'center',wrapText:true,rowHeight:minHeight};
    head.format={fill:dark,font:font('#FFFFFF',true,10),horizontalAlignment:'center',verticalAlignment:'center',
                wrapText:true,rowHeight:37};
    head.format.borders={insideVertical:{style:'thin',color:'#FFFFFF'}};
    widths.forEach((width,j)=>{dim(s,0,j,1,1).format.columnWidth=width});
    for(const [j,fill,fg,opts]of style){
      const area=body(s,j,n);
      if(fill)area.format.fill=fill;
      if(fg)area.format.font=fg;
      if(opts?.heading)dim(s,0,j,1,1).format.fill=opts.heading;
      if(opts?.center)area.format.horizontalAlignment='center';
      if(opts?.format)area.setNumberFormat(opts.format);
    }
    const formulas=new Map();
    for(let start=0;start<n;start+=1200){
      const values=rows.slice(start,start+1200).map((r,i)=>{
        assert.equal(r.length,w);
        const line=r.map(v=>v===''?null:v);
        if(transform){
          transform(line,start+i+2);
          for(let j=0;j<w;j++)if(typeof line[j]==='string'&&line[j].startsWith('=')){
            if(!formulas.has(j))formulas.set(j,Array(n).fill([null]));
            formulas.get(j)[start+i]=[line[j]];
            line[j]=null;
          }
        }
        return line;
      });
      const block=dim(s,start+1,0,values.length,w);
      block.values=values;
    }
    if(minHeight>26){
      const heights=measures(rows,widths,minHeight);
      for(let i=0;i<n;){
        let last=i+1;
        while(last<n&&heights[last]===heights[i])last++;
        if(heights[i]!==minHeight)dim(s,i+1,0,last-i,1).format.rowHeight=heights[i];
        i=last;
      }
    }
    table(s,headers,n,tableName);
    for(const [j,values] of formulas){
      log(name+' '+letters(j));
      body(s,j,n).formulas=values;
    }
    return s;
  };
  const center={center:true},total={center:true,format:'#,##0'},focus={heading:teal},change={heading:'#205783'};
  grid(finder,muted,records,
    ['CM number / GBIF if shared','Comparison','Original name and qualifier','GBIF occurrence ID'],
    [29,31,64,26],'CMfinder',24,[
    [0,paper,font(dark,true),{format:'@'}],[1,green,font(teal,true),focus],[3,null,font(muted),{format:'@'}]]);
  const additionalLinks=followUp?['Link 8','Link 9','Link 10','Link 11']:[];
  const sourceColumns=[3,4,7,8,9,10,11,...additionalLinks.map((_,j)=>j+12)];
  grid(refs,teal,works,
    ['Comparison','No.','Reference','Link 1','Link 2','Used in','Source notes and locations','Link 3','Link 4','Link 5','Link 6','Link 7',...additionalLinks,'Where cited'],
    [24,10,64,22,22,39,98,23,23,23,23,23,...additionalLinks.map(()=>23),22],'CMreferences',48,[
    [0,paper,font(dark,true)],[1,green,font(teal,true),center],[5,paper,font(muted)],[6,warm,null,focus],
    ...sourceColumns.map(j=>[j,null,linkFont,focus])],
    row=>{for(let j of sourceColumns)if(row[j])row[j]=hyperlink(row[j][1],row[j][0])});
  grid(details,teal,questions,
    ['Comparison','Subject','Review stage','Finding','Evidence and numbered sources','Implication and next check','Sources','Decision sheet','Confidence or scope',updated?'Recorded → reviewed':'Recorded → proposed','Supporting details and name history','Decision ID','Identification ID'],
    [24,26,16,25,79,64,24,24,25,39,98,28,32],'CMfindingDetails',52,[
    [0,paper,font(dark,true)],[1,null,font(dark,true)],[2,warm,font(muted),center],[3,green,font(teal,true),focus],
    [5,warm,null],[6,null,linkFont],[7,paper,linkFont,focus],[9,tint,font(blue,true),change],[10,paper,null]],
    (row,n)=>{
      if(row[6])row[6]=jump(refs,'A',position(refs,'A'+n,row[0],works.length+1),row[6]);
      if(row[11]){
        const [sheetName,match]=ownerMatch(row[11],'L'+n);
        row[7]=jump(sheetName,'D',match,sheetName);
      }
    });
  grid(comparisons,teal,index,
    ['Comparison · open details','Original name and qualifier','Records','Name review','Change level',updated?'Recorded → reviewed':'Recorded → proposed','Other findings','References','Main finding','Implications and next checks','Related records','Identification ID','Proposal ID','Group opinion ID',...(byRank?['Check topics','Order review','Family review','Genus review','Species review','Subspecies review','Open name status']:[])],
    [24,32,14,22,22,42,36,18,78,66,49,32,24,25,...(byRank?[38,27,30,29,29,27,22]:[])],'CMcomparisons',55,[
    [0,paper,link],[1,null,font(dark,true)],[2,paper,font(dark,true),total],[3,green,font(teal,true),focus],
    [4,null,font(blue,true),change],[5,tint,font(blue,true),change],[6,warm,null],[7,null,linkFont,focus],
    [9,warm,null],[10,paper,null],...(byRank?[[14,warm,font(gold,true),{heading:gold}],[15,paper,null],[17,paper,null],[19,paper,null],[20,warm,font(gold,true)]]:[])],
    (row,n)=>{
      row[7]=jump(refs,'A',position(refs,'A'+n,row[0],works.length+1),row[7]);
      row[0]=jump(details,'A',position(details,q(row[0]),row[0],questions.length+1),row[0]);
      if(row[12])row[4]=jump(proposals,'A',position(proposals,'M'+n,row[12],changes.length+1,'O'),row[4]);
    });
  body(sheet(comparisons),4,index.length).format.font=link;
  const pending=grid(proposals,blue,changes,
    ['Original name and qualifier','Example comparison','Scope','Records','Change level','Recorded',updated?'Change to':'Proposed','Decision','Open decision',updated?'Name if changed':'Proposed name if changed','Name evidence for this comparison','Sources','Confidence or scope','Identification ID','Decision ID',...(updated?['Priority question','Research finding','Recommendation and limits']:[])],
    [32,24,17,14,21,31,33,17,22,32,78,19,25,32,24,...(updated?[28,32,72]:[])],'CMproposedChanges',65,[
    [0,paper,font(dark,true)],[1,null,linkFont],[3,null,font(dark,true),total],[4,null,font(blue,true),change],
    [5,warm,font(ink,true)],[6,tint,font(blue,true),change],[7,'#FFF1D5',font(gold,true),{heading:gold,center:true}],
    [8,paper,linkFont,focus],[9,tint,font(blue,true),change],[11,null,linkFont,focus],...(updated?[[15,paper,font(teal,true)],[16,green,font(teal,true)],[17,warm,null]]:[])],
    (row,n)=>{
      const [key,match]=ownerMatch(row[14],'O'+n);
      if(row[11])row[11]=jump(refs,'A',position(refs,'B'+n,row[1],works.length+1),row[11]);
      row[1]=jump(comparisons,'A',position(comparisons,q(row[1]),row[1],index.length+1),row[1]);
      row[7]='=INDEX('+sourceRange(key,'D',lengths[key])+','+match+')';
      row[8]=jump(key,'D',match,key);
    });
  for(const [status,fill,color] of [[selected,'#DAF0E5',teal],['Declined','#FCE4DD','#863C2B'],['Deferred',paper,muted]]){
    body(pending,7,changes.length).conditionalFormats.addCustom('=$H2="'+status+'"',{fill,font:{color,bold:true}});
  }
  log('Guide and counts');
  const g=sheet(guide);
  g.showGridLines=false;g.tabColor=teal;g.freezePanes.freezeRows(2);
  const field=(address,v,fill,style,align='left',size=10)=>{
    v=display(v);
    const cell=g.getRange(address);
    if(address.includes(':'))cell.merge();
    cell.format={fill,font:style||font(ink,false,size),horizontalAlignment:align,verticalAlignment:'center',wrapText:true};
    const at=g.getRange(address.split(':')[0]);
    if(typeof v==='string'&&v.startsWith('='))at.formulas=[[v]];else at.values=[[v]];
  };
  const h=(r,v)=>g.getRange('A'+r).format.rowHeight=v;
  [26,26,28,26,27].forEach((w,i)=>{dim(g,0,i,1,1).format.columnWidth=w});
  const band=(r,label)=>{
    field('A'+r+':E'+r,'  '+label,teal,font('#FFFFFF',true,11));h(r,26);
  };
  const nav=(tab,addr='A1',label=tab)=>hyperlink("#'"+tab+"'!"+addr,label);
  field('A1:E1','  Mammal taxonomy review',dark,font('#FFFFFF',true,19));h(1,39);
  field('A2:E2','  Carnegie Museum  ·  Vertebrate Paleontology     /     2024 catalogue     /     '+(followUp?'Research through B036':current?'B035  ·  Research through B034':'Research through '+(independent?'B034':byRank?'B033':families?'B032':evidence?'B031':wolves?'B030':montana?'B029':fresh?'B028':updated?'B027':'B026')),dark,font('#DAE9E7',false,11));h(2,24);
  const max=changes.length+1;
  const count=(sheet,col,n)=>'=COUNTA('+sourceRange(sheet,col,n+1)+')';
  const metrics=[
    ['Specimens','=SUM('+sourceRange(comparisons,'C',index.length+1)+')'],
    ['Comparisons',count(comparisons,'A',index.length)],
    ['Change proposals',count(proposals,'O',changes.length)],
    ['Records affected','=SUM('+sourceRange(proposals,'D',max)+')'],
    ['Pending proposals','=COUNTIF('+sourceRange(proposals,'H',max)+',"Pending")']
  ];
  for(let j=0;j<5;j++){
    const col=letters(j);
    field(col+'3',metrics[j][0],j===4?'#FFF1D5':green,font(j===4?gold:teal,true), 'center');
    field(col+'4',metrics[j][1],j===4?'#FFF1D5':green,font(j===4?gold:teal,true,17),'center');
    g.getRange(col+'4').setNumberFormat('#,##0');
  }
  h(3,23);h(4,30);
  band(5,'Find a specimen');
  field('A6','CM number',paper,font(ink,true),'center');
  const lookup=sourceRange(finder,'B',records.length+1);
  field('B6','12048','#FFF1D5',font(blue,true,12),'center');
  g.getRange('B6').setNumberFormat('@');
  field('C6','=IFERROR(INDEX('+lookup+','+findRow('B6&""',finder,records.length+1)+'),"Check number")',paper,font(dark,true,11),'center');
  const open=(tab,n,label)=>'=IFERROR('+jump(tab,'A',findRow('C6',tab,n+1),label).slice(1)+',"")';
  field('D6',open(comparisons,index.length,'Open findings'),tint,link,'center');
  field('E6',open(refs,works.length,'Open sources'),tint,link,'center');h(6,34);
  field('A7:E7','  Enter the catalogue number in the gold cell without CM. Keep any suffix. For a shared number, use the full entry from Specimen finder, such as 1159 / 1271968507.',warm);h(7,35);
  band(8,'Explore the review');
  const paths=[
    [comparisons,byRank?'Open A for evidence and E for a change. Filter O for check topics, P–T for separate rank assessments and U for the open identification status. A comparison name is a lead.':'Open a comparison in column A for its evidence. A number after + counts the other records sharing that evidence. The change level opens the relevant proposal.'],
    [proposals,followUp?'See Q and R for recommendations and limits. The 106 reassessed proposals include 92 rank proposals. H shows the decision. Column I opens its source.':independent?'Filter C to Rank only for 92 proposals. Filter Q for advice and read R for limits. Six older priority proposals also have new advice. H shows your decision and I opens it.':byRank?'Filter C to Rank only for 92 new suggestions covering 2,002 records. Column H shows the decision. Open I to decide only the rank in E. The original assessment stays on file.':wolves?'Filter H by decision. Pending means a proposal awaits the project owner’s decision. Open the decision in I. Columns P–R show priority questions, findings and next checks.':updated?'Filter H for Approved or Pending. Column I opens the decision. Columns P–R identify the eight questions, findings and next checks. The counts cover one row per proposal.':'Each decision appears once. Blue cells show the proposed values. Column H reads the decision. Select the sheet in column I to change it at its source.'],
    [details,followUp?'Filter Subject to Specimen follow-up for 299 individual checks. Earlier assessments and all original readings remain available. Read the evidence and next check together.':'Filter by comparison and stage. Current findings come first within each comparison. History retains earlier assessments. The decision link applies to that specific question.'],
    [refs,'Numbers such as [1] start over for each comparison. Match both the comparison and number. One paper can have several links to pages or figures. Some catalogue entries have no web address.'],
    [finder,'Find any catalogue number, including every member of a shared comparison. Column D identifies the exact GBIF occurrence.'],
    ['Decisions',wolves?'The project owner approves a specific change for this review in D. Notes are in E. Approval leaves the original catalogue unchanged. A type match alone says nothing about approval.':'Record a decision in column D and notes in E. Group opinions, alternatives and specimen opinions have separate rows. A match to a type description leaves the name decision open.'],
    ['Summary','See the original screening counts and the decisions on types, ages, casts and other evidence. The counts at the top of this guide cover proposed name or classification changes only.']
  ];
  paths.forEach(([tab,text],i)=>{
    const row=9+i;
    field('A'+row,nav(tab),paper,link,'center');
    field('B'+row+':E'+row,text,i%2?'#FFFFFF':'#F7FAF9');h(row,43);
  });
  band(16,'Scope and decisions');
  field('A17:E17',byRank?'  A genus can change while the species remains unresolved. For CM 69, only the genus Stegodon is proposed. The family, species, locality and cast source need separate checks.':wolves?'  Needs review calls for more research. Proposed means a decision is open. Approved records the project owner’s choice. These labels do not measure evidence strength or imply museum approval.':montana?'  Museum records are unchanged. The Montana decision covers only the 62 listed specimens. See Decisions row 5101 in the original sort. Row 184 preserves the earlier group proposal. Use the lookup for CM 51890.':'  The catalogue stays as recorded. A group decision covers its original identification. A specimen-only proposal concerns one record. Neither changes the catalogue automatically.',green);h(17,35);
  field('A18:E18','  Clear filters on the destination sheet before following links. Use the comparison label to find all related rows after sorting. The original research and decision sheets follow Specimen finder, with Specimens on the first tab.',warm);h(18,35);
  ['Specimens','Taxonomy Review','Age Review','Holotype Review','Teeth and Casts'].forEach((name,j)=>field(letters(j)+'19',nav(name),paper,link,'center'));h(19,32);
  if(updated){
    band(20,'Decisions on name and classification changes');
    const status=sourceRange(proposals,'H',max),size=sourceRange(proposals,'D',max),topic=sourceRange(proposals,'P',max);
    const totals=[
      ['Approved changes','=COUNTIF('+status+',"Approved")'],
      ['Records approved','=SUMIF('+status+',"Approved",'+size+')'],
      ['Records still open','=SUMIF('+status+',"Pending",'+size+')'],
      fresh?['Open priorities','=COUNTIFS('+topic+',"<>",'+status+',"Pending")']:['Priority proposals','=COUNTA('+topic+')'],
      fresh?['Their records','=SUMIFS('+size+','+topic+',"<>",'+status+',"Pending")']:['Priority records','=SUM(B25:B32)']
    ];
    totals.forEach(([label,expr],j)=>{
      const c=letters(j),bg=j<2?green:j===2?'#FFF1D5':tint,fg=j<2?teal:j===2?gold:blue;
      field(c+'21',label,bg,font(fg,true),'center');
      field(c+'22',expr,bg,font(fg,true,15),'center');
      g.getRange(c+'22').setNumberFormat('#,##0');
    });
    h(21,25);h(22,29);
    band(23,families?'Eight questions   /   422 approved records and 160 open   /   CM 51890 is separate   /   Select a question to open its first proposal':wolves?'Eight questions   /   286 approved records and 296 open   /   CM 51890 is separate   /   Select a question to open its first proposal':montana?'Eight questions   /   249 approved records and 333 open   /   CM 51890 is separate   /   Select a question to open its first proposal':fresh?'Eight questions   /   All 583 records, including 187 approved   /   Select a question to open its first proposal':'Eight questions for review   /   Select a question to open its first proposal');
    field('A24','Question',paper,font(dark,true),'center');
    field('B24','Records',paper,font(dark,true),'center');
    field('C24:E24','Finding and limits',paper,font(dark,true),'center');h(24,24);
    const notes=families?[
      ['Mioclaenid family','Approved at family level for 136 Promioclaenus records. Hold CM 46515 and three Mioclaenus records, including the Wyoming jaw CM 11458.'],
      ['Paradjidaumo synonymy','Approved for 72 hypsodus and 62 Montana minor records. Decisions row 5101 covers only the latter. CM 51890 stays separate.'],
      ['Spurimus family','Approved for 74 records. Use Ischyromyidae at family level only. Keep open species designations.'],
      ['Microsyops synonymy','Hold all 65. Compare CM 46617 with the opposite side of the angustidens type jaw. Verify the 16 P/5 entries before applying the cusp test.'],
      ['Epihippus synonymy','Use gracilis for searches only. Compare the milk teeth CM 14531 and CM 18190 with AMNH FM2042 separately from adult teeth.'],
      ['Pseudadjidaumo','Approved for 41 records at genus level only. The tentative comparison on CM 76296 is preserved.'],
      ['Dire wolf','Genus approved for 37 dirus records. Hold CM 2505. Elbow width overlaps in both left and right humeri in the published wolf samples.'],
      ['Verdigre pronghorns','Hold all 37. Check CM 19661 and CM 19650 for two lower molars in place. Compare jaws at similar stages of tooth wear.']
    ]:evidence?[
      ['Mioclaenid family','Consider family only for 136 Promioclaenus records under the narrower classification. Hold three Mioclaenus and the wilsoni cast.'],
      ['Paradjidaumo synonymy','Approved for 72 hypsodus and 62 Montana minor records. Decisions row 5101 covers only the latter. CM 51890 stays separate.'],
      ['Spurimus family','Approved for 74 records. Use Ischyromyidae at family level only. Keep open species designations.'],
      ['Microsyops synonymy','Hold all 65. Harvard documents a copy of the alfi type UCMP 44777. Check both Carnegie casts and the 16 P/5 labels.'],
      ['Epihippus synonymy','Consider gracilis as a search synonym only. Compare CM 14427 and CM 14429, right lower third molars from the same Badwater 6 crew.'],
      ['Pseudadjidaumo','Approved for 41 records at genus level only. The tentative comparison on CM 76296 is preserved.'],
      ['Dire wolf','Genus approved for 37 dirus records. Hold CM 2505 separately. Both gray and dire wolves occur at the site. Check the elbow against both.'],
      ['Verdigre pronghorns','Hold all 37. Check the six upper teeth on CM 19649 and the jaws of CM 19661. Look for teeth with the paired horns of CM 19657.']
    ]:wolves?[
      ['Mioclaenid family','Six proposals remain open. Compare CM 42864 and the paired molars in CM 18114 and CM 82362. Keep Mioclaenus separate.'],
      ['Paradjidaumo synonymy','Approved for 72 hypsodus and 62 Montana minor records. Decisions row 5101 covers only the latter. CM 51890 stays separate.'],
      ['Spurimus family','Approved for 74 records. Use Ischyromyidae at family level only. Keep open species designations.'],
      ['Microsyops synonymy','Matthew named angustidens in 1915. Check the premolar on CM 46617. Seven second molars alone cannot resolve the species.'],
      ['Epihippus synonymy','Peterson’s 3397 points to the Utah horse CM 3397 A. Check the tooth positions on plate XLII and assess the Wyoming teeth separately.'],
      ['Pseudadjidaumo','Approved for 41 records at genus level only. The tentative comparison on CM 76296 is preserved.'],
      ['Dire wolf','Aenocyon approved for 37 dirus records. CM 12625 still needs a cast, bone and date check. CM 2505 remains a separate proposal.'],
      ['Verdigre pronghorns','Four records mention jaws. Start with CM 19650 and CM 19661. Compare teeth at similar wear stages before reassigning horns.']
    ]:montana?[
      ['Mioclaenid family','Six proposals remain open. AMNH 2421 is the type of P. lemuroides. Neither Carnegie cast has a confirmed source. Check family placement separately.'],
      ['Paradjidaumo synonymy','Approved for 72 hypsodus and 62 Montana minor records. CM 735 remains the type of minor. CM 51890 has no active change.'],
      ['Spurimus family','Approved for 74 records. Use Ischyromyidae at family level only. Keep open species designations.'],
      ['Microsyops synonymy','P/5 recurs in seven names from Sand Quarry. Check the numbering convention and the two casts before extending the synonym.'],
      ['Epihippus synonymy','Compare the premolar of CM 3397 A and the second molars of CM 3397 A, 15273 and 21993. The sample is too small to use size alone.'],
      ['Pseudadjidaumo','Approved for 41 records at genus level only. The tentative comparison on CM 76296 is preserved.'],
      ['Dire wolf','Consider Aenocyon for 37 dirus records. Check the cast discrepancy on CM 12625. Elbow size overlaps in wolves, so CM 2505 needs more evidence.'],
      ['Verdigre pronghorns','Match dental wear in CM 19656 and 19661 before comparing crown height. Transport can erase evidence on the horns.']
    ]:fresh?[
      ['Mioclaenid family','All six remain open. The genera fall on separate branches. For CM 46515 check the upper teeth against Valenia wilsoni before choosing a family.'],
      ['Paradjidaumo synonymy','Approved for 72 hypsodus records. Consider the 62 Montana minor records separately. Korth leaves CM 51890 at genus and calls the tooth permanent.'],
      ['Spurimus family','Approved for 74 records. Use Ischyromyidae at family level only. Keep open species designations.'],
      ['Microsyops synonymy','The synonym has support. Check P/5 notation on 16 Sand Quarry teeth. Trace the two casts separately.'],
      ['Epihippus synonymy','Compare the upper molars of CM 3397 A and 15273 with the published measurements. Keep baby teeth out of that comparison.'],
      ['Pseudadjidaumo','Approved for 41 records at genus level only. The tentative comparison on CM 76296 is preserved.'],
      ['Dire wolf','Two names refer to one Indiana jaw. The California arm bone CM 2505 needs its own comparison. Treat the genus separately on the other 37 records.'],
      ['Verdigre pronghorns','The original combination is Cosoryx furcatus. Compare teeth in the two skulls with attached jaws before extending a change to 37 records.']
    ]:[
      ['Mioclaenid family','Keep the six placements open. The dental analysis separates the two genera and combines two Promioclaenus species in one entry.'],
      ['Paradjidaumo synonymy','Crown heights overlap. Consider hypsodus under trilophus. Separate CM 51890 from the minor series before a decision.'],
      ['Spurimus family','The upper and lower molar evidence supports Ischyromyidae. Keep open species identifications as recorded.'],
      ['Microsyops synonymy','The Four Mile analysis supports angustidens as a working synonym. A distinct older species remains possible. Check the two casts separately.'],
      ['Epihippus synonymy','The later treatment includes parvus in gracilis. Compare the Badwater teeth for wear and keep the rabbit jaw separate.'],
      ['Pseudadjidaumo','The genus discussion supports all three species transfers. Preserve the tentative identification of CM 76296.'],
      ['Dire wolf','The genus Aenocyon has support. Review the synonym on CM 2505 separately. Confirm the Talara bones and check the age of CM 40400.'],
      ['Verdigre pronghorns','Cosoryx furcatus is the original combination. Horn variation limits identification. Check the dentition of CM 19661 before referring isolated bones.']
    ];
    if(independent){
      notes[0][1]='Family approved for 136 records. Recommend Mioclaenidae for the name on CM 46515 only. Verify the cast separately. Hold three Mioclaenus records.';
      notes[3][1]='Check the two cast originals and 16 P/5 entries. Compare CM 46617 with MCZ VPM-21006 before accepting the species synonym.';
      notes[4][1]='Compare the lower third molar of CM 14429 with the parvus type. The gracilis type lacks this tooth. Separate juvenile jaws from adult comparisons.';
      notes[6][1]='Genus approved for 37 dirus records. For CM 2505, recommend Aenocyon dirus for the historical name only. Check the humerus independently.';
      notes[7][1]='Recommend Cosoryx for the 37 records under furcatus. Compare teeth at similar wear stages and keep bone identifications separate.';
    }
    notes.forEach(([name,txt],j)=>{
      const n=25+j,bg=j%2?'#FFFFFF':paper;
      field('A'+n,jump(proposals,'A',findRow(q(name),proposals,max,'P'),name),bg,link,'center');
      field('B'+n,'=SUMIF('+topic+','+q(name)+','+size+')',bg,font(dark,true),'center');
      field('C'+n+':E'+n,txt,bg);h(n,56);
    });
    field('A33:E33',families?'  Filter Proposed changes to Pending in H and nonblank questions in P to see the six remaining proposals. Q and R give the findings and next checks. Finding details includes earlier evidence.':evidence?'  Filter Proposed changes to Pending in H and nonblank questions in P. Read Q and R for the ten open recommendations. No new approvals. Earlier evidence remains in Finding details.':wolves?'  For the ten remaining priorities, filter Proposed changes to Pending in H and nonblank questions in P. Find CM 12625 in the lookup above. Decisions row 2126 covers the genus alone.':montana?'  For the 11 open priorities, select Pending in column H of Proposed changes and nonblank questions in P. See Q and R for findings and next checks. Finding details includes eight individual wolf comparisons.':fresh?'  For the 12 open priorities, filter Proposed changes to Pending in H and nonblank questions in P. Read Q and R for the findings and limits. Use the specimen lookup above for CM 51890 and CM 2505.':'  These findings concern names and classifications. Only the 38 recorded decisions have approval. The 22 priority proposals remain open. See Finding details for the full comparisons and earlier evidence.',warm);h(33,40);
  }
  log('Recalculating review');
}

export async function checkBeforeExport(book){
  const sheet=book.worksheets.getItem(guide);
  console.log('Guide results',sheet.getRange('A4:E4').values, sheet.getRange('B6:E6').values);
  assert.deepEqual(sheet.getRange('A4:E4').values[0],releaseTotals);
  if(updated){
    console.log('Decision counts',sheet.getRange('A22:E22').values);
    assert.deepEqual(sheet.getRange('A22:E22').values[0],byRank?[54,2153,5531,6,160]:families?[54,2153,3529,6,160]:wolves?[50,2017,3665,10,296]:montana?[49,1980,3702,11,333]:fresh?[48,1918,3765,12,396]:[38,1731,3952,22,583]);
    assert.deepEqual(sheet.getRange('B25:B32').values.flat(),[140,montana?134:135,74,65,53,41,38,37]);
  }
  assert.deepEqual(sheet.getRange('C6:E6').values[0],['CM 12048','Open findings','Open sources']);
}

// Reopen independently so the generation heap can be released. The published
// file never receives probe values. The full specimen block is tested by the
// office reader after the standard assembly step.
async function checkViews(){
  const folder=followUp?'.work/B036/':current?'.work/B035/':independent?'.work/B034/':byRank?'.work/B033/':families?'.work/B032/':evidence?'.work/B031/':wolves?'.work/B030/':montana?'.work/B029/':fresh?'.work/B028/':updated?'.work/B027/':'.work/consolidated/';
  const data=JSON.parse(await fs.readFile(folder+'tables.json','utf8'));
  const book=await SpreadsheetFile.importXlsx(await FileBlob.load(folder+'layout.xlsx'));
  const cell=(tab,address)=>book.worksheets.getItem(tab).getRange(address);
  const read=(tab,address)=>cell(tab,address).values[0][0];
  log('Reopened the saved layout');
  console.log((await book.inspect({kind:'sheet',include:'id,name',maxChars:450})).ndjson);
  for(const [tab,range,file] of [
    [guide,'A1:E19','guide'],...(independent?[[proposals,'P612:R614','recommendations']]:[]),...(byRank?[[comparisons,'O21:U23','ranks'],[proposals,'B613:I613','skull'],[comparisons,'O1:U4','levels']]:[]),...(updated?[[guide,'A20:E33','priority'],[proposals,'F66:L69','approvals'],...(fresh?[...(wolves?[[proposals,'F127:L129','genus'],['Decisions','A2125:F2127','dire']]:[]),[proposals,'P89:R91','wolf'],[proposals,'P24:R26','tooth']]:[]),['Decisions','A2275:F2277','decisions']]:[]),[comparisons,'A1:H5','comparison'],[proposals,'A1:I5','changes'],
    [details,'A1:H4','details'],[refs,'A1:G5','references'],[finder,'A1:D8','finder'],
    [refs,'A'+(data.refs.findIndex(r=>r[0]==='CM 12048')+2)+':G'+(data.refs.findIndex(r=>r[0]==='CM 12048')+5),'colbert']
  ]){
    const region=await book.inspect({kind:'region',sheetId:tab,range,tableMaxRows:2,tableMaxCols:4,maxChars:350});
    console.log(tab,region.ndjson);
    const png=await book.render({sheetName:tab,range,scale:1,format:'png'});
    await fs.writeFile(folder+file+'.png',new Uint8Array(await png.arrayBuffer()));
  }
  assert.deepEqual(cell(guide,'A4:E4').values[0],releaseTotals);
  assert.equal(read(guide,'C6'),'CM 12048');
  if(fresh){
    // Exercise the release-specific links in this disposable, reopened copy only.
    if(current){
      assert.equal(read(guide,'A21'),'Preferred changes');
      assert.match(read(guide,'B14'),/Preferred means/);
      assert.equal(read('Summary','F57'),'Preferred');
    }
    if(independent){
      assert.match(read(guide,'C31'),/historical name only/);
      for(const r of [90,284,500,613])assert.equal(read(proposals,'Q'+r),display('Recommend approval'));
      for(const r of [114,465])assert.equal(read(proposals,'Q'+r),'Check first');
      assert.equal(read(proposals,'Q65'),'Hold as written');
    }
    if(families){
      for(const [r,n] of [[64,91],[280,34],[281,9],[491,2]]){
        assert.equal(read(proposals,'H'+r),selected);
        assert.equal(read(proposals,'D'+r),n);
      }
      for(const r of [65,90,114,284,465,500])assert.equal(read(proposals,'H'+r),'Pending');
    }
    if(wolves){
      assert.equal(read('Decisions','D2126'),selected);
      assert.equal(read(proposals,'H128'),selected);
      assert.equal(read(proposals,'D128'),37);
      cell(guide,'B6').values=[['12625']];
      book.recalculate();
      assert.equal(read(guide,'C6'),'CM 12625');
      assert.equal(read(proposals,'H90'),'Pending');
    }
    for(const [cat,n,match] of [['51890',25,'CM 51890'],['2505',90,'CM 2505']]){
      const row=data.proposals[n-2],who=data.owners[row[14]];
      assert.equal(who.sheet,'Decisions');
      const control=cell(who.sheet,'D'+who.row);
      if(montana&&n===25){
        assert.equal(who.row,5101);
        assert.equal(control.values[0][0],selected);
        cell(guide,'B6').values=[[cat]];
        cell('Decisions','D184').values=[['Deferred']];
        book.recalculate();
        assert.equal(read(guide,'C6'),match);
        assert.equal(read(proposals,'H25'),selected);
        assert.equal(read(proposals,'D25'),62);
        cell('Decisions','D184').values=[['Pending']];
        continue;
      }
      assert.equal(control.values[0][0],'Pending');
      cell(guide,'B6').values=[[cat]];
      control.values=[['Deferred']];
      book.recalculate();
      assert.equal(read(guide,'C6'),match);
      assert.equal(read(proposals,'H'+n),'Deferred');
      assert.deepEqual(cell(guide,'A22:E22').values[0],byRank?[54,2153,5531-row[3],5,160-row[3]]:families?[54,2153,3529-row[3],5,160-row[3]]:wolves?[50,2017,3665-row[3],9,296-row[3]]:montana?[49,1980,3702-row[3],10,333-row[3]]:[48,1918,3765-row[3],11,396-row[3]]);
      control.values=[['Pending']];
    }
    book.recalculate();
    assert.deepEqual(cell(guide,'A22:E22').values[0],byRank?[54,2153,5531,6,160]:families?[54,2153,3529,6,160]:wolves?[50,2017,3665,10,296]:montana?[49,1980,3702,11,333]:[48,1918,3765,12,396]);
  }
  if(byRank){
    assert.equal(read(comparisons,'R22'),'Propose Stegodon');
    assert.equal(read(comparisons,'S22'),'Check');
    assert.equal(read(comparisons,'U22'),'Unresolved');
    assert.equal(read(proposals,'G613'),'Genus · Stegodon');
    assert.equal(read(proposals,'H613'),'Pending');
    const item=data.proposals[611],control=cell('Decisions','D'+data.owners[item[14]].row);
    control.values=[['Deferred']];
    cell(guide,'B6').values=[['69']];
    book.recalculate();
    assert.equal(read(guide,'C6'),'CM 69');
    assert.equal(read(proposals,'H613'),'Deferred');
    assert.equal(read(guide,'E4'),647);
    control.values=[['Pending']];
  }
  if(independent){
    // Force the same MATCH branch that a sort of the decision rows uses.
    // This reopened object is disposable. Neither source sheet is saved.
    const a=613,b=614;
    const [i,j]=[a,b].map(r=>data.owners[data.proposals[r-2][14]]);
    assert.equal(i.sheet,'Decisions');assert.equal(j.sheet,'Decisions');
    const [x,y]=[i,j].map(v=>cell(v.sheet,'U'+v.row));
    const [first,second]=[x.values[0][0],y.values[0][0]];
    assert.equal(first,read(proposals,'O613'));assert.equal(second,read(proposals,'O614'));
    x.values=[[second]];y.values=[[first]];
    cell(j.sheet,'D'+j.row).values=[['Deferred']];
    book.recalculate();
    assert.equal(read(proposals,'H613'),'Deferred');
    assert.equal(read(proposals,'H614'),'Pending');
    assert.equal(read(guide,'E4'),647);
    cell(j.sheet,'D'+j.row).values=[['Pending']];
    x.values=[[first]];y.values=[[second]];book.recalculate();
    assert.equal(read(proposals,'H613'),'Pending');
    assert.equal(read(guide,'E4'),648);
    console.log('Moved decision keys resolved by ID after reordering.');
  }
  const probes=['CM 12048','CM 15799','CM 34803'].map(k=>data.proposals.findIndex(r=>r[1]===k));
  const decisions=probes.map(i=>data.owners[data.proposals[i][14]]);
  for(const [j,who]of decisions.entries()){
    const control=cell(who.sheet,'D'+who.row);
    assert.equal(control.values[0][0],'Pending');
    control.values=[['Deferred']];
    cell(guide,'B6').values=[[['2261','1159 / 1271968507','1159'][j]]];
    book.recalculate();
    assert.equal(read(guide,'C6'),['CM 406 + 37','CM 1159 / 1271968507','Check number'][j]);
    assert.equal(read(guide,'E4'),releaseTotals[4]-1);
    probes.forEach((i,k)=>assert.equal(read(proposals,'H'+(i+2)),j===k?'Deferred':'Pending'));
    control.values=[['Pending']];
  }
  cell(guide,'B6').values=[['12048']];
  book.recalculate();
  assert.deepEqual(cell(guide,'A4:E4').values[0],releaseTotals);
  assert.equal(read(guide,'C6'),'CM 12048');
  assert.equal(read(guide,'D6'),'Open findings');
  assert.equal(read(guide,'E6'),'Open sources');
  console.log('Group, individual and conflict decisions respond separately. The saved release retains the recorded decisions.');
}
if(process.argv.includes('--check-views'))await checkViews();
