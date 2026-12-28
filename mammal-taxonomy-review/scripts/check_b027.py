"""Reconcile the exact authorized decisions, unchanged catalogue, reader and workbook model."""
from collections import Counter
import gzip,base64,json
import research_b027 as release

root,work,db=release.ROOT,release.WORK,release.DB
plan=release.read(release.REGISTER)
assert plan==release.selection()
authorized={x['pid']:x for x in plan['items'] if x['decision']=='Approved'}
questions={x['gid']:x for x in plan['items'] if x['decision']=='Pending'}
prior=release.historical_db(db)
assert release.digest(prior)==release.BEFORE and release.digest(db)==release.AFTER
with release.ro(db) as con:
    release.check(con,plan['items'],True)
    con.execute('attach database ? as baseline',(prior.as_uri()+'?mode=ro',))
    assert list(con.execute('select * from main.sqlite_schema except select * from baseline.sqlite_schema'))==[]
    assert list(con.execute('select * from baseline.sqlite_schema except select * from main.sqlite_schema'))==[]
    # Compare rows in storage order. No table other than the decision ledger should differ.
    count={}
    for name, in con.execute("select name from main.sqlite_schema where type='table' and name!='curator_decisions'"):
        count[name]=0
        for a,b in zip(con.execute(f'select * from main."{name}"'),con.execute(f'select * from baseline."{name}"'),strict=True):
            assert a==b,name
            count[name]+=1
    assert count['specimens']==66463 and count['opinions']==5099
    print('Identical schema and',len(count),'unchanged tables including',con.execute('select count(*) from source_records').fetchone()[0],'source records')
with release.ro(release.OUT) as ev:
    assert ev.execute('pragma integrity_check').fetchone()==('ok',)
    assert not list(ev.execute('pragma foreign_key_check'))
    assert dict(ev.execute('select * from inputs'))==release.inputs()
    assert set(ev.execute('select identification_id,opinion_id,records from priorities'))=={(k,x['pid'],x['count'])for k,x in questions.items()}
    print(list(ev.execute('select topic,count(*),sum(records) from priorities group by topic')))
def reader(path):
    html=path.read_text('utf8')
    blob=html.split('<script id="payload" type="application/octet-stream">')[1].split('</script>')[0]
    return json.loads(gzip.decompress(base64.b64decode(blob)))
d=reader(root/'review/index.html')
if (work/'before-index.html').exists():
    old=reader(work/'before-index.html')
    assert set(d)-set(old)=={'priorityReview','separateCheck'}
    for k,v in old.items():
        if k!='opinions':
            assert d[k]==v,k
    assert set(old['opinions'])==set(d['opinions'])
    for k,v in old['opinions'].items():
        assert d['opinions'][k]==dict(v,decision='Approved' if k in authorized else 'Pending')
    print('All earlier reader datasets and 5,099 opinion texts retained')
assert d['priorityReview'].keys()==questions.keys()
assert [s for s in d['separateCheck']]==['CMVP-4455688390']
assert sum(d['groups'][x[1]]['id'] in questions for x in d['rows'])==583
export=release.read(work/'tables.json')
p={x[14]:x for x in export['proposals']}
assert len(p)==610 and sum(r[3] for r in p.values())==5683
assert Counter(r[7]for r in p.values())=={'Pending':572,'Approved':38}
assert {k for k,r in p.items() if r[7]=='Approved'}==authorized.keys()
assert {k for k,r in export['owners'].items()if r['decision']=='Approved'}==authorized.keys()
assert {r[13] for r in p.values() if r[15]}==questions.keys()
assert sum(r[2]for r in export['index']if r[3]=='Approved change')==1731
for gid,m in questions.items():
    r=p[m['pid']]
    q=d['priorityReview'][gid]
    assert r[15:]==[q['title'],q['result'],q['action']] and q['text'] in r[10] and r[7]=='Pending'
    assert all(q['text'] in i[8] and q['action'] in i[9] for i in export['index']if i[11]==gid)
assert sum(r[2] for r in export['index']if r[11] in questions)==583
for x in export['proposals']:
    if x[14] in authorized:
        assert 'Approved' in x[10] and 'Proposed name' not in x[10]
assert len([i for i in export['index']if i[0]=='CM 51890' and 'Specimen exception' in i[9]])==1
print('Exact approval and research scopes on the reader and in the Excel tables verified')
