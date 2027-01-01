"""Reconcile B034 with every B033 membership, source, decision and rank assessment."""
from collections import Counter, defaultdict
from contextlib import closing
import csv, hashlib, json, re, sqlite3
from research_b033 import DB, OUT, CSV, ROOT, RANKS, TOPICS, inputs, digest, read
import research_b034 as study
from research_b034 import WORK, SNAP, BASE
from check_b032 import payload

def register(filename):
    with (BASE/filename).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check_registers(new, queue):
    """Reconcile the private handoff, independently of the presentation tables."""
    ranks = register('rank-assessment.csv')
    assert ranks == [r for r in queue if r['scope']=='Rank only']
    assert {r['opinion_id'] for r in register('authority-checks.csv')} == {r['pid'] for r in ranks}
    assert Counter(r['basis'] for r in queue) == {'B034':98, 'Historical triage':550, 'Owner decision':54}
    assert {r['pid'] for r in queue if r['basis']=='B034'} == {
        r[0] for r in new.execute("select opinion from reviews where scope in ('Rank only','Priority')")}
    assert set(map(tuple,new.execute(
        "select assessment,rating,count(*),sum(n) from pending group by 1,2"))) == {
        ('B034','Recommend approval',86,1986), ('B034','Check first',11,173), ('B034','Hold as written',1,3),
        ('Historical triage','Recommend approval',253,2501), ('Historical triage','Check first',264,706),
        ('Historical triage','Hold as written',33,162)}
    assert not any(r['current_rating'] for r in queue if r['decision']=='Approved')
    original=register('original-links.csv')
    assert len({r['reference_id'] for r in original})==74
    assert Counter(r['role'] for r in original)=={'primary':92,'additional':138,'opposing':7}
    links=register('evidence-links.csv')
    assert len({r['reference_id'] for r in links})==71
    assert Counter(r['role'] for r in links)=={'primary':136,'additional':118,'opposing':8}
    fields=('opinion_id','identification_id','reference_id','role','source_key','locator','citation','url','doi')
    assert Counter(tuple(r[k] for k in fields) for r in links)==Counter(
        tuple(v or '' for v in row) for row in new.execute(
        'select opinion,gid,ref,review_sources.role,code,locator,label,url,doi '
        'from reviews join review_sources using(gid) join sources using(code)'))
    traced=register('individual-evidence.csv')
    assert len(traced)==589 and len({r['identification_id'] for r in traced})==12
    assert sum(r['earlier_check']=='True' for r in traced)==31
    assert sum(r['identification_id'] in {g['gid'] for g in ranks} for r in traced)==399
    assert {r['specimen_id']:(r['result'],r['literature'],r['next']) for r in traced}=={
        row[0]:tuple(row[1:]) for row in new.execute('select sid,status,evidence,action from trace')}
    mentions=register('printed-numbers.csv')
    assert len(mentions)==614 and sum(not r['specimen_id'] for r in mentions)==2
    pairs={(r['specimen_id'],r['source']) for r in mentions if r['specimen_id']}
    assert pairs==set(map(tuple,new.execute('select sid,code from primary_links')))
    assert Counter(k for _,k in pairs)=={'powder':249,'wind':6,'north':161,'late':47,'cedar':144}
    covered=register('coverage.csv')
    assert len(covered)==len({r['specimen_id'] for r in covered})==7492
    assert {(r['specimen_id'],tag) for r in covered for tag in r['studies'].split(' | ')}==set(
        map(tuple,new.execute('select sid,study from coverage')))
    by_group=register('open-groups.csv')
    assert len(by_group)==2024 and sum(int(r['records']) for r in by_group)==23708
    assert {(r['gid'],r['next_route'],int(r['records'])) for r in by_group}==set(map(tuple,new.execute(
        'select gid,route,n from open_groups join identifications using(gid)')))
    assert set(map(tuple,new.execute('select route,count(*),sum(n) from open_groups '
        'join identifications using(gid) group by route')))=={
        ('Rank proposal',92,2002),('Reassessed',7,2837),('Specimen documentation',580,6914),('Taxonomic concept',1345,11955)}


