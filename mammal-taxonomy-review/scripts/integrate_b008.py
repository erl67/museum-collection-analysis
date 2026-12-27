"""Stage CMVP-B008 from the sealed Phase 1 DB. No acceptance or source update path."""
from __future__ import annotations

import csv
import io
import json
import sqlite3
import zipfile
from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import islice

import check_return
import prepare as p
from prepare import ROOT, WORK, check, digest

STAGE = WORK / 'B008'
CANDIDATE = STAGE / p.DATABASE.name
SNAPSHOT = 'CMVP-B008'
ARCHIVE = ROOT / 'transfer' / 'CMVP-B008-results.zip'
EXPECTED = 'b827571950858e25772c7cb75b72686880945fc2be2f9390dc5946abd9d57b56'
BASE = json.loads((ROOT/'validation.json').read_bytes())
OUTPUT = p.BOOK.with_name(p.BOOK.stem + '_B008.xlsx')
BOOK = STAGE / OUTPUT.name
REPORT = ROOT/'validation_B008.json'
COUNTS = {'Proposed change':605, 'No change':1499, 'Needs review':1636, 'Unresolved':388}
TABLES = {'opinions':5099,'publications':1256,'opinion_references':9795,'historical_names':1711,
          'name_references':1781,'opinion_specimens':681,'conflicts':738}
EXTRAS = ['opinion_id','proposal_scope','queue_position','checked_records','restricted_records']
DECISION_FIELDS = ['verbatimScientificName','proposed_scientific_name','research_status',
    'curator_decision','curator_notes','opinion_scope','queue_position','priority',
    'identificationQualifier','museum_family','proposed_family','museum_order','proposed_order',
    'group_count','type_count','catalogues','nature_of_change','confidence','scope_note',
    'evidence_summary','opinion_id','identification_id','restricted_ids','related_opinions',
    'reference_id','citation','doi','as_of','proposed_genus','taxonomic_status','taxonomic_authority']


def read_csv(stream):
    with io.TextIOWrapper(stream, encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f,strict=True)


def index(records, key, n):
    rows=list(records)
    lookup={r[key]:r for r in rows}
    check(len(lookup)==len(rows)==n and all(lookup),f'Duplicate or missing {key}')
    return lookup


def verify_inputs():
    check(digest(ARCHIVE)==EXPECTED,'Unexpected research archive. Use the full unmodified B008 ZIP.')
    check(digest(p.BOOK)==BASE['workbook_sha256'],'Phase 1 workbook differs from the validated original')
    for name in (p.SPEC,p.AMBIG,p.REVIEW,'source_columns.csv','screening.csv'):
        check(digest(ROOT/name)==BASE['sha256'][name],'Changed Phase 1 input '+name)
    with zipfile.ZipFile(ARCHIVE) as z:
        lines=z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines()
        sums={line[66:]:line[:64] for line in lines if line.strip()}
        check(len(z.namelist())==len(sums)+1==383 and set(z.namelist())==set(sums)|{'SHA256SUMS.txt'},'Archive inventory')
        for name,h in sums.items():
            check(sha256(z.read(name)).hexdigest()==h,'Checksum failure '+name)
        manifest=json.loads(z.read('manifest.json'))
        check(manifest['source_sha256']==BASE['source_sha256']==p.SOURCE_HASH and
              manifest['batch_id']==SNAPSHOT and manifest['version']=='CM-VP-v1','Wrong snapshot')
        check({n for n in z.namelist() if n.startswith('sqlite/')}=={'sqlite/'+t+'.csv' for t in TABLES},
              'Unexpected set of normalized tables')
    return manifest


def phase1():
    # Allow a clean rebuild from the archived baseline without touching a working database.
    if digest(p.DATABASE)==BASE['sha256'][p.DATABASE.name]:
        return p.DATABASE
    STAGE.mkdir(exist_ok=True,parents=True)
    original=STAGE/'baseline.sqlite'
    with zipfile.ZipFile(ROOT/'transfer/CM_Mammal_Phase_1.zip') as z:
        original.write_bytes(z.read(p.DATABASE.name))
    check(digest(original)==BASE['sha256'][p.DATABASE.name],'Missing valid Phase 1 database')
    return original


