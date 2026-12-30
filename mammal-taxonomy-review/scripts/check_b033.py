"""Reconcile each review topic and pending change by identification and occurrence."""
from collections import Counter, defaultdict
from contextlib import closing
import csv, hashlib, json, re, sqlite3
from research_b033 import DB, OUT, CSV, WORK, ROOT, RANKS, TOPICS, inputs, digest, read, prior
from check_b032 import payload, links

def check():
    path=ROOT/'review/index.html'
    d=payload(path)
    assert digest(OUT) in re.search(r'<meta name="cm-inputs" content="([^"]+)">',path.read_text(encoding='utf8'))[1].split(',')
    earlier={k:v for k,v in d.items() if k not in ('rankAudit','rankExceptions','issueLabels')}
    # Original payload was read from the verified B032 website before preparation.
    # Reciprocal link indexes can change on later publication refreshes.
    assert hashlib.sha256(json.dumps(earlier,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()=='088f061c90c0c3fe4d9387d7a88ef913ca18319a28e342f28f1f1d8c508f5a42'
    html=read(WORK/'comparisons.json')
    assert html['reader']==digest(path)
    t=read(WORK/'tables.json')
    assert len(t['index'])==len(html['comparisons'])==7383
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
    old=prior.WORK/'tables.json'
    if old.exists():
        b=read(old)
        assert b['finder']==t['finder'] and b['owners']==t['owners']
        assert b['proposals']==t['proposals'][:610]
        assert links(b)<=links(t)
        print('Preserved',len(links(b)),'source links and all 610 prior decisions. Additional links',len(links(t)-links(b)))
    print('Checked 2,024 groups, 23,708 records, separate CM 51890 and 92 new suggestions.')
if __name__=='__main__':
    check()
