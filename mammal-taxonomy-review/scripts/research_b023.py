"""Trace possible cast originals without importing any taxonomic decision."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

from research_b009 import ROOT, DB, digest, require
from research_b010 import raw
from research_b015 import readonly
import research_b017 as first
import research_b018 as second
import research_b022 as prior
from extract_b023 import BASE, PLATE
from research_b010 import ZIP_HASH

OUT=BASE/'CMVP-B023-evidence.sqlite'
SCOPE='Cast source note only'
LEVELS=['Strong lead','Possible lead']
FILES=['cases','checks','sources','extract','comparisons']

def load(k):
    return json.loads((BASE/(k+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p) for p in (DB,first.OUT,second.OUT,prior.OUT,PLATE,*(BASE/(k+'.json') for k in FILES))}

def earlier():
    entries=[x for x in [*first.read().values(),*second.read().values(),*prior.by_specimen().values()]
             if x['result']=='Possible cast source']
    require(len(entries)==6 and all(x['decision']=='Pending' for x in entries),'Earlier leads')
    return {x['sid']:x for x in entries}

def audit(ext,rows,checks):
    events=ext['events']
    require(ext['archive']==ZIP_HASH and len(events)==36 and len(ext['files'])==17,'Public snapshot')
    for k,(oid,who,date,country,*links)in events.items():
        require((oid,who)==(rows[k]['oid'],rows[k]['donor']),k)
        if k in checks:require(not any(links)and 'cast: YES'in rows[k]['prep'],'Check for a direct link '+k)
    dates={checks[k]['cat']:events[k][2]for k in checks}
    require(dates=={'12438':'1963','12439':'1963','25747':'','34968':'1981','42929':'1978','11748':'1928'},'Dates')
    exchange={rows[k]['cat']:e[3]for k,e in events.items()if e[1]=='U CAL: EXCH'and e[2]=='1963'}
    require(set(exchange)==set(map(str,range(12424,12449)))and Counter(exchange.values())=={'France':17,'Switzerland':8},
            'Exchange series')
    require({r['cat']for r in rows.values()if 'V-77026'in r['loc']}=={'42929','42930'},'Site companions')
    require({r['cat']for r in rows.values()if 'TRUTH OR CONSEQUENCES'in r['loc']}=={'34968'},'New Mexico')
    b=ext['berkeley']
    require(len(b)==6 and [e[:2]for e in b if e[2]=='/R DP4-M2']==[['63025','MNHN MP12']]and
            [r[0] for r in b if not r[2]]==['63022','63023','63027'],'Lautrec comparisons')
    w=ext['wiggins']
    require(len(w)==len({r[0]for r in w})==35 and len({r[1]for r in w})==10 and
           [r for r in w if r[3].startswith('Miocyon')]==[['176308','16642','Upper Wiggins Formation (UW V-77026)','Miocyon sp.','36145']],
           'Wiggins occurrence')
    require([r[2] for r in ext['history']]==['Uintacyon sp.','Miocyon sp.','Miocyon sp.'] and
            all(r[0]=='176308'for r in ext['history']),'Single occurrence history')

def derive():
    m=manifest()
    require([m[x.name]for x in (DB,first.OUT,second.OUT,prior.OUT,PLATE)]==[
            '4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885',
            '2af3ac81eb75b471f272733cc2e43fadc6eefc8149a7cf91ad37206cd0454efb',
            'dc51cb81b2dd6387b7cbfe2bfb9425d9f132f3a2c8cad86a627910b4206f43f4',
            '6f7fe0a8906a518840479e444bbdc75322b674c98d9b90505fd1937050481d97',
            '9f592d78fe3d0cd0466babf14300843d10152b831c048a207f4a125ac73d2132'],'Inputs changed')
    with readonly(DB)as db:rows=raw(db)
    cases,checks,sources,ext,comparisons=map(load,FILES)
    old=earlier()
    require(len(rows)==66463 and len(old)==6 and old.keys()==checks.keys()and len({r['gid']for r in old.values()})==5,'Coverage')
    audit(ext,rows,checks)
    require(comparisons.keys()==cases.keys()=={c['case']for c in checks.values()}and
            Counter(q['result']for q in cases.values())==dict(zip(LEVELS,[4,2])),'Comparisons')
    require({k for q in cases.values()for k in q['sources']}==sources.keys()and len(sources)==27 and all(
        url.startswith('https://') and len(url)<256 and not re.search(r'["\s]',url) and '"' not in label
        for label,url,locator in sources.values()),'Citations')
    require(sum(len(q['sources'])for q in cases.values())==35 and all(1<=len(q['sources'])<=8 for q in cases.values()),'Links')
    require(all(a[-1]in cases[k]['sources']for k,v in comparisons.items()for a in v),'Comparison sources')
    data={}
    for k,c in checks.items():
        o=old[k]
        q=cases[c['case']]
        r=rows[k]
        require((r['cat'],r['gid'],r['op'],r['flag'])==(c['cat'],o['gid'],o['op'],''),k)
        require(k not in c['related']and set(c['related'])==set(o['related'])and len(c['related'])==len(set(c['related'])),k)
        data[k]=dict(id='CMVP-CS-'+k[5:],sid=k,gid=o['gid'],op=o['op'],prior=o['id'],level='Possible cast source',
            scope=SCOPE,decision='Pending',qualifier=o['qualifier'],refs=[sources[i] for i in q['sources']],
            **{i:c[i] for i in ['material','finding','follow','need','case','related']},
            **{i:q[i] for i in ['result','topic','context','limit']})
    ids=set(ext['events'])|{sid for v in data.values()for sid in v['related']}
    records=[tuple(rows[k][j]for j in 'sid gid op cat nam hc prep loc field flag oid ep'.split())for k in sorted(ids)]
    findings=[(v['id'],k,v['prior'],v['case'],v['level'],v['material'],v['finding'],v['follow'],v['need'],
               v['qualifier'],v['decision'],None,i)for i,(k,v)in enumerate(data.items(),1)]
    return data,dict(provenance=list(m.items()),specimens=records,
        questions=[(k,v['topic'],v['result'],v['context'],v['limit'],SCOPE)for k,v in cases.items()],
        findings=findings,sources=[(k,*s)for k,s in sources.items()],
        citations=[(v['id'],i,x)for v in data.values()for i,x in enumerate(cases[v['case']]['sources'],1)],
        related=[(v['id'],i,x)for v in data.values()for i,x in enumerate(v['related'],1)],

        catalogue=[(k,*v)for k,v in ext['events'].items()],
        specimens_compared=[(k,i,*v)for k,items in comparisons.items()for i,v in enumerate(items,1)],
        berkeley=list(map(tuple,ext['berkeley'])),wiggins=list(map(tuple,ext['wiggins'])),
        identifications=list(map(tuple,ext['history'])),
        snapshots=[(k,*v)for k,v in ext['files'].items()])

SCHEMA=prior.SCHEMA.split('create table issues')[0]+"""
create table catalogue(specimen_id text primary key references specimens,occurrence_id text unique,
 recorded_by text,event_date text,country text,other_numbers text,associated_occurrences text,associated_media text);
