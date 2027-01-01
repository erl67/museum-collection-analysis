"""B034. Compile rank recommendations and numbered literature comparisons.

All earlier databases, control rows and research tables are inputs only.
No catalogue or decision write operations. Build an independent SQLite file.
"""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import csv, hashlib, json, re, sqlite3
import research_b033 as prior
from research_b033 import (ROOT, DB, digest, read, require, OP, GID, EXCEPT, PARENT,
                            ARCHIVE, SCOPE, EVIDENCE, WOLF, MONTANA, REGISTER, RANKS)

BASE = ROOT/'research/B034'
WORK = ROOT/'.work/B034'
OUT = BASE/'CMVP-B034-evidence.sqlite'
LAST = ROOT/'validation_B033.json'
SUMMARY = '31 Dec 2026     Independent assessment of 92 rank proposals and six priority changes. All remain pending.'
RATING = dict(R='Recommend approval', V='Check first', H='Hold as written', N='Needs review')
SNAP = WORK/'baseline'
CACHE = WORK/'cache'
DRAFT = BASE/'assessment.json'
CITES = BASE/'sources.json'
TRANSCRIPTS = ['innominatum.txt','powder.txt','wyoming.txt','figures.txt','measurements.txt','notes.json']
EXCLUDED = {'25037':'The only CM 25037 in this export is a Montana Leptomeryx lower molar. The published number is a Wyoming upper deciduous marsupial premolar. Exclude the collision.',
            '26467':'No exact CM 26467 in the mammal export. No number substitution.'}
PAPERS = dict(late='1975', cedar='1978', wind='1983, Wind River', north='1983, North America', powder='1984')
ORDER = list(PAPERS)


def ro(p):
    c = sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
    c.row_factory = sqlite3.Row
    return closing(c)


def inputs():
    prior.inputs()
    baseline = read(BASE/'baseline.json')
    for name,h in baseline.items():
        if name in ('README.md','review/index.html','review_links_validation.json') or name.startswith('..'):
            continue
        require(digest(ROOT/name)==h,'Reconcile changed input first '+name)
    last=read(LAST)
    require(digest(prior.OUT)==last['B033_sha256'] and digest(DB)==last['database_sha256'],'Earlier research')
    for k,f in [('index.html','review/index.html'),('prepared.html','../../ericlaslo-website/dist/research/vp/mammals/index.html')]:
        require(digest(SNAP/k)==baseline[f],'Rollback copy '+k)
    for f in ['tables.json','comparisons.json']:
        require(digest(SNAP/f)==digest(prior.WORK/f),'B033 '+f)
    return {p.relative_to(ROOT).as_posix():digest(p) for p in
            [DB,LAST,prior.OUT,prior.CSV,REGISTER,DRAFT,CITES,BASE/'baseline.json',BASE/'authority-checks.csv',BASE/'original-links.csv',BASE/'indexed-opinions.csv',
             BASE/'access.csv',ROOT/'scripts/proposal_assessment.txt',ROOT/'.work/consolidated/tables.json',
             SNAP/'index.html',SNAP/'comparisons.json',SNAP/'tables.json',*(BASE/f for f in TRANSCRIPTS)]}


def lines(file):
    for line in (BASE/file).read_text('utf-8-sig').splitlines():
        if line and not line.startswith('#'):
            yield line.split('|')


def write_csv(file,header,rows):
    with (BASE/file).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(header)
        out.writerows(rows)


def citations(paper,page,name,cat,term):
    return f"Printed p. {page}, CM {cat} under {name}, {term}."


