"""Make a compact offline extract of public indexes and historical publication fields.

Run only against the retained downloads, never as a live refresh during a workbook build.
The immutable archive identifiers and hashes are in the preceding publisher audit.
"""
from collections import Counter
import csv
import hashlib
import json
import re
import sys
import zipfile

from research_b009 import ROOT, DB, digest, require
from research_b010 import ZIP, raw
from research_b015 import readonly
import publisher_history_b018 as history
import research_b019 as previous

BASE=ROOT/'research/B020'
CACHE=ROOT/'.work/B020'
INPUT=BASE/'extract.json'
URLS={
    "camelops.json": "https://paleobiodb.org/data1.2/taxa/opinions.json?ref_id=96578&show=full&vocab=pbdb",
    "paper.json": "https://paleobiodb.org/data1.2/refs/list.json?ref_id=96578,31435&show=both&vocab=pbdb",
    "verpro.json": "https://paleobiodb.org/data1.2/occs/list.json?ref_id=96578&show=class,ident,refattr,rem&vocab=pbdb&limit=3500",
    "sitehistory.json": "https://paleobiodb.org/data1.2/occs/list.json?occ_id=184153,184567,184880,185655,191104,187295,187278,838491&ident=all&show=class,ident,refattr,rem,loc&vocab=pbdb",
    "camesites.json": "https://paleobiodb.org/data1.2/colls/list.json?coll_id=18034,18088,18124,18216,19185,18116,18337,18205,18132,18361,18260,18414,18217,18256,18134,18336,18334,18430,18443&show=refattr,rem&vocab=pbdb",
    "mintaxa.json": "https://paleobiodb.org/data1.2/taxa/list.json?base_name=Procamelus&show=attr,parent,full&vocab=pbdb",
    "roc.json": "https://paleobiodb.org/data1.2/taxa/list.json?base_name=Procyon&show=full,attr&vocab=pbdb",
    "ampty.json": "https://paleobiodb.org/data1.2/taxa/opinions.json?base_name=Amphicyon&show=full&vocab=pbdb",
    "synonyms.csv": "https://zenodo.org/api/records/21654811/files/Species_Syn_v2.5.csv/content"
}
FIELDS='family genus specificEpithet taxonRank higherClassification scientificName identificationQualifier preparations fieldNumber eventDate verbatimLocality recordedBy'.split()
NOTES='otherCatalogNumbers previousIdentifications identificationRemarks occurrenceRemarks taxonRemarks associatedMedia associatedReferences'.split()

def publication(rows):
    targets={k for k,r in previous.by_specimen().items() if r['level'] in ['Procamelus','Beaver jaws','Catalogue only']}
    ids={rows[k]['oid']:k for k in targets}
    others='11747 408 2251 2252 1599 34197 47625 47639 47640 29231 29232 29237 29233 29234 20209'.split()
    ids.update({r['oid']:sid for sid,r in rows.items() if r['cat']in others})
    require(len(ids)==25,'Scope')
    # Use actual published sameAs links even for the 15 comparisons outside the previous 203.
    with zipfile.ZipFile(ZIP)as z,z.open('resourcerelationship.txt')as f:
        hdr=f.readline().decode().strip().split('\t')
        aliases={}
        for line in f:
            v=dict(zip(hdr,line.decode().rstrip('\r\n').split('\t')))
            if v['relationshipOfResource']=='sameAs' and v['relatedResourceID'] in ids:
                require(v['resourceID']not in ids and v['resourceID']not in aliases,'Duplicate alias')
                aliases[v['resourceID']]=ids[v['relatedResourceID']]
    ids.update(aliases)
    out={}
    for version,reference in history.snapshot()['versions'].items():
        path=CACHE.parent/'B018'/('ipt'+version.replace('.','')+'.zip') if version!='4.5' else ZIP
        require(digest(path)==reference['sha256'],version)
        with zipfile.ZipFile(path)as z,z.open('occurrence.txt')as f:
            hdr=f.readline().decode().strip().split('\t')
            found=set()
            for line in f:
                key=line.split(b'\t',1)[0].decode()
                sid=ids.get(key)
                if not sid: continue
                v=dict(zip(hdr,line.decode().rstrip('\r\n').split('\t')))
                require(sid not in found and key==v['occurrenceID']and rows[sid]['cat']==v['catalogNumber'].lstrip('0'),key)
                if sid in targets:require(reference['data'][sid][0]==key,sid)
                found.add(sid)
                require(all(not v[k] for k in NOTES),'Additional evidence '+sid)
                values=[v[k]for k in FIELDS]
                runs=out.setdefault(sid,[])
                if not runs or runs[-1][1]!=values:runs.append([[],values])
                runs[-1][0].append(version)
            require(len(found)==25,version)
    return dict(columns=FIELDS,empty_fields=NOTES,versions=history.DATES,records=out)

