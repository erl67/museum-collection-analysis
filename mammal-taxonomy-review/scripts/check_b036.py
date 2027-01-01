"""Independent checks of the B036 study, decisions, reciprocal links and workbook."""
import argparse
import gzip
import json
import re
import zipfile
from collections import Counter
from check_b032 import payload
from research_b034 import SUMMARY as ORIGINAL_TITLE
from review_terms import display
from check_b035 import ROOT, RESEARCH, STANDALONE, links, read, sha
from research_b036 import BASE, DB, SNAP, LAST, OUT, WORK, QUEUE, inputs, ro, rows, attach, SUMMARY


def verify():
    last=read(LAST)
    original=next((ROOT/'outputs').glob('*/'+last['workbook']))
    stamp=re.search(r'<meta name="cm-inputs" content="([^"]+)">',STANDALONE.read_text(encoding='utf8'))[1].split(',')
    assert sha(OUT)==stamp[-1] and last['B035_sha256']==stamp[-2]
    old=payload(SNAP/'index.html')
    attach(old)
    data=payload(STANDALONE)
    assert old==data,'Only the new caseReview and caseAdvice evidence layers may change'
    del old
    cases=data['caseReview']
    advice=data['caseAdvice']
    by_number={r[2]:r[0] for r in data['rows'] if r[0] in cases}
    assert len(by_number)==len(cases)==299
    assert Counter(r['kind'] for r in cases.values())=={
        'Earlier follow-ups':26,'Additional accounts':54,'Early horses':113,'Badwater primates':106}
    assert {n for n,sid in by_number.items() if cases[sid]['role']=='Double referral'}=={
        '44814','54169','62411','44802','61770'}
    assert {n for n,sid in by_number.items() if cases[sid]['role']=='Rejected'}=={'39793','61728'}
    assert not set(by_number)&{'26467','30723','25037','2263A'}
    assert cases[by_number['2263 A']]['role']=='Numbered' and cases[by_number['2263 B']]['role']=='Unprinted'
    assert '22 December 2022' in cases[by_number['51237']]['text']
    assert len(cases.keys() & data['numberReview'].keys())==27
    assert {sid for sid,x in cases.items() if x['kind']=='Earlier follow-ups'}=={
        sid for sid,x in data['numberReview'].items() if x['action']}
    assert all(cases[by_number[k]]['role']=='Unprinted' for k in ('23749','23796','37023','22435','47109'))
    assert sum(r['role']=='Unprinted' for r in cases.values())==11
    assert all('ref' not in x and x['refs'] for x in [*cases.values(),*advice.values()])
    with ro(OUT) as db,ro(DB) as main,ro(RESEARCH/'CMVP-B034-evidence.sqlite') as previous:
        for conn in (db,main,previous):
            assert conn.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert not list(conn.execute('PRAGMA foreign_key_check'))
        assert dict(db.execute('SELECT * FROM inputs'))==inputs()
        before={r[0] for r in previous.execute('SELECT sid FROM coverage')}
        now={r[0] for r in db.execute('SELECT sid FROM coverage')}
        assert now==before|cases.keys() and len(now)==7661 and len(now-before)==169
        assert {r['sid'] for r in rows(BASE/'coverage.csv')}==now
        assert {r['specimen_id'] for r in rows(BASE/'individual-evidence.csv')}==cases.keys()
        active=dict(main.execute("SELECT specimen_id,opinion_id FROM current_name_review WHERE decision='Approved'"))
        assert active==dict(previous.execute("SELECT sid,pid FROM affected JOIN proposals USING(pid) WHERE decision='Approved'"))
        assert Counter(r[0] for r in db.execute('SELECT decision FROM queue'))=={'Preferred':54,'Pending':648}
        assert dict(db.execute('SELECT route,count(*) FROM horse_screen GROUP BY route'))=={
            'Cast or model':10,'Juvenile or deciduous code':61,'Upper premolar and molar':52,'Check other material':1548}
    original_queue=rows(QUEUE)
    current=rows(BASE/'current-queue.csv')
    assert len(current)==len(original_queue)==702
    changed=set()
    for x,y in zip(original_queue,current,strict=True):
        delta={k for k in x if x[k]!=y[k]}
        if delta:
            assert delta<={'current_rating','basis','reason','limits','references'} and x['gid'] in advice
            assert y['decision']=='Pending' and y['current_rating']==advice[x['gid']]['rating']
            changed.add(x['gid'])
    assert changed==advice.keys()
    model=read(WORK/'tables.json')
    prior=read(SNAP/'tables.json')
    assert read(WORK/'workbook.json')==read(SNAP/'workbook.json')
    assert model['owners']==prior['owners'] and len(model['owners'])==9289
    assert Counter(x['decision'] for x in model['owners'].values())=={'Preferred':54,'Pending':9235}
    picked={r[14]:r for r in model['proposals'] if r[7]=='Preferred'}
    assert set(picked)=={k for k,x in data['opinions'].items() if x['decision']=='Preferred'}
    assert Counter(r[4] for r in picked.values())=={'Family':45,'Genus':7,'Species':2}
    assert Counter(active.values())=={k:v[3] for k,v in picked.items()} and len(active)==2153
    assert set(data['restrictedApproval'])=={k for k,p in active.items() if picked[p][2]=='Montana only'}
    assert len(data['restrictedApproval'])==62 and 'CMVP-4455688390' not in active
    assert len(data['wolfIds'])==37 and 'CMVP-1271931222' not in active
    assert set(data['wolfIds'])=={k for k,p in active.items() if p==model['proposals'][126][14]}
    assert {r['sid'] for r in read(ROOT/'research/B032/decisions.json')['families']}=={
        k for k,p in active.items() if p in {model['proposals'][r-2][14] for r in (64,280,281,491)}}
    assert len(model['finder'])==66463
    # A printed account earns its own comparison unless it already had one.
    # A fully split group loses its old combined row. Never add the raw batch size.
    earlier=Counter(r[1] for r in prior['finder'])
    split=Counter(r[1] for r in prior['finder'] if 'CMVP-'+r[3] in cases)
    increase=sum(n-int(n==earlier[k]) for k,n in split.items())
    assert increase==196 and len(model['index'])==len(prior['index'])+increase==8136
    rank=rows(BASE/'rank-assessment.csv')
    assert rank==[r for r in current if r['scope']=='Rank only'] and len(rank)==92
    assert sum(int(x['n']) for x in rank if x['current_rating']=='Recommend adoption')==1953
    unresolved=rows(BASE/'open-groups.csv')
    assert len(unresolved)==2024 and sum(int(r['records']) for r in unresolved)==23708
    assert sum(int(r['B036_cases']) for r in unresolved)==224
    assert sum(int(r['B036_cases'])>0 for r in unresolved)==20
    assert sum(int(r['dedicated_check'])-int(r['earlier_checks']) for r in unresolved)==138
    archived=json.loads(gzip.decompress((BASE/'editions.json.gz').read_bytes()))
    published=archived['versions']
    assert len(published)==6 and archived['scope']==355
    scoped={r[0] for r in data['rows'] if r[0] in cases or data['groups'][r[1]]['id'] in advice}
    assert len(scoped)==355
    for version in published.values():
        assert scoped=={key for key in version['data'] if not key.startswith('Control-')}
    name=archived['fields'].index('scientificName')
    changed={key for key in scoped if len({v['data'][key][name] for v in published.values()})>1}
    assert changed=={by_number['51237']}
    assert all(len(x)==3 for x in archived['number2263'].values())
    for r,s in zip(prior['finder'],model['finder'],strict=True):
        assert r[0]==s[0] and r[2:]==s[2:]
    idx={r[0]:r for r in model['index']}
    findings={r[0]:r for r in model['details'] if r[1]=='Specimen follow-up'}
    for _,key,_,occ in model['finder']:
        sid='CMVP-'+occ
        if sid in cases:
            row=findings[key]
            assert idx[key][2]==1 and row[2]=='Current' and row[3]==cases[sid]['result']
            assert cases[sid]['text'] in row[4] and cases[sid]['action'] in row[5] and row[6]
        else:
            assert key not in findings
    for p,r,x in zip(prior['proposals'],model['proposals'],current,strict=True):
        assert p[0]==r[0] and p[2:10]==r[2:10] and p[13:16]==r[13:16] and r[14]==x['pid']
        assert r[7]==x['decision'] and idx[r[1]][12]==r[14]
        if r[13] in advice:
            v=advice[r[13]]
            assert v['text'] in r[10] and r[16:18]==[v['rating'],v['action']]
        else:
            assert p[10:]==r[10:]
    pending=[r for r in model['proposals'] if r[7]=='Pending']
    assert len(pending)==648 and sum(r[3] for r in pending)==5531
    for label,n,records in [('Recommend adoption',96,2079),('Check first',9,172),('Hold as written',1,3)]:
        items=[r for r in pending if r[16]==label]
        assert len(items)==n and sum(r[3] for r in items)==records
    bundle=read(WORK/'comparisons.json')
    assert len(model['refs'])==bundle['works'] and len(findings)==299
    refreshed = bundle['reader'] != sha(STANDALONE)
    if refreshed:
        from check_mammal_links import check_b036_refresh
        check_b036_refresh(STANDALONE, bundle['reader'])
    counts=Counter(r['decision'] for r in current)
    assert counts=={'Pending':648,'Preferred':54}
    assert max(sum(isinstance(v,list) for v in r) for r in model['refs'])==11
    print('B035 payload preserved. All 299 findings, 702 proposal identities and 9,289 decision controls verified.')
    return original, refreshed