def printed(c):
    """Resolve original CM numbers only. Decode tooth positions visually from the page images."""
    numbers=defaultdict(list)
    for r in c.execute("""SELECT specimen_id,catalogNumber,identification_id,group_opinion,verbatimScientificName,
                        preparations,verbatimLocality,fieldNumber,formation,earliestEpochOrLowestSeries
                        FROM current_name_review JOIN screening USING(specimen_id,catalogNumber)
                        JOIN source_records USING(source_row,catalogNumber) ORDER BY specimen_id"""):
        numbers[r['catalogNumber']].append(dict(r))
    data=[('powder','35','Peratherium innominatum',*x) for x in lines('innominatum.txt')]
    data.extend(('powder',*x) for x in lines('powder.txt'))
    data.extend(lines('wyoming.txt'))
    mentions=defaultdict(list)
    for paper,page,name,term,nos in data:
        for printed_no in nos.split():
            bounds=printed_no.split('-')
            for n in range(int(bounds[0]),int(bounds[-1])+1):
                mentions[str(n)].append((paper,page,name,term,printed_no))
    notes=read(BASE/'notes.json')
    pictures={n:(fig,term,page)for n,fig,term,page in lines('figures.txt')}
    sizes=defaultdict(list)
    for n,page,term,length,width in lines('measurements.txt'):
        sizes[n].append((page,term,length,width))
    assert len(sizes)==27 and len(pictures)==20 and set(notes)|set(pictures)|set(sizes)<=mentions.keys()
    assert not numbers['26467'] and len(numbers['25037'])==1 and numbers['25037'][0]['verbatimScientificName'].startswith('Leptomeryx')
    powder={n for n,v in mentions.items() if v[0][0]=='powder'}
    assert len(powder)==249 and sum(len(mentions[n])for n in powder)==251
    cedar={n for n,v in mentions.items() if v[0][0]=='cedar'}
    assert cedar=={n for n,rs in numbers.items() if any(r['group_opinion']=='CMVP-B006-O1067' for r in rs)} and len(cedar)==144
    rejected={'41761','42196','33404','23794'}
    assert {n for n,v in mentions.items()if len(set(x[0]for x in v))<len(v)}==rejected
    result={}
    for n,v in sorted(mentions.items(),key=lambda t:int(t[0])):
        if n in EXCLUDED:continue
        assert len(numbers[n])==1,n
        rec,=numbers[n]
        sid=rec['specimen_id']
        locality=rec['verbatimLocality']
        items=sorted(v,key=lambda x:ORDER.index(x[0]))
        if n in powder:
            assert 'POWDER WASH' in locality and rec['verbatimScientificName']==v[0][2]
        if n in cedar:
            assert 'BADWATER 19' in locality and rec['verbatimScientificName']=='Peratherium spindleri cf'
        if any(x[0]=='late' for x in items):assert 'BADWATER' in locality,n
        grouped=defaultdict(list)
        for paper,page,name,term,seq in items:
            grouped[(paper,page,name)].append((term,seq))
        text=[]
        links=[]
        for (paper,page,name),seqs in grouped.items():
            terms=' and '.join(term+(' (range '+seq.replace('-','–')+')' if '-' in seq else '') for term,seq in seqs)
            text.append(f"{PAPERS[paper]} · {name}, {terms} (p. {page}).")
            links.append((paper,page,citations(paper,page,name,n,terms)))
        if n in pictures:
            fig,term,page=pictures[n]
            paper={'265':'late','271':'late','217':'wind','16':'cedar'}.get(page,'powder')
            caption={'271':'270','16':'17','38':'39'}.get(page,page)
            txt=f'Figure {fig} shows the {term} on p. {page}'+(f' (caption p. {caption})' if caption!=page else '')+'.'
            text.append(txt)
            links.append((paper,page,txt))
        if n in sizes:
            page=sizes[n][0][0]
            vals=', '.join(f'{term} {length} × '+(width or 'width unreported') for _,term,length,width in sizes[n])
            text.append(('Table 1 on p. 34 gives' if page=='34' else 'Measurements on p. '+page+' give')+' length × width in mm as '+vals+'.')
            links.append(('powder',page,'Individual dimensions for CM '+n+(', Table 1.' if page=='34' else ', description or measurements.')))
        status='Published qualifier' if 'cf.' in items[-1][2] else 'Published referral'
        next_step=''
        if n in notes:
            status,detail,*actions=notes[n]
            text.append(detail)
            next_step=' '.join(actions)
        elif n in cedar:
            text.append('The author retained a comparison at locality 19. The sample varied in size and in the ridge around the crown. Table 1 reports pooled values.')
        elif n in powder and v[0][1]=='35':
            text.append('Table 2 gives sample statistics only.'+(' Page 36 explains why the two positions remain alternatives.' if v[0][3]=='lower m2 or m3' else ''))
        elif n in ('41725','41726'):
            text.append('The inventory records only the inner half of the tooth.')
        elif 'cf.' in items[-1][2]:
            text.append('Retain the published comparison separately from the catalogue wording.')
        if n in ('23787','23832','23935','23936','23788'):links.append(('north','235','P. knighti, exclusions from Setoguchi’s comparison.'))
        if n in ('23803','23793'):links.append(('north','232','P. marsupium, exclusions from the earlier list.'))
        if n in ('16007','23846'):links.append(('north','248','Discussion of the earlier Nanodelphys material.'))
        if n in ('36531','22001'):links.append(('wind','212','Table 1, individual molar dimensions.'))
        if n in ('22000','22001','23194'):links.append(('wind','218' if n!='23194' else '216','Review of the earlier referral.'))
        if n=='23784':links.append(('late','269','Comparison with the corresponding tooth of the knighti type.'))
        result[sid]=dict(rec=rec,status=status,text=' '.join(text),action=next_step,links=links,
                         papers=sorted(set(x[0]for x in items),key=ORDER.index),figure=pictures.get(n),sizes=sizes.get(n,[]))
    return result,mentions,numbers


