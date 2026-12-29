"""One approved dire wolf genus proposal. All other work is evidence only."""
import base64, gzip, hashlib, json, re, shutil, sqlite3, zipfile
from contextlib import closing
from collections import Counter
import research_b029 as prior
from research_b029 import ROOT, DB, read, ro, digest, require, USER, OP, GID, EXCEPT, PARENT, ARCHIVE, SCOPE, EVIDENCE

BASE=ROOT/'research/B030'
WORK=ROOT/'.work/B030'
REGISTER=BASE/'decisions.json'
REVIEW=BASE/'review.json'
AUDIT=BASE/'catalogue-checks.json'
OUT=BASE/'CMVP-B030-evidence.sqlite'
LAST=ROOT/'validation_B029.json'
BEFORE=prior.AFTER
DATE='2026-12-28'
SUMMARY='28 Dec 2026     See Review guide for 50 approvals including 37 dire wolves. CM 2505 remains open.'
WOLF='CMVP-B001-O1006'
DIRE='CMI-fc994f05a2985c67c5a6'
CAVE='CMVP-1271941416'
ARM='CMVP-1271931222'
NOTE='Genus only. Use Aenocyon for the 37 Canis dirus records. No species, cast, material or date changes. Exclude CM 2505.'
OPEN=[64,65,90,114,280,281,284,465,491,500]
HISTORY=prior.prior.HISTORY
SOURCE='561ce5707f5da097623ceb77150216d634582bf34ccffecb43546b671dd22bb2'

def catalogue(con):
    rows=list(con.execute("""select a.specimen_id,a.catalogNumber,s.occurrenceID,s.verbatimLocality,s.verbatimScientificName,
               s.identificationQualifier,s.genus,s.specificEpithet,s.family,s."order",a.identification_id,a.group_opinion
        from current_name_review a join screening b on a.specimen_id=b.specimen_id
        join source_records s using(source_row)
        where a.opinion_id=? order by cast(a.catalogNumber as integer),a.specimen_id""",(WOLF,)))
    require(len(rows)==37 and Counter(r[3].split(' | ')[0] for r in rows)=={'USA':17,'PERU':20},'Series size and locality')
    require(all(r[4:]==('Canis dirus','','Canis','dirus','Canidae','Carnivora',DIRE,WOLF) for r in rows),'Source and rank')
    require({r[0] for r in rows}=={x[0]for x in con.execute('select specimen_id from specimens where identification_id=?',(DIRE,))},'Whole series')
    require([(r[0],r[1])for r in rows if r[0]==CAVE or r[1] in ('12625','2505')]==[(CAVE,'12625')],'Welch Cave inclusion')
    require(con.execute('select opinion_id,decision from current_name_review where specimen_id=?',(ARM,)).fetchone()==('CMVP-B001-O1011','Pending'),'CM 2505 is separate')
    require(con.execute("""select identification_id,opinion_scope,proposed_scientific_name,proposed_genus,
        proposed_family,proposed_order from proposal_review where opinion_id=?""",(WOLF,)).fetchone()==
        (DIRE,'Group','Aenocyon dirus','Aenocyon','Canidae','Carnivora'),'Only genus changes')
    return [dict(sid=s,cat=n,occurrence=k,place=p) for s,n,k,p,*_ in rows]

def selection(con):
    meta=read(LAST)
    src,=(ROOT/'outputs').glob('*/'+meta['workbook'])
    require(digest(src)==meta['workbook_sha256']==SOURCE and digest(prior.OUT)==meta['B029_sha256']
        and digest(prior.REGISTER)==meta['inputs']['decisions.json'] and meta['database_sha256']==BEFORE,'Confirm B029')
    plan=read(prior.REGISTER)
    items=plan['items']
    wolf,=[x for x in items if x['row']==128]
    require([wolf[k]for k in ('name','count','pid','gid','before','after','level','decision','cell')]==
        ['Canis dirus',37,WOLF,DIRE,'Genus · Canis','Genus · Aenocyon','Genus','Pending','Decisions!D2126'],'Requested decision')
    for x in items:
        if x['pid']==WOLF:x.update(decision='Approved',note=NOTE,action='Approve')
        elif x['action']=='Approve':x['action']='Previously approved'
    require(sorted(x['row']for x in items if x['decision']=='Pending')==OPEN and
        sum(x['count']for x in items if x['decision']=='Pending')==296,'Open scope')
    return dict(date=DATE,reviewer=USER,source=SOURCE,items=items,wolves=catalogue(con),
                members=plan['members'],held=plan['held'])

