"""Reconcile the scoped decision, prior studies, reader and workbook by stable ID."""
import base64
import gzip
import json
import re
from collections import Counter
import research_b029 as release

root,work,db=release.ROOT,release.WORK,release.DB
plan=release.read(release.REGISTER)
prior=release.previous_db(db)
authorized={x['pid'] for x in plan['items'] if x['decision']=='Approved'}
open_items=[x for x in plan['items'] if x['decision']=='Pending']
members={x['sid'] for x in plan['members']}
assert release.digest(prior)==release.BEFORE and release.digest(db)==release.AFTER
assert [x['pid'] for x in plan['items'] if x['action']=='Approve']==[release.OP]
assert len(authorized)==49 and len(open_items)==11 and sum(x['count'] for x in open_items)==333
with release.ro(db) as con:
    release.check(con,plan)
    assert plan==release.select(con)
    con.execute('attach database ? as baseline',(prior.as_uri()+'?mode=ro',))
    # The old schema, catalogue, links and evidence must all remain present.
    assert not list(con.execute('select * from baseline.sqlite_schema except select * from main.sqlite_schema'))
    assert set(con.execute('select type,name from main.sqlite_schema except select type,name from baseline.sqlite_schema'))=={
        ('table','approval_scopes'),('index','sqlite_autoindex_approval_scopes_2'),('view','current_name_review')}
    changes={'curator_decisions':1,'opinions':1,'opinion_specimens':62,
             'opinion_references':con.execute('select count(*) from baseline.opinion_references where opinion_id=?',(release.PARENT,)).fetchone()[0]}
    for name, in con.execute("select name from baseline.sqlite_schema where type='table'"):
        sql=f'select * from main."{name}"'
        if name in changes:
            assert con.execute(sql.replace('*','count(*)')).fetchone()[0]==con.execute(
                f'select count(*) from baseline."{name}"').fetchone()[0]+changes[name],name
            sql+=' where opinion_id<>?'
        for a,b in zip(con.execute(sql,(release.OP,) if name in changes else ()),con.execute(f'select * from baseline."{name}"'),strict=True):
            assert a==b,name
    assert set(con.execute('select * from main.curator_decisions except select * from baseline.curator_decisions'))=={release.ledger()}
    current=dict(con.execute("select specimen_id,opinion_id from current_name_review where decision='Approved'"))
    assert set(current.values())==authorized and len(current)==1980
    assert {s for s,p in current.items() if p==release.OP}==members
    assert not list(con.execute("select * from current_name_review where decision='Needs review' and specimen_id<>?",(release.EXCEPT,)))
    print('All earlier database rows retained. Exactly one new decision and 62 members.')
with release.ro(release.OUT) as ev:
    assert ev.execute('pragma integrity_check').fetchone()==('ok',)
    assert not list(ev.execute('pragma foreign_key_check'))
    assert dict(ev.execute('select * from inputs'))==release.inputs()
    assert set(ev.execute("select opinion_id,records from priorities where decision='Pending'"))=={(x['pid'],x['count'])for x in open_items}
    assert ev.execute('select count(*) from checks').fetchone()==(8,)
    assert ev.execute('select count(*) from members').fetchone()==(2313,)
    assert ev.execute('select specimen_id from exceptions').fetchall()==[(release.EXCEPT,)]
    print(ev.execute('select decision,count(*),sum(records) from priorities group by decision').fetchall())
def reader(path):
    html=path.read_text('utf8')
    if path.parent.name=='review':
        assert release.digest(release.OUT) in re.search(r'name="cm-inputs" content="([^"]+)"',html)[1].split(',')
    blob=html.split('<script id="payload" type="application/octet-stream">')[1].split('</script>')[0]
    return json.loads(gzip.decompress(base64.b64decode(blob)))
d=reader(root/'review/index.html')
if (work/'before-index.html').exists():
    old=reader(work/'before-index.html')
    assert set(d)-set(old)=={'intermediateQuestions','recordChecks','restrictedApproval'}
    for k,v in old.items():
        if k not in ('opinions','priorityReview','separateCheck'):
            assert d[k]==v,k
    assert old['priorityReview']=={**d['priorityReview'],**d['intermediateQuestions']}
    assert old['opinions']=={k:v for k,v in d['opinions'].items()if k!=release.OP}
    assert set(old['separateCheck'])==set(d['separateCheck'])
    print('Prior opinions, original comparative evidence and all catalogue fields retained.')