def history():
    """Resolve the old triage by its own worksheet once, then use stable proposal IDs."""
    old=read(ROOT/'.work/consolidated/tables.json')['proposals']
    ledger={}
    totals=Counter()
    for line in (ROOT/'scripts/proposal_assessment.txt').read_text('utf-8-sig').splitlines():
        if not line.strip():continue
        ns,title,text,step=line.split('|')
        grade,*nums=ns.split()
        for n in nums:
            row=old[int(n)-2]
            assert row[14] not in ledger
            ledger[row[14]]=(n,grade,title,text,step)
            totals[grade]+=row[3]
    assert len(ledger)==610 and totals==dict(R=4232,V=1289,H=162)
    return ledger


def coverage(c):
    """An occurrence must have a dedicated check, not merely membership in a proposal."""
    hits=defaultdict(set)
    def add(key,ids):
        for sid in ids:hits[sid].add(key)
    for table in ('individual_checks','type_checks'):
        add('B008 '+table,[r[0]for r in c.execute('SELECT specimen_id FROM '+table)])
    add('B015 specimen checks',[r['specimen_id'] for r in csv.DictReader((ROOT/'research/B015/specimen_checks.csv').read_text('utf-8-sig').splitlines())])
    for k in list(range(16,24))+list(range(10,16))+[24,25,26,29,30]:
        batch=f'B{k:03d}'
        path=ROOT/'research'/batch/f'CMVP-{batch}-evidence.sqlite'
        with ro(path) as earlier:
            query=('SELECT sid FROM specimen_checks WHERE result!="Group evidence"' if k==24 else
                   'SELECT sid FROM findings' if k in (25,26) else 'SELECT specimen_id FROM checks' if k>=29
                   else 'SELECT specimen_id FROM findings')
            add(batch,[r[0]for r in earlier.execute(query)])
        if k==16:assert len(hits)==6529
    # Two separate priority studies outside the series tables, the explicitly
    # excluded Wyoming tooth and the sole subject of the elbow comparison.
    with ro(ROOT/'research/B029/CMVP-B029-evidence.sqlite') as e:
        add('B029 Wyoming exception',[r[0]for r in e.execute('select specimen_id from exceptions')])
    elbow=read(ROOT/'research/B032/catalogue-checks.json')['targets']['90']
    assert elbow==['CMVP-1271931222']
    add('B032 humerus',elbow)
    assert len(hits)==6934
    return hits


