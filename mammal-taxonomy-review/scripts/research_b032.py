"""Record four family-only approvals. Six additional investigations carry no decision."""
from contextlib import closing
import sqlite3, base64, gzip, hashlib, shutil, json, sys
import research_b031 as prior
from research_b031 import (ROOT, DB, read, ro, digest, require, write, questions, OP, GID, EXCEPT,
                           PARENT, ARCHIVE, SCOPE, EVIDENCE, WOLF, MONTANA)
from research_b027 import USER

BASE=ROOT/'research/B032'
WORK=ROOT/'.work/B032'
LAST=ROOT/'validation_B031.json'
REGISTER=BASE/'decisions.json'
REVIEW=BASE/'review.json'
AUDIT=BASE/'catalogue-checks.json'
OUT=BASE/'CMVP-B032-evidence.sqlite'
PATCH=BASE/'baseline-pages.json'
DATE='2026-12-28'
SUMMARY='28 Dec 2026     Four family changes approved for 136 records. Six priority proposals remain open for 160 records.'
ACCEPT={64:('CMVP-B007-O2194',91),280:('CMVP-B007-O2196',34),281:('CMVP-B007-O2200',9),491:('CMVP-B007-O2198',2)}
IDS={x[0]for x in ACCEPT.values()}
OPEN=[65,90,114,284,465,500]
BEFORE=prior.prior.AFTER
SOURCE='47ab4b57a562aca431de614859fbcc0a40a5a16e4cd8eb8016de8ca871a80448'
NOTE='Family only. Use Mioclaenidae in this review. Keep the original genus, species, qualifiers, cast and material entries. No specimen redetermination.'

def previous_db(path):
    if not PATCH.exists() or digest(path)!=read(PATCH)['after']:
        return path
    original=WORK/'history'/path.name
    if not original.exists():
        original.parent.mkdir(parents=True,exist_ok=True)
        patch=read(PATCH)
        buf=bytearray(path.read_bytes()[:patch['size']])
        for pos,data in patch['pages'].items():
            block=gzip.decompress(base64.b64decode(data))
            require(len(block)==4096,'Page')
            buf[int(pos):int(pos)+4096]=block
        require(hashlib.sha256(buf).hexdigest()==BEFORE,'Baseline reconstruction')
        original.write_bytes(buf)
    require(digest(original)==BEFORE,'Check historical input')
    return original

def baseline():
    path=previous_db(DB)
    last=read(LAST)
    src,=(ROOT/'outputs').glob('*/'+last['workbook'])
    require(digest(src)==last['workbook_sha256']==SOURCE and digest(prior.OUT)==last['B031_sha256']
        and prior.inputs(path)==last['inputs'] and digest(path)==last['database_sha256']==BEFORE,'B031 inputs')
    return path

def plan_for(con):
    plan=read(prior.REGISTER)
    with ro(prior.OUT) as ev:
        wanted=dict(ev.execute("select specimen_id, opinion_id from members join findings using(opinion_id) where tier='Family only'"))
    members=[]
    for x in plan['items']:
        n=x['row']
        if n not in ACCEPT:
            if x['action']=='Approve':x['action']='Previously approved'
            continue
        pid=x['pid']
        require((pid,x['count'])==ACCEPT[n] and x['decision']=='Pending' and x['level']=='Family'
            and x['before']=='Family · Arctocyonidae' and x['after']=='Family · Mioclaenidae','Decision scope')
        rows=con.execute("""select a.specimen_id,a.catalogNumber,s.occurrenceID,s.verbatimScientificName,s.identificationQualifier,
             s.preparations,a.proposed_scientific_name,a.proposed_genus,a.proposed_family,a.proposed_order,s.higherClassification
             from current_name_review a join screening b on b.specimen_id=a.specimen_id join source_records s using(source_row)
             where a.opinion_id=? and a.group_opinion=a.opinion_id and a.identification_id=? and a.decision='Pending'
             order by a.specimen_id""",(pid,x['gid'])).fetchall()
        require(len(rows)==x['count'] and len(rows)==con.execute('select count(*) from specimens where identification_id=?',(x['gid'],)).fetchone()[0],'Complete group')
        for sid,num,occ,label,qual,prep,*fields in rows:
            require(fields==[label,'Promioclaenus','Mioclaenidae',None,'MAMMALIA | CONDYLARTHRA | ARCTOCYONIDAE | PROMIOCLAENUS']
                and qual==('sp.' if n==64 else '') and num!='46515','Only family may change')
            members.append(dict(sid=sid,pid=pid,cat=num,occurrence=occ,name=label,qualifier=qual,preparation=prep))
        x.update(decision='Approved',action='Approve',note=NOTE)
    require(len(wanted)==len(members)==136 and wanted=={x['sid']:x['pid']for x in members}
        and sum(x['preparation'].endswith('YES') for x in members)==5,'B031 exact membership')
    require(sorted(x['row']for x in plan['items']if x['decision']=='Pending')==OPEN,'Remaining six')
    plan.update(date=DATE,source=SOURCE,reviewer=USER,families=members)
    return plan

