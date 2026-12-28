"""Apply the owner's exact B026 First set once. Keep priority evidence separate."""
from __future__ import annotations
from collections import Counter
from contextlib import closing
from pathlib import Path
import json, sqlite3, shutil, sys, zipfile
from xml.etree import ElementTree as ET

import base64, gzip, hashlib

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'CM_Mammal_Research.sqlite'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

BASE = ROOT/'research/B027'
WORK = ROOT/'.work/B027'
OUT = BASE/'CMVP-B027-evidence.sqlite'
REGISTER = BASE/'mandate.json'
BEFORE = '4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885'
SOURCE = '599aa2e4f573da618df757dab66e5d8f68820404bebee32da5a972c72fbc6227'
FIRST = [66,68,168,170,180,201,215,239,250,268,282,289,301,302,313,385,400,401,402,
         433,435,467,470,471,484,489,521,562,563,567,568,569,577,585,599,601,602,607]
QUESTIONS = [25,64,65,69,90,114,128,244,245,273,280,281,284,319,391,460,465,491,500,537,564,580]
DATE = '2026-12-27' # Owner's local date
USER = 'Project owner'
SUMMARY = '27 Dec 2026     See Review guide for 38 approved changes and eight taxonomic questions. Catalogue entries remain as recorded.'


def read(path):
    return json.loads(path.read_text('utf8'))


def ro(path):
    return closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True))


def selection():
    source, = (ROOT/'outputs').glob('*/CM_Mammal_Proposal_Assessment.xlsx')
    require(digest(source)==SOURCE,'Wrong assessment')
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with zipfile.ZipFile(source) as book:
        rows = ET.fromstring(book.read('xl/worksheets/sheet2.xml')).find(ns+'sheetData')
        data = [{cell.get('r').rstrip('0123456789'):cell.findtext(ns+'v','') for cell in row} for row in rows]
    header = data.pop(0)
    require([header[k]for k in 'AEST']==['Source row','Start here','Identification ID','Proposal ID'],'Assessment schema')
    require(len(data)==610 and len({r['T'] for r in data})==610 and all(r['R']=='Pending' for r in data),'Assessment')
    require([int(r['A']) for r in data if r.get('E')=='First set']==FIRST,'Authorization')
    result = []
    for r in data:
        n = int(r['A'])
        if n not in FIRST+QUESTIONS:
            continue
        ok = n in FIRST
        require(r['L']=='Group' and r['Q'].startswith('Decisions!D') and
                r['B']==('Recommend approval' if ok else 'Check first'),str(n))
        if ok:
            require(r['F'] in ('Family','Genus') and all(r[k]=='0' for k in 'MNO'),str(n))
        note = (f"{DATE} · {r['F']} only. {r['G'].split(' · ')[1]} → {r['H'].split(' · ')[1]}. "
                "Original identification and qualifiers retained.") if ok else ''
        result.append(dict(row=n,gid=r['S'],pid=r['T'],name=r['C'],count=int(r['D']),topic=r['K'],
            cell=r['Q'],level=r['F'],before=r['G'],after=r['H'],decision='Approved' if ok else 'Pending',note=note))
    require([x['row'] for x in result if x['decision']=='Pending']==QUESTIONS,'Question list')
    return dict(assessment=SOURCE,reviewer=USER,date=DATE,items=result)


