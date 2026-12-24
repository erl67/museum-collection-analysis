"""Create a small research transfer and a complete portable Phase 1 archive."""
import csv, hashlib, json, zipfile
from pathlib import Path
import prepare as p

ROOT=p.ROOT
OUT=ROOT/'transfer'
OUT.mkdir(exist_ok=True)
p.WORK.mkdir(exist_ok=True)
validation=json.loads((ROOT/'validation.json').read_bytes())
for name,h in validation['sha256'].items():
    p.check(p.digest(ROOT/name)==h,f'Run verification for {name} before packaging')
p.check(p.digest(p.BOOK)==validation['workbook_sha256'],'Workbook differs from verified build')
compact=p.WORK/'specimen_context.csv'
fields=['specimen_id','identification_id','catalogNumber','gbifID','occurrenceID','source_row','typeStatus','scope_note',
        'countryCode','stateProvince','verbatimLocality','earliestEpochOrLowestSeries','formation',
        'member','bed','preparations','atlas_layer','catalogue_url']
with (ROOT/p.SPEC).open(encoding='utf-8-sig',newline='') as f:
    p.csv_write(compact,fields,csv.DictReader(f,strict=True))
core=[ROOT/name for name in ['RESEARCH_HANDOFF.md',p.REVIEW,p.AMBIG,'scripts/schema.sql','scripts/check_return.py',
                              'atlas_exceptions.csv','summary.json']]
core += [ROOT/'return_templates'/f'{t}.csv' for t in p.RETURN]
extras=[ROOT/name for name in ['README.md',p.SPEC,'screening.csv','source_columns.csv',
                                'validation.json','workbook_columns.json','.gitignore','.gitattributes']]
extras += [p.BOOK,p.DATABASE]
extras += sorted(x for x in (ROOT/'scripts').iterdir() if x.suffix in ('.py','.mjs') and x not in core)

def package(name,files):
    path=OUT/f'CM_Mammal_{name}.zip'
    hashes={}
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as out:
        for f in files:
            rel=f.name if f==compact else f.relative_to(ROOT).as_posix()
            p.check(rel not in hashes,'Duplicate member')
            hashes[rel]=p.digest(f)
            out.write(f,rel)
        out.writestr('SHA256SUMS.txt',''.join(f'{h}  {k}\n' for k,h in sorted(hashes.items())))
    with zipfile.ZipFile(path) as archive:
        p.check(len(archive.namelist())==len(files)+1,'Archive member count')
        for entry,h in hashes.items():
            with archive.open(entry) as f:
                p.check(hashlib.file_digest(f,'sha256').hexdigest()==h,'Bad archive member '+entry)
    print(path.name,path.stat().st_size,'bytes,',len(files),'verified files')

package('Research_Handoff',core+[compact])
package('Phase_1',core+extras)
