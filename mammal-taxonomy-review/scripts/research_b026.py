"""Evidence for four teeth, two replicas and one type citation. Preserve earlier decisions and source records."""
import csv,json,sqlite3,sys,tempfile
from contextlib import closing
from collections import Counter
from pathlib import Path
from research_b009 import ROOT,DB,digest,require
from research_b015 import readonly
import research_b025 as previous
import research_b010 as types
from extract_b026 import BASE

OUT=BASE/'CMVP-B026-evidence.sqlite'
RESULTS=['Molar position','Catalogue number','Jaw position','Jaw cast','Skull cast','Type citation']
FILES=['sources.json','findings.json','pilgrim.json','accession_check.json']

def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p) for p in (DB,previous.OUT,types.OUT,*(BASE/k for k in FILES))}

SCHEMA="""
pragma foreign_keys=on;
create table inputs(file text primary key,sha256 text not null);
create table findings(
 sid text primary key, id text unique, gid text,cat text unique,occurrence text,name text,qualifier text,classification text,
 material text,locality text,formation text,original_type text,field_number text,previous text unique,prior_result text,
 prior text,prior_name text,model text,result text,scope text check(scope='Evidence note only'),
 title text,evidence text,limitation text,need text,confidence text,
 decision text default 'Pending' not null check(decision in ('Pending','Approved','Declined','Deferred')),notes text);
create table sources(ref text primary key,label text,url text,locator text);
create table citations(sid text references findings,position integer,ref text references sources,
 primary key(sid,position),unique(sid,ref));
create table comparisons(sid text references findings,position integer,object text,first_value text,second_value text,
 primary key(sid,position));
create table molars(sid text primary key,cat text unique,published_set text,published_jaw text,preparation text,
 original_name text,side text,catalogue_jaw text);
create table history(sid text references findings,version text,published text,sha256 text,occurrences int,source_number text,
 source_id text,credit text,name text,year text,preparation text,other_numbers text,field_number text,remarks text,
 associated_references text,previous_identifications text,record_number text,relation text,primary key(sid,version));
create table series(sid text primary key,cat text,original_name text,preparation text,credit text,yr text);
create view review as select * from findings;
"""

def comparisons(db,src,old):
    def lookup(cat):
        r,=src.execute('select * from source_values where catalogNumber=?',(str(cat),))
        return 'CMVP-'+r['gbifID'],r
    for key,nums in load('pilgrim').items():
        group,jaw=key.split()
        for num in nums:
            sid,row=lookup(num)
            raw=row['preparations'].split(';')[0]
            side={'L':'left','R':'right'}.get(raw[0],'unsided')
            require('PILGRIM' in row['verbatimLocality'] and (num==91652 or row['verbatimScientificName'].startswith('Paradjidaumo')),num)
            label='excluded' if num==91652 else 'upper' if 'M1/' in raw else 'lower' if 'M/1' in raw else 'unclear'
            db.execute('insert into molars values(?,?,?,?,?,?,?,?)',(sid,str(num),group,jaw,raw,row['verbatimScientificName'],side,label))
    require(Counter(db.execute("select side,catalogue_jaw from molars where published_jaw='lower'"))==
            {('right','upper'):13,('left','upper'):1,('left','lower'):8,('left','unclear'):1,('unsided','lower'):6},'Recheck lower series')
    require(Counter(x[0] for x in db.execute("select catalogue_jaw from molars where published_jaw='upper'"))=={'upper':30,'excluded':1},'Upper series')
    for k in [*range(2993,3003),*range(38660,38676),38647,14598,15103,15797,15798,15799]:
        sid,x=lookup(k)
        db.execute('insert into series values(?,?,?,?,?,?)',(sid,str(k),x['verbatimScientificName'],x['preparations'],x['recordedBy'],x['year']))
        if 38660<=k<=38675:
            prev,=old.execute("select original_name from catalogue_history where version='4.0' and sid=?",(sid,))
            name='Metanoiamys' if k>=38674 else 'Aulolithomys vexilliames' if k in (38661,38671,38672) else 'Metanoiamys korthi'
            require(prev[0]=='Metanoiamys' and x['verbatimScientificName']==name,k)
        if 2994<=k<=3002:require(x['year']=='1913' and 'cast: YES' in x['preparations'],k)
    for h in load('accession_check')['rows']:
        sid,=old.execute("select sid from catalogue_history where version=? and source_occurrence=? and cat=?",(h[0],h[5],str(int(h[4]))))
        require(h[8]=='1913' and not any(h[10:-1]) and h[-1]=='sameAs' and h[6] in ('AMNH','W K GREGORY'),h)
        db.execute('insert into history values('+','.join('?'*18)+')',(sid[0],*h))
    require(db.execute('select count(*) from history').fetchone()[0]==12,'Six snapshots per cast')

