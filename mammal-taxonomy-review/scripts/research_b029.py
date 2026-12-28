"""Apply a species synonym to a frozen list of specimens. No museum field is edited."""
import base64,gzip,hashlib,json,shutil,sqlite3
from contextlib import closing
from collections import Counter
import research_b028 as prior
from research_b028 import ROOT,DB,read,ro,digest,require,USER

BASE=ROOT/'research/B029'
WORK=ROOT/'.work/B029'
OUT=BASE/'CMVP-B029-evidence.sqlite'
REGISTER=BASE/'decisions.json'
REVIEW=BASE/'review.json'
LAST=ROOT/'validation_B028.json'
BEFORE=prior.AFTER
PARENT='CMVP-B003-O2017'
OP='CMVP-B029-O0001'
GID='CMI-c9e24194ee01e7566e78'
EXCEPT='CMVP-4455688390'
DATE='2026-12-27'
SUMMARY='27 Dec 2026     See Review guide for 49 approvals including the 62 Montana records. CM 51890 stays separate.'
NOTE='Montana only. Species synonym for the 62 listed records. Preserve the historical type of CM 735. Exclude CM 51890.'
ARCHIVE='Original 63-record proposal. No blanket approval. See the separate Montana decision at row 5101. CM 51890 remains under review.'
SCOPE='Only the 62 listed Montana specimens. Apply the species synonym without changing type associations, locality or preparation. CM 51890 is outside this decision.'
EVIDENCE='Korth (2013) places P. minor in the synonymy of P. trilophus. The Montana series includes CM 735, the name-bearing specimen of minor. The Pilgrim Creek specimen has a separate published identification.'
OPEN=[n for n in prior.OPEN if n!=25]


def write(path,obj):
    if path.exists():
        require(read(path)==obj,'Preserve '+path.name)
    else:
        path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')


def select(con):
    meta=read(LAST)
    src,=(ROOT/'outputs').glob('*/'+meta['workbook'])
    require(digest(src)==meta['workbook_sha256']=='c61d51ca52cb1c11920aa79626906f74a881977c7997da5cd0c9b4d849ae21b1'
        and digest(prior.OUT)==meta['B028_sha256'] and digest(prior.REGISTER)==meta['inputs']['decisions.json']
        and meta['database_sha256']==BEFORE,'Verify previous release')
    plan=read(prior.REGISTER)['items']
    base,=[x for x in plan if x['pid']==PARENT]
    require([base[k]for k in ['row','name','count','level','after','gid','decision','cell']]==
        [25,'Paradjidaumo minor',63,'Species','Species · trilophus',GID,'Pending','Decisions!D184'],'Scope changed')
    rows=list(con.execute("""select s.specimen_id,b.catalogNumber,r.gbifID,r.stateProvince,r.verbatimLocality,r.typeStatus,
        r.verbatimScientificName,r.occurrenceID from specimens s join screening b using(specimen_id)
        join source_records r using(source_row) where identification_id=? order by cast(b.catalogNumber as integer),s.specimen_id""",(GID,)))
    with ro(prior.OUT)as old:
        require({r[0]for r in rows}=={r[0]for r in old.execute('select specimen_id from members where opinion_id=?',(PARENT,))},
                'Earlier membership')
    require(len(rows)==63 and Counter(r[3]for r in rows)=={'Montana':62,'Wyoming':1},'State counts')
    eligible=[]
    for sid,cat,gbif,state,place,typ,name,oid in rows:
        require('CMVP-'+str(gbif)==sid and place.split(' | ')[:2]==['USA',state.upper()]
             and name=='Paradjidaumo minor' and bool(oid),sid)
        rec=dict(sid=sid,cat=cat,occurrence=oid,place=place)
        if state=='Montana':
            require(sid!=EXCEPT and cat!='51890',sid)
            eligible.append(rec)
        else:
            require((sid,cat,place)==(EXCEPT,'51890','USA | WYOMING | PILGRIM CREEK, TETON WILDERNESS'),'Exception')
            held=rec
    require([(r[1],r[5])for r in rows if r[5]]==[('735','Holotype')],'Type record')
    for x in plan:
        if x['pid']==PARENT:
            x.update(parent=PARENT,pid=OP,count=62,cell='Decisions!D5101',decision='Approved',note=NOTE,action='Approve')
        elif x['action']=='Approve':
            x['action']='Previously approved'
    require(sum(x['count']for x in plan if x['decision']=='Approved')==1980 and
            sum(x['count']for x in plan if x['decision']=='Pending')==333,'Research totals')
    return dict(date=DATE,reviewer=USER,source=meta['workbook_sha256'],items=plan,members=eligible,held=held)