def check(c, plan, applied):
    require(c.execute('pragma integrity_check').fetchone()==('ok',) and not list(c.execute('pragma foreign_key_check')),'Integrity')
    ok = [r for r in plan if r['decision']=='Approved']
    questions = [r for r in plan if r['decision']=='Pending']
    require(Counter(r['level'] for r in ok)=={'Family':37,'Genus':1} and sum(r['count'] for r in ok)==1731
            and sum(r['count'] for r in questions)==583 and len({r['topic']for r in questions})==8,'Totals')
    mandate = sorted((r['pid'],'Approved',USER,DATE,r['note'])for r in ok)
    require(list(c.execute('select * from curator_decisions order by opinion_id'))==(mandate if applied else []),'Decision mismatch')
    for r in plan:
        fields = c.execute('''select identification_id,opinion_scope,curator_decision,proposed_genus,proposed_family,
                     research_status from proposal_review where opinion_id=?''',(r['pid'],)).fetchone()
        require(fields[:3]==(r['gid'],'Group',r['decision'] if applied else 'Pending') and fields[5]=='Proposed change',r['pid'])
        if r['decision']=='Approved':
            require(fields[3 if r['level']=='Genus' else 4]==r['after'].split(' · ')[1],r['pid'])
        require(c.execute('select count(*) from specimens where identification_id=?',(r['gid'],)).fetchone()==(r['count'],),r['name'])
    require(c.execute("select count(*),sum(specimen_count) from group_review where curator_decision='Approved'").fetchone()==
            ((38,1731) if applied else (0,None)),'Approval scope')
    return mandate


def apply():
    WORK.mkdir(exist_ok=True,parents=True)
    BASE.mkdir(exist_ok=True,parents=True)
    manifest = selection()
    if REGISTER.is_file():
        require(read(REGISTER)==manifest,'Mandate changed')
    else:
        REGISTER.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf8')
    if digest(DB)==BEFORE:
        for src,checksum in [(DB,BEFORE),(ROOT/'review/index.html','8d30a3bc9a59d3a2b86c7a1dab812352097eebb0254e1fefaa9a3ad33484c132')]:
            old=WORK/('before-'+src.name)
            if not old.exists():
                shutil.copyfile(src,old)
            require(digest(old)==checksum,'Checkpoint mismatch')
        with closing(sqlite3.connect(DB)) as c, c:
            c.execute('pragma foreign_keys=on')
            c.execute('begin immediate')
            require(digest(DB)==BEFORE,'Unexpected baseline')
            values=check(c,manifest['items'],False)
            c.executemany('insert into curator_decisions(opinion_id,decision,reviewer,decided_on,notes) values(?,?,?,?,?)',values)
            require(c.total_changes==38,'Unexpected writes')
            check(c,manifest['items'],True)
    with ro(DB) as c:
        check(c,manifest['items'],True)
    print('Verified exact 38 decisions and 22 independent questions',digest(DB))

AFTER = '5d20baabe9b8147b2ea356302f696d1df38bb9e10b49ea305c8afad2aef6b757'


def historical_db(path):
    """Supply the actual byte-identical B008 snapshot to historical readers only."""
    if digest(path)!=AFTER:
        return path
    original=WORK/'history'/path.name
    if not original.exists():
        original.parent.mkdir(exist_ok=True,parents=True)
        old=bytearray(path.read_bytes())
        for pos,chunk in read(BASE/'baseline-pages.json').items():
            page=gzip.decompress(base64.b64decode(chunk))
            require(len(page)==4096,'Original page size')
            old[int(pos):int(pos)+4096]=page
        require(hashlib.sha256(old).hexdigest()==BEFORE,'Historical snapshot mismatch')
        original.write_bytes(old)
    require(digest(original)==BEFORE,'Preserve historical inputs')
    return original


def inputs():
    require(digest(DB)==AFTER,'Unexpected changes to the approved database')
    return {DB.name:AFTER,'pre-approval':BEFORE,'assessment':SOURCE,
            'mandate.json':digest(REGISTER),'review.json':digest(BASE/'review.json')}


