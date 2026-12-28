"""Materialise the cumulative crosswalk, evidence and next checks in a separate SQLite checkpoint."""
from intake import *
import sys
sys.path.insert(0,str(ROOT/'research'))
import evidence as ev

WORK=PRIVATE/ev.VERSION
WORK.mkdir(exist_ok=True)
BIND=ROOT/'research'/f'{ev.VERSION}-bindings.json'
TURTLE=SITE/'dist/assets/turtle.svg'
LINK_KEYS={'3312':('785967935','types'),'P1772':('786176907','syntypes-paratypes'),
           '3283':('785967623','syntypes-paratypes'),'157606':('1143471717','alcohol')}
INPUTS=ROOT/'research'/'checksums.json'
NO='Unreviewed'
RANKS={'Class':'class','Order':'order','Family':'family','Genus':'genus','Species':'specificEpithet','Subspecies':'infraspecificEpithet'}
def groups_from(con):
    return {r['gid']:dict(r) for r in con.execute('select * from coverage order by gid')}
def source():
    con=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    con.row_factory=sqlite3.Row
    return con
def pairs(d,o):
    if not o:return {}
    check(bool(o['change'])==(o['status']==ev.PRO),o)
    res={}
    for rank,value in o['change'].items():
        old=d[RANKS[rank]]
        check(bool(old and value and old.casefold()!=value.casefold()),(d,o))
        res[rank]=[old,value]
    return res