def read_return(z):
    read=lambda name:list(read_csv(z.open(name+'.csv')))
    ids=index(read_csv((ROOT/p.REVIEW).open('rb')),'identification_id',4128)
    group=index(read('notes/progress'),'identification_id',4128)
    sheet=index(read('excel/Taxonomy_Review'),'identification_id',4128)
    queue=index(read('curation/curator_queue'),'identification_id',2629)
    check(ids.keys()==group.keys()==sheet.keys(),'Unmatched group IDs')
    check(list(next(iter(sheet.values())))==['identification_id']+p.RESEARCH,'Unexpected review columns')
    check(Counter(r['review_status'] for r in sheet.values())==COUNTS,'Unexpected outcome counts')
    check(queue.keys()=={k for k,v in sheet.items() if v['review_status']!='No change'},'Queue membership')
    order={k:i for i,k in enumerate(queue,1)}
    for key,r in group.items():
        orig=ids[key]
        for field in (r.keys()&orig.keys())-{'review_status'}:
            check(orig[field]==r[field],f'Changed input {key}/{field}')
        check(not any(orig[k] for k in p.RESEARCH) and r['status']=='assessed','Wrong input stage')
        check(sheet[key]['review_status']==r['review_status'],'Status mismatch '+key)
        check(r['whole_group_opinion'].startswith(r['review_batch']+'-'),'Origin batch '+key)
        if key in queue:
            check(queue[key]['opinion_id']==r['whole_group_opinion'],'Queue uses wrong opinion')
    return ids,group,sheet,queue,order


def insert_supplement(db,z,manifest,inputs):
    ids,group,sheet,queue,order=inputs
    db.execute('INSERT INTO research_imports VALUES (?,?,?,?,?,?,?)',
               (SNAPSHOT,manifest['research_date'],manifest['version'],p.SOURCE_HASH,EXPECTED,
                BASE['sha256'][p.DATABASE.name],z.read('manifest.json').decode('utf8')))
    for key,r in group.items():
        x=sheet[key]
        db.execute('INSERT INTO research_groups VALUES (?,?,?,?,?,?,?,?,?,?)',
                   (key,r['whole_group_opinion'],SNAPSHOT,r['review_batch'],r['review_team'],
                    order.get(key),queue.get(key,{}).get('priority'),x['historical_names_and_synonyms'] or None,
                    x['additional_references'] or None,x['conflicting_taxonomic_opinions'] or None))
    for kind,filename,n in [('individual','notes/individual_checks',5084),
                            ('independent','notes/independent_checks',185),
                            ('Flagged holotype','notes/holotype_checks',336),
                            ('Unflagged candidate','notes/unflagged_type_candidates',32),
                            ('Cast annotation','curation/B008_cast_annotations',8)]:
        source=index(read_csv(z.open(filename+'.csv')),'specimen_id',n)
        for sid,r in source.items():
            key=r['identification_id']
            op=r.get('opinion_id') or r['whole_group_opinion']
            check(group[key]['whole_group_opinion']==op,'Check attached to wrong opinion')
            if kind=='individual':
                db.execute('INSERT INTO individual_checks VALUES (?,?,?,?)',(sid,key,op,r['basis']))
            elif kind=='independent':
                db.execute('INSERT INTO independent_checks VALUES (?,?,?,?,?,?,?)',
                    (sid,key,op,r['review_date'],r['reviewers'],r['locator'],r['independent_result']))
            else:
                check(r['typeStatus']==('Holotype' if kind=='Flagged holotype' else ''),'Unexpected type flag')
                db.execute('INSERT INTO type_checks VALUES (?,?,?,?,?,?,?,?)',
                    (sid,key,op,kind,r.get('documented_usages'),r.get('comparison',r.get('action')),
                     r.get('limits'),r.get('reference_locators')))


