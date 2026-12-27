"""Rebuild the 22 open type questions as a separate SQLite evidence supplement."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import tempfile

import research_b014 as prior
from research_b010 import raw
from research_b009 import DB, ROOT, require, digest

BASE=ROOT/'research/B015'
INPUT=BASE/'checks.json'
OUT=BASE/'CMVP-B015-evidence.sqlite'
SCOPES=['Index match','Partial','Still open']
RESULTS=prior.RESULTS
EXPECTED={'Index match':[5,1,0,0],'Partial':[4,0,11,0],'Still open':[0,0,1,0]}
readonly=prior.readonly

def manifest():
    return dict(prior.manifest(),B014=digest(prior.OUT),B015_input=digest(INPUT),checked_UTC='2026-12-26')

def check(db):
    require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not list(db.execute('pragma foreign_key_check')),'SQLite integrity')
    require(dict(db.execute('select item,value from provenance'))==manifest(),'Evidence or baseline changed')
    require(db.execute("select count(*) from findings where decision='Pending' and notes is null").fetchone()[0]==22,
            'Preserve edited evidence decisions before rebuilding')
    require(db.execute('select count(*) from next_steps').fetchone()[0]==22,'Evidence needs')
    for scope,expected in EXPECTED.items():
        counts=dict(db.execute('select result,count(*) from findings where scope=? group by result',(scope,)))
        require([counts.get(k,0) for k in RESULTS]==expected,scope)
    require(db.execute("select count(distinct f.finding_id) from citations c join findings f using(finding_id) join sources s using(reference_id) where f.scope='Index match' and s.url like 'https://doi.org/%'").fetchone()[0]==6,'DOI coverage')

def build():
    before=prior.read()
    cases={sid:v for sid,v in before.items() if v['result'] in SCOPES}
    doc=json.loads(INPUT.read_text('utf8'))
    checks=doc['checks']
    sources=doc['sources']
    require({x['sid'] for x in checks}==cases.keys() and len(cases)==len(checks)==22,'22 earlier findings')
    with readonly(DB) as main:
        rows=raw(main)
    needs=set(cases)
    citations=[];linked=[];findings=[]
    for x in checks:
        key,sid=x['id'],x['sid']
        old=cases[sid]
        r=rows[sid]
        require((x['prior'],x['scope'],x['cat'],x['name'],r['flag'],r['op'],r['gid'])==
                (old['id'],old['result'],r['cat'],r['nam'],'Holotype',old['op'],old['gid']),'Join '+key)
        require(key==old['id'].replace('B014','B015') and x['result'] in RESULTS and
                all(x[k] for k in ('topic','method','finding','follow','need')),key)
        require(1<=len(x['refs'])<=3 and len(set(x['refs']))==len(x['refs']),key)
        if x['scope']=='Index match':
            require(any(sources[k]['url'].startswith('https://doi.org/') for k in x['refs']),key)
            require((x['result']=='Supported')==(sources[x['refs'][0]]['label']=='Full text'),key)
        require((x['result']=='Supported')==(x['need']=='Assess proposal'),key)
        require(len(set(x['related']))==len(x['related']),key)
        for i,ref in enumerate(x['refs']):
            s=sources[ref]
            require(s['url'].startswith('https://') and len(s['url'])<=255 and all(s.values()),key+' link')
            citations.append((key,i,ref))
        for i,other in enumerate(x['related']):
            require(other!=sid and other in rows,key+' comparison')
            needs.add(other)
            linked.append((key,i,other))
        findings.append((key,sid,x['prior'],x['scope'],x['result'],x['topic'],x['method'],x['finding'],x['follow']))
    require({a[2] for a in citations}==sources.keys(),'Sources')
    require(len(sources)==57 and len(citations)==66 and len(linked)==83,'Citation or comparison scope')
    require(len({sources[k]['url'] for x in checks if x['scope']=='Index match'
                 for k in x['refs'] if sources[k]['url'].startswith('https://doi.org/')})==3, 'Three original articles')
    # Use the previous edition's table definitions, never its rows or decisions.
    with readonly(prior.OUT) as old:
        schema=[r[0] for r in old.execute("select sql from sqlite_master where type in ('table','view') and sql is not null order by rowid")]
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        new=Path(tmp)/OUT.name
        from contextlib import closing
        with closing(sqlite3.connect(new)) as db:
            db.execute('pragma foreign_keys=on')
            for sql in schema:db.execute(sql)
            db.executemany('insert into specimens values (?,?,?,?,?,?)',
                [(k,rows[k]['gid'],rows[k]['op'],rows[k]['cat'],rows[k]['nam'],rows[k]['flag']) for k in sorted(needs)])
            db.executemany("insert into findings values (?,?,?,?,?,?,?,?,?,'Pending',NULL)",findings)
            db.executemany("insert into next_steps values (?,?)",[(x['id'],x['need']) for x in checks])
            db.executemany('insert into sources values (?,?,?,?,?)',
                [(k,s['label'],s['url'],s['locator'],s['citation']) for k,s in sources.items()])
            db.executemany('insert into citations values (?,?,?)',citations)
            db.executemany('insert into related values (?,?,?)',linked)
            db.executemany('insert into provenance values (?,?)',manifest().items())
            db.commit()
            check(db)
        if OUT.exists():require(digest(OUT)==digest(new),'Preserve existing decisions and make a new edition')
        else:new.replace(OUT)
    print('Publication checks',len(findings),'records',len(citations),'citations',len(linked),'links',len(needs),'keys',digest(OUT))

def read():
    with readonly(OUT) as db:
        check(db)
        data={r['id']:dict(r,refs=[],related=[]) for r in db.execute("""
            select finding_id id,specimen_id sid,identification_id gid,opinion_id op,prior_id prior,
            scope,result,topic,method,evidence finding,proposal follow,decision,need from review join next_steps using(finding_id)
            order by case scope when 'Index match' then 1 when 'Partial' then 2 else 3 end,finding_id""")}
        for key,pos,ref,url,loc,cit in db.execute("""select finding_id,position,label,url,locator,citation
             from citations join sources using(reference_id) order by finding_id,position"""):
            data[key]['refs'].append([ref,'Evidence' if pos==0 else 'Reference',url,loc,cit,''])
        for key,sid in db.execute('select finding_id,specimen_id from related order by finding_id,position'):
            data[key]['related'].append(sid)
        return {x['sid']:x for x in data.values()}

if __name__=='__main__':
    build()
    print(Counter(x['result'] for x in read().values()))
