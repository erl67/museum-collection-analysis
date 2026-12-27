"""Match 203 occurrences across six Carnegie Museum Darwin Core archives.

Use the publisher's explicit sameAs relations, then check the catalogue number
independently. Preserve the literal fields even where display notes summarize.
"""
from research_b010 import ZIP,ZIP_HASH
from research_b009 import digest,require
import csv,io,zipfile

import gzip
import json
import re
from research_b009 import ROOT
from research_b010 import PUBLISHER

EXCERPT=ROOT/'research/B018/publisher_history.json.gz'
DATES={'4.0':'2016-07-26','4.1':'2022-12-22','4.2':'2022-12-23',
       '4.3':'2023-09-07','4.4':'2023-12-08','4.5':'2024-09-25'}

def link(version):
    return PUBLISHER+'&v='+version

def historical(rows):
    require(digest(ZIP)==ZIP_HASH,'Unexpected latest archive')
    targets={r['oid']:k for k,r in rows.items()}
    require(len(targets)==len(rows),'Duplicate current ID')
    with zipfile.ZipFile(ZIP)as z,z.open('resourcerelationship.txt')as f:
        pairs=[(a['resourceID'],a['relatedResourceID'])for a in csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')
               if a['relationshipOfResource']=='sameAs' and a['relatedResourceID']in targets]
    aliases=dict(pairs)
    require(len(aliases)==len(pairs) and not (targets.keys() & aliases.keys()),'Ambiguous alias')
    fields='scientificName higherClassification identificationQualifier typeStatus preparations verbatimLocality fieldNumber formation earliestEpochOrLowestSeries latestEpochOrHighestSeries earliestAgeOrLowestStage latestAgeOrHighestStage'.split()
    releases={}
    for i in range(6):
        path=ZIP.parent.parent/'B018'/f'ipt4{i}.zip' if i!=5 else ZIP
        version=f'4.{i}'
        evidence={}
        with zipfile.ZipFile(path)as z,z.open('occurrence.txt')as f:
            rawxml=z.read('eml.xml')
            require(('6720aee6-2aad-446d-bb97-ba009d1b5666/v'+version.removesuffix('.0')+'"').encode() in rawxml,'Unexpected version '+version)
            header=f.readline().decode('utf8').strip().split('\t')
            for total,line in enumerate(f,1):
                key=line.split(b'\t',1)[0].decode('utf8')
                sid=targets.get(aliases.get(key,key))
                if not sid:continue
                v=dict(zip(header,line.decode('utf8').rstrip('\r\n').split('\t')))
                require(v['occurrenceID']==key and sid not in evidence and v['catalogNumber'].lstrip('0')==rows[sid]['cat'],sid)
                evidence[sid]=[key]+[v[n]for n in fields]
        releases[version]=dict(sha256=digest(path),records=total,data=evidence)
    return dict(columns=['occurrenceID']+fields,versions=releases)

def snapshot():
    obj=json.loads(gzip.decompress(EXCERPT.read_bytes()))
    vs=obj['versions']
    require(list(vs)==list(DATES) and len(obj['columns'])==13,'Release fields')
    latest=vs['4.5']['data']
    require(len(latest)==203,'Latest export')
    older=vs['4.0']['data']
    require({latest[k][0].split(':')[-1]for k in latest.keys()-older.keys()}==
             {'80836','88462','89970','91933'},'First matched in 2022')
    quarry={k for k,r in latest.items()if r[7]=='30/66'}
    require(len(quarry)==130 and quarry<=older.keys(),'Quarry coverage')
    for version,edition in vs.items():
        first=version=='4.0'
        data=edition['data']
        require(edition['records']==(79254 if first else 84309) and
                data.keys()==(older if first else latest).keys(),'Match population '+version)
        for k,z in data.items():
            x=latest[k]
            require(len(z)==13 and z[1]==x[1] and z[3:5]==x[3:5] and z[7:11]==x[7:11]
                and [a.upper() for a in z[11:]]==[a.upper() for a in x[11:]],k)
            if k in quarry:
                require(z[8:]==['VALENTINE']+['MIDDLE EOCENE']*2+['BARSTOVIAN']*2,k)
            if first:
                require(z[2].replace('| CAMEL?', '| CAMELID?')==x[2] and z[6].replace(' ','')==x[6].replace(' ',''),k)
                expected=(z[5].removesuffix(' | Cast')+' | cast: '+('YES' if z[5].endswith(' | Cast') else 'NO'))
                require(x[5].upper()==expected.upper(),k)
            else:
                require(z==[*(x[:5]),'' if version in ('4.1','4.2') else x[5],*x[6:]],k)
    return obj

def lines(obj):
    for v,info in obj['versions'].items():
        for k,r in sorted(info['data'].items()):
            yield (v,k,*r)

def editions(obj):
    return [(v,DATES[v],link(v),info['sha256'],info['records'],len(info['data']))
            for v,info in obj['versions'].items()]

def summaries():
    vs=snapshot()['versions']
    old=vs['4.0']['data']
    out={}
    for k,x in vs['4.5']['data'].items():
        v='4.0' if k in old else '4.1'
        r=vs[v]['data'][k]
        if k not in old:
            note='Five releases match from 2022. Name and qualifier agree. The preparation field is blank in both 2022 releases and populated from 2023.'
        elif x[7]=='30/66':
            note='All six releases pair Middle Eocene with Barstovian at both ends of the age range. Field 30/66 and the Valentine Formation are consistent throughout.'
        else:
            note='Name and qualifier agree across six releases. The 2016 preparation agrees with 2023–24. The two 2022 releases leave this field blank.'
            if x[2]!=r[2]:
                note+=' The last classification term changed from CAMEL? to CAMELID? by 2022.'
            if x[6]!=r[6]:
                note+=' The locality differs by a space.'
            if x[11]!=r[11]:
                note+=' The age label changed only in capitalization.'
        out[k]=[DATES[v][:4]+' · v'+v,link(v),r[0],note]
    return out