def check(con,plan,original):
    with ro(original) as pre:
        old=set(pre.execute('select * from curator_decisions'))
        before={r[0]:r[1:] for r in pre.execute('select * from current_name_review')}
    require(len(old)==50 and set(con.execute('select * from curator_decisions'))==old|{(k,'Approved',USER,DATE,NOTE)for k in IDS},'Approvals')
    expected={x['pid']:x['count']for x in plan['items'] if x['decision']=='Approved'}
    require(dict(con.execute("select opinion_id,count(*) from current_name_review where decision='Approved' group by opinion_id"))==expected
        and len(expected)==54 and sum(expected.values())==2153,'Effective decisions')
    changed=set()
    for sid,*row in con.execute('select * from current_name_review'):
        prev=before.pop(sid)
        if tuple(row)!=prev:
            require(prev[3] in IDS and prev[4]=='Pending' and row[4]=='Approved' and tuple(row[:4]+row[5:])==prev[:4]+prev[5:],'Only decision field')
            changed.add(sid)
    require(not before and changed=={x['sid']for x in plan['families']},'Exact change list')
    require(con.execute("select count(*) from proposal_review where curator_decision='Pending'").fetchone()==(5046,)
        and not list(con.execute('pragma foreign_key_check')) and con.execute('pragma integrity_check').fetchone()==('ok',),'Integrity')

def apply():
    WORK.mkdir(exist_ok=True,parents=True)
    BASE.mkdir(exist_ok=True,parents=True)
    original=baseline()
    with ro(original) as pre:
        prior.prior.check(pre,read(prior.REGISTER))
        plan=plan_for(pre)
    write(REGISTER,plan)
    if digest(DB)==BEFORE:
        backup=WORK/('before-'+DB.name)
        if not backup.exists():shutil.copyfile(DB,backup)
        require(digest(backup)==BEFORE and digest(ROOT/'review/index.html')==read(LAST)['reader_sha256'],'Verify baseline before writing')
        with closing(sqlite3.connect(DB)) as c,c:
            c.execute('pragma foreign_keys=on')
            c.execute('begin immediate')
            require(digest(DB)==BEFORE,'Concurrent change')
            c.executemany('insert into curator_decisions(opinion_id,decision,reviewer,decided_on,notes) values(?,?,?,?,?)',
                [(pid,'Approved',USER,DATE,NOTE)for pid in sorted(IDS)])
            require(c.total_changes==4,'Four approvals only')
            check(c,plan,backup)
        with backup.open('rb') as old,DB.open('rb') as now:
            pages={}
            while chunk:=old.read(4096):
                if chunk!=now.read(4096):
                    pages[str(old.tell()-len(chunk))]=base64.b64encode(gzip.compress(chunk,mtime=0)).decode()
        write(PATCH,dict(size=backup.stat().st_size,after=digest(DB),pages=pages))
    with ro(DB)as c:check(c,plan,baseline())
    print('Verified 54 decisions covering 2,153 records, including 136 new family approvals',digest(DB))

if __name__=='__main__' and sys.argv[1:]==['approve']:
    apply()

def inputs():
    baseline()
    require(digest(DB)==read(PATCH)['after'] and digest(prior.OUT)==read(LAST)['B031_sha256'],'Decision lineage')
    return {p.name:digest(p)for p in (DB,LAST,REGISTER,PATCH,AUDIT,REVIEW,prior.OUT)}

