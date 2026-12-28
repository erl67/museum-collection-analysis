"""Record only the ten additional decisions authorized against the B027 comparison set."""
from pathlib import Path
from collections import Counter,defaultdict
from contextlib import closing
import json,sqlite3,gzip,sys
import research_b027 as prior
from research_b027 import ROOT,DB,digest,require,ro,read

BASE=ROOT/'research/B028'
WORK=ROOT/'.work/B028'
OUT=BASE/'CMVP-B028-evidence.sqlite'
REGISTER=BASE/'decisions.json'
REVIEW=BASE/'review.json'
HISTORY=BASE/'editions.json.gz'
LAST=ROOT/'validation_B027.json'
FIRST=[69,244,245,273,319,391,460,537,564,580]
OPEN=[25,64,65,90,114,128,280,281,284,465,491,500]
EXTRA=['2504','2506','2507','51891','91657','91687','91730','51746','91674','91677','91676']
DATE='2026-12-27'
USER='Project owner'
SUMMARY='27 Dec 2026     See Review guide for 48 approved changes and 12 proposals examined further. Catalogue entries remain as recorded.'
BEFORE=prior.AFTER

def capture():
    """The publisher links the six editions with occurrence IDs. Check suffixes independently."""
    from publisher_history_b018 import ZIP,ZIP_HASH,DATES,EXCERPT
    import zipfile,csv,io
    require(digest(ZIP)==ZIP_HASH,'Recent publisher edition')
    plan=read(prior.REGISTER)['items']
    gid={x['gid']for x in plan if x['row']in OPEN+FIRST}
    with ro(DB)as db:
        targets={oid:(s,n,g)for s,g,n,oid in db.execute(
            """select s.specimen_id,s.identification_id,r.catalogNumber,r.occurrenceID from specimens s
            join screening using(specimen_id) join source_records r using(source_row)""")if g in gid or n in EXTRA}
    require(len(targets)==583+len(EXTRA),'Historical scope')
    with zipfile.ZipFile(ZIP) as z,z.open('resourcerelationship.txt')as f:
        pairs=[(a['resourceID'],a['relatedResourceID'])for a in csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')
            if a['relationshipOfResource']=='sameAs' and a['relatedResourceID']in targets]
    aliases=dict(pairs)
    require(len(aliases)==len(pairs) and not (targets.keys()&aliases.keys()),'Ambiguous equivalence')
    fields='occurrenceID catalogNumber scientificName higherClassification identificationQualifier typeStatus preparations verbatimLocality fieldNumber formation earliestEpochOrLowestSeries latestEpochOrHighestSeries recordedBy verbatimEventDate'.split()
    baseline=json.loads(gzip.decompress(EXCERPT.read_bytes()))['versions']
    history={}
    for i,version in enumerate(DATES):
        path=ZIP.parent.parent/'B018'/f'ipt4{i}.zip' if i!=5 else ZIP
        require(digest(path)==baseline[version]['sha256'],version)
        evidence={}
        with zipfile.ZipFile(path)as z,z.open('occurrence.txt')as f:
            keys=f.readline().decode('utf8').strip().split('\t')
            for total,line in enumerate(f,1):
                key=line.split(b'\t',1)[0].decode('utf8')
                item=targets.get(aliases.get(key,key))
                if not item:continue
                sid,cat,gid=item
                v=dict(zip(keys,line.decode('utf8').rstrip('\r\n').split('\t')))
                require(v['occurrenceID']==key and sid not in evidence and
                    v['catalogNumber'].lstrip('0').replace(' ','')==cat.replace(' ',''),sid+' '+v['catalogNumber'])
                evidence[sid]=[v[k]for k in fields]
            require(total==baseline[version]['records'],version)
        history[version]=dict(date=DATES[version],sha256=digest(path),data=evidence)
    require(len(history['4.5']['data'])==len(targets),'Full coverage')
    block=dict(columns=fields,versions=history)
    packed=gzip.compress(json.dumps(block,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)
    if HISTORY.exists():require(gzip.decompress(HISTORY.read_bytes())==gzip.decompress(packed),'Preserve editions')
    else:HISTORY.write_bytes(packed)
    print('Publisher coverage',[(k,len(v['data'])) for k,v in history.items()])

def selection():
    import zipfile
    import xml.etree.ElementTree as ET
    meta=read(LAST)
    src,=(ROOT/'outputs').glob('*/'+meta['workbook'])
    require(digest(src)==meta['workbook_sha256']=='8b77be10b26158ee8a0428073fda26876963aa7ae368f49daaf470deb0dbc7ac'
        and digest(prior.REGISTER)==meta['inputs']['mandate.json'] and digest(prior.OUT)==meta['B027_sha256'],'Check B027')
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    plan=read(prior.REGISTER)['items']
    with zipfile.ZipFile(src) as z:
        names=[n.get('name')for n in ET.fromstring(z.read('xl/workbook.xml')).find(ns+'sheets')]
        def extract(title,columns):
            result={}
            with z.open('xl/worksheets/sheet'+str(names.index(title)+1)+'.xml') as f:
                for _,r in ET.iterparse(f):
                    if r.tag!=ns+'row':continue
                    result[int(r.get('r'))]={k:c.findtext(ns+'v','') for c in r if (k:=c.get('r').rstrip('0123456789')) in columns}
                    r.clear()
            return result
        proposals=extract('Proposed changes','ACDEFGHIMNOPQ')
        controls=extract('Decisions','DEUV')
    require([n for n,r in proposals.items() if r.get('Q')in ('Supports the change','Retain the qualifier')]==FIRST,'Ten approved rows')
    require([n for n,r in proposals.items() if n>1 and r.get('P') and n not in FIRST]==OPEN,'Twelve other rows')
    require({r['U']for r in controls.values()if r.get('D')=='Approved'}==
            {x['pid']for x in plan if x['decision']=='Approved'},'Previous approvals')
    for x in plan:
        n=x['row']
        r=proposals[n]
        require([r[k]for k in 'ACDEFGHINO']==[x['name'],'Group',str(x['count']),x['level'],x['before'],x['after'],x['decision'],'Decisions',x['gid'],x['pid']],x['pid'])
        control=controls[int(x['cell'].split('!D')[1])]
        require([control[k]for k in 'DUV']==[x['decision'],x['pid'],x['gid']] and control.get('E','')==x['note'],x['cell'])
        if n in FIRST:
            require(x['decision']=='Pending' and x['level'] in ('Family','Genus','Species'),x['pid'])
            x['decision']='Approved'
            x['note']=f"{DATE} · {x['level']} only. {x['before'].split(' · ')[1]} → {x['after'].split(' · ')[1]}. "+(
                 'Retain the tentative comparison (cf.).' if n==580 else
                 'Retain the historical type association.' if n==273 else
                 'Retain the open species designation.' if n==537 else 'Preserve original identification and qualifiers.')
        x['action']='Approve' if n in FIRST else 'Investigate' if n in OPEN else 'Retain'
    require(sum(x['count']for x in plan if x['row'] in FIRST)==187 and
            sum(x['count']for x in plan if x['row'] in OPEN)==396,'Scope')
    return dict(date=DATE,reviewer=USER,source=meta['workbook_sha256'],items=plan)


def ledger(x):
    return (x['pid'],'Approved',USER,DATE,x['note'])


def check(con,items):
    require(con.execute('pragma integrity_check').fetchone()==('ok',) and not list(con.execute('pragma foreign_key_check')),'Integrity')
    require(list(con.execute('select * from curator_decisions order by opinion_id'))==
        sorted(ledger(x) for x in items if x['decision']=='Approved'),'Decision mismatch')
    for x in items:
        row=con.execute("""select identification_id,opinion_scope,curator_decision,proposed_genus,proposed_family,
            proposed_scientific_name,research_status from proposal_review where opinion_id=?""",(x['pid'],)).fetchone()
        require(row[:3]==(x['gid'],'Group',x['decision']) and row[6]=='Proposed change',x['pid'])
        if x['decision']=='Approved':
            value=row[{'Genus':3,'Family':4,'Species':5}[x['level']]]
            require(value.split()[-1]==x['after'].split(' · ')[1] and
                    (x['level']!='Species' or value=='Paradjidaumo trilophus'),x['pid'])
        require(con.execute('select count(*) from specimens where identification_id=?',(x['gid'],)).fetchone()[0]==x['count'],x['gid'])
    require(con.execute("select count(*),sum(specimen_count) from group_review where curator_decision='Approved'").fetchone()==(48,1918),'Total')
    require(con.execute("select count(*) from proposal_review where curator_decision='Pending'").fetchone()==(5051,),'Pending')


def apply():
    import shutil
    WORK.mkdir(exist_ok=True,parents=True)
    data=selection()
    if REGISTER.exists():require(data==read(REGISTER),'Source decision changed')
    else:REGISTER.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    plan=data['items']
    current=digest(DB)
    if current==BEFORE:
        for p,sha in [(DB,BEFORE),(ROOT/'review/index.html',read(LAST)['reader_sha256'])]:
            old=WORK/('before-'+p.name)
            if not old.exists():shutil.copyfile(p,old)
            require(digest(old)==sha,'Retain the pre-approval checkpoint')
        with closing(sqlite3.connect(DB))as db,db:
            db.execute('pragma foreign_keys=on')
            db.execute('begin immediate')
            require(digest(DB)==BEFORE,'Baseline moved')
            prior.check(db,read(prior.REGISTER)['items'],True)
            db.executemany('insert into curator_decisions(opinion_id,decision,reviewer,decided_on,notes) values(?,?,?,?,?)',
                          [ledger(x)for x in plan if x['action']=='Approve'])
            require(db.total_changes==10,'Unexpected write')
            check(db,plan)
    with ro(DB)as db:check(db,plan)
    print('Verified 48 approvals, 1,918 records',digest(DB))

AFTER='f815d9b39e11f6c41c5b32abec6f33fa082ae1c0efcc08718ca7e4fe6b200921'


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
    require(digest(DB)==AFTER and digest(prior.OUT)==read(LAST)['B027_sha256'],'Check decision lineage')
    return {DB.name:AFTER,'pre-approval':BEFORE,prior.OUT.name:digest(prior.OUT),
            **{p.name:digest(p) for p in (REGISTER,REVIEW,HISTORY,BASE/'baseline-pages.json',LAST)}}


def compile_evidence():
    import shutil
    apply()
    plan=read(REGISTER)['items']
    source=read(BASE/'review.json')
    questions=source['assessments']
    require(sorted(map(int,questions))==OPEN,'Incomplete review')
    dst=WORK/OUT.name
    if dst.exists():
        dst.unlink()
    with ro(DB) as main, closing(sqlite3.connect(dst)) as b,b:
        b.executescript("""
        pragma foreign_keys=on;
        create table inputs(file text primary key,sha256 text not null);
        create table scope(opinion_id text primary key,identification_id text unique,assessment_row integer unique,
           decision_cell text unique,original_name text,records integer,topic text,level text,old_value text,new_value text,
           action text,decision text check(decision in ('Approved','Pending')),note text);
        create table members(specimen_id text primary key,opinion_id text references scope);
        create index by_opinion on members(opinion_id);
        create table findings(opinion_id text primary key references scope,result text,evidence text,next_check text);
        create table sources(source_id text primary key,ref text,role text,url text,locator text,citation text,doi text);
        create table citations(opinion_id text references findings,source_id text references sources,
            seq integer, primary key(opinion_id,source_id), unique(opinion_id,seq));
        create table editions(edition text primary key,date text,sha256 text);
        create table comparisons(edition text references editions,specimen_id text,catalogue_number text,
            opinion_id text references scope,occurrence_id text,record_json text,
            primary key(edition,specimen_id),unique(edition,occurrence_id));
        create view priorities as select scope.*,result,evidence,next_check from scope join findings using(opinion_id);
        """)
        b.executemany('insert into inputs values(?,?)',inputs().items())
        history=json.loads(gzip.decompress(HISTORY.read_bytes()))
        for key,ref in source['sources'].items():
            if ref[0].startswith('CMVP-'):
                title,doi=main.execute('select citation,doi from publications where reference_id=?',(ref[0],)).fetchone()
                ref[4]=title
                if doi:
                    require(doi==ref[5],key)
            b.execute('insert into sources values(?,?,?,?,?,?,?)',(key,*ref))
        for x in plan:
            pid=x['pid']
            b.execute('insert into scope values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                tuple(x[k]for k in ['pid','gid','row','cell','name','count','topic','level','before','after','action','decision','note']))
            b.executemany('insert into members values(?,?)',main.execute(
                'select specimen_id,? from specimens where identification_id=? order by specimen_id',(pid,x['gid'])))
            if x['decision']=='Pending':
                q=questions[str(x['row'])]
                b.execute('insert into findings values(?,?,?,?)',(pid,q['result'],q['text'],q['action']))
                b.executemany('insert into citations values(?,?,?)',((pid,key,n)for n,key in enumerate(q['refs'],1)))
        for ed,v in history['versions'].items():
            b.execute("insert into editions values(?,?,?)",(ed,v['date'],v['sha256']))
            b.executemany("""insert into comparisons values(?,?,?,(select opinion_id from members where specimen_id=?),?,?)""",
                ((ed,sid,a[1],sid,a[0],json.dumps(dict(zip(history['columns'],a)),ensure_ascii=False))
                 for sid,a in sorted(v['data'].items())))
        require(b.execute("select count(*) from comparisons where edition='4.5' and opinion_id is not null").fetchone()==(583,)
             and b.execute("select count(*),sum(records) from scope where action='Approve'").fetchone()==(10,187)
             and b.execute("pragma integrity_check").fetchone()==('ok',),'History integrity')
        require(not list(b.execute('pragma foreign_key_check')) and
              b.execute('select count(*),sum(records),count(distinct topic) from priorities').fetchone()==(12,396,6)
              and b.execute('select count(*) from members').fetchone()==(2314,)
              and b.execute('select count(*) from sources where source_id not in (select source_id from citations)').fetchone()==(0,),
              'Evidence integrity')
    if not OUT.exists() or digest(OUT)!=digest(dst):
        shutil.copyfile(dst,OUT)
    print('Release evidence',digest(OUT))


def questions(con):
    for pid,gid,topic,result,evidence,action in con.execute(
            'select opinion_id,identification_id,topic,result,evidence,next_check from priorities order by assessment_row'):
        refs=list(con.execute('''select ref,role,url,locator,citation,doi from citations join sources using(source_id)
                                 where opinion_id=? order by seq''',(pid,)))
        require(refs,'Missing evidence')
        yield gid,dict(title=topic,result=result,text=evidence,action=action,refs=refs)


def attach(data):
    opinion=data['opinions']
    with ro(OUT)as con,ro(prior.OUT)as older:
        require(dict(con.execute('select * from inputs'))==inputs(),'Stale review')
        require({k for k,v in opinion.items() if v['decision']=='Approved'}==
            {r[0]for r in con.execute("select opinion_id from scope where decision='Approved'")},'Decision scope')
        previous=dict(questions(older))
        revised=dict(questions(con))
        expected=dict(con.execute('select * from members'))
        actual={r[0]:g['opinion'] for r in data['rows'] for g in [data['groups'][r[1]]]
                if g['id'] in previous or opinion[g['opinion']]['decision']=='Approved'}
        require(len(previous)==22 and len(revised)==12 and actual==expected and len(actual)==2314,'Membership')
        require({opinion[p]['gid']for p in set(actual.values()) if opinion[p]['decision']=='Pending'}==set(revised),
               'Review scope')
        data['priorityReview']={**previous,**revised}
        data['previousQuestions']={gid:previous[gid]for gid in revised}
        data['separateCheck']={'CMVP-4455688390':'The group proposal excludes this tooth from the recommendation. The catalogue still says Paradjidaumo minor.'}
        data['priorityFocus']=['CMVP-4455688390','CMVP-1271931222']
        require({(r[0],r[2])for r in data['rows']if r[0]in data['priorityFocus']}==
               {('CMVP-4455688390','51890'),('CMVP-1271931222','2505')},'Priority records')


if __name__=='__main__':
    compile_evidence()
