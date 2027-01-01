"""Build the independent B036 specimen and proposal supplement from reviewed evidence."""
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from research_b034 import ROOT, DB, OUT as PREVIOUS, digest, read, require, ro

BASE = ROOT/'research/B036'
WORK = ROOT/'.work/B036'
OUT = BASE/'CMVP-B036-evidence.sqlite'
SUMMARY = '31 Dec 2026     Specimen follow-ups for 299 records and new advice on 11 pending proposals. See Finding details.'
LAST = ROOT/'validation_B035.json'
QUEUE = ROOT/'research/B035/current-queue.csv'
SNAP = WORK/'baseline'
FILES = ['baseline.json','cases.txt','badwater.txt','horses.txt','sources.json','assessment.json',
         'findings.json','original-checks.json','editions.json.gz','edition-check.csv','voles.csv','excluded-numbers.csv','horse-priorities.csv']


def inputs():
    last = read(LAST)
    pinned = read(BASE/'baseline.json')['files']
    prior_book = next((ROOT/'outputs').glob('*/'+last['workbook']))
    for path, h in [(LAST,pinned[LAST.name]), (DB,last['database_sha256']),
                    (PREVIOUS,last['B034_sha256']), (prior_book,last['workbook_sha256']),
                    (SNAP/prior_book.name,last['workbook_sha256']), (SNAP/'index.html',last['reader_sha256']),
                    (SNAP/'prepared.html',next(v for k,v in pinned.items() if k.endswith('mammals/index.html'))),
                    (QUEUE,digest(SNAP/'current-queue.csv'))]:
        require(digest(path)==h,'Reconcile changed B035 input '+path.name)
    return {p.relative_to(ROOT).as_posix():digest(p) for p in
            [DB,PREVIOUS,LAST,prior_book,QUEUE,*(BASE/f for f in FILES)]}


def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def save(name,items):
    with (BASE/name).open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,list(items[0]))
        writer.writeheader()
        writer.writerows(items)


def open_groups(coverage, members, cases):
    """Count each occurrence once, including records without pending proposals."""
    inventory=rows(ROOT/'research/B034/open-groups.csv')
    previous={row['gid']:row for row in inventory}
    assert len(previous)==len(inventory)==2024
    current=Counter(members[sid][0] for sid in coverage)
    here=Counter(members[x['sid']][0] for x in cases)
    for r in inventory:
        r['earlier_checks']=r['dedicated_check']
        r['dedicated_check']=current[r['gid']]
        r['B036_cases']=here[r['gid']]
        assert int(r['earlier_checks'])<=r['dedicated_check']<=int(r['records'])
    return inventory


def handoff(findings):
    """Separate interpretation of a paper from any proposed specimen determination."""
    routes={'Documentary question answered':'15016 16007 18216 23844 23847 42135',
            'Partial answer, verify remaining issue':'23787 23788 23845 29024 41751 41761 42196',
            'Priority label, lot or crown check':'22000 23194 23794 42137 51237',
            'Open, seek additional evidence':'15006 15606 17082 23793 23850 36967 55564 55938'}
    lookup={f['catalogue']:f for f in findings if f['kind']=='Earlier follow-ups'}
    data=[dict(route=route,**lookup[k]) for route,numbers in routes.items() for k in numbers.split()]
    assert len(data)==len({x['specimen_id'] for x in data})==len(lookup)==26
    return data


