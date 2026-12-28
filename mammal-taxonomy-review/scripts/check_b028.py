"""Reconcile the exact authorized decisions, unchanged catalogue, reader and workbook model."""
from collections import Counter
import gzip,base64,json
import research_b028 as release

root,work,db=release.ROOT,release.WORK,release.DB
plan=release.read(release.REGISTER)
assert plan==release.selection()
authorized={x['pid']:x for x in plan['items'] if x['decision']=='Approved'}
questions={x['gid']:x for x in plan['items'] if x['decision']=='Pending'}
newly={x['pid']:x for x in plan['items']if x['action']=='Approve'}
prior=release.previous_db(db)
assert len(newly)==10 and sum(x['count']for x in newly.values())==187
assert release.digest(prior)==release.BEFORE and release.digest(db)==release.AFTER
with release.ro(db) as con:
    release.check(con,plan['items'])
    con.execute('attach database ? as baseline',(prior.as_uri()+'?mode=ro',))
    assert set(con.execute('select * from main.curator_decisions except select * from baseline.curator_decisions'))=={release.ledger(x)for x in newly.values()}
    assert not list(con.execute('select * from baseline.curator_decisions except select * from main.curator_decisions'))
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
    assert set(d)-set(old)=={'priorityFocus','previousQuestions'}
    for k,v in old.items():
        if k not in ('opinions','priorityReview','separateCheck'):
            assert d[k]==v,k
    assert old['priorityReview']=={**d['priorityReview'],**d['previousQuestions']}
    assert set(old['opinions'])==set(d['opinions'])
    for k,v in old['opinions'].items():
        assert d['opinions'][k]==dict(v,decision='Approved' if k in authorized else 'Pending')
    print('All earlier reader datasets and 5,099 opinion texts retained')
assert d['previousQuestions'].keys()==questions.keys()
assert d['priorityReview'].keys()==questions.keys()|{x['gid']for x in newly.values()}
assert [s for s in d['separateCheck']]==['CMVP-4455688390']
assert sum(d['groups'][x[1]]['id'] in questions for x in d['rows'])==396
export=release.read(work/'tables.json')
p={x[14]:x for x in export['proposals']}
assert len(p)==610 and sum(r[3] for r in p.values())==5683
assert Counter(r[7]for r in p.values())=={'Pending':562,'Approved':48}
assert {k for k,r in p.items() if r[7]=='Approved'}==authorized.keys()
assert {k for k,r in export['owners'].items()if r['decision']=='Approved'}==authorized.keys()
assert {r[13] for r in p.values() if r[15]}==d['priorityReview'].keys()
assert sum(r[2]for r in export['index']if r[3]=='Approved change')==1918
for gid,m in questions.items():
    r=p[m['pid']]
    q=d['priorityReview'][gid]
    assert r[15:]==[q['title'],q['result'],q['action']] and q['text'] in r[10] and r[7]=='Pending'
    assert all(q['text'] in i[8] and q['action'] in i[9] for i in export['index']if i[11]==gid)
assert sum(r[2] for r in export['index']if r[11] in questions)==396
for x in export['proposals']:
    if x[14] in authorized:
        assert 'Approved' in x[10] and 'Proposed name' not in x[10]
assert len([i for i in export['index']if i[0]=='CM 51890' and 'Specimen exception' in i[9]])==1
old=release.read(release.prior.REGISTER)['items']
for d0 in old:
    row=p[d0['pid']]
    if d0['pid'] in newly:
        assert row[7]=='Approved' and d0['decision']=='Pending'
    else:
        assert row[7]==d0['decision']
a={v[0]:v for v in export['index']}
assert 'ANSP 11614' in a['CM 2505'][8] and 'TERA-155' in a['CM 2505'][8]
assert 'Group proposal only' in a['CM 51890'][8] and 'permanent left p4' in a['CM 51890'][8]
assert 'cf. douglassi' in a['CM 76296'][9]
assert Counter(r[4]for r in p.values()if r[7]=='Approved')=={'Family':41,'Genus':6,'Species':1}
for gid,prev in d['previousQuestions'].items():
    earlier=[r for r in export['details'] if r[12]==gid and r[1]=='Previous comparison' and r[2]=='History']
    assert len(earlier)==sum(1 for r in export['index'] if r[11]==gid)
    assert all(prev['text']in r[4] and prev['action']in r[5]for r in earlier)
print('Exact approval and research scopes on the reader and in the Excel tables verified')

# Repeatable when the previous export is present. This is in addition to
# validating the previous sealed workbook and decision scope by opinion ID.
if (release.prior.WORK/'tables.json').is_file():
    earlier=release.read(release.prior.WORK/'tables.json')
    assert earlier['finder']==export['finder']
    affected={r[0]for r in export['index']if r[11] in d['priorityReview']}
    assert len(affected)==71
    for name in ('index','details','refs'):
        assert [r for r in earlier[name]if r[0]not in affected]==[r for r in export[name]if r[0]not in affected]
    def targets(model):
        return {(row[0],value[1])for row in model['refs']for value in row if isinstance(value,list)}
    assert targets(earlier)<=targets(export)
    assert {r[14]for r,v in zip(earlier['proposals'],export['proposals'],strict=True)if r!=v}=={r[14]for r in export['proposals']if r[15]}
    print('All earlier source targets retained. Exactly 22 proposals and 71 comparisons in scope.')
