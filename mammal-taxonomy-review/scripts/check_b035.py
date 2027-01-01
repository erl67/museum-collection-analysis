"""Audit the presentation release against the sealed B034 evidence and both VP readers."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
from contextlib import closing
import zipfile

import review_terms as terms
from check_b032 import payload

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'review-style'))
import review_matches as matches

WORK = ROOT / '.work/B035'
BEFORE = WORK / 'baseline'
RESEARCH = ROOT / 'research/B034'
STANDALONE = ROOT / 'review/index.html'
PALEO = ROOT.parent / 'Carnegie-Paleo-Audit/deliverables/Carnegie_Paleo_Audit_2005-2026.html'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def declaration(path):
    return matches.declaration(path.read_text(encoding='utf8'))


def target(path):
    return json.loads(declaration(path).removeprefix(matches.PREFIX).removesuffix(';'))


def links(hosted):
    vp = matches.page('paleo')
    assert sha(vp) == (BEFORE / 'paleo.sha256').read_text()
    assert sha(PALEO) == (BEFORE / 'standalone-paleo.sha256').read_text()
    assert 'data-edition="0.18"' in vp.read_text(encoding='utf8')
    # Join the actual evidence independently of the two embedded link indexes.
    literature = matches.payload('paleo')
    evidence = {e['record'] for p in literature['papers'] for e in p['evidence']}
    ordered = [(r[0],matches.occurrence(*r[:2])) for r in literature['ix']]
    vp_ids = {key for gbif,key in ordered if gbif in evidence}
    local = payload(STANDALONE)
    ids = {matches.occurrence(row[0][5:],row[2]) for row in local['rows']}
    assert len(ids)==66463 and ids==matches.targets('mammals')
    assert vp_ids==matches.targets('paleo')
    expected = ids & vp_ids
    old = ids & set(target(ROOT/'.work/B034/baseline/index.html')['matches'])
    assert len(old)==4079 and not old-expected and len(expected-old)==24
    # The B034 build had already incorporated the edition 0.18 declaration.
    assert ids & set(target(BEFORE/'index.html')['matches']) == expected
    for page in [STANDALONE] + ([matches.page('mammals')] if hosted else []):
        assert declaration(page)==matches.component('mammals')
        assert set(target(page)['matches']) & ids == expected
    assert declaration(vp)==matches.component('paleo')
    back = target(vp)
    assert not back['matches']
    backward = {key for (gbif,key),flag in zip(ordered,back['index'],strict=True)
                if flag=='1' and gbif in evidence}
    assert backward == expected and len(expected)==4103
    assert '1271968507/1159' in expected and '1271929670/1159' not in expected
    if hosted:
        assert matches.payload('mammals')==local
    return dict(edition='0.18',previous=len(old),forward=len(expected),reverse=len(backward),
                added=sorted(expected-old),lost=sorted(old-expected),paleo_sha256=sha(vp),
                paleo_standalone_sha256=sha(PALEO),mammals_sha256=sha(STANDALONE),
                prepared_sha256=sha(matches.page('mammals')) if hosted else None)


def verify_registers():
    """Every current queue entry must preserve its full B034 scope and evidence."""
    def rows(path):
        with path.open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    manifest = read(RESEARCH / 'manifest.json')['files']
    for name, count in [('current-queue.csv',702), ('rank-assessment.csv',92)]:
        source = RESEARCH / name
        assert sha(source) == manifest['research/B034/'+name]['sha256']
        expected = rows(source)
        for row in expected:
            for field in ('decision','historic_rating','current_rating','limits'):
                row[field] = terms.display(row[field])
            if row['basis']=='Owner decision':
                row['basis']='Recorded preference'
            row['limits'] = (row['limits']
                .replace('Approve the family alone.', 'Prefer the family alone.')
                .replace('Limit approval to the identification.', 'Limit the preference to the identification.')
                .replace('Do not approve the combined row.', 'Keep the combined proposal open.'))
        current = rows(ROOT / 'research/B035' / name)
        assert len(current)==count and current==expected,name


def continuity():
    verify_registers()
    prior = read(ROOT/'validation_B034.json')
    original = next((ROOT/'outputs').glob('*/'+prior['workbook']))
    assert sha(original)==sha(BEFORE/original.name)==prior['workbook_sha256']
    assert sha(BEFORE/'index.html')==prior['reader_sha256']
    assert sha(BEFORE/'prepared.html')==read(BEFORE/'review_links_validation.json')['prepared_sha256']
    for key in ['CM_Mammal_Research.sqlite','research/B032/decisions.json',
                'research/B034/CMVP-B034-evidence.sqlite','research/B033/CMVP-B033-ranks.sqlite',
                'CM_Mammal_Specimens.csv','validation_B034.json','.work/B034/workbook.json',
                '.work/B034/tables.json','.work/B034/comparisons.json']:
        path=ROOT/key
        expected=read(RESEARCH/'manifest.json')['files'].get(key)
        if expected:
            assert sha(path)==expected['sha256'],key
        elif key in prior['inputs']:
            assert sha(path)==prior['inputs'][key],key
        if (BEFORE/path.name).is_file():
            assert sha(path)==sha(BEFORE/path.name),key
    old = payload(BEFORE/'index.html')
    data = payload(STANDALONE)
    assert old['rows']==data['rows'] and old['strings']==data['strings'] and old['pubs']==data['pubs']
    assert terms.reader(old)==data
    assert sha(terms.TERMS) in re.search(r'<meta name="cm-inputs" content="([^"]+)">',
        STANDALONE.read_text(encoding='utf8'))[1].split(',')
    before = read(BEFORE/'tables.json')
    now = read(WORK/'tables.json')
    assert now==terms.display(before)
    assert now['refs']==before['refs'] and now['finder']==before['finder']
    assert len(now['index'])==7940 and len(now['finder'])==66463
    assert terms.workbook(read(ROOT/'.work/B034/workbook.json'))==read(WORK/'workbook.json')
    assert Counter(r['decision'] for r in now['owners'].values())=={'Preferred':54,'Pending':9235}
    chosen = {r[14]:r for r in now['proposals'] if r[7]=='Preferred'}
    assert set(chosen)=={k for k,x in data['opinions'].items() if x['decision']=='Preferred'}
    assert Counter(r[4] for r in chosen.values())=={'Family':45,'Genus':7,'Species':2}
    assert len(now['proposals'])==702 and sum(r[3] for r in chosen.values())==2153
    pending = [r for r in now['proposals'] if r[7]=='Pending']
    assert len(pending)==648 and sum(r[3] for r in pending)==5531
    assert sum(r[16]=='Recommend adoption' for r in pending)==86
    with closing(sqlite3.connect((ROOT/'CM_Mammal_Research.sqlite').as_uri()+'?mode=ro',uri=True)) as db, \
         closing(sqlite3.connect((RESEARCH/'CMVP-B034-evidence.sqlite').as_uri()+'?mode=ro',uri=True)) as ev:
        for c in (db,ev):
            assert c.execute('pragma integrity_check').fetchone()==('ok',) and not list(c.execute('pragma foreign_key_check'))
        actual = dict(db.execute("select specimen_id,opinion_id from current_name_review where decision='Approved'"))
        assert len(actual)==2153 and set(actual.values())==set(chosen)
        assert actual==dict(ev.execute("select sid,pid from affected join proposals using(pid) where decision='Approved'"))
        assert Counter(actual.values())=={k:v[3] for k,v in chosen.items()}
        assert set(data['restrictedApproval'])=={sid for sid,pid in actual.items() if chosen[pid][2]=='Montana only'}
        assert len(data['restrictedApproval'])==62 and 'CMVP-4455688390' not in actual
        assert len(data['wolfIds'])==37 and 'CMVP-1271931222' not in actual
        assert set(data['wolfIds'])=={sid for sid,pid in actual.items() if pid==now['proposals'][126][14]}
        assert {r['sid'] for r in read(ROOT/'research/B032/decisions.json')['families']}=={
            sid for sid,pid in actual.items() if pid in {now['proposals'][r-2][14] for r in (64,280,281,491)}}
    return original


def excel(original, updated):
    """Only display strings, preference formulas and their validation lists can differ."""
    with zipfile.ZipFile(original) as a, zipfile.ZipFile(updated) as b:
        assert b.testzip() is None
        assert a.read('xl/tables/table1.xml')==b.read('xl/tables/table1.xml')
        assert a.read('xl/worksheets/sheet1.xml')==b.read('xl/worksheets/sheet1.xml')
        assert len([k for k in b.namelist() if re.fullmatch('xl/worksheets/sheet[0-9]+.xml',k)])==37
        controls=0
        for j in range(2,38):
            key=f'xl/worksheets/sheet{j}.xml'
            def normalize(book):
                return re.sub(r'r:id="[^"]+"','r:id=""',book.read(key).decode('utf8'))
            prior,actual=normalize(a),normalize(b)
            # Every original list, highlight condition and reference must still exist.
            lists=re.findall(r'<x:dataValidation .*?</x:dataValidation>',prior,re.S)
            controls+=len(lists)
            assert [terms.display(x) for x in lists]==re.findall(r'<x:dataValidation .*?</x:dataValidation>',actual,re.S),j
            assert not re.search(r'\bapprov(?:e[ds]?|als?)\b|project owner',
                actual.replace('request to designate a neotype not approved',''),re.I),j
            if j>=8:
                expected = terms.display(prior)
                if j==11:
                    # Decisions row 74 wraps to one additional line for CM 709.
                    expected=expected.replace('<x:row r="74" ht="122"', '<x:row r="74" ht="136"')
                assert expected==actual,('Unexpected legacy sheet edit',j)
        assert controls==25
        print('37 sheets,', controls,'decision lists and all earlier research and controls checked')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--hosted',action='store_true')
    parser.add_argument('--workbook',action='store_true')
    args=parser.parse_args()
    source=continuity()
    summary=links(args.hosted)
    if args.workbook:
        book=source.with_name(source.name.replace('B034','B035'))
        if not args.hosted:
            book=WORK/book.name
        excel(source,book)
        assert read(WORK/'office.json')['workbook_sha256']==sha(book)
        summary['workbook_sha256']=sha(book)
    (WORK/('hosted.json' if args.hosted else 'standalone.json')).write_text(
        json.dumps(summary,indent=2)+'\n',encoding='utf8')
    print('B035 preserved 9,289 decisions and their scope, including 54 preferred changes.')
    print('Paleo',summary['edition'],summary['forward'],'forward and',summary['reverse'],
          'reverse matches,',len(summary['added']),'added,',len(summary['lost']),'lost.')