def check():
    path=ROOT/'review/index.html'
    d=payload(path)
    assert digest(OUT) in re.search(r'<meta name="cm-inputs" content="([^"]+)">',path.read_text(encoding='utf8'))[1].split(',')
    old=payload(SNAP/'index.html')
    assert set(d)==set(old)|{'independentReview','numberReview'}
    assert all(d[k]==v for k,v in old.items()), [k for k in old if d[k]!=old[k]]
    assert digest(study.OUT) in re.search(r'<meta name="cm-inputs" content="([^"]+)">',path.read_text(encoding='utf8'))[1].split(',')
    earlier={k:v for k,v in old.items() if k not in ('rankAudit','rankExceptions','issueLabels')}
    # Original payload was read from the verified B032 website before preparation.
    # Reciprocal link indexes can change on later publication refreshes.
    assert hashlib.sha256(json.dumps(earlier,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()=='088f061c90c0c3fe4d9387d7a88ef913ca18319a28e342f28f1f1d8c508f5a42'
    html=read(WORK/'comparisons.json')
    assert html['reader']==digest(path)
    t=read(WORK/'tables.json')
    assert len(t['index'])==len(html['comparisons'])==7940
    assert len(t['finder'])==66463 and len(t['proposals'])==702
    payload_data=d['rankAudit']
    assert len(payload_data)==2024
    by_comparison=defaultdict(set)
    for row in t['refs']:
        by_comparison[row[0]].update(cell[1] for cell in row if isinstance(cell,list))
    missing=[]
    for row in t['index']:
        audit=payload_data.get(row[11],{})
        for source in audit.get('refs',[]):
            if source[2] not in by_comparison[row[0]]: missing.append((row[0],source[2]))
    assert not missing, missing[:4]
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True))as db,closing(sqlite3.connect(OUT.as_uri()+'?mode=ro',uri=True))as ev:
        assert dict(ev.execute('select * from inputs'))==inputs()
        assert not list(ev.execute('pragma foreign_key_check')) and ev.execute('pragma integrity_check').fetchone()==('ok',)
        assert db.execute('select count(*) from curator_decisions').fetchone()==(54,)
        assert db.execute("select count(*) from current_name_review where decision='Approved'").fetchone()==(2153,)
        actual=dict(db.execute("""select u.specimen_id,u.identification_id from current_name_review u join opinions o using(opinion_id)
              where o.review_status in ('Unresolved','Needs review')"""))
        assert actual==dict(ev.execute('select specimen_id,gid from members')) and len(actual)==23708
        assert ev.execute('select count(*) from ranks').fetchone()==(2024*5,)
        assert ev.execute('select count(distinct gid) from original_sources').fetchone()==(2024,)
        cases={op:(gid,n,k,b,a,s)for gid,op,n,k,b,a,s in ev.execute('select * from pending_ranks')}
        assert len(cases)==92 and sum(r[1]for r in cases.values())==2002
        assert Counter(r[2] for r in cases.values())=={'Genus':9,'Family':33,'Order':50}
        assert dict(ev.execute('select rank,sum(n) from pending_ranks group by rank'))=={'Order':299,'Family':559,'Genus':1144}
        assert list(ev.execute('select prior_status,count(*),sum(a.n) from assessments a join pending_ranks using(gid) group by prior_status order by 1'))==[('Needs review',79,1944),('Unresolved',13,58)]
        for row in t['proposals'][610:]:
            gid,n,k,b,a,status=cases.pop(row[14])
            assert row[2:8]==['Rank only',n,k,k+' · '+b,k+' · '+a,'Pending'] and row[13]==gid
            assert status=='Pending' and row[11] and t['owners'][row[14]]['decision']=='Pending'
        assert not cases
        with CSV.open(encoding='utf-8-sig') as f:
            audited={row['Identification ID']:row for row in csv.DictReader(f)}
        assert len(audited)==2024 and set(audited)==set(d['rankAudit'])
        n=Counter()
        for item in t['index']:
            gid=item[11]
            if item[20]:
                assert item[14] and set(item[14].split(' · '))<=set(TOPICS)
                if item[0]=='CM 51890':
                    assert item[14]=='Species · Material' and not item[4]
                    continue
                record=audited[gid]
                n[gid]+=item[2]
                assert item[15:20]==[record[k] for k in RANKS]
                assert record['Status']==item[20]
                assert set(record['Open questions'].split(' | '))<=set(item[14].split(' · '))
        assert n==Counter(actual.values())
    assert t['index'][20][0]=='CM 69' and t['index'][20][15:]==['Same in review','Check','Propose Stegodon','Check','Not recorded','Unresolved']
    assert t['proposals'][611][1]=='CM 69' and t['owners'][t['proposals'][611][14]]['row']==267
    base=read(SNAP/'tables.json')
    assert base['owners']==t['owners'] and len(t['owners'])==9289
    assert read(WORK/'workbook.json')==read(study.prior.WORK/'workbook.json')
    assert len(read(WORK/'workbook.json')['ambiguous'])==126
    with study.ro(DB) as main, study.ro(study.OUT) as new:
        for c in (new,main):
            assert not list(c.execute('pragma foreign_key_check')) and c.execute('pragma integrity_check').fetchone()[0]=='ok'
        assert dict(new.execute('select * from inputs'))==study.inputs()
        assert len(d['independentReview'])==106 and len(d['numberReview'])==589
        verified={}
        study.attach(verified)
        assert all(d[k]==v for k,v in verified.items())
        for tab,n in [('screening',84309),('source_records',66589),('specimens',66463),
                      ('ambiguous_records',126),('source_columns',231)]:
            assert main.execute('select count(*) from '+tab).fetchone()[0]==n,tab
        assert new.execute('select count(*) from context').fetchone()[0]==5000
        assert new.execute('select count(*) from primary_links').fetchone()[0]==607
        assert new.execute('select count(*) from mentions').fetchone()[0]==614
        assert set(x[0]for x in new.execute('select cat from mentions where sid is null'))==set(study.EXCLUDED)
        assert len({x[0] for x in new.execute('select sid from coverage')})==7492
        traces=d['numberReview']
        assert set(traces)=={x[0] for x in new.execute('select sid from primary_links')}
        assert sum(map(bool,[x['action'] for x in traces.values()]))==26
        assert sum(x['figure'] for x in traces.values())==20 and sum(x['measured'] for x in traces.values())==29
        assert len(set(traces)-{x[0] for x in new.execute('select sid from coverage where study not like "B034%"')})==558
        assert {tuple(x) for x in new.execute('select opinion,reference_id,role,locator from previous_evidence')}=={
            tuple(x) for x in main.execute('select opinion_id,reference_id,role,locator from opinion_references')
            if x[0] in {r[14]for r in t['proposals'][610:]}}
        effective=defaultdict(set)
        records=defaultdict(set)
        for sid,gid,pid,decision in main.execute('select specimen_id,identification_id,opinion_id,decision from current_name_review'):
            if decision=='Approved':effective[pid].add(sid)
            records[gid].add(sid)
        control=read(study.REGISTER)
        assert len(records)==4128 and len(effective)==54
        assert set(effective)=={x['pid']for x in control['items'] if x['decision']=='Approved'}
        assert effective[study.OP]=={x['sid']for x in control['members']}==records[study.GID]-{study.EXCEPT}
        assert effective[study.WOLF]=={x['sid']for x in control['wolves']}==set(d['wolfIds'])
        assert len(effective[study.WOLF])==37 and 'CMVP-1271931222' not in effective[study.WOLF]
        assert set.union(*(effective[x['pid']]for x in control['families']))=={x['sid']for x in control['families']}
        assert len(control['families'])==136
        affected=defaultdict(set)
        for sid,pid in new.execute('select * from affected'):affected[pid].add(sid)
        assert len(affected)==702 and sum(map(len,affected.values()))==7684
        assert set.union(*effective.values())==set.union(*(affected[k]for k in effective))
        assert all(affected[k]==s for k,s in effective.items())
        assert sum(map(len,effective.values()))==2153 and study.EXCEPT not in set.union(*affected.values())
        assert set(map(tuple,new.execute('select rating,count(*),sum(n) from pending group by rating')))=={
            ('Recommend approval',339,4487),('Check first',275,879),('Hold as written',34,165)}
        assert set(map(tuple,new.execute('select prior_confidence,rating,count(*),sum(n) from new_ranks group by 1,2')))=={
            ('High','Recommend approval',66,1090),('Moderate','Recommend approval',17,857),
            ('High','Check first',2,42),('Moderate','Check first',7,13)}
        audited={x['pid']:x for x in new.execute('select * from proposals')}
        with (BASE/'current-queue.csv').open(encoding='utf-8-sig',newline='')as f:
            queue=list(csv.DictReader(f))
        check_registers(new,queue)
        for prev,row,m in zip(base['proposals'],t['proposals'],queue,strict=True):
            pid=row[14]
            assert prev[0]==row[0] and prev[2:10]==row[2:10] and prev[13:16]==row[13:16]
            assert m['pid']==pid and m['current_rating']==audited[pid]['rating']
            assert row[7]==m['decision']==audited[pid]['decision']==t['owners'][pid]['decision']
            assert row[3]==len(affected[pid])
            if row[2]!='Specimen only' and pid!=study.OP:assert records[row[13]]==affected[pid]
            if m['basis']=='B034':
                assert row[7]=='Pending' and row[11] and m['reason'] in row[10]
                assert row[16:]==[m['current_rating'],m['limits']]
                assert m['B034_confidence'] in row[12]
            else:assert prev[16:]==row[16:]
        assert sum(m['basis']=='B034' for m in queue)==98
    # Split just the newly documented specimens out of their old comparisons.
    expected=defaultdict(set)
    oldlinks=defaultdict(set)
    for row in base['refs']:
        oldlinks[row[0]].update(x[1] for x in row if isinstance(x,list))
    for (sid,gi,*_),a,b in zip(d['rows'],base['finder'],t['finder'],strict=True):
        assert a[0]==b[0] and a[2:]==b[2:] and b[3]==sid[5:]
        assert oldlinks[a[1]]<=by_comparison[b[1]],(sid,oldlinks[a[1]]-by_comparison[b[1]])
        expected[a[1],sid if sid in traces else ''].add(b[1])
    assert all(len(v)==1 for v in expected.values())
    assert len(expected)==len(t['index'])==len(oldlinks)+557
    sections={(r[0],r[1]):r for r in t['details'] if r[1] in
        ('Independent recommendation','Earlier recommendation for this proposal','Published number','Further name research')}
    numbers=0
    for row,comp in zip(t['index'],html['comparisons'],strict=True):
        key,gid=row[0],row[11]
        members=[d['rows'][j][0]for j,_ in comp['items']]
        if row[12]:assert set(members)<=affected[row[12]]
        if set(members)&traces.keys():
            sid,=members
            x=traces[sid]
            finding=sections[key,'Published number']
            assert x['text'] in finding[4] and x['action'] in finding[5] and finding[6]
            assert all(ref[2] in by_comparison[key] for ref in x['refs'])
            numbers+=1
        if gid in d['independentReview']:
            x=d['independentReview'][gid]
            proposed=x['scope'] in ('Rank only','Priority')
            f=sections[key,'Independent recommendation' if proposed else 'Further name research']
            assert f[3]==x['rating'] and x['text'] in f[4] and x['action'] in f[5],key
            assert all(ref[2] in by_comparison[key] for ref in x['refs'])
            if proposed:assert f[6] and f[11]==row[12]
            if x['scope']=='Priority':
                assert d['priorityReview'][gid]['action'] in sections[key,'Earlier recommendation for this proposal'][5]
    assert numbers==589
    print('Verified all 66,463 records, 7,940 comparisons, 702 proposals, 98 recommendations, 589 numbered specimens, earlier references and decisions.')


if __name__=='__main__':
    check()