assert d['restrictedApproval']==dict.fromkeys(members,release.OP)
assert list(d['separateCheck'])==[release.EXCEPT]
assert len(d['recordChecks'])==8
# Reproduce the comparisons made from the original strings. No tooth code is normalized.
groups=d['groups']
cols={k:i for i,k in enumerate(d['keys'])}
def value(row,key):
    return d['strings'][row[cols[key]]]
gids={x['row']:x['gid']for x in plan['items']}
def sample(n):
    return [r for r in d['rows'] if groups[r[1]]['id']==gids[n]]
places=Counter(value(r,'locality').split(' | ')[2] for r in sample(25) if r[0] in members)
assert sum(places.values())==62 and sum(n for k,n in places.items() if k.startswith('PIPESTONE SPRINGS'))==47
assert sum(n for k,n in places.items() if k.startswith('LITTLE PIPESTONE CREEK'))==2
assert places['RATTLESNAKE CREEK']==11 and places['PIPESTONE CREEK, NEAR WHITEHALL']==1
assert sum(n for k,n in places.items() if k.startswith('CANYON FERRY'))==1
twin=[r for r in sample(64) if value(r,'locality')=='USA | WYOMING | TWIN BUTTES']
third=Counter(value(r,'prep') for r in twin)
assert len(twin)==88 and (third['L M/3;cast: NO'],third['R M/3;cast: NO'])==(8,10)
assert not any('P/4' in p for p in third)
assert {r[2] for r in sample(280) if 'P/4' in value(r,'prep')}=={'18012','18013','18014','18048'}
assert [r[2]for r in sample(281)if value(r,'locality').endswith('SADDLE CAIRN')]==['89470']
assert Counter(value(r,'locality').split(' | ')[0] for r in sample(128))=={'USA':17,'PERU':20}
assert {r[2] for r in sample(128) if r[0] in d['recordChecks']}=={
    '3995','11024','11025','11026','12625','24327','40400','41258'}
sand=[r for r in d['rows'] if value(r,'locality')=='USA | COLORADO | FOUR MILE, SAND QUARRY'
      and value(r,'date')=='1975' and value(r,'person')=='MALCOLM C MCKENNA']
numbered=[r for r in sand if 'P/5' in value(r,'prep')]
assert (len(sand),len(numbered),len({groups[r[1]]['name'] for r in numbered}))==(631,31,7)
assert sum('DP/5' in value(r,'prep') for r in numbered)==2
assert sum(groups[r[1]]['id']==gids[465] for r in numbered)==16
assert sum(value(r,'prep').endswith('cast: YES') for r in sample(465))==2
print('Reproduced Montana, Twin Buttes, Bison Basin, dire wolf and Sand Quarry comparisons.')
model=release.read(work/'tables.json')
index={r[0]:r for r in model['index']}
proposals={r[14]:r for r in model['proposals']}
assert len(index)==7381 and len(proposals)==610 and release.PARENT not in proposals
assert len(model['finder'])==66463
approved={}
for row in model['finder']:
    i=index[row[1]]
    sid='CMVP-'+row[3]
    if i[3]=='Approved change':
        approved[sid]=i[12]
    if sid in members:
        assert i[4:6]==['Species','Species · minor → trilophus'] and i[12]==release.OP
    if sid==release.EXCEPT:
        assert row[0]=='51890' and i[3:6]==['Needs review','',''] and not i[12]
        assert 'permanent left p4' in i[8] and 'Specimen exception' in i[9]
    if sid in d['recordChecks']:
        q=d['recordChecks'][sid]
        assert i[2]==1 and any(r[0]==i[0] and r[2]=='Current' and q['text'] in r[4] and q['action'] in r[5] and r[6] for r in model['details'])
assert current==approved
assert {k for k,r in proposals.items() if r[7]=='Approved'}==authorized
assert sum(r[3] for r in proposals.values() if r[7]=='Pending')==3702
assert proposals[release.OP][2:5]==['Montana only',62,'Species']
for x in open_items:
    row=proposals[x['pid']]
    q=d['priorityReview'][x['gid']]
    assert row[7]=='Pending' and row[15:]==[q['title'],q['result'],q['action']]
    assert q['text'] in row[10]
    assert all(q['text'] in i[8] and q['action'] in i[9] for i in index.values() if i[11]==x['gid'])
print('Reader, workbook and database agree on all 1,980 approved records, 333 open priorities and CM 51890.')
