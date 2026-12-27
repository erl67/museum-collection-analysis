"""Build a separate B009 workbook using the existing layout and verified specimen block."""
from collections import Counter
from contextlib import closing
import argparse
import hashlib
import json
import re
import sqlite3
import zipfile
import xml.etree.ElementTree as ET

import integrate_b008 as baseline
import research_b009 as batch
import verify_b008 as prior
from verify import NS, sheet_rows, letter
from research_b009 import require, display, digest

STAGE = batch.ROOT/'.work/B009/excel'
DB = batch.HERE/'CMVP-B009-evidence.sqlite'
BOOK = batch.BOOK.with_name('CM_Mammal_Taxonomy_Review_B009.xlsx')
TEMP = STAGE/BOOK.name
REPORT = batch.ROOT/'validation_B009.json'
TABS = prior.TABS[:4] + ['Decisions','Holotype Review']
KEYS = ('catalogNumber','verbatimScientificName','comparison','decision','notes','finding','proposed_follow_up',
        'reference_id','other_id','locator','preparations','verbatimLocality','formation','member','epoch','fieldNumber',
        'family','ord','queue_position','research_status','typeStatus','method','finding_id','specimen_id',
        'identification_id','baseline_opinion_id','related','citation','other_citation')
LINKS = {0:'catalogue_url',7:'url',8:'other_url'}


def readonly(path):
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    return closing(db)


def prepare():
    batch.original_state()
    with readonly(batch.DB) as b,zipfile.ZipFile(batch.OLD_ZIP) as z:
        inputs=baseline.read_return(z)
        groups=baseline.validate_research(b,z,inputs)
        config=baseline.workbook_data(b,inputs,groups)
        flags=batch.get_baseline(b)[1]
    # Only display wording in prior research text changes. Museum fields remain verbatim.
    for row in config['review']:
        for k in (*config['research'],'proposal_scope'):
            row[k]=display(row[k])
    for row in config['choices']:
        for k in ['nature_of_change','scope_note','evidence_summary']:
            j=config['decisions'].index(k)
            row[j]=display(row[j])
    with readonly(DB) as db:
        require(db.execute('PRAGMA integrity_check').fetchone()[0]=='ok' and not list(db.execute('PRAGMA foreign_key_check')), 'Evidence DB')
        q=db.execute("""SELECT v.*, d.curator_decision AS decision, NULL AS notes,d.method,
               g.museum_family AS family,g.museum_order AS ord,
               f.earliestEpochOrLowestSeries AS epoch, s.citation,
               c.reference_id AS other_id,c.url AS other_url,a.citation AS other_citation,
               (SELECT group_concat(specimen_id,', ') FROM
                   (SELECT specimen_id FROM b009_related_records x WHERE x.finding_id=v.finding_id ORDER BY specimen_id)) AS related
             FROM b009_review v JOIN b009_findings d USING(finding_id,specimen_id,identification_id,baseline_opinion_id)
             JOIN b009_groups g USING(identification_id,baseline_opinion_id)
             JOIN b009_flags f USING(specimen_id)
             JOIN b009_sources s ON s.reference_id=v.reference_id
             LEFT JOIN b009_citations c ON c.finding_id=v.finding_id AND c.role='Comparison'
             LEFT JOIN b009_sources a ON a.reference_id=c.reference_id
             ORDER BY v.queue_position,v.specimen_id""")
        rows=[dict(r) for r in q]
    ids={r['identification_id']:r['opinion_id'] for r in config['review']}
    require(len(rows)==179 and {r['specimen_id'] for r in rows}==set(flags),'Holotype coverage')
    for r in rows:
        flag=flags[r['specimen_id']]
        require(all(r[k]==flag[k] for k in ('identification_id','baseline_opinion_id','catalogNumber','catalogue_url',
                      'preparations','verbatimLocality','fieldNumber','typeStatus')),r['finding_id'])
        require(r['decision']=='Pending' and r['baseline_opinion_id']==ids[r['identification_id']],'Opinion link')
        require(all(not isinstance(r[k],str) or len(r[k])<32767 and not r[k].startswith('=') for k in KEYS),'Cell text')
        require(all(len(r[k] or '')<=255 for k in LINKS.values()),'Excel link length')
    config.update(holotypes=[[r[k] or None for k in KEYS] for r in rows],
                  urls=[{str(i):r[k] for i,k in LINKS.items() if r[k]} for r in rows])
    return config