def comparison(c):
    source=read(prior.AUDIT)
    records=source['records']
    catalogues={r['catalogue']:r for rows in records.values()for r in rows}
    require(sum(len(records[str(n)]) for n in OPEN)==160 and len(catalogues)==296,'Research set')
    compare=[dict(zip(['specimen_id','catalogue','name','preparation','place','credit','year'],r)) for r in c.execute("""
        select a.specimen_id,s.catalogNumber,s.verbatimScientificName,s.preparations,s.verbatimLocality,s.recordedBy,s.verbatimEventDate
        from current_name_review a join screening b on a.specimen_id=b.specimen_id join source_records s using(source_row)
        where s.catalogNumber in ('11460','11462','11467','14427') order by s.catalogNumber""")]
    require([x['catalogue']for x in compare]==['11460','11462','11467','14427'] and all(
        r['place']==catalogues['11458']['locality'] and r['year']=='1927' and r['credit']=='J LEROY KAY' and 'M/3' in r['preparation']
        for r in compare[:3]),'Comparison series')
    require([x['catalogue'] for x in records['114'] if 'DP' in x['preparation']]==['14531','18190'],'Milk premolars')
    for cat,part in [('14531','L DP3/'),('18190','R DP/4'),('2505','DISTAL HUMERUS'),('46515','UPPER & LOWER JAWS'),
                     ('46617','L P/4-M/2'),('55759','R M1/-M3/'),('19649','CRUSHED SKULL WITH 2 L T#/ & 4 R T#/'),('19651','2 MOLARS, ASSOCIATED')]:
        require(catalogues[cat]['preparation'].split(';cast')[0]==part,cat)
    require(sum('P/5' in x['preparation'] for x in records['465'])==16,'Numbering')
    # Koper tables 6, 7, 12 and 13. Summaries of row 6 only. Missing dashes omitted.
    measurements={"direLStats":[17,43.91,52.21,12],"direRStats":[12,44.37,55.22,6],"grayLStats":[35,37.78,50.75,15],"grayRStats":[35,37.54,49.95,14]}
    for side in ('L','R'):
        d,g=(measurements[n+side+'Stats'] for n in ('dire','gray'))
        require(g[1]<d[1]<=g[2]<d[2],'Partial overlap')
    require(sum(x[0]for x in measurements.values())==99 and sum(x[3] for k,x in measurements.items()if k.startswith('dire'))==18,'Ranges')
    return dict(targets={k:[r['specimen_id']for r in v] for k,v in records.items() if int(k) in OPEN},
        outside_scope=compare,measurements=measurements,units=['available widths','minimum mm','maximum mm','within other same-side range'],
        location='Koper 2013, tables 6, 7, 12 and 13, row 6. Counts are measurements of humeri, not individuals.',
        wilsoni=dict(sample=['KU 9446','AMNH 23157','AMNH 59788','AMNH 59904','NMMNH P-15212'],
                     dental=[13],ankle=[51,58],location='Williamson and Weil 2011, p. 255, appendices 1 and 2, node B'))

def compile_evidence():
    WORK.mkdir(exist_ok=True,parents=True)
    with ro(DB) as c:
        plan=read(REGISTER)
        check(c,plan,baseline())
        scope={x['row']:x for x in plan['items'] if x['row'] in prior.OPEN}
        inventory_data=read(prior.AUDIT)
        write(AUDIT,comparison(c))
        q=read(REVIEW)
        require(sorted(map(int,q['assessments']))==prior.OPEN,'Ten proposals')
        temp=WORK/'new-evidence.sqlite'
        temp.unlink(missing_ok=True)
        with closing(sqlite3.connect(temp)) as ev,ev:
            ev.executescript("""
            pragma foreign_keys=on;
            create table inputs(file text primary key,sha256 text);
            create table scope(opinion_id text primary key,identification_id text unique,assessment_row integer unique,
              decision_cell text unique,original_name text,records integer,topic text,level text,old_value text,new_value text,
              decision text check(decision in ('Approved','Pending')));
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
                ev.execute('insert into findings values(?,?,?,?,?)',(pid,'Family only' if pid in IDS else 'Hold',f['result'],f['text'],f['action']))
                ev.executemany('insert into citations values(?,?,?)',[(pid,k,j)for j,k in enumerate(f['refs'],1)])
            require(list(ev.execute('select tier,count(*),sum(records) from priorities group by tier order by tier'))==
                [('Family only',4,136),('Hold',6,160)],'Recommendations')
            require(ev.execute('select count(*) from members').fetchone()==(296,) and len(dict(questions(ev)))==10 and
                not list(ev.execute('select source_id from sources except select source_id from citations')) and
                ev.execute('pragma integrity_check').fetchone()==('ok',) and not list(ev.execute('pragma foreign_key_check')),'Evidence')
        if not OUT.exists() or digest(OUT)!=digest(temp):temp.replace(OUT)
        print('Four approvals, six pending, 296 distinct records',digest(OUT))

def attach(data):
    # Replay earlier evidence against the exact database it was derived from.
    history=dict(data)
    history['opinions']={k:(dict(v,decision='Pending')if k in IDS else v) for k,v in data['opinions'].items()}
    prior.attach(history,baseline())
    data.update({k:v for k,v in history.items() if k not in data})
    with ro(OUT) as con:
        require(dict(con.execute('select * from inputs'))==inputs(),'Stale evidence')
        recent=dict(questions(con))
        require(len(recent)==10 and recent.keys()==data['lastQuestions'].keys(),'History coverage')
        data['priorAssessments']={k:data['priorityReview'][k] for k in recent}
        data['priorityReview'].update(recent)
        wanted=dict(con.execute('select specimen_id,opinion_id from members'))
        current={r[0]:g['opinion'] for r in data['rows'] for g in [data['groups'][r[1]]] if g['id'] in recent}
        require(current==wanted and len(wanted)==296,'Specimen membership')
        require({k for k,v in data['opinions'].items() if v['decision']=='Approved'}==
            {x['pid']for x in read(REGISTER)['items'] if x['decision']=='Approved'},'Decision difference')
        require(all(data['opinions'][pid]['decision']==choice for pid,choice in con.execute('select opinion_id,decision from scope')),'Decision scope')

if __name__=='__main__' and sys.argv[1:]==[]:
    compile_evidence()