def panel(r):
    """Inventory routing flags are independent. They describe strings, not physical associations."""
    s=r['preparations'] or ''
    text=s.split(';cast:')[0]
    flags=[]
    for key,pat in [('Cast',r'cast: YES'),('Juvenile or milk',r'JUV|INFANT|D[PM]|DECID|MILK'),
                    ('Jaw or skull',r'JAW|DENTAR|MAX|SKULL|CRANI|RAMUS|MANDIB'),
                    ('Upper P2–4',r'P[234]/'),('Upper M1–3',r'M[123]/'),('Lower m1',r'M/1'),
                    ('Lower m2',r'M/2'),('Lower m3',r'M/3'),('P/5',r'P/5'),('Fragment',r'FRAG|BROKEN|PARTIAL')]:
        if re.search(pat,s):flags.append(key)
    route=next((f for f in ('Cast','Juvenile or milk','P/5') if f in flags),None)
    if not route:
        if {'Upper P2–4','Upper M1–3'}<=set(flags):route='Upper premolar and molar codes'
        elif 'Jaw or skull' in flags:route='Jaw or skull'
        elif 'Lower m1' in flags and 'COMPLETE' in text and 'INCOMPLETE' not in text:route='Complete m1 wording'
        elif re.search(r'[PM][1-4]/|[PM]/[1-4]',text):route='Tooth position named'
        else:route='Other or imprecise'
    return route,' | '.join(flags)


def source_role(code, seq):
    # Relationship to the present rank or caution. Primary means principal
    # evidence for that claim. Index records remain secondary publications.
    if code in {'albright','dromalt','miopb','korth'}:
        return 'opposing'
    if not seq or code in {'north','prev','nowak','early2','eberle','voledata','squirrel',
                            'sole','chapter','ere','kelly','plate','robin','robm','mol'}:
        return 'primary'
    return 'additional'