create table specimens_compared(question_id text references questions,position integer,comparison text,
 context text,description text,reference_id text references sources,primary key(question_id,position));
create table berkeley(ucmp text primary key,mnhn text,element text,occurrence_id text,gbif_id integer);
create table wiggins(occurrence_no text primary key,collection_no text,site text,identification text,reference_no text);
create table identifications(occurrence_no text references wiggins,reidentification text,identification text,
 author text,year text,reference_no text,primary key(occurrence_no,reidentification));
create table snapshots(filename text primary key,source_url text,sha256 text);
create view review as select * from findings join specimens using(specimen_id) join questions using(question_id)
 join catalogue using(specimen_id,occurrence_id);
"""
EXPORTS={'review':'select * from review order by position','sources':'select * from sources order by reference_id',
 'comparisons':'select * from specimens_compared order by rowid'}

def by_specimen(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok'and not db.execute('pragma foreign_key_check').fetchall(),'Integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed')
        require(db.execute("select count(*) from review where decision='Pending' and notes is null and type_flag=''").fetchone()[0]==6 and db.execute('select count(*) from review').fetchone()[0]==6,'Decision change')
        data={x['sid']:dict(x,refs=[],related=[])for x in db.execute("""select finding_id id,specimen_id sid,identification_id gid,
          opinion_id op,previous_finding_id prior,question_id as "case",category level,topic,result,context,material,
          evidence_limit as "limit",observation finding,proposal follow,next_step need,qualifier,decision,scope from review order by position""")}
        for k,a,b,c in db.execute("""select specimen_id,label,url,locator from citations c join sources using(reference_id)
                                 join findings using(finding_id) order by c.position"""):
            data[k]['refs'].append([a,b,c])
        for k,t in db.execute('select specimen_id,other_specimen_id from related r join findings using(finding_id) order by r.position'):
            data[k]['related'].append(t)
    return data

def run(check):
    data,tables=derive()
    with tempfile.TemporaryDirectory(dir=BASE)as work:
        path=OUT if check else Path(work)/OUT.name
        if not check:
            require(not OUT.exists(),'Keep existing evidence and decisions')
            with closing(sqlite3.connect(path))as db:
                db.execute('pragma foreign_keys=on')
                db.executescript(SCHEMA)
                for key,values in tables.items():
                    db.executemany('insert into '+key+' values('+','.join('?'*len(values[0]))+')',values)
                db.commit()
        require(by_specimen(path)==data,'Review differs')
        with readonly(path)as db:
            for key,values in tables.items():
                require([tuple(r)for r in db.execute('select * from '+key+' order by rowid')]==values,key)
            for k,query in EXPORTS.items():
                rs=db.execute(query)
                with (Path(work)/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
                    w=csv.writer(f)
                    w.writerow([c[0]for c in rs.description])
                    w.writerows(rs)
        for p in Path(work).iterdir():
            dest=BASE/p.name
            if check or dest.exists():require(dest.exists()and digest(dest)==digest(p),'Preserve '+p.name)
        if not check:
            for p in Path(work).iterdir():
                if not (BASE/p.name).exists():p.replace(BASE/p.name)
    print({k:len(v)for k,v in tables.items()},digest(OUT))


if __name__=='__main__':
    require(sys.argv[1:]in (['check'],['build']),'Use check or build')
    run(sys.argv[1]=='check')
