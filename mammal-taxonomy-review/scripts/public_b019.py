"""Audit paired publisher and classification fields in 50 GBIF responses. No inferred specimen IDs."""
import csv
import io
import json
import re
import sys
from collections import Counter
from research_b009 import ROOT, digest, require

BASE=ROOT/'research/B019'
SNAPSHOT=BASE/'gbif.csv'
RAW=ROOT/'.work/B019'
COL='7ddf754f-d193-4cc9-b351-99906754a03b'
BACKBONE='d7dddbf4-2cf0-4f39-9b2a-bb099caae36c'
DATASET='6720aee6-2aad-446d-bb97-ba009d1b5666'
FIELDS='specimen_id catalogue occurrence_id original_name qualifier preparation parsed_name backbone_name backbone_key backbone_rank backbone_status backbone_higher col_name col_key col_rank col_higher media_count interpreted url verbatim_url record_sha256 verbatim_sha256'.split()

def source_url(sid):
    require(re.fullmatch('CMVP-[0-9]+',sid),sid)
    return 'https://api.gbif.org/v1/occurrence/'+sid[5:]

def json_file(p):
    return json.loads(p.read_text('utf8'))

def extract():
    for filename,name,key in [('col19.json','Catalogue of Life',COL),('bkb19.json','GBIF Backbone Taxonomy',BACKBONE)]:
        r=json_file(RAW/filename)
        require((r['key'],r['title'])==(key,name),filename)
    for sid,item in json_file(BASE/'checks.json').items():
        cat=item['catalogue']
        a=RAW/f'gb{cat}.json'
        b=RAW/f'vgb{cat}.json'
        r=json_file(a)
        v={k.split('/')[-1]:w for k,w in json_file(b).items()}
        require(v['key']==r['key']==int(sid[5:])and v['datasetKey']==r['datasetKey']==DATASET,sid)
        require(r['occurrenceID']==v['occurrenceID']and cat==v['catalogNumber']==r['catalogNumber'],sid)
        require(r['preparations'].replace('|',';')==re.sub(r'\s*\|\s*',';',v['preparations']),sid)
        require(r.get('identificationQualifier','')==v.get('identificationQualifier','') and
                not v.get('associatedMedia')and not any('multimedia'in k.lower()for k in v['extensions']),sid)
        col,gb=(r['classifications'][key]for key in (COL,BACKBONE))
        require(gb['usage']['name']==r['scientificName']and gb['acceptedUsage']['name']==r['acceptedScientificName'],sid)
        require(gb['taxonomicStatus']==r['taxonomicStatus'] and col['taxonomicStatus']=='ACCEPTED',sid)
        higher=lambda x:'Yes'if 'TAXON_MATCH_HIGHERRANK'in x['issues']else 'No'
        for m in [col,gb]:
            require(any(t['rank']=='CLASS'and t['name']=='Mammalia'for t in m['classification']),sid)
        g=gb['acceptedUsage']
        c=col['acceptedUsage']
        url=source_url(sid)
        yield [sid,cat,r['occurrenceID'],v['scientificName'],v.get('identificationQualifier',''),v['preparations'],
               gb['usage']['name'],g['name'],g['key'],g['rank'],gb['taxonomicStatus'],higher(gb),
               c['name'],c['key'],c['rank'],higher(col),str(len(r['media'])),r['lastInterpreted'],
               url,url+'/verbatim',digest(a),digest(b)]

def audit():
    with SNAPSHOT.open(encoding='utf-8-sig',newline='')as f:
        it=csv.DictReader(f)
        require(it.fieldnames==FIELDS,'GBIF fields')
        lines=list(it)
    rows={r['specimen_id']:r for r in lines}
    require(len(lines)==len(rows)==50 and rows.keys()==json_file(BASE/'checks.json').keys(),'GBIF scope')
    require(Counter(r['backbone_rank']for r in lines)==dict(SPECIES=39,GENUS=9,FAMILY=2),'GBIF ranks')
    require(Counter(r['col_rank']for r in lines)==dict(GENUS=48,FAMILY=2),'Catalogue of Life ranks')
    require([sum(r[k]=='Yes'for r in lines)for k in ('backbone_higher','col_higher')]==[3,42],'Higher ranks')
    for sid,r in rows.items():
        require(r['url']==source_url(sid)and r['verbatim_url']==r['url']+'/verbatim'and r['media_count']=='0',sid)
        require((r['original_name']=='Merycodus furcatus')==(r['backbone_key']=='4970635')==(r['backbone_status']=='SYNONYM'),sid)
    return rows

def references():
    return json_file(BASE/'public_sources.json')

def comments():
    return json_file(BASE/'public_notes.json')

def view(sid,case,r,notes,refs):
    group='milk'if r['catalogue']=='19629'else case
    note,links=notes[group]
    return dict(sid=sid,published=r['original_name'],parsed=r['parsed_name'],backbone=r['backbone_name'],col=r['col_name'],
        media=int(r['media_count']),gbRank=r['backbone_rank'],colRank=r['col_rank'],gbHigher=r['backbone_higher'],
        colHigher=r['col_higher'],url=r['url'],verbatim=r['verbatim_url'],note=note,links=[refs[k] for k in links])

if __name__=='__main__':
    require(sys.argv[1:]in (['prepare'],['check']),'Use prepare or check')
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(FIELDS)
    w.writerows(extract())
    out=buf.getvalue().encode('utf-8-sig')
    if not SNAPSHOT.exists()and sys.argv[1]=='prepare':
        SNAPSHOT.write_bytes(out)
    require(out==SNAPSHOT.read_bytes(),'Archive response mismatch')
    print(len(audit()),'publisher and processed pairs verified')
