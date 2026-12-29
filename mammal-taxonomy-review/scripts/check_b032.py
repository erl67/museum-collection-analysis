"""Verify four approvals and six investigations against the rendered reader and Excel source tables."""
from pathlib import Path
import json, gzip, base64, re
from research_b032 import ACCEPT, IDS, check as check_db, baseline, DB, REGISTER, ROOT, WORK, BASE, REVIEW, OUT, OPEN, read, ro, digest, inputs, prior, questions

def payload(path):
    raw=path.read_bytes()
    body=raw.split(b'<script id="payload" type="application/octet-stream">')[1].split(b'</script>')[0]
    return json.loads(gzip.decompress(base64.b64decode(body)))

def links(tables):
    return {(r[0],x[1]) for r in tables['refs'] for x in r if isinstance(x,list)}

def check():
    with ro(DB) as active:check_db(active,read(REGISTER),baseline())
    assert len(IDS)==4 and not set(ACCEPT).intersection(OPEN)
    path=ROOT/'review/index.html'
    d=payload(path)
    model=read(WORK/'tables.json')
    assert read(WORK/'comparisons.json')['reader']==digest(path)
    readings=read(REVIEW)['assessments']
    assert digest(OUT) in re.search(r'<meta name="cm-inputs" content="([^"]+)">',path.read_text(encoding='utf8'))[1].split(',')
    with ro(OUT) as ev:
        assert dict(ev.execute('select * from inputs'))==inputs()
        new=dict(questions(ev))
        members=dict(ev.execute('select specimen_id,opinion_id from members'))
        pids={n:(pid,gid,cell)for n,pid,gid,cell in ev.execute("select assessment_row,opinion_id,identification_id,decision_cell from priorities")}
    with ro(prior.OUT) as c:
        last=dict(questions(c))
    assert sorted(pids)==prior.OPEN and len(new)==len(d['priorAssessments'])==10 and len(members)==296
    for field,expected in [('priorAssessments',last),('priorityReview',new)]:
        for k in new:
            assert d[field][k]==json.loads(json.dumps(expected[k])),k
    before=WORK/'before-index.html'
    if before.is_file():
        old=payload(before)
        assert set(d)==set(old)|{'priorAssessments'}
        assert [k for k in old if d[k]!=old[k]]==['opinions','priorityReview']
        assert {k for k,v in old['opinions'].items() if d['opinions'][k]!=v}==IDS
        for k in IDS:
            assert old['opinions'][k]['decision']=='Pending'
            assert d['opinions'][k]==dict(old['opinions'][k],decision='Approved')
        assert {**d['priorityReview'],**d['priorAssessments']}==old['priorityReview']
    records={x[0]:x for x in model['index'] if x[12] in set(members.values())}
    assert len(records)==49 and sum(r[2] for r in records.values())==296
    for n,(pid,gid,cell) in pids.items():
        x=model['proposals'][n-2]
        f=readings[str(n)]
        assert x[7]==('Approved' if n in ACCEPT else 'Pending') and x[13:15]==[gid,pid] and x[16:]==[f['result'],f['action']]
        assert f['text'] in x[10] and x[11]
        assert cell=='Decisions!D'+str(model['owners'][pid]['row'])
        assert sum(1 for val in members.values() if val==pid)==x[3]
    for key,r in records.items():
        gid=r[11]
        assert new[gid]['text'] in r[8] and new[gid]['action'] in r[9]
        earlier,=[x for x in model['details'] if x[:3]==[key,'Earlier recommendation','History']]
        assert last[gid]['text'] in earlier[4] and last[gid]['action'] in earlier[5]
    previous=prior.WORK/'tables.json'
    if previous.is_file():
        b=read(previous)
        assert b['finder']==model['finder']
        assert {k:(dict(v,decision='Approved')if k in IDS else v)for k,v in b['owners'].items()}==model['owners']
        assert links(b)<=links(model)
        assert [i for i,(x,y) in enumerate(zip(b['proposals'],model['proposals'],strict=True),2) if x!=y]==prior.OPEN
        assert [n for n,(x,y)in enumerate(zip(b['proposals'],model['proposals']),2) if x[7]!=y[7]]==sorted(ACCEPT)
        assert all(x[:7]==y[:7] and x[8:10]==y[8:10] and x[12:16]==y[12:16] for x,y in zip(b['proposals'],model['proposals']))
        assert {x[0] for x,y in zip(b['index'],model['index'],strict=True) if x!=y}==records.keys()
        print('Prior workbook links retained',len(links(b)),'New links',len(links(model)-links(b)))
    print('Verified 49 comparisons, four new family decisions, six pending, all previous findings and decision scopes.')

if __name__=='__main__':
    check()