def ledger():
    return (WOLF,'Approved',USER,DATE,NOTE)

def check(con,plan):
    require(con.execute('pragma integrity_check').fetchone()==('ok',) and not list(con.execute('pragma foreign_key_check')),'Integrity')
    old={prior.prior.ledger(x) for x in read(prior.prior.REGISTER)['items'] if x['decision']=='Approved'}
    require(set(con.execute('select * from curator_decisions'))==old|{prior.ledger(),ledger()},'Only the authorized decision')
    require(catalogue(con)==plan['wolves'],'Specimen identity drift')
    approved={x['pid']:x['count'] for x in plan['items']if x['decision']=='Approved'}
    require(dict(con.execute("select opinion_id,count(*) from current_name_review where decision='Approved' group by opinion_id"))==approved
        and len(approved)==50 and sum(approved.values())==2017,'Review totals')
    require(con.execute("select count(*),count(distinct specimen_id) from current_name_review").fetchone()==(66463,66463)
        and con.execute("select decision,opinion_id from current_name_review where specimen_id=?",(EXCEPT,)).fetchone()==('Needs review',None),'Previous scope')
    require(con.execute("select count(*) from proposal_review where curator_decision='Pending'").fetchone()==(5050,),'All other decisions pending')
    require(con.execute("select count(*) from current_name_review where opinion_id=? and decision='Approved' and proposed_scientific_name='Aenocyon dirus'",(WOLF,)).fetchone()==(37,),'Genus')

def apply():
    WORK.mkdir(parents=True,exist_ok=True)
    BASE.mkdir(parents=True,exist_ok=True)
    with ro(DB) as con:plan=selection(con)
    prior.write(REGISTER,plan)
    if digest(DB)==BEFORE:
        for p,h in ((DB,BEFORE),(ROOT/'review/index.html',read(LAST)['reader_sha256'])):
            old=WORK/('before-'+p.name)
            if not old.exists():shutil.copyfile(p,old)
            require(digest(old)==h,'Check prior '+p.name)
        with closing(sqlite3.connect(DB)) as con,con:
            con.execute('pragma foreign_keys=on')
            con.execute('begin immediate')
            require(digest(DB)==BEFORE,'Baseline moved')
            prior.check(con,read(prior.REGISTER))
            con.execute('insert into curator_decisions(opinion_id,decision,reviewer,decided_on,notes) values(?,?,?,?,?)',ledger())
            require(con.total_changes==1,'One decision only')
            check(con,plan)
    with ro(DB) as con:check(con,plan)
    print('Verified 50 approvals, 2,017 specimens',digest(DB))

AFTER='683994fd55db50819530a046633271312c4af7524aa8bd0d463f7d39410f6a66'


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


def historical_checks():
    from publisher_history_b018 import ZIP,DATES
    versions=json.loads(gzip.decompress(HISTORY.read_bytes()))['versions']
    editions={}
    for i,k in enumerate(DATES):
        path=ZIP.parent.parent/'B018'/f'ipt4{i}.zip' if i!=5 else ZIP
        require(digest(path)==versions[k]['sha256'],k)
        matched=[]
        with zipfile.ZipFile(path)as z,z.open('occurrence.txt') as f:
            fields=f.readline().decode('utf8').strip().split('\t')
            col=fields.index('catalogNumber')
            for line in f:
                if b'12625' not in line:continue
                values=line.rstrip(b'\r\n').decode('utf8').split('\t')
                number=values[col]
                if re.fullmatch(r'0*12625(?:\W*[a-zA-Z]+)?',number.strip(),re.I):
                    record=dict(zip(fields,values))
                    matched.append({j:record.get(j,'') for j in ('catalogNumber','occurrenceID','verbatimLocality','verbatimEventDate','preparations')})
        editions[k]=dict(date=DATES[k],sha256=digest(path),matches=matched)
    return editions