def workbook(original,updated):
    assert read(WORK/'office.json')['workbook_sha256']==sha(updated)
    with zipfile.ZipFile(original) as a,zipfile.ZipFile(updated) as b:
        assert b.testzip() is None
        assert a.read('xl/tables/table1.xml')==b.read('xl/tables/table1.xml')
        assert a.read('xl/worksheets/sheet1.xml')==b.read('xl/worksheets/sheet1.xml')
        assert len([k for k in b.namelist() if re.fullmatch(r'xl/worksheets/sheet[0-9]+.xml',k)])==37
        controls=0
        summaries=0
        for j in range(2,38):
            key=f'xl/worksheets/sheet{j}.xml'
            def normalize(book):
                return re.sub(r'r:id="[^"]+"','r:id=""',book.read(key).decode('utf8'))
            prior,actual=normalize(a),normalize(b)
            lists=re.findall(r'<x:dataValidation .*?</x:dataValidation>',prior,re.S)
            controls+=len(lists)
            assert lists==re.findall(r'<x:dataValidation .*?</x:dataValidation>',actual,re.S),j
            assert not re.search(r'\bapprov(?:e[ds]?|als?)\b|project owner',
                actual.replace('request to designate a neotype not approved',''),re.I),j
            if j>=8:
                old_title=display(ORIGINAL_TITLE)
                summaries+=prior.count(old_title)
                assert prior.replace(old_title,SUMMARY)==actual,('Unexpected legacy sheet edit',j)
        assert summaries==1 and controls==25
    print('37 sheets, 25 validation lists, specimen data and previous research cells checked.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--hosted',action='store_true')
    parser.add_argument('--workbook',action='store_true')
    args=parser.parse_args()
    original, refreshed=verify()
    if refreshed:
        # Keep the sealed 0.18 reports in .work/B036 intact.
        from check_mammal_links import audit, literature
        result = (audit()['literature'] if args.hosted else
                  literature(payload(STANDALONE), STANDALONE.read_bytes()))
    else:
        result=links(args.hosted)
        assert read(BASE/'baseline.json')['paleo']==result['paleo_sha256']
    if args.workbook:
        path=original.with_name(original.name.replace('B035','B036'))
        if not args.hosted:
            path=WORK/path.name
        workbook(original,path)
        result['workbook_sha256']=sha(path)
    if not refreshed:
        (WORK/('hosted.json' if args.hosted else 'standalone.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print('Paleo',result['edition'],result['forward'],'forward and',result['reverse'],'reverse matches.')

