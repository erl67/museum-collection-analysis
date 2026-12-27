// Read the source workbooks without modifying them. Run from the review directory.
import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";
import { writeFile, readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
for(const name of ['Eggs','Fluids','Types','AviList']){
  const file=name==='AviList'?'.work/AviList.xlsx':'AviList_'+name+'_taxonomic_review.xlsx';
  const book=await SpreadsheetFile.importXlsx(await FileBlob.load(file));
  console.log((await book.inspect({kind:"sheet",include:"id,name",maxChars:500})).ndjson);
  const data={sha:createHash('sha256').update(await readFile(file)).digest('hex')};
  for(const sheet of book.worksheets.items){
    if(['Read me','Link index','Recommended citation','How to use'].includes(sheet.name)) continue;
    const values=sheet.getUsedRange(true).values;
    console.log(name,sheet.name,values.length,values[0].length);
    data[sheet.name]=values;
  }
  await writeFile('.work/'+name+'.json',JSON.stringify(data));
}