def ledger():
    return (OP,'Approved',USER,DATE,NOTE)


def check(con,plan):
    require(not list(con.execute('pragma foreign_key_check')) and
          con.execute('pragma integrity_check').fetchone()==('ok',),'Database integrity')
    before=read(prior.REGISTER)['items']
    require(set(con.execute('select * from curator_decisions'))==
            {prior.ledger(x)for x in before if x['decision']=='Approved'}|{ledger()},'Exact approval ledger')
    require(con.execute('select opinion_scope,curator_decision,proposed_scientific_name from proposal_review where opinion_id=?',(OP,)).fetchone()
            ==('Specimen only','Approved','Paradjidaumo trilophus'),'Narrow approval')
    require(con.execute('select curator_decision from group_review where opinion_id=?',(PARENT,)).fetchone()==('Pending',),
            'No blanket approval')
    require({x[0]for x in con.execute('select specimen_id from opinion_specimens where opinion_id=?',(OP,))}
        =={x['sid']for x in plan['members']},'Membership changed')
    require(list(con.execute("""select decision,count(*),count(distinct opinion_id) from current_name_review
         where decision='Approved' group by decision"""))==[('Approved',1980,49)],'Approval counts')
    require(con.execute('select count(*),count(distinct specimen_id) from current_name_review').fetchone()==(66463,66463),
            'Review membership')
    require(con.execute('select decision,opinion_id,proposed_scientific_name from current_name_review where specimen_id=?',(EXCEPT,)).fetchone()
          ==('Needs review',None,None),'Wyoming exclusion')
    require([k for k,v in con.execute("select opinion_id,curator_decision from proposal_review") if v!='Pending' and
       k not in {x['pid']for x in plan['items'] if x['decision']=='Approved'}]==[],'Decision changed')


def apply():
    WORK.mkdir(exist_ok=True,parents=True)
    BASE.mkdir(exist_ok=True,parents=True)
    with ro(DB)as con:
        plan=select(con)
    write(REGISTER,plan)
    if digest(DB)==BEFORE:
        for p,h in [(DB,BEFORE),(ROOT/'review/index.html',read(LAST)['reader_sha256'])]:
            old=WORK/('before-'+p.name)
            if not old.exists():shutil.copyfile(p,old)
            require(digest(old)==h,'Check prior '+p.name)
        with closing(sqlite3.connect(DB))as con,con:
            con.execute('pragma foreign_keys=on')
            con.execute('begin immediate')
            require(digest(DB)==BEFORE and plan==select(con),'Baseline changed')
            prior.check(con,read(prior.REGISTER)['items'])
            con.execute("""insert into opinions select ?,identification_id,?,?,accepted_scientific_name,accepted_genus,
              accepted_family,accepted_order,taxonomic_status,nature_of_change,taxonomic_authority,?,confidence,review_status,?
              from opinions where opinion_id=? and identification_id=? and accepted_scientific_name='Paradjidaumo trilophus'""",
              (OP,'Collection Analysis',DATE,EVIDENCE,SCOPE,PARENT,GID))
            con.execute('insert into opinion_references select ?,reference_id,role,locator from opinion_references where opinion_id=?',(OP,PARENT))
            con.executemany('insert into opinion_specimens values(?,?,?)',((OP,GID,x['sid'])for x in plan['members']))
            con.execute('insert into curator_decisions values(?,?,?,?,?)',ledger())
            con.execute("""create table approval_scopes(
              group_opinion text primary key, restricted_opinion text unique not null,
              identification_id text not null references identifications,
              foreign key(group_opinion,identification_id) references opinions(opinion_id,identification_id),
              foreign key(restricted_opinion,identification_id) references opinions(opinion_id,identification_id),
              check(group_opinion<>restricted_opinion)) without rowid""")
            con.execute('insert into approval_scopes values(?,?,?)',(PARENT,OP,GID))
            con.execute("""create view current_name_review as
              select s.specimen_id,b.catalogNumber,s.identification_id,g.opinion_id as group_opinion,
                 r.opinion_id,coalesce(r.curator_decision,'Needs review') as decision,
                 r.proposed_scientific_name,r.proposed_genus,r.proposed_family,r.proposed_order
              from specimens s join screening b using(specimen_id)
              join research_groups g using(identification_id)
              left join approval_scopes a on a.group_opinion=g.opinion_id
              left join opinion_specimens m on m.opinion_id=a.restricted_opinion and m.specimen_id=s.specimen_id
              left join proposal_review r on r.opinion_id=case when a.group_opinion is null
                  then g.opinion_id else m.opinion_id end""")
            check(con,plan)
    with ro(DB)as con:check(con,plan)
    print('Verified 49 decisions covering 1,980 records',digest(DB))