def original_unchanged(db,original):
    # Compare all stored values and schema definitions, including the full source view.
    db.execute('ATTACH DATABASE ? AS baseline',(original.as_uri()+'?mode=ro',))
    for name,sql in db.execute("SELECT name,sql FROM baseline.sqlite_master WHERE sql IS NOT NULL"):
        check(db.execute('SELECT sql FROM main.sqlite_master WHERE name=?',(name,)).fetchone()[0]==sql,
              'Schema changed '+name)
    for table,key in [('metadata','key'),('screening','source_row'),('source_columns','position'),
                      ('source_values','source_row'),('identifications','identification_id'),
                      ('specimens','specimen_id'),('ambiguous_records','specimen_id')]:
        def values(schema):
            return db.execute(f'SELECT * FROM {schema}.{table} ORDER BY {key}')
        for a,b in zip(values('main'),values('baseline'),strict=True):
            check(tuple(a)==tuple(b),'Original data mismatch in '+table)
    db.execute('DETACH DATABASE baseline')


def validate_research(db,z,inputs):
    ids,group,sheet,queue,order=inputs
    db.row_factory=sqlite3.Row
    scalar=lambda sql:db.execute(sql).fetchone()[0]
    check(scalar('PRAGMA integrity_check')=='ok' and db.execute('PRAGMA foreign_key_check').fetchone() is None,
          'Database integrity')
    check(scalar('SELECT count(*) FROM curator_decisions')==0,'Unexpected decision')
    check(scalar("SELECT count(*) FROM proposal_review WHERE curator_decision='Pending'")==5099,'Nonpending opinion')
    check(scalar("SELECT count(*) FROM specimen_exceptions WHERE research_status='Specimen only'")==681 and
          scalar("SELECT count(DISTINCT specimen_id) FROM specimen_exceptions")==670,'Restricted records')
    check(scalar("SELECT count(*) FROM proposal_review WHERE opinion_scope='Alternative' AND research_status='Alternative'")==723,
          'Alternatives mixed with group treatments')
    check(scalar("SELECT count(*) FROM proposal_review WHERE opinion_scope='Specimen only'")==248,'Restricted opinions')
    check(scalar("SELECT count(*) FROM (SELECT opinion_id FROM opinion_references WHERE role='primary' GROUP BY opinion_id HAVING count(*)=1)")==5099,
          'Primary citation count')
    check(scalar("""SELECT count(*) FROM type_checks c JOIN screening s USING(specimen_id)
        JOIN source_records r ON r.source_row=s.source_row WHERE
        (c.kind='Flagged holotype' AND r.typeStatus='Holotype') OR
        (c.kind<>'Flagged holotype' AND r.typeStatus='')""")==376,'Type flags changed')
    check(scalar('SELECT count(*) FROM individual_checks')==5084 and
          scalar('SELECT count(*) FROM independent_checks')==185,'Individual checks')
    check(db.execute('SELECT count(*) FROM research_imports WHERE archive_sha256=?',(EXPECTED,)).fetchone()[0]==1,
          'Batch receipt')
    for table,n in TABLES.items():
        def norm(row):
            return tuple(x if x and x.strip() else None for x in row)
        src=Counter(norm(r.values()) for r in read_csv(z.open('sqlite/'+table+'.csv')))
        check(sum(src.values())==n and src==Counter(tuple(r) for r in db.execute('SELECT * FROM '+table)),
              'Stored return differs from CSV '+table)
    groups=index((dict(r) for r in db.execute('SELECT * FROM group_review')),'identification_id',4128)
    check(groups.keys()==ids.keys(),'Projection coverage')
    for key,r in groups.items():
        check(r['opinion_id']==group[key]['whole_group_opinion'] and r['queue_position']==order.get(key),
              'Queue order or key error '+key)
        check(r['checked_records']==int(group[key]['individual_records_checked']) and
              r['specimen_count']==int(ids[key]['specimen_count']),'Group totals '+key)
        for k in p.RESEARCH:
            col='research_status' if k=='review_status' else k.replace('accepted_','proposed_')
            check((r[col] or '')==sheet[key][k],f'Research view mismatch {key}/{col}')
        if key in queue:
            check(int(queue[key]['restricted_records'])==r['restricted_records'] and
                  int(queue[key]['conflicts'])==r['conflict_count'],'Group scope counts '+key)
    return groups


