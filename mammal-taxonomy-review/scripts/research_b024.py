"""Review family-level evidence separately from every original catalogue field."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
import tempfile
import sys

from research_b009 import ROOT, DB, digest, require
from research_b010 import raw
from research_b015 import readonly
import research_b023 as previous

BASE=ROOT/'research/B024'
OUT=BASE/'CMVP-B024-evidence.sqlite'
GROUPS=['Name history','Label check','Material check','Published records']
RESULTS=['Name proposal','Numbered evidence','Conflicting evidence','Cast lead','Follow-up','Group evidence']
FILES=['groups','specimen_checks','references']

def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p) for p in (DB,previous.OUT,*(BASE/(k+'.json') for k in FILES))}

SCHEMA="""
pragma foreign_keys=on;
create table inputs(file text primary key,sha256 text not null);
create table sources(ref text primary key,label text,url text,locator text,original_reference_id text);
create table group_checks(
    gid text primary key, id text unique, op text, name text, family text, original_order text,
    classification text, qualifier text, n integer, status text, category text,title text,
    reason text,need text,decision text not null default 'Pending'
    check(decision in ('Pending','Approved','Declined','Deferred')), notes text);
create table group_sources(gid text references group_checks,ref text references sources,
    position integer, primary key(gid,ref),unique(gid,position));
create table specimen_checks(
    sid text primary key, id text unique, gid text references group_checks, cat text, occurrence text,
    original_type text, material text, locality text, formation text, field_number text,
    result text,basis text,detail text,need text,proposed text,level text,model text,prior text,ref text,
    scope text,decision text not null default 'Pending'
    check(decision in ('Pending','Approved','Declined','Deferred')), notes text,
    foreign key (gid,ref) references group_sources(gid,ref),
    check ((result='Name proposal')=(proposed<>'')));
create index specimen_group on specimen_checks(gid);
create view review as select s.*,g.name,g.op,g.status,g.family,g.classification,g.qualifier,g.category,
   g.title,g.reason,g.id group_check_id,r.label,r.url,r.locator
   from specimen_checks s join group_checks g using(gid) join sources r using(ref);