def compile_evidence(db):
    db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE inputs(path TEXT PRIMARY KEY, sha256 TEXT NOT NULL);
        CREATE TABLE sources(code TEXT PRIMARY KEY, ref TEXT, role TEXT, url TEXT, locator TEXT, citation TEXT, doi TEXT);
        CREATE TABLE cases(sid TEXT PRIMARY KEY, catalogue TEXT, gid TEXT, kind TEXT, role TEXT, printed TEXT,
                           result TEXT, text TEXT, action TEXT);
        CREATE TABLE advice(gid TEXT PRIMARY KEY, opinion TEXT UNIQUE, n INTEGER, scope TEXT, previous TEXT,
                            rating TEXT, confidence TEXT, text TEXT, action TEXT);
        CREATE TABLE citations(sid TEXT REFERENCES cases, gid TEXT REFERENCES advice,
                               seq INTEGER, code TEXT REFERENCES sources, CHECK((sid IS NULL) <> (gid IS NULL)),
                               UNIQUE(sid,seq), UNIQUE(gid,seq));
        CREATE TABLE coverage(sid TEXT, study TEXT, PRIMARY KEY(sid,study));
        CREATE TABLE queue(opinion TEXT PRIMARY KEY, gid TEXT, n INTEGER, control TEXT,
                           decision TEXT, recommendation TEXT, basis TEXT);
        CREATE TABLE exclusions(number TEXT PRIMARY KEY, claimed TEXT, catalogue TEXT, reason TEXT);
        CREATE TABLE horse_screen(sid TEXT PRIMARY KEY, catalogue TEXT, formation TEXT,
                                  locality TEXT, preparation TEXT, route TEXT, upper_pair INTEGER, checked TEXT);
    """)
    db.executemany('INSERT INTO inputs VALUES(?,?)',inputs().items())
    for k,r in read(BASE/'sources.json').items():
        assert len(r)==6 and r[2].startswith('https://') and r[3] and r[4]
        db.execute('INSERT INTO sources VALUES(?,?,?,?,?,?,?)',[k,*r])
    advice=read(BASE/'assessment.json')
    cases=read(BASE/'findings.json')
    queue=rows(QUEUE)
    proposals={r['pid']:r for r in queue}
    assert len(proposals)==len(queue)==702
    with ro(DB) as cat,ro(PREVIOUS) as old:
        members={r[0]:r[1:] for r in cat.execute("""SELECT s.specimen_id,s.identification_id,v.catalogNumber,
            v.verbatimScientificName,v.preparations,v.verbatimLocality FROM specimens s
            JOIN source_values v ON s.specimen_id='CMVP-'||v.gbifID""")}
        assert len(members)==66463
        covered=defaultdict(list)
        for sid,study in old.execute('SELECT sid,study FROM coverage ORDER BY sid,study'):
            covered[sid].append(study)
        expected={r[0] for r in old.execute("SELECT sid FROM trace WHERE action<>''")}
        assert len(expected)==26 and expected=={r['sid'] for r in cases if r['kind']=='Earlier follow-ups'}
        assert len(covered)==7492
    sizes=Counter(x[0] for x in members.values())
    changes=[]
    for x in advice:
        g=x['gid']
        q=proposals[x['opinion']]
        assert (q['gid'],q['name'],int(q['n']),q['decision'],q['proposed'],q['current_rating'])==(
            g,x['name'],sizes[g],'Pending',x['rank'],x['earlier'])
        assert sizes[g]==x['n'] and x['refs'] and x['scope'] in ('Rank only','Earlier proposal')
        db.execute('INSERT INTO advice VALUES(?,?,?,?,?,?,?,?,?)',
                   [x[k] for k in ('gid','opinion','n','scope','previous','rating','confidence','text','action')])
        db.executemany('INSERT INTO citations VALUES(NULL,?,?,?)',[(g,i,k) for i,k in enumerate(x['refs'])])
        changes.append(dict(pid=q['pid'],gid=g,name=q['name'],n=x['n'],proposed=q['proposed'],
                            before=q['current_rating'],now=x['rating'],control=q['control'],decision=q['decision']))
        q.update(current_rating=x['rating'],reason=x['text'],limits=x['action'],basis='B036',
                 references=' '.join(x['refs']))
    counts=Counter((q['decision'],int(q['n'])) for q in queue)
    assert len(advice)==11 and sum(x['n'] for x in advice)==98
    assert sum(n*num for (key,n),num in counts.items() if key=='Preferred')==2153
    assert Counter(q['decision'] for q in queue)=={'Preferred':54,'Pending':648}
    assert sum(int(q['n']) for q in queue if q['decision']=='Pending')==5531
    for q in queue:
        q['B036_confidence']=next((x['confidence'] for x in advice if x['opinion']==q['pid']),'')
        db.execute('INSERT INTO queue VALUES(?,?,?,?,?,?,?)',
                   [q[k] for k in ('pid','gid','n','control','decision','current_rating','basis')])
    assert Counter(q['basis'] for q in queue if q['basis'] in ('B034','B036'))=={'B034':95,'B036':11}
    findings=[]
    for x in cases:
        sid=x['sid']
        g,num,name,prep,site=members[sid]
        assert x['catalogue']==num and x['refs'] and x['text'] and x['action']
        db.execute('INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?)',
                   [sid,num,g,*[x[k] for k in ('kind','role','printed','result','text','action')]])
        db.executemany('INSERT INTO citations VALUES(?,NULL,?,?)',[(sid,i,k) for i,k in enumerate(x['refs'])])
        findings.append(dict(specimen_id=sid,catalogue=num,gid=g,name=name,preparation=prep,locality=site,
                      earlier=' | '.join(covered[sid]),**{k:v for k,v in x.items() if k not in ('sid','catalogue','refs')},
                      sources=' '.join(x['refs'])))
        covered[sid].append('B036 '+x['role'])
    assert len(cases)==299 and len(covered)==7661 and len({x['gid'] for x in findings})==35
    db.executemany('INSERT INTO coverage VALUES(?,?)',
                   [(sid,study) for sid in sorted(covered) for study in covered[sid]])
    db.executemany('INSERT INTO exclusions VALUES(?,?,?,?)',
                   [list(x.values()) for x in rows(BASE/'excluded-numbers.csv')])
    horses=rows(BASE/'horse-priorities.csv')
    assert len(horses)==1671 and sum(int(x['upper_pair']) for x in horses)==59
    assert len({members[r['sid']][0] for r in horses})==1
    for r in horses:
        assert members[r['sid']][1:]==(r['catalogue'],'Hyracotherium',r['preparation'],r['locality'])
        db.execute('INSERT INTO horse_screen VALUES(?,?,?,?,?,?,?,?)',list(r.values()))
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok' and not list(db.execute('PRAGMA foreign_key_check'))
    return {'individual-evidence.csv':findings,'reassessed.csv':changes,'current-queue.csv':queue,
            'follow-ups.csv':handoff(findings),
            'rank-assessment.csv':[q for q in queue if q['scope']=='Rank only'],
            'open-groups.csv':open_groups(covered,members,cases),
            'coverage.csv':[dict(sid=k,checks=' | '.join(covered[k])) for k in sorted(covered)]}


def attach(data):
    with ro(OUT) as db:
        require(dict(db.execute('SELECT * FROM inputs'))==inputs(),'Recheck B036 evidence inputs')
        refs={r[0]:list(r[1:]) for r in db.execute('SELECT * FROM sources')}
        links=defaultdict(list)
        for sid,gid,seq,k in db.execute('SELECT * FROM citations ORDER BY seq'):
            links[sid or gid].append(refs[k])
        for table,key,fields,slot in [('cases','sid','kind,role,result,text,action','caseReview'),
                                      ('advice','gid','scope,previous,rating,confidence,text,action','caseAdvice')]:
            data[slot]={}
            for r in db.execute(f'SELECT {key},{fields} FROM {table} ORDER BY {key}'):
                rec=dict(r)
                identity=rec.pop(key)
                data[slot][identity]=dict(**rec,refs=links[identity])
        assert len(data['caseReview'])==299 and len(data['caseAdvice'])==11


if __name__=='__main__':
    tmp=WORK/'evidence.tmp'
    if tmp.exists():
        tmp.unlink()
    with closing(sqlite3.connect(tmp)) as db,db:
        exports=compile_evidence(db)
    if OUT.exists():
        require(digest(OUT)==digest(tmp),'Existing supplement differs. Reconcile the change first.')
        tmp.unlink()
    else:
        tmp.replace(OUT)
    for name,items in exports.items():
        save(name,items)
    print(OUT.name,digest(OUT),{k:len(v) for k,v in exports.items()})