def compile_evidence():
    apply()
    plan=read(REGISTER)['items']
    source=read(BASE/'review.json')
    questions=source['assessments']
    require(sorted(map(int,questions))==QUESTIONS,'Incomplete review')
    dst=WORK/OUT.name
    if dst.exists():
        dst.unlink()
    with ro(DB) as main, closing(sqlite3.connect(dst)) as b,b:
        b.executescript("""
        pragma foreign_keys=on;
        create table inputs(file text primary key,sha256 text not null);
        create table scope(opinion_id text primary key,identification_id text unique,assessment_row integer unique,
           decision_cell text unique,original_name text,records integer,topic text,level text,old_value text,new_value text,
           decision text check(decision in ('Approved','Pending')),note text);
        create table members(specimen_id text primary key,opinion_id text references scope);
        create index by_opinion on members(opinion_id);
        create table findings(opinion_id text primary key references scope,result text,evidence text,next_check text);
        create table sources(source_id text primary key,ref text,role text,url text,locator text,citation text,doi text);
        create table citations(opinion_id text references findings,source_id text references sources,
            seq integer, primary key(opinion_id,source_id), unique(opinion_id,seq));
        create view priorities as select scope.*,result,evidence,next_check from scope join findings using(opinion_id);
        """)
        b.executemany('insert into inputs values(?,?)',inputs().items())
        for key,ref in source['sources'].items():
            if ref[0].startswith('CMVP-'):
                title,doi=main.execute('select citation,doi from publications where reference_id=?',(ref[0],)).fetchone()
                ref[4]=title
                if doi:
                    require(doi==ref[5],key)
            b.execute('insert into sources values(?,?,?,?,?,?,?)',(key,*ref))
        for x in plan:
            pid=x['pid']
            b.execute('insert into scope values(?,?,?,?,?,?,?,?,?,?,?,?)',
                tuple(x[k]for k in ['pid','gid','row','cell','name','count','topic','level','before','after','decision','note']))
            b.executemany('insert into members values(?,?)',main.execute(
                'select specimen_id,? from specimens where identification_id=? order by specimen_id',(pid,x['gid'])))
            if x['decision']=='Pending':
                q=questions[str(x['row'])]
                b.execute('insert into findings values(?,?,?,?)',(pid,q['result'],q['text'],q['action']))
                b.executemany('insert into citations values(?,?,?)',((pid,key,n)for n,key in enumerate(q['refs'],1)))
        require(not list(b.execute('pragma foreign_key_check')) and
              b.execute('select count(*),sum(records),count(distinct topic) from priorities').fetchone()==(22,583,8)
              and b.execute('select count(*) from members').fetchone()==(2314,)
              and b.execute('select count(*) from sources where source_id not in (select source_id from citations)').fetchone()==(0,),
              'Evidence integrity')
    if not OUT.exists() or digest(OUT)!=digest(dst):
        shutil.copyfile(dst,OUT)
    print('Release evidence',digest(OUT))


def attach(data):
    opinion=data['opinions']
    with ro(OUT) as con:
        require(dict(con.execute('select * from inputs'))==inputs(),'Stale review')
        require({k for k,v in opinion.items() if v['decision']=='Approved'}==
              {r[0]for r in con.execute("select opinion_id from scope where decision='Approved'")},'Unexpected decision')
        notes={}
        for pid,gid,topic,result,evidence,action in con.execute(
              'select opinion_id,identification_id,topic,result,evidence,next_check from priorities order by assessment_row'):
            refs=list(con.execute('''select ref,role,url,locator,citation,doi from citations join sources using(source_id)
                              where opinion_id=? order by seq''',(pid,)))
            require(refs and opinion[pid]['gid']==gid and opinion[pid]['decision']=='Pending','Priority relationship')
            notes[gid]=dict(title=topic,result=result,text=evidence,action=action,refs=refs)
        expected={sid:pid for sid,pid in con.execute('select * from members')}
        actual={r[0]:g['opinion'] for r in data['rows'] for g in [data['groups'][r[1]]]
                if g['id'] in notes or opinion[g['opinion']]['decision']=='Approved'}
        require(len(notes)==22 and actual==expected and len(actual)==2314,'Specimen integrity')
        data['priorityReview']=notes
        sid='CMVP-4455688390'
        require(any(r[0]==sid and r[2]=='51890' and notes[data['groups'][r[1]]['id']]['result']=='Separate CM 51890'
                    for r in data['rows']),'Specimen exception')
        data['separateCheck']={sid:'Keep this Pilgrim Creek tooth outside the suggested species transfer until its identity is checked.'}


if __name__=='__main__':
    compile_evidence()
