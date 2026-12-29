"""Revisit ten decisions. The original register and research database are read-only."""
from contextlib import closing
from collections import Counter
import sqlite3
import research_b030 as prior
from research_b030 import (ROOT, DB, read, ro, digest, require, REGISTER, OPEN, OP, GID,
                           EXCEPT, PARENT, ARCHIVE, SCOPE, EVIDENCE, WOLF)
from research_b028 import questions
from research_b029 import write

WORK=ROOT/'.work/B031'
BASE=ROOT/'research/B031'
OUT=BASE/'CMVP-B031-evidence.sqlite'
REVIEW=BASE/'review.json'
AUDIT=BASE/'catalogue-checks.json'
LAST=ROOT/'validation_B030.json'
SUMMARY='28 Dec 2026     Ten proposals reviewed for 296 records. No new approvals. See Review guide and Proposed changes.'
DATE='2026-12-28'
MONTANA=prior.prior.DATE
COUNTS={64:91,65:3,90:1,114:53,280:34,281:9,284:37,465:65,491:2,500:1}

def inputs(database=DB):
    meta=read(LAST)
    book,=(ROOT/'outputs').glob('*/'+meta['workbook'])
    require(digest(book)==meta['workbook_sha256']=='b50cc4e51101b89ae8e1c68a745f8038f87eb27d0f1b65d51627cac207ebafe6','B030 workbook')
    require(digest(database)==meta['database_sha256']==prior.AFTER and digest(prior.OUT)==meta['B030_sha256']
        and prior.inputs(database)==meta['inputs'],'B030 lineage')
    return {p.name:digest(p) for p in (database,prior.OUT,REGISTER,book,LAST,REVIEW,AUDIT)}

def inventory(c):
    plan=read(REGISTER)
    prior.check(c,plan)
    scope={x['row']:x for x in plan['items'] if x['decision']=='Pending'}
    require(sorted(scope)==OPEN and {n:x['count']for n,x in scope.items()}==COUNTS,'Frozen priorities')
    fields='specimen_id catalogue occurrence name qualifier classification preparation locality formation credit date'.split()
    def select(where,*args):
        return [dict(zip(fields,r)) for r in c.execute("""select a.specimen_id,s.catalogNumber,s.occurrenceID,s.verbatimScientificName,
          s.identificationQualifier,s.higherClassification,s.preparations,s.verbatimLocality,s.formation,s.recordedBy,s.verbatimEventDate
          from current_name_review a join screening b on a.specimen_id=b.specimen_id join source_records s using(source_row)
          where """+where+" order by cast(s.catalogNumber as integer),s.catalogNumber,a.specimen_id",args)]
    rows={str(n):select("a.opinion_id=? and a.identification_id=? and a.decision='Pending'",x['pid'],x['gid']) for n,x in sorted(scope.items())}
    require({int(k):len(v)for k,v in rows.items()}==COUNTS,'Membership changes')
    allrows=[r for v in rows.values()for r in v]
    ids={r['specimen_id']for r in allrows}
    require(len(ids)==296 and EXCEPT not in ids and not ids.intersection(x['sid']for x in plan['wolves']),'Distinct occurrences')
    comparators={
        'Stein Ranch':select("s.higherClassification like '%| MIOCLAENUS?' and s.verbatimLocality like '%STEIN RANCH%'"),
        'Badwater':select("s.verbatimScientificName='Epihippus gracilis' and s.verbatimLocality like '%BADWATER%'"),
        'Rancho La Brea':select("s.verbatimScientificName='Canis dirus' and s.verbatimLocality like '%RANCHO LA BREA%'")}
    require({k:[x['catalogue'] for x in v]for k,v in comparators.items()}=={
        'Stein Ranch':['11456','11456 A'],'Badwater':['14423','14426','14427','16861','23506'],
        'Rancho La Brea':['3994','3995','3996','3997','10194']},'Comparators')
    require(not ids.intersection(x['specimen_id'] for v in comparators.values()for x in v),'Comparator in scope')
    cats={x['catalogue']:x for pool in (rows,comparators) for v in pool.values()for x in v}
    a,b=cats['14427'],cats['14429']
    require(all(a[k]==b[k] for k in ['credit','date','locality','preparation']) and a['name']!=b['name']
            and a['preparation']=='R M/3;cast: NO' and a['date']=='1962','Same tooth position')
    require(sum('BADWATER' in x['locality'] for x in rows['114'])==51 and 'DRY CREEK' in cats['18260']['locality']
        and cats['14582']['preparation']=='R P2/;cast: NO','Horse localities')
    def parts(n,words):
        return [r['catalogue'] for r in rows[str(n)] if any(s in r['preparation']for s in words)]
    require(parts(284,['T#/','MOLAR'])==['19649','19651','19652','19653'] and len(parts(284,['JAW']))==4
        and len(parts(284,['HORN']))==5 and len(parts(284,['T#/','MOLAR','JAW','HORN']))==13,'Tooth leads')
    require(len(parts(465,['P/5']))==16 and parts(465,['P/4'])==['46617'] and parts(465,['cast: YES'])==['46617','55759'],'Sand Quarry')
    family=[x for n in ('64','280','281','491')for x in rows[n]]
    require(all(x['classification'].endswith('ARCTOCYONIDAE | PROMIOCLAENUS') for x in family)
        and len(family)==136 and sum(x['qualifier']=='sp.' for x in family)==91
        and sum(x['preparation'].endswith('YES')for x in family)==5,'Family scope')
    return scope,dict(records=rows,comparators=comparators)

