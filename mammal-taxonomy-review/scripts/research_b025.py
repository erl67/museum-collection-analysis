"""Reconcile eight disputed identifications and two possible casts without editing old opinions."""
import base64, csv, json, sqlite3, sys, tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path
from research_b009 import ROOT, DB, digest, require
from research_b015 import readonly
from extract_b025 import PILGRIM, NUMBERS, BASE
import research_b024 as previous

OUT=BASE/'CMVP-B025-evidence.sqlite'
RESULTS=['Name proposal','Published referral','Number check','Tooth position','Cast lead']
FILES=['findings.json','sources.json','catalogues.json','peterson-lix.jpg','peterson-fig8.jpg']

def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p) for p in (DB,previous.OUT,*(BASE/k for k in FILES))}

SCHEMA="""
pragma foreign_keys=on;
create table inputs(file text primary key, sha256 text not null);
create table editions(version text primary key,published text,archive_sha256 text,matched integer);
create table catalogue_history(version text references editions, sid text,cat text,occurrence text,source_occurrence text,
 source_number text,original_name text,preparation text,primary key(version,sid));
create table verbatim(gbif text primary key,occurrence text,cat text,original_name text,preparation text,state text,locality text,formation text);
create table sources(ref text primary key,label text,url text,locator text);
create table findings(
 sid text primary key,id text unique,gid text,cat text,occurrence text,name text,qualifier text,classification text,
 material text,locality text,formation text,original_type text,field_number text,
 previous text unique,prior_result text,op text,prior text,prior_name text,model text,
 result text,scope text,level text,proposed text,genus text,epithet text,authority text,historic text,
 title text,evidence text,limitation text,need text,confidence text,image text,caption text,
 decision text default 'Pending' not null check(decision in ('Pending','Approved','Declined','Deferred')),notes text,
 check((result='Name proposal')=(proposed!='')),check((result='Cast lead')=(model!='')));
create table citations(sid text references findings,position integer,ref text references sources,
 primary key(sid,position),unique(sid,ref));
create table comparisons(sid text references findings,position integer,object text,first_value text,second_value text,
 primary key(sid,position));
create view review as select f.*,c.ref,s.label,s.url,s.locator from findings f
 join citations c on c.sid=f.sid and c.position=1 join sources s using(ref);
"""

def check_history(db,src,targets):
    a=load('catalogues')
    db.executemany('insert into editions values(?,?,?,?)',a['releases'])
    db.executemany('insert into catalogue_history values(?,?,?,?,?,?,?,?)',a['rows'])
    db.executemany('insert into verbatim values(?,?,?,?,?,?,?,?)',a['verbatim'])
    require(Counter(x[0]for x in a['rows'])=={v:n for v,_,_,n in a['releases']} and len(a['rows'])==386,'Edition coverage')
    latest={r[1]:r for r in a['rows']if r[0]=='4.5'}
    require(sorted(int(x[2])for x in latest.values())==NUMBERS,'Reference records')
    for v,sid,n,occ,oid,cno,name,prep in a['rows']:
        require(latest[sid][2:4]==[n,occ] and int(cno)==int(n),(v,n))
    for sid,(_,_,n,occ,oid,cno,name,prep) in latest.items():
        r,=src.execute('select * from source_values where gbifID=?',(sid[5:],))
        require((n,occ,name)==(r['catalogNumber'],r['occurrenceID'],r['verbatimScientificName']),sid)
    require({'CMVP-'+k[0]for k in a['verbatim'][:-1]}==set(targets),'GBIF coverage')
    for row in a['verbatim'][:-1]:
        require(latest['CMVP-'+row[0]][4:]==row[1:5],row[0])
    u=a['verbatim'][-1]
    require(u[0]=='5054400807' and u[2]=='UCM:FossilVert:29005' and u[-3:]==['Colorado','Sand Quarry','Wasatch Formation'],'Colorado comparison')
    expected={'Adjidaumo minimus':({38682},set()),'Metanoiamys korthi':(set(),{38682}),
              'Aulolithomys bounites':(set(),{91654}),'Aulolithomys vexilliames':({38647},{38674}),
              'Paradjidaumo sp (large)':({91654},{51746,51890})}
    for label,printed in PILGRIM.items():
        found={int(r[0]) for r in src.execute("""select catalogNumber from source_values where verbatimLocality like '%PILGRIM CREEK%'
                                                and verbatimScientificName=?""",(label,))}
        require((found-printed,printed-found)==expected[label],label)
    require(src.execute("""select count(*) from source_values where length(catalogNumber)=5 and catalogNumber between '29001' and '29009'
        and verbatimLocality like '%BADWATER 20' and fieldNumber='6/74' and eventDate='1974-07-09'""").fetchone()[0]==9,'Badwater series')
    h={(r[0],r[2]):r[-2:] for r in a['rows']}
    require(h['4.0','38647']==['Erinaceidae','R M#/'] and h['4.1','38647'][0]=='Aulolithomys vexilliames'
            and h['4.3','38647'][1].startswith('R DP4/') and all(h['4.0',n][1]=='R DP4/' for n in ['38674','38675']),'History')