AFTER='96542e7c297292eb828645df6bbe57fb5946c9bc66138bb18e7424661ef14632'


def previous_db(path):
    """Pass a verified copy to earlier evidence readers, never substitute their sealed inputs."""
    import base64,hashlib
    if digest(path)!=AFTER:
        return path
    original=WORK/'history'/path.name
    if not original.exists():
        original.parent.mkdir(exist_ok=True,parents=True)
        pages=read(BASE/'baseline-pages.json')
        old=bytearray(path.read_bytes()[:pages['size']])
        for pos,chunk in pages['pages'].items():
            page=gzip.decompress(base64.b64decode(chunk))
            require(len(page)==4096,'Original page size')
            old[int(pos):int(pos)+4096]=page
        require(hashlib.sha256(old).hexdigest()==BEFORE,'Check prior release')
        original.write_bytes(old)
    require(digest(original)==BEFORE,'Preserve historical inputs')
    return original


def inputs():
    require(digest(DB)==AFTER and digest(prior.OUT)==read(LAST)['B028_sha256'],'Decision lineage')
    return {DB.name:AFTER,'pre-approval':BEFORE,
        **{p.name:digest(p)for p in (prior.OUT,prior.prior.OUT,REGISTER,REVIEW,BASE/'baseline-pages.json',LAST)}}