def names():
    p=CACHE/'synonyms.csv'
    require(hashlib.md5(p.read_bytes()).hexdigest()=='018ab2df0e2f18b7aa032965511e3e11','Zenodo release checksum')
    csv.field_size_limit(5000000)
    counts=Counter()
    terms=['ursanus','Procyon ursanus','Elimys','Amphicyon confertus']
    checked={t:0 for t in terms}
    regex=re.compile(r'\b('+'|'.join(terms)+r')\b',re.I)
    with p.open(encoding='utf-8-sig',newline='')as f:
        for n,r in enumerate(csv.DictReader(f),1):
            if r['MDD_genus']=='Procyon' or any(r[k].lower().startswith('procyon ')for k in
                   ['MDD_original_combination','MDD_normalized_original_combination']):
                counts[r['MDD_species']]+=1
            if regex.search(' '.join(r.values())):
                for t in terms:checked[t]+=bool(re.search(r'\b'+t+r'\b',' '.join(r.values()),re.I))
    return dict(rows=n,procyon=counts,hits=checked,release='2.5',file='Species_Syn_v2.5.csv')

def extract():
    def records(k):
        obj=json.loads((CACHE/(k+'.json')).read_text('utf8'))
        require(not obj.get('warnings'),k)
        return obj['records']
    def cols(s,rs):
        return [{f:r.get(f,'')for f in s.split()}for r in rs]
    with readonly(DB)as db: arch=publication(raw(db))
    opin=cols('opinion_no taxon_name status parent_name author pubyr pages reference_no',records('camelops')+
        [r for r in records('ampty') if r['taxon_name']=='Amphicyon'])
    sites=cols('collection_no collection_name',records('camesites'))
    fields='occurrence_no reid_no collection_no identified_name accepted_name ref_author ref_pubyr reference_no early_interval late_interval'
    chapter=cols(fields,records('verpro'))
    occurrence=cols(fields,records('sitehistory'))
    refs=cols('reference_no reftitle pubyr firstpage lastpage',records('paper'))
    procyon=cols('taxon_no taxon_name accepted_name',records('roc'))
    webb=cols('taxon_no taxon_name type_specimen type_body_part',[r for r in records('mintaxa') if r['taxon_name']=='Procamelus webbi'])
    # Keep a few factual character checks. Do not reproduce the text of the diagnoses.
    diags={r['opinion_no']:' '.join(r.get('diagnosis','').split())for r in records('camelops')}
    require('P3 internal crescents incomplete' in diags['1030811'],'P3')
    for key,values in [('1030812',['25','40','80','120']),('1030820',['37','110'])]:
        d=diags[key]
        require('p2-4' in d and 'm1-3'in d and all(v in d for v in values),key)
    return dict(sources={k:[v,digest(CACHE/k)]for k,v in URLS.items()},published=arch,mammals=names(),
                opinions=opin,collections=sites,chapter=chapter,history=occurrence,refs=refs,procyon=procyon,webbi=webb)

if __name__=='__main__':
    value=extract()
    if sys.argv[1:]==['create']and not INPUT.exists():
        BASE.mkdir(exist_ok=True)
        INPUT.write_text(json.dumps(value,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')
    require(value==json.loads(INPUT.read_text('utf8')),'Public extract differs')
    print('Public extract verified.',digest(INPUT))
