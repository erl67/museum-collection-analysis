"""Rebuild the 50 specimen comparisons from stable IDs and audit the evidence boundaries."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import re

import public_b019 as public
import research_b018 as prior
from research_b009 import DB, ROOT, digest, require
from research_b010 import raw
from research_b015 import readonly

BASE=ROOT/'research/B019'
OUT=BASE/'CMVP-B019-evidence.sqlite'
COUNT=dict(prong=37,skinner=3,camel=3,beaver=2,frick=1,flats=1,coon=2,lagny=1)
LEVELS=['Pronghorn','Cranioceras','Procamelus','Beaver jaws','Catalogue only']

def load(k):
    return json.loads((BASE/(k+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p) for p in (DB,prior.OUT,public.SNAPSHOT,*(BASE/(n+'.json')for n in ['checks','cases','sources','opinions','public_notes','public_sources']))}

# Positions and sides transcribed independently from Korth (2008), p. 177.
PRINTED={'18877':('L','m2–m3'),'18878':('R','p4–m1')}
def jaw_tests(rows):
    jaws={v['cat']:v for v in rows.values() if v['loc']==prior.VERDIGRE and v['field']=='30/66' and v['family']=='CASTORIDAE'}
    require(set(jaws)==set('18875 18876 18877 18878 18879 18880 19671 19672'.split()),'Beaver comparison set')
    # Require explicit lower tooth positions. Blank means no comparable lower span in the description.
    parsed={}
    for n,r in sorted(jaws.items()):
        m=re.search(r'\b([LR]) ([PM])\/([1-4])-([PM])\/([1-4])\b',r['prep'])
        parsed[n]=(m[1],(m[2]+m[3]+'–'+m[4]+m[5]).lower())if m else ('','')
    require(parsed['18877']==('R','m1–m2')and parsed['18878']==('L','p4–m1'),'Jaw transcription')
    for n,pair in PRINTED.items():
        swapped=parsed['18878' if n=='18877'else '18877']
        require(pair not in parsed.values() and swapped[0]==pair[0] and swapped[1]!=pair[1],n)
    return [(jaws[n]['sid'],*pos,*PRINTED.get(n,('','')))for n,pos in parsed.items()]

def derive():
    m=manifest()
    require(m[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885' and
            m[prior.OUT.name]=='dc51cb81b2dd6387b7cbfe2bfb9425d9f132f3a2c8cad86a627910b4206f43f4','Changed source or prior evidence')
    with readonly(DB)as db:
        rows=raw(db)
    with readonly(prior.OUT)as db:
        earlier={r['specimen_id']:dict(r)for r in db.execute('select * from review')}
    site=prior.site_notes()
    old={x['sid']:x for x in prior.read().values()if x['result']in ('Anatomy conflict','No external match')
         or (x['sid']in site and site[x['sid']][3])}
    checks,cases,sources,ops=map(load,['checks','cases','sources','opinions'])
    require(checks.keys()==old.keys() and len(checks)==50 and len({r['gid']for r in old.values()})==10,'Selection')
    require(Counter(x['case']for x in checks.values())==COUNT and cases.keys()==COUNT.keys(),'Coverage')
    require(Counter(x['case']for x in ops.values())==dict(prong=4,skinner=4,camel=4),'Opinion coverage')
    require({i for i,x in checks.items()if x['case']=='prong'}=={i for i,r in rows.items()if r['nam']=='Merycodus furcatus'},'Name scope')
    require(sum(r['loc']==rows[s]['loc'] for s,x in checks.items()if x['case']=='flats'for r in rows.values())==31,'Flats')
    jaws=jaw_tests(rows)
    paired=public.audit()
    data={}
    for i,(sid,c)in enumerate(checks.items()):
        r=rows[sid]
        o=old[sid]
        t=paired[sid]
        require((t['catalogue'],t['occurrence_id'],t['original_name'],t['qualifier'],re.sub(r'\s*\|\s*',';',t['preparation']))==
                (r['cat'],r['oid'],r['nam'],o['qualifier'],r['prep']),sid)
        a=earlier[sid]
        q=cases[c['case']]
        require((c['catalogue'],a['original_name'],a['preparation'],o['gid'],o['op'],o['qualifier'],'')==
                (r['cat'],r['nam'],r['prep'],r['gid'],r['op'],a['qualifier'],r['flag']),sid)
        if 'occ'in q:
            require(site[sid][0]==q['occ'] and o['scope']=='Age' and r['field']=='30/66' and r['loc']==prior.VERDIGRE,sid)
            require((o['result']=='Anatomy conflict')==(r['cat']in PRINTED)==(c['case']=='beaver'),sid)
        else:
            require(o['result']=='No external match' and o['scope']=='Comparison',sid)
        links=q['refs']+([c['extra']]if 'extra'in c else [])
        require(1<=len(links)<=6 and len(set(links))==len(links) and sid not in c['related'] and
                len(set(c['related']))==len(c['related']) and set(c['related'])<=rows.keys(),sid)
        fid='CMVP-DE-'+sid[5:]
        data[fid]=dict(id=fid,sid=sid,gid=r['gid'],op=r['op'],prior=o['id'],case=c['case'],level=q['category'],
            topic=q['topic'],scope=q['scope'],result=q['result'],material=c['material'],context=q['evidence'],
            finding=c['observation'],follow=c.get('proposal')or q['proposal'],need=c['test'],limit=q['limit'],
            qualifier=o['qualifier'],decision='Pending',related=c['related'],refs=[sources[k]for k in links],
            opinions=[k for k,v in ops.items()if v['case']==c['case']])
    require(Counter(x['level']for x in data.values())==dict(zip(LEVELS,[37,3,3,2,5])),'Categories')
    require({v[1]for x in data.values()for v in x['refs']}=={r[1]for r in sources.values()} and
            all(u.startswith('https://') and len(u)<256 and not re.search(r'["\s]',u)for l,u,t in sources.values()),'Source links')
    require(sum('HORN' in rows[x['sid']]['prep']for x in data.values()if x['case']=='prong')==5,'Horns')
    return data,rows,jaws

SCHEMA="""
create table provenance(file text primary key,sha256 text not null);
create table specimens(specimen_id text primary key,identification_id text,opinion_id text,catalogue text,original_name text,
  classification text,preparation text,locality text,field_number text,type_flag text,occurrence_id text,original_epoch text);
