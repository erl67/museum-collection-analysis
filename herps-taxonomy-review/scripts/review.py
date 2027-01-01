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
    sha.update({p.name:digest(p) for p in PRIVATE.glob('*.txt') if p.stem.startswith(('acm','act1','snakes22','cg10','pjs19','br6','mccoy','pj12','lizards','bishop13','brev14a','ro14','diff15','dis15','le15p','ta15','th15','tw15','ty15h','ps90','bm146','cope15','she15','marx16','coch17','grif18','goin18'))})
    for key in ('jh1999','jr7s','jr7l','lin7'):
        sha[key+'.json']=digest(PRIVATE/(key+'.json'))
    for file in [PRIVATE/'hist13.json',PRIVATE/'fm1930.json',PRIVATE/'fm1931.json',PRIVATE/'nzgcol.zip',*PRIVATE.glob('rec16*.json'),*PRIVATE.glob('rec17*.json'),PRIVATE/'u18m.json',PRIVATE/'mc18scan.jpg',*PRIVATE.glob('led18*.jpg'),*PRIVATE.glob('rece14*.json'),*PRIVATE.glob('fmv*.json'),*PRIVATE.glob('hmc*.txt')]:
        sha[file.name]=digest(file)
    for pattern in ('*19.pdf','*19*.jpg','a19*.json','gb19*.json','ga19*.txt','a19g*.txt','skin19.txt','grip19.txt','gali19.txt','hua19.txt','fml19.txt'):
        sha.update({p.name:digest(p) for p in PRIVATE.glob(pattern) if not p.name.startswith('t19')})
    for file in ['fein20.doc','ssar.txt','ttwg.txt','kauf20.txt']:
        sha[file]=digest(PRIVATE/file)
    for pattern in ('h22*','n22*.urls','h23*','h24*','h25*','h26*','h27*','h28*','h29*',*(f'h{i}*' for i in range(30,int(ev.VERSION[1:])+1))):
        sha.update({p.name:digest(p) for p in PRIVATE.glob(pattern) if p.suffix in ('.txt','.jpg','.json','.urls') or p.name in ('h25br0.pdf','h25wv.pdf')})
    sha["taylor.txt"]=digest(PRIVATE/"taylor.txt")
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
    portions=ev.portions()
    findings=ev.individual()
    subsets=ev.names27.subsets(ev.opinion,ev.refs)
    profiles=ev.names27.profiles(groups,opinions,ev.opinion,ev.refs)
    profiles.update(ev.names28.evaluate(groups,ev.opinion,ev.refs)[1])
    profiles.update(ev.names29.profiles(groups,opinions,ev.opinion,ev.refs))
    profiles.update(ev.additional(groups,opinions))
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
    create table portion(gid text primary key references crosswalk, opinion text, rank_changes text);
    create table included(sid text primary key, gid text references portion, foreign key(sid,gid) references record(sid,gid));
    create table subset(gid text primary key references crosswalk, opinion text, rank_changes text);
    create table selected(sid text primary key, gid text references subset, foreign key(sid,gid) references record(sid,gid));
    create table rank_review(gid text primary key references crosswalk, profile text);
    create table rank_exception(sid text primary key references record, profile text);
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
        if gid in profiles:
            private.execute('insert into rank_review values(?,?)',(gid,dump(profiles[gid])))
            citations(gid+'/ranks',profiles[gid])
        if x['name'] in subsets:
            sub=subsets[x['name']]
            check(o['status']==ev.HOLD and not d['identificationQualifier'],gid)
            private.execute('insert into subset values(?,?,?)',(gid,dump(sub),dump(pairs(d,sub))))
            citations(gid+'/subset',sub)
        if x['name'] in portions:
            sub=portions[x['name']]
            check(o['status']==ev.HOLD and not d['identificationQualifier'],gid)
            private.execute('insert into portion values(?,?,?)',(gid,dump(sub),dump(pairs(d,sub))))
            citations(gid+'/portion',sub)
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
        name=groups[gid]['name']
        if name in portions and (not note or note['kind']=='Habitat wording' or c in ev.preserve) and ev.within(name,dict(zip(fh,r['verbatim'].split('\t'))),n,flags):
            private.execute('insert into included values(?,?)',(sid,gid))
        if name in subsets and not note and ev.names27.within(name,dict(zip(fh,r['verbatim'].split('\t'))),n,flags):
            check(not private.execute('select 1 from included where sid=?',(sid,)).fetchone(),c)
            private.execute('insert into selected values(?,?)',(sid,gid))
        if note and note['kind']=='Measured voucher':
            v=dict(zip(fh,r['verbatim'].split('\t')))
            county='Burlington' if c in ('26238','26242','26243','26244','62005','140094') else 'Ocean'
            check((v['stateProvince'],v['county'],name,n)==('New Jersey',county,'RANA SPHENOCEPHALA','Lithobates sphenocephala'),c)
        if note:
            check(c not in bindings and gid in opinions,c)
            bindings[c]=[sid,r['occ'],gid]
            original=json.loads(groups[gid]['determination'])
            o=note['specific']
            if c in ev.types27.CHECKS:
                changes={'Family':'Geoemydidae','Genus':'Mauremys'} if c=='47463' else {}
                z=ev.names27.profile(original,ev.types27.CHECKS[c][0],changes,'',o['refs'])
                if c=='3803':z['states']=dict.fromkeys(RANKS,'Inapplicable · model')
                private.execute('insert into rank_exception values(?,?)',(sid,dump(z)))
            case=ev.types28.exception(c,original,o) or ev.types29.exception(c,original,o) or ev.extra_case(c,original,o)
            if case:
                private.execute('insert into rank_exception values(?,?)',(sid,dump(case)))
                citations(sid+'/ranks',case)
            if note['kind']=='Published voucher':
                check(n in ('Graptemys pearlensis','Graptemys gibbonsi'),c)
                if r['typ']:
                    note['text']+=' Verify the paratype designation separately against Lovich and McCoy (1992).'
            if o:
                # Explicitly documented disagreements with the later museum determination.
                if c in ev.HOLDS:
                    check((name,n)==ev.HOLDS[c] and o['status']==ev.HOLD and not o['change'] and
                          not o['name'] and not typ and not r['typ'] and 'ipt' in o['refs'],c)
                elif c in ev.extraNo:
                    check(not typ and not r['typ'] and (name,n)==ev.extraNo[c][:2] and name.upper()==n.upper()
                          and o['status']==ev.NO and not o['name'] and not o['change'],c)
                elif c in ev.extraPro:
                    old,later_bound,target,author,changes,*_=ev.extraPro[c]
                    check(not typ and not r['typ'] and (name,n,o['name'],o['author'],o['change'])==(old,later_bound,target,author,changes),c)
                elif c in ev.types29.RETAIN:
                    idx,_=ev.types29.RETAIN[c]
                    check(not typ and not r['typ'] and name==ev.names29.SCOPE[idx][1]==n.upper()
                          and o['status']==ev.NO and not o['name'] and not o['change'],c)
                elif c in ev.types29.PRO:
                    filed,later29,name29,_,changes29,*_=ev.types29.PRO[c]
                    check(not typ and not r['typ'] and (name,n,o['name'],o['change'])==(filed,later29,name29,changes29),c)
                elif c in ev.types28.PRO:
                    i,name28,_,changes28=ev.types28.PRO[c]
                    check(not typ and not r['typ'] and o['name']==name28 and o['change']==changes28 and
                          n==('Lampropeltis calligaster' if i==56 else name28),c)
                elif c in ('P2220','P2221'):
                    check(n=='Pinoyscincus jagori jagori' and o['status']==ev.HOLD and not o['change'] and
                          not o['name'] and not typ and not r['typ'] and 'w17Pinoyscincusabdictus' in o['refs'],c)
                elif c=='20451':
                    check(n=='Eleutherodactylus planirostris' and o['name']=='Eleutherodactylus rogersi'
                          and o['change']=={'Species':'rogersi'} and not r['typ'] and not typ
                          and {'sixrogers','goin18','ms18A-24585','led15219'}<=o['refs'].keys(),c)
                elif c=='26263':
                    check((n,o['name'])==('Plethodon wehrlei','Plethodon dixi') and 'kuch18' in o['refs'],c)
                elif c in {'29290','29291'}:
                    check((n,o['name'])==('Desmognathus ochrophaeus','Desmognathus ocoee') and 'pyr22' in o['refs'],c)
                elif c in {'R216','39565'}:
                    check((n,o['name'])==('Liotyphlops albirostris','Liotyphlops bondensis') and 'lin21' in o['refs'],c)
                elif c=='39612':
                    check((n,o['name'])==('Antillotyphlops catapontus','Antillotyphlops naugus') and
                          {'vi13','th13','ant13'}<=o['refs'].keys() and 'naugus' in typ.lower() and r['typ']=='paratype',c)
                elif c=='S5655':
                    check((n,o['name'])==('Trachylepis spilogaster','Trachylepis attenboroughi') and 'sk11' in o['refs'] and not typ and not r['typ'],c)
                elif c in {'6754','6756','6788'}:
                    check((n,o['name'])==('Amnirana darlingi','Hylarana adiscifera') and {'up11','con11','as11adiscifera'}<=o['refs'].keys() and r['typ']=='paratype',c)
                elif c=='50406':
                    check((n,o['name'])==('Osteocephalus buckleyi','Osteocephalus cabrerai') and {'ron10','cg10'}<=o['refs'].keys(),c)
                elif c=='38696':
                    check((n,o['name'])==('Ptychadena mossambica','Ptychadena gansi') and {'ann51','mczg10','as10gansi'}<=o['refs'].keys(),c)
                elif c=='3496':
                    check((n,o['name'])==('Platymantis dorsalis','Platymantis laticeps') and 'pit' in o['refs'],c)
                elif c in {'P1976','P1981','65206','65217','65220','65225','65227','65228','65230','65235'}:
                    check((n,o['name'])==('Brachymeles bonitae','Brachymeles burksi') and 'bur' in o['refs'],c)
                elif c=='P2052':
                    check((n,o['name'])==('Hemiphyllodactylus typus','Hemiphyllodactylus insularis') and 'p18' in o['refs'],c)
                else:check(n==o['name'],c)
            private.execute('insert into finding values(?,?,?,?,?,?,?,?)',(sid,gid,note['kind'],note['original'],note['text'],note['related'],dump(o),dump(pairs(original,o))))
            citations(sid,note);citations(sid,o)
        closed_screen=note and note['kind'] in ('Habitat wording','Age series','Class retained')
        if r['typ'] or typ or (note and ('conflict' in note['kind'] or 'Unflagged' in note['kind'])) or 'status lead' in flags or (not closed_screen and ('mixed lead' in flags or 'class differs' in flags)):
            priority=0 if 'unflagged type lead' in flags or (note and ('conflict' in note['kind'] or 'Unflagged' in note['kind'])) else 1 if r['typ'] in ('holotype','syntype') else 2 if r['typ'] else 3
            reason='Check original description, disposition and subsequent designations' if r['typ'] else 'Inspect flagged record against vouchers and original documentation'
            if note and note['kind'] in ('Jar reconciliation','Mixed preparation','Jar identity to check'):
                reason='Reconcile original container, tags and uncertainty. Do not infer individual provenance.'
            private.execute('insert into queue values(?,?,?,?,?)',(priority,'follow-up' if note else 'record',gid,sid,reason))
    # These numbers are cited as additional material in the 2024 skink
    # revision. They are real CM records outside the frozen archive.
    outside=[]
    for cat,occ,raw,joined in con.execute("select cat,occ,raw,exact_sid from later where cat between '172593' and '172598' order by cat"):
        data=dict(zip(lh,raw.split('\t')))
        check(joined is None and not con.execute('select 1 from records where cat=? or occ=?',(cat,occ)).fetchone(),cat)
        check(data['scientificName']=='Trachylepis attenboroughi' and not data['typeStatus'],cat)
        outside.append(dict(catalogNumber=cat,occurrenceID=occ,identification=data['scientificName'],row_sha256=sha256(raw.encode()).hexdigest()))
    check(len(outside)==6,'later additional material')
    save(WORK/'outside.json',dict(source='CM Herps 9.3',archive=digest(PRIVATE/'cm_herps_9.3.zip'),
         reference=ev.SOURCES['sk11'][1],paper=sha['sk11.pdf'],locator='p. 33, additional material',included=False,records=outside))
    check(set(bindings)==set(findings),'missing evidence links')
    for old in sorted((ROOT/'research').glob('H*-bindings.json')):
        if old.name>=BIND.name:continue
        previous=json.loads(old.read_bytes())
        check(all(bindings.get(c)==v for c,v in previous.items()),'changed identity in '+old.name)
    if BIND.exists():check(bindings==json.loads(BIND.read_bytes()),'record binding changed')
    else:save(BIND,bindings)
    for gid,names in later.items():
        check(sum(names.values())==groups[gid]['n'],gid)
        private.execute('update crosswalk set later_names=? where gid=?',(dump(names),gid))
    private.executescript("""create index findings_by_group on finding(gid);
    create index records_by_group on record(gid);
    create view comparison_scope as select sid,gid,1 as segment from included union all select sid,gid,2 from selected;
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