def compile_evidence():
    apply()
    plan=read(REGISTER)
    source=read(REVIEW)
    require(sorted(map(int,source['assessments']))==[25,*OPEN],'Group findings')
    tmp=WORK/'evidence-next.sqlite'
    if tmp.exists():tmp.unlink()
    with ro(DB)as main,closing(sqlite3.connect(tmp))as ev,ev:
        ev.executescript("""
        PRAGMA foreign_keys=on;
        create table inputs(file text primary key,sha256 text);
        create table scope(opinion_id text primary key,identification_id text unique,parent text,
          assessment_row integer unique,decision_cell text unique,original_name text,records integer,
          topic text,level text,old_value text,new_value text,action text,decision text,note text);
        create table members(specimen_id text primary key,opinion_id text references scope,catalogue text);
        create table exceptions(specimen_id text primary key,parent text,catalogue text,reason text);
        create table findings(opinion_id text primary key references scope,result text,evidence text,next_check text);
        create table sources(source_id text primary key,ref text,role text,url text,locator text,citation text,doi text);
        create table citations(opinion_id text references findings,source_id text references sources,
            seq integer,primary key(opinion_id,source_id),unique(opinion_id,seq));
        create table checks(specimen_id text primary key references members,result text,evidence text,next_check text);
        create table check_refs(specimen_id text references checks,source_id text references sources,
            seq integer,primary key(specimen_id,source_id),unique(specimen_id,seq));
        create view priorities as select scope.*,result,evidence,next_check from scope join findings using(opinion_id);
        """)
        ev.executemany('insert into inputs values(?,?)',inputs().items())
        for k,ref in source['sources'].items():
            if ref[0].startswith('CMVP-'):
                ref[4]=main.execute('select citation from publications where reference_id=?',(ref[0],)).fetchone()[0]
            ev.execute('insert into sources values(?,?,?,?,?,?,?)',(k,*ref))
        ev.execute('insert into exceptions values(?,?,?,?)',(EXCEPT,PARENT,'51890',source['exception']))
        for x in plan['items']:
            pid=x['pid']
            ev.execute('insert into scope values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                tuple(x.get(k)for k in 'pid gid parent row cell name count topic level before after action decision note'.split()))
            members=list(main.execute('select specimen_id,opinion_id,catalogNumber from current_name_review where opinion_id=? order by specimen_id',(pid,)))
            require(len(members)==x['count'],pid)
            ev.executemany('insert into members values(?,?,?)',members)
            if x['row']in [25,*OPEN]:
                q=source['assessments'][str(x['row'])]
                ev.execute('insert into findings values(?,?,?,?)',(pid,q['result'],q['text'],q['action']))
                ev.executemany('insert into citations values(?,?,?)',[(pid,k,j) for j,k in enumerate(q['refs'],1)])
        for cat,q in source['records'].items():
            (sid,op),=list(ev.execute('select specimen_id,opinion_id from members where catalogue=?',(cat,)))
            require(op=='CMVP-B001-O1006' and sid==q['sid'],cat)
            ev.execute('insert into checks values(?,?,?,?)',(sid,q['result'],q['text'],q['action']))
            ev.executemany('insert into check_refs values(?,?,?)',[(sid,k,j)for j,k in enumerate(q['refs'],1)])
        require(ev.execute("select count(*),sum(records) from priorities where decision='Pending'").fetchone()==(11,333)
            and ev.execute('select count(*) from members').fetchone()==(2313,)
            and ev.execute('select count(*) from checks').fetchone()==(8,)
            and ev.execute('select count(*) from sources where source_id not in (select source_id from citations union select source_id from check_refs)').fetchone()==(0,)
            and ev.execute("pragma integrity_check").fetchone()==('ok',)and not list(ev.execute('pragma foreign_key_check')),'Supplement')
    if not OUT.exists() or digest(OUT)!=digest(tmp):
        shutil.copyfile(tmp,OUT)
    print('Release evidence',digest(OUT))


def attach(data):
    with ro(OUT)as con,ro(prior.OUT)as previous,ro(prior.prior.OUT)as original:
        require(dict(con.execute('select * from inputs'))==inputs(),'Stale release')
        require({k for k,v in data['opinions'].items()if v['decision']=='Approved'}==
            {r[0]for r in con.execute("select opinion_id from scope where decision='Approved'")},'Decision mismatch')
        first=dict(prior.questions(original))
        last=dict(prior.questions(previous))
        now=dict(prior.questions(con))
        require(len(first)==22 and now.keys()==last.keys() and len(now)==12,'Retain studies')
        data['priorityReview']={**first,**now}
        data['previousQuestions']={gid:first[gid]for gid in now}
        data['intermediateQuestions']=last
        data['separateCheck']=dict(con.execute('select specimen_id,reason from exceptions'))
        data['priorityFocus']=[EXCEPT,'CMVP-1271931222']
        scope={s:op for s,op in con.execute('select specimen_id,opinion_id from members where opinion_id=?',(OP,))}
        require(set(scope)=={r['sid']for r in read(REGISTER)['members']} and EXCEPT not in scope,'Scoped approval')
        data['restrictedApproval']=scope
        data['recordChecks']={}
        for sid,result,txt,action in con.execute('select * from checks order by specimen_id'):
            refs=list(con.execute('''select ref,role,url,locator,citation,doi from check_refs join sources using(source_id)
               where specimen_id=? order by seq''',(sid,)))
            data['recordChecks'][sid]=dict(result=result,text=txt,action=action,refs=refs)
        expected=dict(con.execute('select specimen_id,opinion_id from members'))
        actual={r[0]:scope.get(r[0],g['opinion'])for r in data['rows']for g in [data['groups'][r[1]]]
            if r[0]!=EXCEPT and (g['id']in first or data['opinions'][g['opinion']]['decision']=='Approved')}
        require(expected==actual and len(actual)==2313,'Review join')


if __name__=='__main__':
    compile_evidence()
