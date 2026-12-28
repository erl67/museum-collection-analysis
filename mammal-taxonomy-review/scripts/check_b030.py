"""Reconcile the dire wolf decision, prior studies, reader and workbook by stable ID."""
import base64
import gzip
import json
import re
from collections import Counter
import research_b030 as release

root,work,db=release.ROOT,release.WORK,release.DB
plan=release.read(release.REGISTER)
prior=release.previous_db(db)
authorized={x['pid'] for x in plan['items'] if x['decision']=='Approved'}
open_items=[x for x in plan['items'] if x['decision']=='Pending']
members={x['sid'] for x in plan['members']}
assert release.digest(prior)==release.BEFORE and release.digest(db)==release.AFTER
wolves={x['sid']for x in plan['wolves']}
assert [x['pid'] for x in plan['items'] if x['action']=='Approve']==[release.WOLF]
assert len(authorized)==50 and len(open_items)==10 and sum(x['count'] for x in open_items)==296
with release.ro(db) as con:
    release.check(con,plan)
    assert plan==release.selection(con)
    assert release.comparison(con)==release.read(release.AUDIT)
    con.execute('attach database ? as baseline',(prior.as_uri()+'?mode=ro',))
    assert not list(con.execute('select * from main.sqlite_schema except select * from baseline.sqlite_schema'))
    assert not list(con.execute('select * from baseline.sqlite_schema except select * from main.sqlite_schema'))
    for name, in con.execute("select name from baseline.sqlite_schema where type='table'"):
        sql=f'select * from main."{name}"'
        if name=='curator_decisions':
            sql+=" where opinion_id<>'"+release.WOLF+"'"
        for a,b in zip(con.execute(sql),con.execute(f'select * from baseline."{name}"'),strict=True):
            assert a==b,name
    assert set(con.execute('select * from main.curator_decisions except select * from baseline.curator_decisions'))=={release.ledger()}
    current=dict(con.execute("select specimen_id,opinion_id from current_name_review where decision='Approved'"))
    assert set(current.values())==authorized and len(current)==2017
    assert {s for s,p in current.items() if p==release.OP}==members
    assert {s for s,p in current.items() if p==release.WOLF}==wolves
    assert set(con.execute('select * from main.current_name_review except select * from baseline.current_name_review'))==set(con.execute("select * from main.current_name_review where opinion_id=?",(release.WOLF,)))
    print('Only the dire wolf approval was added. All other review rows, original fields and evidence retained.')
with release.ro(release.OUT) as ev:
    assert ev.execute('pragma integrity_check').fetchone()==('ok',)
    assert not list(ev.execute('pragma foreign_key_check'))
    assert dict(ev.execute('select * from inputs'))==release.inputs()
    assert set(ev.execute("select opinion_id,records from priorities where decision='Pending'"))=={(x['pid'],x['count'])for x in open_items}
    assert ev.execute('select count(*) from checks').fetchone()==(5,)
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
    assert release.digest(work/'before-index.html')==release.read(release.LAST)['reader_sha256']
    assert set(d)-set(old)=={'recentQuestions','previousRecords','wolfIds'}
    for k,v in old.items():
        if k not in ('opinions','priorityReview','recordChecks'):
            assert d[k]==v,k
    assert old['priorityReview']=={**d['priorityReview'],**d['recentQuestions']}
    assert all(v==d['previousRecords'].get(sid,d['recordChecks'][sid])for sid,v in old['recordChecks'].items())
    assert {**old['opinions'],release.WOLF:{**old['opinions'][release.WOLF],'decision':'Approved'}}==d['opinions']
    print('All prior reader research and catalogue fields retained.')
assert set(d['wolfIds'])==wolves and len(wolves)==37 and release.ARM not in wolves
assert len(d['recentQuestions'])==11 and len(d['previousRecords'])==2
assert d['restrictedApproval']==dict.fromkeys(members,release.OP)
assert list(d['separateCheck'])==[release.EXCEPT]
assert len(d['recordChecks'])==11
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
    '3995','3996','3997','11024','11025','11026','12625','24327','40400','41258'}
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
assert len(index)==7383 and len(proposals)==610 and release.PARENT not in proposals
assert len(model['finder'])==66463
approved={}
for row in model['finder']:
    i=index[row[1]]
    sid='CMVP-'+row[3]
    if i[3]=='Approved change':
        approved[sid]=i[12]
    if sid in wolves:
        assert i[4:6]==['Genus','Genus · Canis → Aenocyon'] and i[12]==release.WOLF
    if sid==release.ARM:
        assert i[3]=='Proposed change' and i[12]=='CMVP-B001-O1011'
    if sid in members:
        assert i[4:6]==['Species','Species · minor → trilophus'] and i[12]==release.OP
    if sid==release.EXCEPT:
        assert row[0]=='51890' and i[3:6]==['Needs review','',''] and not i[12]
        assert 'permanent left p4' in i[8] and 'Specimen exception' in i[9]
    if sid in d['recordChecks']:
        q=d['recordChecks'][sid]
        assert i[2]==1 and any(r[0]==i[0] and r[2]=='Current' and q['text'] in r[4] and q['action'] in r[5] and r[6] for r in model['details'])
    if sid in d['previousRecords']:
        q=d['previousRecords'][sid]
        assert any(r[0]==i[0] and r[2]=='History' and q['text'] in r[4] and r[6]for r in model['details'])
assert current==approved
assert len(model['refs'])==21206 and len(model['details'])==16087
primates=d['priorityReview'][gids[465]]['text']
assert 'Arctodontomys nuptus' in primates and 'Microsyops angustidens (Matthew, 1915)' in primates
for gid,q in d['recentQuestions'].items():
    labels={i[0]for i in index.values() if i[11]==gid}
    assert labels and labels=={r[0]for r in model['details'] if r[0] in labels and r[2]=='History' and q['text'] in r[4] and r[6]}

assert {k for k,r in proposals.items() if r[7]=='Approved'}==authorized
assert sum(r[3] for r in proposals.values() if r[7]=='Pending')==3665
assert proposals[release.OP][2:5]==['Montana only',62,'Species']
for x in open_items:
    row=proposals[x['pid']]
    q=d['priorityReview'][x['gid']]
    assert row[7]=='Pending' and row[15:]==[q['title'],q['result'],q['action']]
    assert q['text'] in row[10]
    assert all(q['text'] in i[8] and q['action'] in i[9] for i in index.values() if i[11]==x['gid'])
print('Reader, workbook and database agree on all 2,017 approved records, 296 open priorities and CM 51890.')

# A printed page number and a PDF page index are rarely the same.
pages={'welsh':{'Page 249':259,'Page 274':284,'Page 281':291},
       'matt':{'Page 429':1,'Page 477':49},
       'uinta':{'Page 102':184,'Page 158':256,'Plate XLII':257},
       'honey':{'Page 43':48,'Page 45':50},'usgs':{'Page 154':183}}
sources=release.read(release.REVIEW)['sources']
for key,labels in pages.items():
    path=sources[key][2].split('#')[0]+'#page='
    expected={(k,path+str(v))for k,v in labels.items()}
    links={(a[0],a[1])for r in model['refs'] for a in r[3:10]if a and a[1].startswith(path)}
    assert expected<=links,(key,expected-links)
assert len([r for r in model['refs']if r[0]=='CM 12625' and 'Welsh Cave peccaries' in r[2]])==1
print('Printed page labels verified for the eleven new direct scan links. One entry for the 1971 study on CM 12625.')