create table questions(question_id text primary key,category text,topic text,scope text,result text,context text,
  evidence_limit text,site_occurrence text);
create table findings(finding_id text primary key,specimen_id text unique references specimens,previous_finding_id text unique not null,
  question_id text references questions,material text,observation text,proposal text,next_step text,qualifier text,
  decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')),notes text,position integer unique);
create table sources(reference_id text primary key,label text,url text unique,locator text);
create table citations(finding_id text references findings,position integer,reference_id text references sources,
  primary key(finding_id,position),unique(finding_id,reference_id));
create table related(finding_id text references findings,position integer,other_specimen_id text references specimens,
  primary key(finding_id,position),unique(finding_id,other_specimen_id));
create table taxonomic_opinions(pbdb_opinion_no text primary key,question_id text references questions,reference_id text references sources,
  cited_name text,relationship text,target text,author text,year text,pbdb_reference_no text,pages text,title text,position integer);
create table jaw_test(specimen_id text primary key references specimens,comparable_side text,lower_span text,printed_side text,printed_span text);
create table gbif_checks(specimen_id text primary key references findings(specimen_id),
    catalogue text,occurrence_id text,original_name text,qualifier text,preparation text,parsed_name text,
    backbone_name text,backbone_key text,backbone_rank text,backbone_status text,backbone_higher text,
    col_name text,col_key text,col_rank text,col_higher text,media_count text,interpreted text,
    url text,verbatim_url text,record_sha256 text,verbatim_sha256 text,interpretation text);
create table name_sources(reference_id text primary key,label text,url text unique,locator text);
create table name_citations(specimen_id text references gbif_checks,position integer,reference_id text references name_sources,
  primary key(specimen_id,position),unique(specimen_id,reference_id));
create view review as select * from findings join specimens using(specimen_id) join questions using(question_id);
create view coverage as select category,question_id,identification_id,opinion_id,original_name,qualifier,scope,result,count(*) as records
  from review group by question_id,identification_id,opinion_id,original_name,qualifier;
create view jaws as select catalogue,j.specimen_id,preparation,comparable_side,lower_span,printed_side,printed_span,
  case when j.printed_side<>'' then
    (select count(*) from jaw_test c where c.comparable_side=j.printed_side and c.lower_span=j.printed_span) end as exact_matches
  from jaw_test j join specimens using(specimen_id);
"""
def inserts(data,rows,jaws):
    ids={x['sid']for x in data.values()}.union(*(x['related']for x in data.values()),{r[0]for r in jaws})
    yield 'provenance',list(manifest().items())
    yield 'specimens',[tuple(rows[i][k]for k in 'sid gid op cat nam hc prep loc field flag oid ep'.split())for i in sorted(ids)]
    yield 'questions',[(k,*[q[a]for a in ['category','topic','scope','result','evidence','limit']],q.get('occ'))for k,q in load('cases').items()]
    yield 'findings',[(key,x['sid'],x['prior'],x['case'],x['material'],x['finding'],x['follow'],x['need'],x['qualifier'],
                       x['decision'],None,i)for i,(key,x)in enumerate(data.items())]
    src=load('sources')
    from_url={r[1]:k for k,r in src.items()}
    yield 'sources',[(k,*r)for k,r in src.items()]
    yield 'citations',[(k,j,from_url[t[1]])for k,x in data.items()for j,t in enumerate(x['refs'])]
    yield 'related',[(k,j,t)for k,x in data.items()for j,t in enumerate(x['related'])]
    yield 'taxonomic_opinions',[(k,*[x[a]for a in 'case source name relationship target author year ref pages title'.split()],i)
        for i,(k,x)in enumerate(load('opinions').items())]
    yield 'jaw_test',jaws
    notes,refs=public.comments(),public.references()
    audit=public.audit()
    info={x['sid']:public.view(x['sid'],x['case'],audit[x['sid']],notes,refs)for x in data.values()}
    yield 'gbif_checks',[(*r.values(),info[k]['note'])for k,r in audit.items()]
    yield 'name_sources',[(k,*r)for k,r in refs.items()]
    keys={v[1]:k for k,v in refs.items()}
    yield 'name_citations',[(sid,i,keys[v[1]])for sid,t in info.items()for i,v in enumerate(t['links'])]

def read(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok'and not db.execute('pragma foreign_key_check').fetchall(),'Integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed')
        require(db.execute("select count(*) from review where decision='Pending' and notes is null and type_flag=''").fetchone()[0]==50,'Decision or type changed')
        out={r['id']:dict(r,related=[],refs=[],opinions=[])for r in db.execute("""select finding_id id,specimen_id sid,
            identification_id gid,opinion_id op,previous_finding_id prior,question_id as "case",category level,topic,scope,result,
            material,context,observation finding,proposal follow,next_step need,evidence_limit as "limit",qualifier,decision
            from review order by position""")}
        for k,a,b,c in db.execute('select finding_id,label,url,locator from citations join sources using(reference_id) order by position'):
            out[k]['refs'].append([a,b,c])
        for k,v in db.execute('select finding_id,other_specimen_id from related order by position'):
            out[k]['related'].append(v)
        for k,v in db.execute('select finding_id,pbdb_opinion_no from findings join taxonomic_opinions t using(question_id) order by t.position'):
            out[k]['opinions'].append(v)
        require(len(out)==50 and len({x['gid']for x in out.values()})==10,'Findings')
        return out

def names(path=OUT):
    with readonly(path)as db:
        out={r['sid']:dict(r,links=[])for r in db.execute('''select specimen_id sid,original_name published,
            parsed_name parsed,backbone_name backbone,col_name col,cast(media_count as integer) media,
            backbone_rank gbRank,col_rank colRank,backbone_higher gbHigher,col_higher colHigher,url,
            verbatim_url verbatim,interpretation note from gbif_checks''')}
        for sid,a,b,c in db.execute('''select specimen_id,label,url,locator from name_citations
                join name_sources using(reference_id) order by position'''):
            out[sid]['links'].append([a,b,c])
        require(len(out)==50 and all(len(x['links'])<=5 for x in out.values()),'Public classification crosswalk')
        return out

def by_specimen():
    return {x['sid']:x for x in read().values()}

EXPORTS={'review':'select * from review order by position','jaws':'select * from jaws order by catalogue',
    'identifications':'select * from coverage order by question_id,identification_id',
    'indexed_opinions':'select t.*,url from taxonomic_opinions t join sources using(reference_id) order by position'}

def run(check):
    data,rows,jaws=derive()
    tables=dict(inserts(data,rows,jaws))
    with tempfile.TemporaryDirectory(dir=BASE)as work:
        dest=OUT if check else Path(work)/OUT.name
        if not check:
            with closing(sqlite3.connect(dest))as db:
                db.execute('pragma foreign_keys=on')
                db.executescript(SCHEMA)
                for key,vals in tables.items():
                    db.executemany('insert into '+key+' values('+','.join('?'*len(vals[0]))+')',vals)
                db.commit()
        require(list(read(dest).items())==list(data.items()),'Rebuild mismatch')
        notes,refs,audit=public.comments(),public.references(),public.audit()
        require(names(dest)=={x['sid']:public.view(x['sid'],x['case'],audit[x['sid']],notes,refs)
            for x in data.values()},'Classification comparison')
        with readonly(dest)as db:
            for key,vals in tables.items():
                require([tuple(v) for v in db.execute('select * from '+key+' order by rowid')]==vals,key)
            for key,sql in EXPORTS.items():
                it=db.execute(sql)
                with (Path(work)/(key+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
                    w=csv.writer(f)
                    w.writerow([c[0]for c in it.description])
                    w.writerows(it)
        for f in Path(work).iterdir():
            t=BASE/f.name
            if check or t.exists():require(t.exists()and digest(t)==digest(f),'Keep existing '+t.name)
        if not check:
            for f in list(Path(work).iterdir()):
                if not (BASE/f.name).exists():f.replace(BASE/f.name)
    print({k:len(v)for k,v in tables.items()},digest(OUT))
    print(Counter(v['result']for v in data.values()))

if __name__=='__main__':
    require(sys.argv[1:] in (['build'],['check']),'Use build or check')
    run(sys.argv[1]=='check')