def workbook_data(db,inputs,groups):
    ids,group,sheet,queue,order=inputs
    review=[]
    for key,orig in ids.items():
        r=groups[key]
        review.append({**orig,**sheet[key],'specimen_count':int(orig['specimen_count']),
            'type_count':int(orig['type_count']),'opinion_id':r['opinion_id'],'proposal_scope':r['scope_note'],
            'queue_position':order.get(key),'checked_records':r['checked_records'],
            'restricted_records':r['restricted_records']})
    related=defaultdict(list)
    for a,b in db.execute('SELECT opinion_a,opinion_b FROM conflicts ORDER BY conflict_id'):
        related[a].append(b)
        related[b].append(a)
    restricted=defaultdict(list)
    for op,sid,cat in db.execute('''SELECT m.opinion_id,m.specimen_id,e.catalogNumber FROM opinion_specimens m
                                    JOIN screening e USING(specimen_id) ORDER BY m.opinion_id,e.source_row'''):
        restricted[op].append((sid,cat))
    choices=[]
    for row in db.execute("""SELECT r.*,p.reference_id,p.citation,p.doi FROM proposal_review r
                JOIN opinion_references l ON l.opinion_id=r.opinion_id AND l.role='primary'
                JOIN publications p USING(reference_id)"""):
        r=dict(row)
        key,op=r['identification_id'],r['opinion_id']
        g=groups[key]
        original=ids[key]
        grouped=r['opinion_scope']=='Group'
        r.update(verbatimScientificName=original['verbatimScientificName'],
                 queue_position=order.get(key) if grouped else None,
                 priority=g['priority'].split(' · ',1)[-1] if grouped and g['priority'] else None,
                 identificationQualifier=original['identificationQualifier'],
                 museum_family=original['museum_family'],museum_order=original['museum_order'],
                 group_count=int(original['specimen_count']),type_count=int(original['type_count']),
                 catalogues=', '.join(cat for sid,cat in restricted[op]),
                 restricted_ids=', '.join(sid for sid,cat in restricted[op]),
                 related_opinions=', '.join(related[op]))
        choices.append(r)
    choices.sort(key=lambda r:({'Group':0,'Alternative':1,'Specimen only':2}[r['opinion_scope']],
                 r['queue_position'] or 9999,r['verbatimScientificName'],r['opinion_id']))
    check(len(choices)==5099 and choices[0]['identification_id']==next(iter(queue)),'Opinion ordering')
    first=list(islice(read_csv((ROOT/p.SPEC).open('rb')),16))
    ambiguous=list(read_csv((ROOT/p.AMBIG).open('rb')))
    for r in first+ambiguous:
        r['source_row']=int(r['source_row'])
    result=dict(header=[r['field'] for r in read_csv((ROOT/'source_columns.csv').open('rb'))],
                review=review,first=first,ambiguous=ambiguous,research=p.RESEARCH,gbif=p.GBIF_FIELDS,
                extra=EXTRAS,decisions=DECISION_FIELDS,
                choices=[[r[k] if r[k]!='' else None for k in DECISION_FIELDS] for r in choices])
    for records in [review,choices]:
        check(not any(isinstance(x,str) and (x.startswith('=') or len(x)>32767)
                      for r in records for x in r.values()),'Unsafe or oversized spreadsheet field')
    return result


def stage():
    STAGE.mkdir(exist_ok=True,parents=True)
    manifest=verify_inputs()
    original=phase1()
    sql=(ROOT/'scripts/b008.sql').read_text(encoding='utf-8')
    data=STAGE/'sqlite'
    data.mkdir(exist_ok=True)
    with zipfile.ZipFile(ARCHIVE) as z:
        inputs=read_return(z)
        for t in TABLES:
            (data/(t+'.csv')).write_bytes(z.read('sqlite/'+t+'.csv'))
        with closing(sqlite3.connect(original.as_uri()+'?mode=ro',uri=True)) as old, \
             closing(sqlite3.connect(CANDIDATE,uri=True)) as db:
            old.backup(db)
            db.execute('PRAGMA foreign_keys=ON')
            with db:
                db.executescript('BEGIN IMMEDIATE;\n'+sql)
                check(check_return.validate(db,data)==TABLES,'Research table sizes')
                insert_supplement(db,z,manifest,inputs)
            db.execute('VACUUM')
            print('Staged SQLite bytes',CANDIDATE.stat().st_size,flush=True)
            original_unchanged(db,original)
            groups=validate_research(db,z,inputs)
            result=workbook_data(db,inputs,groups)
    (STAGE/'workbook.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('Original data and all research fields verified. No curator decisions recorded.')


if __name__=='__main__':
    stage()
