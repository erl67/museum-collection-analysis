"""Build a pending, separately keyed type follow-up, preserving B008–B010."""
from contextlib import closing
from collections import Counter
import json
import sqlite3
import tempfile
from pathlib import Path

import research_b010 as previous
from research_b009 import DB, ROOT, require, digest
from specimen_review import EVIDENCE

BASE = ROOT / 'research/B011'
INPUT = BASE / 'checks.json'
OUT = BASE / 'CMVP-B011-evidence.sqlite'
SCOPES = {'Discrepancy':56, 'Needs review':35, 'Possible paratype':4, 'Additional paratype':7}
RESULTS = ['Supported', 'Index match', 'Partial', 'Still open']
EXTRA = {'44866':'44860','47942':'44860','47943':'44860','47976':'44860',
         '70235':'44860','44867':'47938','47929':'47938'}

def readonly(path):
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    return closing(db)

def prior_cases():
    with readonly(EVIDENCE) as db:
        cases={r[0]:(r[1],r[2]) for r in db.execute(
            "select specimen_id,finding_id,documented_match from b009_findings")}
    for x in previous.read()[1].values():
        if x['scope']=='Holotype' or x['result']=='Possible paratype':
            require(x['sid'] not in cases,'Duplicate prior finding')
            cases[x['sid']]=(x['id'],x['result'])
    return {sid:c for sid,c in cases.items() if c[1] in list(SCOPES)[:3]}

def manifest():
    return {'B008':digest(DB),'B009':digest(EVIDENCE),'B010':digest(previous.OUT),
            'B011 input':digest(INPUT),'reviewed UTC':'2026-12-26'}

def check(con):
    require(con.execute('pragma integrity_check').fetchone()[0]=='ok'
            and not list(con.execute('pragma foreign_key_check')),'B011 SQLite integrity')
    require(dict(con.execute('select item,value from provenance'))==manifest(),'Stale B011 supplement')
    require(con.execute("select count(*) from findings where decision='Pending' and notes is null").fetchone()[0]==102,
            'Preserve edited B011 decisions before refreshing')

def build():
    previous.old.original_state()
    cases=prior_cases()
    with readonly(DB) as db:
        rows=previous.raw(db)
    doc=json.loads(INPUT.read_text('utf8'))
    sources=doc['sources']
    claims=doc['checks']
    require(Counter(x['scope'] for x in claims)==SCOPES,'Scope totals')
    require(set(cases)=={x['sid'] for x in claims if x['scope']!='Additional paratype'} and len(cases)==95,'Original queue')
    by_cat={r['cat']:sid for sid,r in rows.items() if r['cat'] in set(EXTRA.values())|set(EXTRA)}
    require(len(by_cat)==len(EXTRA)+2,'Buck Spring')
    require({x['cat'] for x in claims if x['scope']=='Additional paratype'}==set(EXTRA),'Additional series')
    needs={x['sid'] for x in claims}
    cite=[];links=[];findings=[]
    for i,x in enumerate(claims,1):
        key,sid=x['id'],x['sid']
        r=rows[sid]
        require(key=='CMVP-B011-F%04d'%i and (x['cat'],x['name'])==(r['cat'],r['nam']),'Key '+key)
        require(x['result'] in RESULTS and x['finding'] and x['follow'] and x['method'] and x['topic'],key)
        if x['scope']=='Additional paratype':
            parent=by_cat[EXTRA[r['cat']]]
            require(by_cat[r['cat']]==sid and x['related'][0]==parent and cases[parent][0]==x['prior'],key)
        else:
            require(cases[sid]==(x['prior'],x['scope']),key+' prior finding')
        require((r['flag']=='Holotype')==(x['scope'] in ('Discrepancy','Needs review')),key+' flag')
        require(1<=len(x['refs'])<=3 and len(set(x['refs']))==len(x['refs']),key+' sources')
        for j,ref in enumerate(x['refs']):
            s=sources[ref]
            require(s['url'].startswith('https://') and len(s['url'])<=255 and all(s.values()),key+' link')
            cite.append((key,j,ref))
        for k,other in enumerate(x['related']):
            require(other!=sid and other in rows,key+' comparison')
            links.append((key,k,other))
            needs.add(other)
        findings.append((key,sid,x['prior'],x['scope'],x['result'],x['topic'],x['method'],x['finding'],x['follow']))
    require({r[2] for r in cite}==sources.keys(),'Unused reference')
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        new=Path(tmp)/OUT.name
        with closing(sqlite3.connect(new)) as d:
            d.executescript("""
            pragma foreign_keys=on;
            create table specimens(specimen_id text primary key, identification_id text not null,
                opinion_id text not null, catalogue text, original_name text, original_type text) without rowid;
            create table findings(finding_id text primary key,specimen_id text unique references specimens,
                prior_id text not null,scope text not null,result text not null,topic text not null,
                method text not null,evidence text not null,proposal text not null,
                decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')),
                notes text) without rowid;
            create table sources(reference_id text primary key,label text,url text,locator text,citation text) without rowid;
            create table citations(finding_id text references findings,position integer,reference_id text references sources,
                primary key(finding_id,position)) without rowid;
            create table related(finding_id text references findings,position integer,specimen_id text references specimens,
                primary key(finding_id,position),unique(finding_id,specimen_id)) without rowid;
            create table provenance(item text primary key,value text) without rowid;
            create view review as select * from findings join specimens using(specimen_id);
            """)
            d.executemany('insert into specimens values (?,?,?,?,?,?)',
                [(k,rows[k]['gid'],rows[k]['op'],rows[k]['cat'],rows[k]['nam'],rows[k]['flag']) for k in sorted(needs)])
            d.executemany("insert into findings values (?,?,?,?,?,?,?,?,?,'Pending',NULL)",findings)
            d.executemany('insert into sources values (?,?,?,?,?)',
                [(ref,r['label'],r['url'],r['locator'],r['citation']) for ref,r in sources.items()])
            d.executemany('insert into citations values (?,?,?)',cite)
            d.executemany('insert into related values (?,?,?)',links)
            d.executemany('insert into provenance values (?,?)',manifest().items())
            d.commit()
            check(d)
        if OUT.exists():
            require(digest(OUT)==digest(new),'Existing B011 differs. Preserve decisions and create a new edition.')
        else:
            new.replace(OUT)
    print(len(findings),'findings',len(cite),'citations',len(links),'related links',digest(OUT))

def read():
    with readonly(OUT) as d:
        check(d)
        items={r['id']:dict(r,refs=[],related=[]) for r in d.execute("""
           select finding_id id,specimen_id sid,identification_id gid,opinion_id op,prior_id prior,
                  scope,result,topic,method,evidence finding,proposal follow,decision
           from review order by finding_id""")}
        for key,pos,label,url,loc,cit in d.execute("""select finding_id,position,label,url,locator,citation
                from citations join sources using(reference_id) order by finding_id,position"""):
            items[key]['refs'].append([label,'Evidence' if not pos else 'Comparison',url,loc,cit,''])
        for key,sid in d.execute('select finding_id,specimen_id from related order by finding_id,position'):
            items[key]['related'].append(sid)
    return {v['sid']:v for v in items.values()}

if __name__=='__main__':
    build()
    values=list(read().values())
    for scope in SCOPES:
        print(scope,Counter(x['result'] for x in values if x['scope']==scope))