def build(c,ev,old):
    ev.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE inputs(file TEXT PRIMARY KEY,sha TEXT NOT NULL);
    CREATE TABLE identifications(gid TEXT PRIMARY KEY,opinion TEXT UNIQUE,name TEXT,status TEXT,n INTEGER);
    CREATE TABLE records(sid TEXT PRIMARY KEY,gid TEXT REFERENCES identifications,cat TEXT);
    CREATE TABLE proposals(pid TEXT PRIMARY KEY,gid TEXT REFERENCES identifications,n INTEGER,levels TEXT,original TEXT,proposed TEXT,
       decision TEXT,control TEXT UNIQUE,earlier_row INTEGER,old_rating TEXT,rating TEXT,assessment TEXT);
    CREATE TABLE affected(sid TEXT PRIMARY KEY REFERENCES records,pid TEXT REFERENCES proposals);
    CREATE TABLE reviews(gid TEXT PRIMARY KEY REFERENCES identifications,opinion TEXT UNIQUE REFERENCES identifications(opinion),
       scope TEXT,rating TEXT,confidence TEXT,prior_confidence TEXT,evidence TEXT,action TEXT);
    CREATE TABLE sources(code TEXT PRIMARY KEY,ref TEXT,role TEXT,url TEXT,locator TEXT,label TEXT,doi TEXT);
    CREATE TABLE review_sources(gid TEXT REFERENCES reviews,code TEXT REFERENCES sources,seq INTEGER,role TEXT CHECK(role IN ('primary','additional','opposing')),PRIMARY KEY(gid,code));
    CREATE TABLE trace(sid TEXT PRIMARY KEY REFERENCES records,status TEXT,evidence TEXT,action TEXT,figure TEXT,dimensions TEXT);
    CREATE TABLE trace_sources(sid TEXT REFERENCES trace,code TEXT REFERENCES sources,page INTEGER,locator TEXT,seq INTEGER,PRIMARY KEY(sid,seq));
    CREATE TABLE mentions(code TEXT REFERENCES sources,page INTEGER,name TEXT,element TEXT,number_string TEXT,cat TEXT,sid TEXT REFERENCES trace,exclusion TEXT,
       CHECK ((sid IS NULL)=(exclusion IS NOT NULL)));
    CREATE TABLE coverage(sid TEXT REFERENCES records,study TEXT,PRIMARY KEY(sid,study));
    CREATE TABLE open_groups(gid TEXT PRIMARY KEY REFERENCES identifications,issues TEXT,route TEXT);
    CREATE TABLE context(sid TEXT PRIMARY KEY REFERENCES records,route TEXT,inventory_flags TEXT,locality TEXT,field TEXT,formation TEXT,epoch TEXT,preparation TEXT);
    CREATE TABLE previous_evidence(opinion TEXT REFERENCES reviews(opinion),reference_id TEXT,role TEXT,locator TEXT,access TEXT);
    CREATE VIEW pending AS SELECT * FROM proposals WHERE decision='Pending';
    CREATE VIEW new_ranks AS SELECT p.*,r.prior_confidence,r.confidence,r.evidence,r.action FROM proposals p JOIN reviews r USING(gid) WHERE r.scope='Rank only';
    CREATE VIEW primary_links AS SELECT sid,code,count(*) AS mentions FROM mentions WHERE sid IS NOT NULL GROUP BY sid,code;
    """)
    ev.executemany('INSERT INTO inputs VALUES(?,?)',inputs().items())
    rec,mentions,numbers=printed(c)
    groups={g['id']:g for g in old['groups']}
    by_gid=defaultdict(list)
    records={}
    for rows in numbers.values():
        for r in rows:
            sid,gid=r['specimen_id'],r['identification_id']
            by_gid[gid].append(sid)
            records[sid]=r
    assert len(records)==66463 and len(groups)==4128 and all(len(by_gid[g])==v['n']for g,v in groups.items())
    ev.executemany('INSERT INTO identifications VALUES(?,?,?,?,?)',[(g['id'],g['opinion'],g['name'],g['status'],g['n'])for g in groups.values()])
    ev.executemany('INSERT INTO records VALUES(?,?,?)',[(sid,r['identification_id'],r['catalogNumber'])for sid,r in records.items()])
    sources=read(CITES)
    ev.executemany('INSERT INTO sources VALUES(?,?,?,?,?,?,?)',[(k,*v) for k,v in sources.items()])
    checks={r['opinion']:r for r in read(DRAFT)}
    assert len(checks)==106
    subjects=[]
    for op,v in checks.items():
        g=groups[v['gid']]
        assert (op,v['n'],v['name'])==(g['opinion'],g['n'],g['name'] or ''),(op,g['name'])
        if v['scope']=='Rank only':
            x=old['rankAudit'][g['id']]
            assert all(v[k]==x[k]for k in ['rank','before','target']) and v['prior']==x['confidence']
        ev.execute('INSERT INTO reviews VALUES(?,?,?,?,?,?,?,?)',(g['id'],op,v['scope'],RATING[v['grade']],v['confidence'],v['prior'],v['text'],v['action']))
        assert v['refs'] or not v['name']
        ev.executemany('INSERT INTO review_sources VALUES(?,?,?,?)',[(g['id'],k,i,source_role(k,i))for i,k in enumerate(v['refs'])])
        for sid in sorted(by_gid[g['id']]):
            r=records[sid]
            route,flags=panel(r)
            row=(sid,route,flags,r['verbatimLocality'],r['fieldNumber'],r['formation'],r['earliestEpochOrLowestSeries'],r['preparations'])
            ev.execute('INSERT INTO context VALUES(?,?,?,?,?,?,?,?)',row)
            subjects.append([op,g['id'],r['catalogNumber'],*row])
    write_csv('evidence-links.csv',['opinion_id','identification_id','reference_id','role','source_key','locator','citation','url','doi'],
        ev.execute('SELECT opinion,gid,ref,review_sources.role,code,locator,label,url,doi FROM reviews JOIN review_sources USING(gid) JOIN sources USING(code) ORDER BY opinion,seq'))
    write_csv('inventory.csv',['opinion_id','identification_id','cat','specimen_id','route','flags','locality','field_number','formation','epoch','preparations'],subjects)
    prior_links=list(csv.DictReader((BASE/'original-links.csv').read_text('utf-8-sig').splitlines()))
    assert len(prior_links)==237
    ev.executemany('INSERT INTO previous_evidence VALUES(?,?,?,?,?)',[(r['opinion_id'],r['reference_id'],r['role'],r['locator'],r['access']+(' '+r['followup_url'] if r['followup_url'] else ''))for r in prior_links])
    allocation=history()
    tables=read(SNAP/'tables.json')
    proposal_rows=[]
    owners=tables['owners']
    for i,row in enumerate(tables['proposals'],2):
        pid,gid=row[14],row[13]
        assert owners[pid]['decision']==row[7]
        control=owners[pid]['sheet']+'!D'+str(owners[pid]['row'])
        if row[2]=='Specimen only':members=['CMVP-'+pid.split('-')[1]]
        elif pid==OP:members=sorted(old['restrictedApproval'])
        else:
            assert groups[gid]['opinion']==pid
            members=sorted(by_gid[gid])
        assert len(members)==row[3] and all(records[s]['identification_id']==gid for s in members)
        prev=allocation.get(PARENT if pid==OP else pid)
        study=checks.get(pid)
        assert prev or study
        rate=RATING[study['grade']] if study and study['grade']!='N' else RATING[prev[1]]
        basis='B034' if study and study['grade']!='N' else 'Historical triage'
        if row[7]=='Approved':rate='';basis='Owner decision'
        env=[pid,gid,row[3],row[4],row[5],row[6],row[7],control,prev[0] if prev else None,RATING[prev[1]] if prev else '',rate,basis]
        ev.execute('INSERT INTO proposals VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',env)
        ev.executemany('INSERT INTO affected VALUES(?,?)',[(s,pid)for s in members])
        proposal_rows.append([i,row[0],*env,study['prior'] if study else '',study['confidence'] if study else '',
                  study['text'] if study else prev[3],study['action'] if study else prev[4],
                  ' | '.join(study['refs']) if study else '',row[2]])
    header=['proposed_row','name','pid','gid','n','levels','original','proposed','decision','control','historic_row','historic_rating','current_rating','basis','B033_confidence','B034_confidence','reason','limits','references','scope']
    write_csv('current-queue.csv',header,proposal_rows)
    write_csv('rank-assessment.csv',header,proposal_rows[610:])
    checked=coverage(c)
    earlier=set(checked)
    for sid,x in rec.items():
        checked[sid].add('B034 printed number')
        ev.execute('INSERT INTO trace VALUES(?,?,?,?,?,?)',(sid,x['status'],x['text'],x['action'],json.dumps(x['figure']),json.dumps(x['sizes'])))
        ev.executemany('INSERT INTO trace_sources VALUES(?,?,?,?,?)',[(sid,*link,i)for i,link in enumerate(x['links'])])
    ev.executemany('INSERT INTO coverage VALUES(?,?)',[(sid,t)for sid in sorted(checked) for t in sorted(checked[sid])])
    entries=[]
    for n,m in mentions.items():
        sid=None if n in EXCLUDED else numbers[n][0]['specimen_id']
        entries.extend([*r,n,sid,EXCLUDED.get(n)] for r in m)
    ev.executemany('INSERT INTO mentions VALUES(?,?,?,?,?,?,?,?)',entries)
    write_csv('printed-numbers.csv',['source','page','published_name','element','number_as_printed','cat','specimen_id','exclusion'],entries)
    write_csv('individual-evidence.csv',['specimen_id','catalogue','identification_id','original','material','locality','result','literature','next','sources','earlier_check'],
        ([s,x['rec']['catalogNumber'],x['rec']['identification_id'],x['rec']['verbatimScientificName'],x['rec']['preparations'],x['rec']['verbatimLocality'],x['status'],x['text'],x['action'],' | '.join(x['papers']),s in earlier] for s,x in rec.items()))
    write_csv('coverage.csv',['specimen_id','catalogue','identification_id','studies'],([s,records[s]['catalogNumber'],records[s]['identification_id'],' | '.join(sorted(checked[s]))]for s in sorted(checked)))
    pending=[]
    for gid,x in old['rankAudit'].items():
        g=groups[gid]
        route='Rank proposal' if x.get('rank') else 'Reassessed' if g['opinion']in checks else 'Specimen documentation' if set(x['checks']) & {'Cast source','Type status','Material','Catalogue','Locality'} else 'Taxonomic concept'
        ev.execute('INSERT INTO open_groups VALUES(?,?,?)',(gid,' | '.join(x['checks']),route))
        pending.append([gid,g['opinion'],g['name'],g['n'],route,' | '.join(x['checks']),sum(s in checked for s in by_gid[gid]),sum(s in rec for s in by_gid[gid])])
    write_csv('open-groups.csv',['gid','opinion','name','records','next_route','issues','dedicated_check','B034_number'],sorted(pending,key=lambda r:(-r[3],r[1])))
    collisions=len(earlier&set(rec))
    print('Prior dedicated checks',len(earlier),'overlap',collisions,'additional',len(rec)-collisions,'union',len(checked))
    for sql in ['select decision,assessment,rating,count(*),sum(n) from proposals group by 1,2,3','select prior_confidence,rating,count(*),sum(n) from new_ranks group by 1,2','select code,count(*) from primary_links group by 1']:
        print(ev.execute(sql).fetchall())
    assert ev.execute('select count(*) from primary_links').fetchone()[0]==607
    assert ev.execute('select count(*) from affected').fetchone()[0]==7684
    assert ev.execute('select count(*) from coverage where study like "B034%"').fetchone()[0]==589
    assert ev.execute('select count(*) from open_groups').fetchone()[0]==2024
    assert not list(ev.execute('pragma foreign_key_check')) and ev.execute('pragma integrity_check').fetchone()==('ok',)


def attach(data):
    with ro(OUT) as db:
        require(dict(db.execute('SELECT * FROM inputs'))==inputs(),'Refresh B034')
        refs={k:v for k,v in read(CITES).items()}
        review={}
        for g,op,scope,rating,confidence,previous,text,action in db.execute('SELECT * FROM reviews ORDER BY gid'):
            codes=[r[0]for r in db.execute('SELECT code FROM review_sources WHERE gid=? ORDER BY seq',(g,))]
            review[g]=dict(scope=scope,rating=rating,confidence=confidence,previous=previous,text=text,action=action,refs=[refs[k]for k in codes])
        trace={}
        for sid,status,text,action,fig,dims in db.execute('SELECT * FROM trace ORDER BY sid'):
            sources=[]
            measured=dims!='[]'
            for code,page,loc in db.execute('SELECT code,page,locator FROM trace_sources WHERE sid=? ORDER BY seq',(sid,)):
                if code=='wind' and page==212:
                    measured=True  # Published m2 columns even though the authors allow m2 or m3.
                item=refs[code].copy()
                label='n'+str(page-1) if code=='cedar' else str(page)
                item[2]=re.sub(r'/page/n?\d+/','/page/'+label+'/',item[2])
                item[3]=loc
                sources.append(item)
            trace[sid]=dict(result=status,text=text,action=action,figure=fig!='null',measured=measured,refs=sources)
        assert len(trace)==589 and len(review)==106
        data['independentReview']=review
        data['numberReview']=trace


def make():
    from check_b032 import payload
    inputs()
    tmp=WORK/'evidence.tmp'
    if tmp.exists():tmp.unlink()
    with ro(DB) as c,closing(sqlite3.connect(tmp))as ev,ev:
        build(c,ev,payload(SNAP/'index.html'))
    if OUT.exists():
        require(digest(OUT)==digest(tmp),'Existing supplement differs. Reconcile before replacement.')
        tmp.unlink()
    else:
        tmp.replace(OUT)
    print(OUT.name,digest(OUT))


if __name__=='__main__':
    make()