def comparison(con):
    versions=historical_checks()
    require(len(versions)==6 and all(len(v['matches'])==1 and int(v['matches'][0]['catalogNumber'])==12625 for v in versions.values()),'Six unsuffixed entries')
    def series(locality,where='',args=()):
        return [dict(zip(('catalogue','occurrence','name','date','credit','preparation','formation'),r))
          for r in con.execute("""select catalogNumber,occurrenceID,verbatimScientificName,verbatimEventDate,
          recordedBy,preparations,formation from source_records where verbatimLocality=? """+where+
          ' order by cast(catalogNumber as integer),catalogNumber',(locality,*args))]
    cave=series('USA | KENTUCKY | WELCH CAVE')
    dated=[x for x in cave if x['date']=='Nov 1964']
    require((len(cave),len(dated))==(216,23) and any(x['catalogue']=='12625'for x in dated),'Welch Cave')
    gift=series('USA | CALIFORNIA | RANCHO LA BREA, LOS ANGELES','and recordedBy=? and verbatimEventDate=?',('ANDREW CARNEGIE: GIFT','1910'))
    stein=series('USA | WYOMING | STEIN RANCH VICINITY','and recordedBy=? and verbatimEventDate=?',('J LEROY KAY','1927'))
    bunm=series('USA | NEW MEXICO | BUNM-77-199A')
    require([x['catalogue']for x in gift]==['2505','2506','2507'] and len(stein)==29,'Series')
    require(len(bunm)==13 and all('cast: YES' in x['preparation']for x in bunm)
            and sum(x['credit']=='NEW MEXICO U' for x in bunm)==9,'New Mexico')
    rows={x['row']:x['pid']for x in read(REGISTER)['items']}
    taxon=lambda i:list(con.execute("""select a.catalogNumber,s.preparations,s.verbatimLocality,s.family,s.taxonRank
        from current_name_review a join screening b on a.specimen_id=b.specimen_id
        join source_records s using(source_row) where a.opinion_id=? order by a.catalogNumber""",(rows[i],)))
    jaws=[n for n,p,*_ in taxon(284) if 'JAW' in p]
    teeth=[n for n,p,l,*_ in taxon(465) if 'SAND QUARRY' in l and re.fullmatch('[RL] M/2;cast: NO',p)]
    fourth=[n for n,p,*_ in taxon(64) if 'P4/' in p and 'DP4/' not in p]
    matches=Counter((f,r)for i in (64,65,280,281,491,500) for n,p,l,f,r in taxon(i))
    require(jaws==['19506','19650','19656','19661'] and len(teeth)==7 and fourth==['42864'],'Dental comparisons')
    require(matches=={('','GENUS'):137,('Hyopsodontidae','FAMILY'):3},'Verbatim versus interpreted family')
    return dict(catalogues=versions,welch_count=len(cave),november=dated,gift=gift,stein=stein,bunm=bunm,
                jaw_mentions=jaws,isolated_m2=teeth,upper_P4=fourth,
                interpreted_family=[list(k)+[v]for k,v in sorted(matches.items())])

def inputs(database=DB):
    require(digest(database)==AFTER and digest(prior.OUT)==read(LAST)['B029_sha256'],'Decision lineage')
    return {DB.name:AFTER,'pre-approval':BEFORE,
        **{p.name:digest(p)for p in (prior.OUT,prior.prior.OUT,REGISTER,REVIEW,AUDIT,HISTORY,BASE/'baseline-pages.json',LAST)}}