def review():
    import openpyxl
    con=source()
    sha={p.name:digest(p) for p in PRIVATE.iterdir() if p.suffix in ('.html','.pdf','.xlsx') and p.name not in ['awfrog.html','duellman.html','rinfo.html']}
    if INPUTS.exists():
        for file,h in json.loads(INPUTS.read_bytes()).items():check(sha.get(file)==h,file)
    if not INPUTS.exists() or sha!=json.loads(INPUTS.read_bytes()):save(INPUTS,sha)
    reptiles={}
    w=openpyxl.load_workbook(PRIVATE/'reptile.xlsx',read_only=True)
    for _,n,auth,year,order,family,_,rid,*rest in w.worksheets[0].iter_rows(min_row=2,values_only=True):
        if n: reptiles.setdefault(n.casefold(),[]).append((rid,n,auth,year,family))
    w.close()
    groups=groups_from(con)
    opinions=ev.opinions(groups)
    findings=ev.individual()
    bindings={}
    fh=json.loads(con.execute("select v from meta where k='verbatim'").fetchone()[0])
    lh=json.loads(con.execute("select v from meta where k='later'").fetchone()[0])
    private=sqlite3.connect(':memory:')
    private.executescript("""
    pragma foreign_keys=on;
    create table publication(ref text primary key, title text,url text,locator text,accessed text);
    create table crosswalk(gid text primary key, snapshot text, original text, n integer, types integer, status text,
        later_names text, checklist_candidates text, opinion text, rank_changes text);
    create table record(sid text primary key,gid text references crosswalk, cat text,gbif text,occ text, later_name text,
        later_type text, later_identification text, flags text,unique(sid,gid));
    create table finding(sid text primary key,gid text, kind text,original_type_name text,evidence text,related text,
        restricted_opinion text,rank_changes text,foreign key(sid,gid) references record(sid,gid));
    create table citation(subject text,ref text references publication,locator text,primary key(subject,ref));
    create table queue(priority integer,scope text,gid text references crosswalk,sid text,reason text,
        foreign key(sid,gid) references record(sid,gid));
    create table revision(edition text primary key,reviewed text,inputs text);
    """)
    private.execute('insert into revision values(?,?,?)',(ev.VERSION,ev.DATE,dump(sha)))
    for k,v in ev.SOURCES.items():
        private.execute('insert into publication values(?,?,?,?,?)',(k,*v))
    def citations(subject,doc):
        if not doc:return
        check(doc['refs'],subject)
        for k,l in doc['refs'].items():
            private.execute('insert or ignore into citation values(?,?,?)',(subject,k,l))
    later=defaultdict(Counter)
    for gid,x in groups.items():
        d=json.loads(x['determination']); o=opinions.get(gid)
        machine=reptiles.get((d['genus']+' '+d['specificEpithet']).casefold(),[]) if d['class']=='Reptilia' else []
        private.execute('insert into crosswalk values(?,?,?,?,?,?,?,?,?,?)',(gid,ev.VERSION,x['determination'],x['n'],x['types'],o['status'] if o else NO,'',dump(machine),dump(o),dump(pairs(d,o))))
        citations(gid,o)
        if not o or o['status'] in (ev.HOLD,ev.OPEN) or x['types']:
            priority=1 if x['holos'] else 2 if x['types'] else 4 if x['qualifier'] or x['interpretations']>1 else 5
            private.execute('insert into queue values(?,?,?,?,?)',(priority,'identification',gid,None,o['limit'] if o else 'Research name history, diagnosis and scope'))
    candidates=Counter()
    for r in con.execute('select r.sid,r.gid,r.cat,r.gbif,r.occ,r.typ,r.flags,r.verbatim,l.raw from records r join later l on r.sid=l.exact_sid'):
        gid,sid,c=r['gid'],r['sid'],r['cat']
        p=dict(zip(lh,r['raw'].split('\t')))
        n=p['scientificName']; later[gid][n]+=1
        typ=p['typeStatus']
        flags=r['flags']
        if not r['typ'] and typ:
            tag='topotype' if 'topotype' in typ.casefold() else 'unflagged type lead'
            flags+=' | '+tag; candidates[tag]+=1
        private.execute('insert into record values(?,?,?,?,?,?,?,?,?)',(sid,gid,c,r['gbif'],r['occ'],n,typ,dump([p[k] for k in ('class','order','family','genus','specificEpithet','infraspecificEpithet','scientificNameAuthorship','identifiedBy','dateIdentified')]),flags))
        note=findings.get(c)
        if note:
            check(c not in bindings and gid in opinions,c)
            bindings[c]=[sid,r['occ'],gid]
            original=json.loads(groups[gid]['determination'])
            o=note['specific']
            if note['kind']=='Published voucher':
                check(n in ('Graptemys pearlensis','Graptemys gibbonsi'),c)
                if r['typ']:
                    note['text']+=' Verify the paratype designation separately against Lovich and McCoy (1992).'
            if o: check(n==o['name'],c)
            private.execute('insert into finding values(?,?,?,?,?,?,?,?)',(sid,gid,note['kind'],note['original'],note['text'],note['related'],dump(o),dump(pairs(original,o))))
            citations(sid,note);citations(sid,o)
        if r['typ'] or typ or (note and 'conflict' in note['kind']) or 'status lead' in flags or 'mixed lead' in flags or 'class differs' in flags:
            priority=0 if 'unflagged type lead' in flags or (note and 'conflict' in note['kind']) else 1 if r['typ'] in ('holotype','syntype') else 2 if r['typ'] else 3
            reason='Check original description, disposition and subsequent designations' if r['typ'] else 'Inspect flagged record against vouchers and original documentation'
            private.execute('insert into queue values(?,?,?,?,?)',(priority,'follow-up' if note else 'record',gid,sid,reason))
    check(set(bindings)==set(findings),'missing evidence links')
    previous=json.loads((ROOT/'research/H001-bindings.json').read_bytes())
    check(all(bindings.get(c)==v for c,v in previous.items()),'changed H001 identity')
    if BIND.exists():check(bindings==json.loads(BIND.read_bytes()),'record binding changed')
    else:save(BIND,bindings)
    for gid,names in later.items():
        check(sum(names.values())==groups[gid]['n'],gid)
        private.execute('update crosswalk set later_names=? where gid=?',(dump(names),gid))
    private.executescript("""create index findings_by_group on finding(gid);
    create index records_by_group on record(gid);
    create view continuation as select priority,scope,queue.gid,sid,cat,gbif,json_extract(original,'$.scientificName') name,n,reason
      from queue join crosswalk using(gid) left join record using(gid,sid) order by priority,scope,n desc,queue.gid,sid;""")
    check(not private.execute('pragma foreign_key_check').fetchall(),'relational links')
    private.commit()
    dest=WORK/'assessment.sqlite'
    with sqlite3.connect(dest.with_suffix('.tmp')) as out:private.backup(out)
    out.close()
    dest.with_suffix('.tmp').replace(dest)
    print('individual',len(bindings),'later',candidates,'groups',len(opinions), 'machine candidates',private.execute("select count(*) from crosswalk where checklist_candidates!='[]'").fetchone())
    print(private.execute('select status,count(*),sum(n) from crosswalk group by status').fetchall())
    private.close();con.close()
if __name__=='__main__': review()