"""

def data():
    m=manifest()
    require(m[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885' and
        m[previous.OUT.name]=='d7de1bc74bd2f289bf63aa3285f3223fe8a3b73044e4cebc9987d618876f25db','Input versions')
    groups=load('groups')
    choices=load('specimen_checks')
    refs=load('references')
    with readonly(DB) as db:
        records=raw(db)
        chosen={r['identification_id']:dict(r) for r in db.execute("""select * from group_review
             where research_status in ('Needs review','Unresolved') and museum_family<>''
             and lower(proposed_scientific_name)=lower(museum_family)""")}
        restricted={r[0]:r[1] for r in db.execute('select specimen_id,opinion_id from opinion_specimens')
                    if records[r[0]]['gid'] in chosen}
    require(len(groups)==len(chosen)==66 and chosen.keys()=={g['gid'] for g in groups},'Exact review set')
    require(len(restricted)==11 and restricted=={k:x['prior']for k,x in choices.items()if x['prior']},'Earlier opinions')
    require({v for g in groups for v in g['refs']}==refs.keys() and
            all(x['url'].startswith('https://') and x['locator'] for x in refs.values()),'Citation coverage')
    checks=[]
    for g in groups:
        gid=g['gid']
        old=chosen[gid]
        require((g['name'],g['op'],g['n'],g['status'],'Pending')==tuple(old[k] for k in
            ('verbatimScientificName','opinion_id','specimen_count','research_status','curator_decision')),gid)
        require(g['category']in GROUPS and g['title'] and g['reason'] and g['need'],gid)
        g.update(id='FG-'+gid[4:],family=old['museum_family'],original_order=old['museum_order'],
                 classification=old['higherClassification'],qualifier=old['identificationQualifier'])
        members=[r for r in records.values()if r['gid']==gid]
        require(len(members)==g['n'],gid)
        for v in sorted(members,key=lambda x:(int(x['cat'].split()[0]),x['cat'],x['sid'])):
            sid=v['sid']
            x=choices.get(sid,dict(result='Group evidence',basis='Group context',detail='',need=g['need'],
                    ref=g['refs'][0],proposed='',model='',prior='',gid=gid,cat=v['cat'])).copy()
            require((x['cat'],x['gid'])==(v['cat'],gid) and x['ref'] in g['refs'] and x['result'] in RESULTS,sid)
            x.update(sid=sid,id='FS-'+sid[5:],occurrence=v['oid'],original_type=v['flag'],material=v['prep'],
               locality=v['loc'],formation=v['form'],field_number=v['field'],
               level='Genus' if x['proposed'].endswith(' sp.') else 'Genus + species' if x['proposed'] else '',
               scope='Specimen name proposal' if x['proposed'] else 'Evidence note only')
            checks.append(x)
    require(set(choices)<={s['sid']for s in checks} and len(checks)==784,'Specimen join')
    require(Counter(s['result']for s in checks)==dict(zip(RESULTS,[3,33,8,2,25,713])),'Findings')
    require(Counter(s['basis']for s in checks)=={'Published range':17,'Individual number':27,
            'Comparison only':27,'Group context':713},'Scope totals')
    require({r['sid']:r['proposed']for r in checks if r['proposed']}==
           {'CMVP-1271962296':'Hemiacodon gracilis','CMVP-1271962295':'Hemiacodon gracilis','CMVP-1271962260':'Omomys sp.'},'New proposals')
    require({(s['cat'],s['model'])for s in checks if s['model']}=={('3001','AMNH 12933'),('3000','AMNH 7333')},'Cast leads')
    require([r['cat']for r in checks if r['original_type']]==['11917'],'Type')
    require({r['cat'] for r in checks if r['basis']=='Published range'}=={str(x)for x in range(8355,8372)},'Bat lots')
    bats=[s['material']for s in checks if s['basis']=='Published range']
    require(sum(x.startswith('L MAX')for x in bats)==6 and sum(x.startswith('R MAX')for x in bats)==5
            and any('6 PARTIAL R MAX, 3 PARTIAL L MAX' in x for x in bats),'Upper jaw totals')
    require([sum(int(t.split()[0]) for t in bats if 'WHOLE OR PARTIAL '+side+' JAWS' in t)
        for side in ('L','R')]==[131,124],'Lower jaw totals')
    teeth=[r['material'] for r in checks if r['gid']==groups[50]['gid']]
    require([sum('M'+str(i)+'/' in t for t in teeth)for i in range(1,4)]==[18,68,43],'Upper molars')
    return m,refs,groups,checks

def fill(db):
    m,refs,groups,checks=data()
    db.executescript(SCHEMA)
    db.executemany("insert into inputs values(?,?)",m.items())
    db.executemany('insert into sources values(?,?,?,?,?)',[(k,r['label'],r['url'],r['locator'],r.get('source_id'))for k,r in refs.items()])
    for table,rows in [('group_checks',groups),('specimen_checks',checks)]:
        keys=[k for k in rows[0]if k!='refs']
        sql='insert into '+table+' ('+','.join(keys)+') values (:'+ ',:'.join(keys)+')'
        if table=='specimen_checks':
            db.executemany("insert into group_sources values(?,?,?)",[(g['gid'],k,i)for g in groups for i,k in enumerate(g['refs'],1)])
        db.executemany(sql,rows)
    db.commit()
    require(not db.execute('pragma foreign_key_check').fetchall() and db.execute('pragma integrity_check').fetchone()[0]=='ok','Integrity')

def reader():
    with readonly(OUT) as db:
        groups={r['gid']:{**{k:r[k]for k in ('category','title','reason','need','n')},'refs':[]}
                for r in db.execute("select * from group_checks")}
        for r in db.execute('select * from group_sources join sources using(ref) order by gid,position'):
            groups[r['gid']]['refs'].append([r['label'],r['url'],r['locator']])
        targeted={r['sid']:{k:r[k]for k in ('result','basis','detail','need','proposed','level','model','position') if r[k]}
          for r in db.execute("""select * from specimen_checks join group_sources using(gid,ref)
                                  where result!='Group evidence'""")}
    return {'groups':groups,'records':targeted}

def run(write=False):
    with tempfile.TemporaryDirectory(dir=BASE) as work:
        p=Path(work)/OUT.name
        with closing(sqlite3.connect(p))as db:
            fill(db)
            for file,table in [('group_checks','group_checks'),('specimen_checks','review')]:
                with (p.parent/(file+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
                    rows=db.execute('select * from '+table)
                    writer=csv.writer(f)
                    writer.writerow([r[0] for r in rows.description])
                    writer.writerows(rows)
        for item in p.parent.iterdir():
            target=BASE/item.name
            if target.exists():
                require(digest(item)==digest(target),'Preserve existing decisions in '+target.name)
            elif write:
                item.replace(target)
            else:
                raise FileNotFoundError(target)
    print('66 groups, 784 records, 11 earlier individual opinions, three new specimen proposals. All decisions pending.')

if __name__=='__main__':
    require(sys.argv[1:]in ([],['--verify']),'Pass --verify to check only')
    run(not sys.argv[1:])