def fill(db):
    db.executescript(SCHEMA)
    files=manifest()
    require(files[previous.OUT.name]=='aaf522fad93e0cdd12e01adcb5db9ccb7b5dd0daf1ef6efca9d6b9cccd348393'
        and files[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885','Check for newer decisions')
    db.executemany('insert into inputs values(?,?)',files.items())
    sources=load('sources')
    db.executemany('insert into sources values(?,?,?,?)',((k,*r)for k,r in sources.items()))
    items=load('findings')
    with readonly(previous.OUT) as old,readonly(DB) as src:
        targets={r['sid']:r for r in old.execute("select * from review where result in ('Conflicting evidence','Cast lead')")}
        require(len(targets)==len(items)==10 and set(targets)=={r['sid']for r in items},'Scope')
        check_history(db,src,targets)
        for r in items:
            sid=r['sid']
            x=targets[sid]
            require(x['id']==r['previous'] and x['gid']==r['gid'] and x['cat']==r['cat'] and x['decision']=='Pending',sid)
            prior=''
            if x['prior']:
                op,=src.execute('select accepted_scientific_name from opinions where opinion_id=?',(x['prior'],))
                prior=op[0] or ''
            name=r.get('proposed','')
            require(not name or (not prior and x['name']=='Omomyidae' and name in ('Walshina shifrae','Walshina mcgrewi')),sid)
            scope='Specimen name only' if name else 'Evidence note only'
            cols=[sid,'CR-'+sid[5:],*[x[k]for k in ('gid','cat','occurrence','name','qualifier','classification','material','locality',
                   'formation','original_type','field_number','id','result','op','prior')],prior,x['model'],r['result'],scope,
                  'Genus + species' if name else '',name,*(name.split() if name else ['','']),
                  r.get('authority',''),r.get('historic',''),r['title'],r['evidence'],r['limit'],r['need'],r['confidence'],
                  r.get('image',''),r.get('caption',''),'Pending',None]
            db.execute('insert into findings values('+','.join('?'*len(cols))+')',cols)
            db.executemany('insert into citations values(?,?,?)',((sid,i,k)for i,k in enumerate(r['refs'],1)))
            db.executemany('insert into comparisons values(?,?,?,?,?)',((sid,i,*v)for i,v in enumerate(r['comparison'])))
    require(dict(db.execute('select result,count(*) from review group by result'))==dict(zip(RESULTS,[2,3,1,2,2])),'Totals')
    require(dict(db.execute("select cat,proposed from findings where proposed!=''"))=={'15799':'Walshina shifrae','29005':'Walshina mcgrewi'},'Proposals')
    require(db.execute("select count(*) from review where prior_name!=''").fetchone()[0]==4,'Prior named opinions')
    require(not db.execute('pragma foreign_key_check').fetchall() and db.execute('pragma integrity_check').fetchone()[0]=='ok','Integrity')
    db.commit()

def records(db):
    for row in db.execute('select * from findings order by rowid'):
        sid=row['sid']
        r={k:row[k]for k in ('result','level','proposed','title','evidence','limitation','need','confidence','authority','historic','prior_name','model','caption') if row[k]}
        r['comparison']=[list(x)for x in db.execute('select object,first_value,second_value from comparisons where sid=? order by position',(sid,))]
        r['refs']=[list(x)for x in db.execute('select label,url,locator from citations join sources using(ref) where sid=? order by position',(sid,))]
        yield row,r

def reader():
    with readonly(OUT) as db:
        data={}
        for row,r in records(db):
            if row['image']:
                r['plate']=base64.b64encode((BASE/row['image']).read_bytes()).decode()
            data[row['sid']]=r
        return data

def run(write=False):
    with tempfile.TemporaryDirectory(dir=BASE) as work:
        path=Path(work)/OUT.name
        with closing(sqlite3.connect(path)) as db:
            fill(db)
            for table in ('review','comparisons','citations'):
                with (path.parent/(table+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
                    sql='select * from '+table
                    if table=='citations':sql+=' join sources using(ref)'
                    rows=db.execute(sql)
                    writer=csv.writer(f)
                    writer.writerow([r[0] for r in rows.description])
                    writer.writerows(rows)
        for item in path.parent.iterdir():
            target=BASE/item.name
            if target.exists():require(digest(item)==digest(target),'Keep existing decisions in '+target.name)
            elif write:item.replace(target)
            else:raise FileNotFoundError(target)
    print('Ten pending reviews, seven groups, two new names. Original records and earlier opinions unchanged.')

if __name__=='__main__':
    require(sys.argv[1:]in ([],['--verify']),'Use --verify to check only')
    run(not sys.argv[1:])