def check_book(path,config):
    # The frozen workbook validation belongs to the batch report inside the ZIP.
    # Check the expanded local reader against the databases independently.
    from specimen_review import verify as verify_viewer, MARKER, OUT
    with zipfile.ZipFile(batch.ARCHIVE) as z:
        report_hash=hashlib.sha256(z.read('B009_review.html')).hexdigest()
    with OUT.open('rb') as f:
        expanded=MARKER.encode() in f.read(1024)
    if expanded:
        verify_viewer()
    else:
        require(digest(OUT)==report_hash,'B009 HTML report differs from its archive')
    report={'batch':'CMVP-B009','workbook':BOOK.name,'baseline_sha256':batch.BASE['workbook_sha256'],
            'database_sha256':digest(batch.DB),'evidence_sha256':digest(DB),
            'archive_sha256':digest(batch.ARCHIVE),'html_sha256':report_hash,
            'workbook_sha256':digest(path),'approved':0,'pending_opinions':5099,'pending_findings':179,
            'specimens':66463,'identifications':4128,'ambiguous':126,'original_specimen_sheet':'byte-identical'}
    prior.compare_book(path,config,report,tabs=TABS)
    with zipfile.ZipFile(path) as z:
        for i in range(1,7):
            with z.open(f'xl/worksheets/sheet{i}.xml') as f:
                head=f.read(1024)
            require(b'state="frozen"' in head and (b'ySplit="3"' if i==4 else b'ySplit="1"') in head,TABS[i-1])
            if i!=1:
                require(b'curator' not in z.read(f'xl/worksheets/sheet{i}.xml').lower(),'Wording '+TABS[i-1])
        t=ET.fromstring(z.read('xl/tables/table5.xml'))
        require(t.get('ref')==t.find(NS+'autoFilter').get('ref')==f'A1:{letter(len(KEYS))}180','Holotype filters')
        dv=ET.fromstring(z.read('xl/worksheets/sheet6.xml')).find(NS+'dataValidations')
        require(len(dv)==1 and dv[0].get('sqref')=='D2:D180' and
                dv[0].findtext(NS+'formula1')=='"Pending,Approved,Declined,Deferred"','Holotype decisions')
        it=sheet_rows(z,6)
        header=list(prior.read_cells(next(it)[1]).values())
        require([v[0] for v in header]==[c.get('name') for c in t.find(NS+'tableColumns')],'Holotype headers')
        for (n,cells),row,links in zip(it,config['holotypes'],config['urls'],strict=True):
            actual=prior.read_cells(cells)
            for j,v in enumerate(row):
                link=links.get(str(j))
                expected=('' if v is None else str(v), f'HYPERLINK("{link}","{v}")' if link else None)
                require(actual.get(letter(j+1),('',None))==expected,'Holotype cell '+letter(j+1)+str(n))
        counts=Counter(r[2] for r in config['holotypes'])
        saved={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in prior.read_cells(cells).items()}
        for n,state in enumerate(['Agreement','Partial match','Discrepancy','Needs review'],71):
            require(saved['B'+str(n)][0]==state and int(saved['C'+str(n)][0])==counts[state],'Summary '+state)
            require(int(saved['G'+str(n)][0])==(179 if n==71 else 0),'Pending totals')
        require(int(saved['C75'][0])==179 and int(saved['G75'][0])==179,'Summary total')
        report.update(holotype_results=counts,holotype_groups=len({r[24] for r in config['holotypes']}),
                      specimen_links=179,source_links=sum(map(len,config['urls']))-179,
                      filters_and_frozen_headers=True,holotype_cells_checked=179*len(KEYS))
        report['formula_counts'][TABS[5]]=sum(map(len,config['urls']))
    batch.original_state()
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('step',choices=['prepare','assemble','verify'])
    step=parser.parse_args().step
    STAGE.mkdir(parents=True,exist_ok=True)
    cfg=prepare()
    if step=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
        print('Built inputs for',len(cfg['holotypes']),'documentary checks.')
    elif step=='assemble':
        require(not BOOK.exists(),'B009 already exists. Preserve decisions and use a new output version.')
        prior.assemble(STAGE,TEMP)
        result=check_book(TEMP,cfg)
        TEMP.rename(BOOK)
        batch.write_json(REPORT,result)
        print('Verified',BOOK)
    else:
        require(check_book(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Validation summary changed')
        print('Workbook and B009 checks passed.')