def compile_evidence():
    apply()
    plan=read(REGISTER)
    if not AUDIT.exists():
        with ro(DB)as c:prior.write(AUDIT,comparison(c))
    source=read(REVIEW)
    require(sorted(map(int,source['assessments']))==sorted([128,*OPEN]),'Group findings')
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
        ev.execute('insert into exceptions values(?,?,?,?)',(EXCEPT,PARENT,'51890',read(prior.REVIEW)['exception']))
        for x in plan['items']:
            pid=x['pid']
            ev.execute('insert into scope values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                tuple(x.get(k)for k in 'pid gid parent row cell name count topic level before after action decision note'.split()))
            members=list(main.execute('select specimen_id,opinion_id,catalogNumber from current_name_review where opinion_id=? order by specimen_id',(pid,)))
            require(len(members)==x['count'],pid)
            ev.executemany('insert into members values(?,?,?)',members)
            if x['row']in [128,*OPEN]:
                q=source['assessments'][str(x['row'])]
                ev.execute('insert into findings values(?,?,?,?)',(pid,q['result'],q['text'],q['action']))
                ev.executemany('insert into citations values(?,?,?)',[(pid,k,j) for j,k in enumerate(q['refs'],1)])
        for cat,q in source['records'].items():
            (sid,op),=list(ev.execute('select specimen_id,opinion_id from members where catalogue=?',(cat,)))
            require(sid==q['sid'],cat)
            ev.execute('insert into checks values(?,?,?,?)',(sid,q['result'],q['text'],q['action']))
            ev.executemany('insert into check_refs values(?,?,?)',[(sid,k,j)for j,k in enumerate(q['refs'],1)])
        require(ev.execute("select count(*),sum(records) from priorities where decision='Pending'").fetchone()==(10,296)
            and ev.execute('select count(*) from members').fetchone()==(2313,)
            and ev.execute('select count(*) from checks').fetchone()==(5,)
            and ev.execute('select count(*) from sources where source_id not in (select source_id from citations union select source_id from check_refs)').fetchone()==(0,)
            and ev.execute("pragma integrity_check").fetchone()==('ok',)and not list(ev.execute('pragma foreign_key_check')),'Supplement')
    if not OUT.exists() or digest(OUT)!=digest(tmp):
        shutil.copyfile(tmp,OUT)
    print('Release evidence',digest(OUT))


def comparisons(con):
    for sid,result,txt,action in con.execute('select * from checks order by specimen_id'):
        refs=list(con.execute('''select ref,role,url,locator,citation,doi from check_refs join sources using(source_id)
               where specimen_id=? order by seq''',(sid,)))
        yield sid,dict(result=result,text=txt,action=action,refs=refs)


def attach(data, database=DB):
    with ro(OUT)as con,ro(prior.OUT)as previous,ro(prior.prior.OUT)as mid,ro(prior.prior.prior.OUT)as original:
        require(dict(con.execute('select * from inputs'))==inputs(database),'Stale release')
        require({k for k,v in data['opinions'].items()if v['decision']=='Approved'}==
            {r[0]for r in con.execute("select opinion_id from scope where decision='Approved'")},'Decision mismatch')
        first,second,last,now=[dict(prior.prior.questions(c))for c in (original,mid,previous,con)]
        require(len(first)==22 and len(last)==12 and last.keys()==second.keys() and now.keys()<last.keys() and len(now)==11,'Retain studies')
        data['priorityReview']={**first,**last,**now}
        data['previousQuestions']={gid:first[gid]for gid in last}
        data['intermediateQuestions']=second
        data['recentQuestions']={gid:last[gid]for gid in now}
        data['separateCheck']=dict(con.execute('select specimen_id,reason from exceptions'))
        data['priorityFocus']=[EXCEPT,ARM]
        scope={s:op for s,op in con.execute('select specimen_id,opinion_id from members where opinion_id=?',(OP,))}
        require(set(scope)=={r['sid']for r in read(REGISTER)['members']} and EXCEPT not in scope,'Scoped approval')
        data['restrictedApproval']=scope
        old=dict(comparisons(previous))
        updated=dict(comparisons(con))
        data['previousRecords']={sid:old[sid]for sid in updated if sid in old}
        data['recordChecks']={**old,**updated}
        data['wolfIds']=[r['sid']for r in read(REGISTER)['wolves']]
        require(len(data['previousRecords'])==2 and len(set(data['wolfIds'])&data['recordChecks'].keys())==10,'Wolf comparisons')
        expected=dict(con.execute('select specimen_id,opinion_id from members'))
        actual={r[0]:scope.get(r[0],g['opinion'])for r in data['rows']for g in [data['groups'][r[1]]]
            if r[0]!=EXCEPT and (g['id']in first or data['opinions'][g['opinion']]['decision']=='Approved')}
        require(expected==actual and len(actual)==2313,'Review join')


if __name__=='__main__':
    compile_evidence()
