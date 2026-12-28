"""Check seven cases and index existing proposals without changing any decisions."""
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
import research_b021 as prior
from change_levels import index, multiple

BASE=ROOT/'research/B022'

OUT=BASE/'CMVP-B022-evidence.sqlite'
LEVELS=['Beaver jaws','Possible cast source','Catalogue only']
SCOPE='Evidence note only'
def load(k):
    return json.loads((BASE/(k+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p)for p in (DB,prior.OUT,Path(__file__).with_name('change_levels.py'),*(BASE/(k+'.json')for k in ['cases','sources','checks','issues','gifts','table']))}


def audit(rows,changes):
    from decimal import Decimal,ROUND_HALF_UP
    issues,measurements,gifts=map(load,['issues','table','gifts'])
    require(len(issues)==27 and len({r[0]for r in issues})==27 and
            [sum(r[i]for r in issues)for i in range(3,10)]==[0]*6+[8]and min(r[2]for r in issues)>33000,'Issue search')
    expected={k for k,r in rows.items() if r['donor']=='CHILDS FRICK: GIFT'}
    require(expected==gifts.keys()and len(gifts)==6 and Counter(r['eventDate']for r in gifts.values())=={'1928':4,'1929':1,'':1},'Gift dates')
    for k,x in gifts.items():
        r=rows[k]
        require((x['occurrenceID'],x['recordedBy'],x['preparations'].replace(' | ',';'))==(r['oid'],r['donor'],r['prep'])and
           not any(x[p]for p in ('otherCatalogNumbers','associatedMedia','associatedOccurrences')),k)
    def mean(col):
        a=[Decimal(str(n)) for n in col if n is not None]
        return float((sum(a)/len(a)).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    summary=[(k,sum(x is not None for x in col),mean(col),mean(col[:-1]))for k,col in
             zip(['p4 length','p4 width','p4–m3 length','incisor width','diastema'],list(zip(*measurements))[1:],strict=True)]
    require([r[2]for r in summary]==[4.71,4.23,14.03,3.81,12.34] and [r[3]for r in summary][1:4]==[4.16,14.03,3.88],'Korth averages')
    require(measurements[-1][0]=='CM 18878'and len(measurements)==5,'Table rows')
    edent=lambda r:bool(re.search('EDENT|TOOTHLESS|NO TEETH',r['prep'],re.I))
    cohorts=[]
    for key,select,test,count,numbers in [
        ('Oligocene Cricetidae',lambda r:r['ep']=='Oligocene'and r['family'].startswith('CRICETIDAE'),edent,1776,['21245','29216']),
        ('Eumys',lambda r:r['nam'].split(' ')[0]=='Eumys',edent,932,['21245']),
        ('Procyon',lambda r:r['nam'].split(' ')[0]=='Procyon',lambda r:'cast: YES'in r['prep'],29,['46622','46623'])]:
        group=[r for r in rows.values()if select(r)]
        hit=[r for r in group if test(r)]
        require(len(group)==count and sorted(r['cat']for r in hit)==numbers,key)
        cohorts.extend((key,count,r['sid'])for r in hit)
    with readonly(DB)as db:
        rec,levels=index(db)
    require(changes==levels,'Proposal comparison')
    proposals=[(x['id'],x['op'],x['name'],x['qual'],x['new'],x['reason'],x['n'],int(multiple(changes[x['id']])))for x in rec]
    links=sorted((sid,r['gid'])for sid,r in rows.items()if r['gid']in changes)
    require(Counter(i for k,i in links)=={r['id']:r['n']for r in rec},'Group counts')
    values=[(k,l,*v)for k,detail in changes.items()for l,v in detail.items()]
    return dict(issues=[tuple(r)for r in issues],gifts=[(k,v['eventDate'])for k,v in gifts.items()],
            jaw_data=[tuple(r)for r in measurements],averages=summary,comparisons=cohorts,proposals=proposals,
            proposal_specimens=links,changes=values)

def by_group(path=OUT):
    with readonly(path)as db:
        result={}
        for gid,rank,src,dst in db.execute('select * from changes order by rowid'):
            result.setdefault(gid,{})[rank]=[src,dst]
    return result

def check_inputs(folder):
    """Optional recheck against the original public download and 27 cached OCR texts."""
    import hashlib
    import io
    from research_b010 import ZIP,ZIP_HASH
    import zipfile
    require(digest(ZIP)==ZIP_HASH,'Publisher archive')
    gifts=load('gifts')
    with zipfile.ZipFile(ZIP)as z:
        g={v['occurrenceID']:v for v in gifts.values()}
        data=csv.DictReader(io.TextIOWrapper(z.open('occurrence.txt'),encoding='utf-8-sig'),delimiter='\t',quoting=csv.QUOTE_NONE)
        match=[r for r in data if r['occurrenceID']in g]
        require(len(match)==6 and all(all(r[k]==v for k,v in g[r['occurrenceID']].items())for r in match),'Gift records')
    for issue,sha,n,*hits in load('issues'):
        url='https://archive.org/download/'+issue+'/'+issue+'_djvu.txt'
        date=issue[13:20]
        path=folder/(issue+'_djvu.txt')
        if not path.exists():
            path=folder/({'1928-01':'cmhist1','1928-10':'cmhist2'}.get(date,'mag'+date)+'.txt')
        require(hashlib.sha256(path.read_bytes()).hexdigest()==sha,url)
        norm=re.sub('[^a-z0-9]','',path.read_text('utf8').lower())
        require(n==len(norm)and hits==[norm.count(k)for k in ('11748','18253','tomarctus','amphicyon','confertus','frendens','childsfrick')],url)
    print('Verified original publisher fields and all issue searches.')

def derive():
    m=manifest()
    require(m[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885' and
            m[prior.OUT.name]=='5ee0524a5a8f5bbebbd73dd29347fecf26094c9ac6f1d20d31a499b7e1a172d9','Earlier evidence changed')
    with readonly(DB)as db:rows=raw(db)
    checks,cases,sources=map(load,['checks','cases','sources'])
    old={k:v for k,v in prior.by_specimen().items()if v['case']!='camel'}
    require(old.keys()==checks.keys()and len(rows)==66463 and len({v['gid']for v in old.values()})==5,'Selection')
    require(Counter(v['case']for v in old.values())==dict(beaver=2,frick=1,flats=1,coon=2,lagny=1),'Scope')
    require({k for v in cases.values()for k in v['sources']}==sources.keys()and all(url.startswith('https://')
            and len(url)<256 and not re.search(r'["\s]',url)for label,url,loc in sources.values()),'Citations')
    require(sum(len(cases[v['case']]['sources'])for v in checks.values())==43 and all(1<=len(q["sources"])<=8 for q in cases.values()),"Reference count")
    data={}
    for k,o in old.items():
        c=checks[k]
        q=cases[c['case']]
        r=rows[k]
        require((r['cat'],r['gid'],r['op'],r['flag'],o['case'])==(c['cat'],o['gid'],o['op'],'',c['case']),k)
        require(k not in c['related'] and len(set(c['related']))==len(c['related'])and set(c['related'])<=rows.keys(),k)
        level='Possible cast source' if o['case']=='frick' else o['level']
        data[k]=dict(id='CMVP-XF-'+k[5:],sid=k,gid=o['gid'],op=o['op'],prior=o['id'],level=level,
            scope=SCOPE,decision='Pending',qualifier=o['qualifier'],refs=[sources[i]for i in q['sources']],
            **{i:c[i]for i in ['material','finding','follow','need','case','related']},
            **{i:q[i]for i in ['result','topic','context','limit']})
    with readonly(DB)as db: _,changes=index(db)
    tests=audit(rows,changes)
    related=set(load("gifts"))
    ids=set(old)|related|{sid for v in data.values()for sid in v['related']}
    records=[tuple(rows[k][j]for j in 'sid gid op cat nam hc prep loc field flag oid ep'.split())for k in sorted(ids)]
    findings=[(v['id'],k,v['prior'],v['case'],v['level'],v['material'],v['finding'],v['follow'],v['need'],
               v['qualifier'],v['decision'],None,i)for i,(k,v)in enumerate(data.items(),1)]
    return data,dict(provenance=list(m.items()),specimens=records,
        questions=[(k,v['topic'],v['result'],v['context'],v['limit'],SCOPE)for k,v in cases.items()],
        findings=findings,sources=[(k,*s)for k,s in sources.items()],
        citations=[(v['id'],i,x)for v in data.values()for i,x in enumerate(cases[v['case']]['sources'],1)],
        related=[(v['id'],i,x)for v in data.values()for i,x in enumerate(v['related'],1)],
        **tests)

SCHEMA=prior.SCHEMA.split('create table aliases')[0]+"""
create table issues(archive_identifier text primary key,sha256 text,nchars int,cm11748 int,amnh18253 int,tomarctus int,
  amphicyon int,confertus int,frendens int,childs_frick int);
create table gifts(specimen_id text primary key references specimens,event_date text);
create table jaw_data(specimen text primary key,p4_length real,p4_width real,row_length real,incisor_width real,diastema real);
create table averages(metric text primary key,n int,calculated real,without_cm18878 real);
create table comparisons(series text,total int,specimen_id text references specimens,primary key(series,specimen_id));
create table proposals(identification_id text primary key,opinion_id text unique,original_name text,qualifier text,
    proposed_name text,reason text,specimen_count integer,multiple_ranks integer);
create table proposal_specimens(specimen_id text primary key,identification_id text references proposals);
create index by_id on proposal_specimens(identification_id);
create table changes(identification_id text references proposals,level text,before_value text,proposed_value text,
   primary key(identification_id,level));
create view review as select * from findings join specimens using(specimen_id) join questions using(question_id);
create view change_levels as select p.*,level,before_value,proposed_value from proposals p join changes using(identification_id);
"""
EXPORTS={'review':'select * from review order by position',
         'change_levels':'select * from change_levels order by opinion_id,level',
         'measurements':'select * from averages order by rowid',
         'sources':'select * from sources order by reference_id'}

def by_specimen(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok'and not db.execute('pragma foreign_key_check').fetchall(),'Integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed')
        require(db.execute("select count(*) from review where decision='Pending' and notes is null and type_flag=''").fetchone()[0]==7,'Decision change')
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
        require(by_specimen(path)==data and by_group(path)=={k:{l:[u,v] for gid,l,u,v in tables['changes'] if gid==k}for k,*_ in tables['proposals']},'Review differs')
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
    if sys.argv[1:]==['inputs']:
        check_inputs(ROOT/'.work/B022')
        sys.exit(0)
    require(sys.argv[1:]in (['check'],['build']),'Use check or build')
    run(sys.argv[1]=='check')
