"""Recheck publisher snapshots for explicit accession references. No downloads or source edits."""
import sys, json, zipfile, re
from extract_b025 import table
from research_b009 import ROOT, digest, require
BASE=ROOT/'research/B026'
REPORT=BASE/'accession_check.json'

def extract():
    output=[]
    for i,(edition,date,sha,_) in enumerate(json.loads((ROOT/'research/B025/catalogues.json').read_text('utf8'))['releases']):
        file=ROOT/('.work/B018/ipt4%d.zip'%i if i<5 else '.work/B010/vert.zip')
        require(sha==digest(file),edition)
        found={}
        with zipfile.ZipFile(file) as z:
            names,rows=table(z,'occurrence')
            keys=['catalogNumber','occurrenceID','recordedBy','scientificName','year','preparations','otherCatalogNumbers',
                  'fieldNumber','occurrenceRemarks','associatedReferences','previousIdentifications','recordNumber']
            ix=[names.index(k) for k in keys]
            n=0
            for row in rows:
                if not row:continue
                n+=1
                cat=row[ix[0]].lstrip('0')
                if cat not in {'3000','3001'}:continue
                require(cat not in found,edition)
                found[cat]=[row[k] for k in ix]
            require(len(found)==2 and n==(79254 if not i else 84309),edition)
            ref,rows=table(z,'resourcerelationship')
            ties=set()
            for row in rows:
                if row and any(k[1] in row for k in found.values()):
                    ties.add(tuple(row[-3:]))
            require(ties and all(v[-1]=='sameAs' and v[-2].split(':')[-1].lstrip('0')==v[-3].split(':')[-1].lstrip('0') in found for v in ties),ties)
            for cat,record in sorted(found.items()):
                require(record[4]=='1913' and not any(record[6:]),record)
                require(not re.search(r'\b(?:0*4985|0*7333|0*12933|Agostini)\b',' '.join(record),re.I),cat)
                output.append([edition,date,sha,n,*record,'sameAs'])
    return dict(columns=['version','date','sha256','occurrences',*keys,'relation'],rows=output)

if __name__=='__main__':
    require(sys.argv[1:] in ([],['--verify']),'Use --verify to check only')
    s=json.dumps(extract(),ensure_ascii=False,indent=2)+'\n'
    if REPORT.exists() or sys.argv[1:]:require(REPORT.read_text('utf8')==s,'Check version history')
    else:REPORT.write_text(s,encoding='utf8',newline='\n')
    print('Verified both casts across six publisher editions.')