def fill(db):
    db.executescript(SCHEMA)
    files=manifest()
    require(files[previous.OUT.name]=='e05b5d06a5efc913957f43893db1eac0824dc733edab1f35ff6c6f16f3c8ab4d'
            and files[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885','Reconcile existing decisions')
    db.executemany('insert into inputs values(?,?)',files.items())
    sources=load('sources')
    require(all(x[1].startswith('https://') for x in sources.values()),'References')
    db.executemany('insert into sources values(?,?,?,?)',((k,*r) for k,r in sources.items()))
    items=load('findings')
    require([r['cat'] for r in items]==['15799','38674','91674','91677','3000','3001','12005'] and
            len({r['gid'] for r in items})==6 and Counter(r['result'] for r in items)==Counter(RESULTS+['Jaw position']),'Scope')
    with readonly(previous.OUT) as old, readonly(DB) as src, readonly(types.OUT) as typ:
        for r in items:
            sid=r['sid']
            if r['result']=='Type citation':
                type_record,=typ.execute('select * from findings join publisher_ages using(specimen_id) where specimen_id=?',(sid,))
                raw,=src.execute("select * from source_values where gbifID=?",(sid[5:],))
                other,=src.execute("select * from source_values where catalogNumber='9951'")
                require(other['preparations'].startswith('L M#/') and 'RANDLETT' in other['verbatimLocality'],'Table 3 control')
                require(type_record['result']=='Agreement' and raw['family']=='Eutypomyidae'
                    and type_record['occurrenceID']==raw['occurrenceID'] and raw['typeStatus']=='Holotype',sid)
                x=dict(id=type_record['finding_id'],gid=type_record['identification_id'],cat=raw['catalogNumber'],
                    occurrence=raw['occurrenceID'],decision=type_record['decision'],name=raw['verbatimScientificName'],
                    qualifier=raw['identificationQualifier'],classification=raw['higherClassification'],material=raw['preparations'],
                    locality=raw['verbatimLocality'],formation=raw['formation'],original_type=raw['typeStatus'],field_number=raw['fieldNumber'],
                    result=type_record['result'],prior=type_record['opinion_id'],prior_name='',proposed='',model='')
            else:
                x,=old.execute('select * from findings where sid=?',(sid,))
            require((x['id'],x['gid'],x['cat'],x['decision'])==(r['previous'],r['gid'],r['cat'],'Pending'),sid)
            values=[sid,'TR-'+sid[5:],*[x[k] for k in ['gid','cat','occurrence','name','qualifier','classification','material','locality',
                    'formation','original_type','field_number','id','result','prior']],x['proposed'] or x['prior_name'],x['model'],
                    r['result'],'Evidence note only',*[r[k] for k in ['title','evidence','limitation','need','confidence']]]
            db.execute('insert into findings values('+','.join('?'*len(values))+",'Pending',null)",values)
            db.executemany('insert into citations values(?,?,?)',((sid,i,k)for i,k in enumerate(r['refs'],1)))
            db.executemany('insert into comparisons values(?,?,?,?,?)',((sid,i,*line)for i,line in enumerate(r['comparison'])))
        comparisons(db,src,old)
    require(not db.execute('pragma foreign_key_check').fetchall() and db.execute('pragma integrity_check').fetchone()==('ok',),'Integrity')
    db.commit()

def records(db):
    for row in db.execute('select * from findings order by rowid'):
        sid=row['sid']
        r={k:row[k] for k in ('result','title','evidence','limitation','need','confidence','prior_name','model') if row[k]}
        r['comparison']=[list(x) for x in db.execute('select object,first_value,second_value from comparisons where sid=? order by position',(sid,))]
        r['refs']=[list(x) for x in db.execute('select label,url,locator from citations join sources using(ref) where sid=? order by position',(sid,))]
        yield row,r

def reader():
    with readonly(OUT) as db:
        return {row['sid']:r for row,r in records(db)}

def run(write=False):
    with tempfile.TemporaryDirectory(dir=BASE) as work:
        path=Path(work)/OUT.name
        with closing(sqlite3.connect(path)) as db:
            fill(db)
            for table in ('review','comparisons','citations','molars','series','history'):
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
    print('Seven pending evidence notes, six groups, no new proposals. Original records and earlier opinions unchanged.')

if __name__=='__main__':
    require(sys.argv[1:]in ([],['--verify']),'Use --verify to check only')
    run(not sys.argv[1:])