def compile_evidence():
    WORK.mkdir(exist_ok=True,parents=True)
    with ro(DB) as c:
        scope,inventory_data=inventory(c)
        write(AUDIT,inventory_data)
        q=read(REVIEW)
        require(sorted(map(int,q['assessments']))==OPEN,'Ten proposals')
        temp=WORK/'new-evidence.sqlite'
        temp.unlink(missing_ok=True)
        with closing(sqlite3.connect(temp)) as ev,ev:
            ev.executescript("""
            pragma foreign_keys=on;
            create table inputs(file text primary key,sha256 text);
            create table scope(opinion_id text primary key,identification_id text unique,assessment_row integer unique,
              decision_cell text unique,original_name text,records integer,topic text,level text,old_value text,new_value text,
              decision text check(decision='Pending'));
            create table members(specimen_id text primary key,opinion_id text references scope,catalogue text,occurrence text unique);
            create table findings(opinion_id text primary key references scope,tier text,result text,evidence text,next_check text);
            create table sources(source_id text primary key,ref text,role text,url text,locator text,citation text,doi text);
            create table citations(opinion_id text references findings,source_id text references sources,
              seq integer,primary key(opinion_id,source_id),unique(opinion_id,seq));
            create view priorities as select * from scope join findings using(opinion_id);
            """)
            ev.executemany('insert into inputs values(?,?)',inputs().items())
            for k,r in q['sources'].items():
                if r[0].startswith('CMVP-'):
                    r[4]=c.execute('select citation from publications where reference_id=?',(r[0],)).fetchone()[0]
                require(r[2].startswith('https://') and r[3] and r[4],k)
                ev.execute('insert into sources values(?,?,?,?,?,?,?)',(k,*r))
            for n,x in sorted(scope.items()):
                pid=x['pid']
                ev.execute('insert into scope values(?,?,?,?,?,?,?,?,?,?,?)',
                    [x[k]for k in 'pid gid row cell name count topic level before after decision'.split()])
                ev.executemany('insert into members values(?,?,?,?)',[(r['specimen_id'],pid,r['catalogue'],r['occurrence'])
                    for r in inventory_data['records'][str(n)]])
                f=q['assessments'][str(n)]
                ev.execute('insert into findings values(?,?,?,?,?)',(pid,f['tier'],f['result'],f['text'],f['action']))
                ev.executemany('insert into citations values(?,?,?)',[(pid,k,j)for j,k in enumerate(f['refs'],1)])
            require(list(ev.execute('select tier,count(*),sum(records) from priorities group by tier order by tier'))==
                [('Family only',4,136),('Hold',5,107),('Name index only',1,53)],'Recommendations')
            require(ev.execute('select count(*) from members').fetchone()==(296,) and len(dict(questions(ev)))==10 and
                not list(ev.execute('select source_id from sources except select source_id from citations')) and
                ev.execute('pragma integrity_check').fetchone()==('ok',) and not list(ev.execute('pragma foreign_key_check')),'Evidence')
        if not OUT.exists() or digest(OUT)!=digest(temp):temp.replace(OUT)
        print('Evidence only, 10 pending, 296 distinct records',digest(OUT))

def attach(data, database=DB):
    prior.attach(data,database)
    with ro(OUT) as con:
        require(dict(con.execute('select * from inputs'))==inputs(database),'Rebuild evidence')
        now=dict(questions(con))
        data['lastQuestions']={k:data['priorityReview'][k]for k in now}
        require(len(now)==10 and set(now)<set(data['recentQuestions']),'Previous findings')
        data['priorityReview'].update(now)
        expect=dict(con.execute('select specimen_id,opinion_id from members'))
        actual={r[0]:g['opinion']for r in data['rows']for g in [data['groups'][r[1]]]if g['id'] in now}
        require(expect==actual and all(data['opinions'][pid]['decision']=='Pending' for pid in actual.values()),'Scope drift')

if __name__=='__main__':
    compile_evidence()
