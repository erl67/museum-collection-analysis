"""Assemble the B008 workbook, check the staged pair and optionally install it."""
from collections import Counter
from contextlib import closing
from datetime import date
import argparse
import hashlib
import json
import re
import shutil
import sqlite3
import xml.etree.ElementTree as ET
import zipfile

import prepare as p
import integrate_b008 as b
from prepare import check,digest
from verify import NS, VALUE, FORMULA, letter, sheet_rows, SCHEMA

SHEET='xl/worksheets/sheet1.xml'
TABS=['Specimens','Taxonomy Review','Ambiguous Records','Summary','Curator Review']


def assemble(stage=b.STAGE, output=b.BOOK):
    # Use Phase 1's verified, already assembled specimen block unchanged. The JS
    # writer supplies all other parts including the full table and style model.
    with zipfile.ZipFile(p.BOOK) as source, zipfile.ZipFile(stage/'layout.xlsx') as layout, \
         zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as dest:
        check(layout.read('xl/tables/table1.xml')==source.read('xl/tables/table1.xml'),'Specimen table changed')
        old,new=[ET.fromstring(z.read('xl/styles.xml')) for z in (source,layout)]
        used=set()
        for name in layout.namelist():
            if name!=SHEET:
                dest.writestr(name,layout.read(name))
        with source.open(SHEET) as src,dest.open(SHEET,'w') as out:
            tail=b''
            for block in iter(lambda:src.read(1024*1024),b''):
                out.write(block)
                used.update(int(m) for m in re.findall(rb' s="(\d+)"',tail+block))
                tail=block[-24:]
        for i in used:
            left,right=[x.find(NS+'cellXfs')[i] for x in (old,new)]
            check(ET.tostring(left)==ET.tostring(right),'Specimen cell style '+str(i))
            for field,table in [('fontId','fonts'),('fillId','fills'),('borderId','borders')]:
                ix=int(left.get(field,'0'))
                check(ET.tostring(old.find(NS+table)[ix])==ET.tostring(new.find(NS+table)[ix]),'Style changed '+field)
        print('Assembled workbook',output.stat().st_size,flush=True)


def hash_part(book,name):
    with book.open(name) as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def read_cells(cells):
    record={}
    for c in cells:
        addr=c.get('r')
        check(c.get('t') not in ('e','s','d'),'Cell error or coercion '+addr)
        v=c.findtext(VALUE,'')
        formula=c.findtext(FORMULA)
        if formula is not None:
            check(v!='' and '#REF!' not in formula,'Missing formula result '+addr)
        record[addr.rstrip('0123456789')]=(v,formula)
    return record


def compare_book(path,config,report,*,tabs=TABS):
    sheet_fx=Counter()
    with zipfile.ZipFile(p.BOOK) as previous,zipfile.ZipFile(path) as book:
        check(book.testzip() is None,'Workbook CRC')
        check([r.get('name') for r in ET.fromstring(book.read('xl/workbook.xml')).findall('.//'+NS+'sheet')]==tabs,
              'Sheet order')
        check(hash_part(previous,SHEET)==hash_part(book,SHEET),'Specimens changed')
        check(previous.read('xl/tables/table1.xml')==book.read('xl/tables/table1.xml'),'Specimens filter changed')
        sheet_fx['Specimens']=66463
        for idx,table,rows,keys in [(2,2,config['review'],SCHEMA['reviewKeys']+b.EXTRAS),
                                    (3,3,config['ambiguous'],SCHEMA['ambKeys']),
                                    (5,4,config['choices'],config['decisions'])]:
            gen=sheet_rows(book,idx)
            headers=read_cells(next(gen)[1])
            titles=[x[0] for x in headers.values()]
            check(len(set(titles))==len(titles)==len(keys),'Duplicate or missing headings')
            t=ET.fromstring(book.read('xl/tables/table'+str(table)+'.xml'))
            check(t.get('ref')==t.find(NS+'autoFilter').get('ref')==f'A1:{letter(len(keys))}{len(rows)+1}',
                  'Filter bounds '+tabs[idx-1])
            check(titles==[c.get('name') for c in t.find(NS+'tableColumns')],'Heading mismatch')
            if idx==2:
                check(titles[6:10]==['Proposed scientific name','Proposed genus','Proposed family','Proposed order'],
                      'Unexpected acceptance labels')
            if idx==5:
                expected_titles=['Decision','Notes'] if tabs[4]=='Decisions' else ['Curator decision','Curator notes']
                check(titles[3:5]==expected_titles,'Decision fields')
            for (n,cells),row in zip(gen,rows,strict=True):
                actual=read_cells(cells)
                expected=dict(zip(keys,row,strict=True)) if idx==5 else dict(row)
                formula={}
                if idx==2 and row['wiki_url']:
                    expected['wiki_level']=row['wiki_level']+' search'
                    formula['wiki_level']=(row['wiki_url'],expected['wiki_level'])
                if idx==3:
                    expected.update(catalogue_link=row['catalogNumber'],
                                    link_target='Paleo Atlas' if row['atlas_layer'] else 'GBIF fallback')
                    formula['catalogue_link']=(row['catalogue_url'],row['catalogNumber'])
                if idx==5:
                    expected['as_of']=(date.fromisoformat(expected['as_of'])-date(1899,12,30)).days
                    check(expected['curator_decision']=='Pending' and not expected['curator_notes'],'Decision found')
                if expected.get('doi'):
                    formula['doi']=('https://doi.org/'+expected['doi'],expected['doi'])
                for i,k in enumerate(keys,1):
                    value,fx=actual.get(letter(i),('',None))
                    wanted='' if expected[k] is None else str(expected[k])
                    if value!=wanted:
                        raise ValueError(f'{idx} {letter(i)}{n} {k}: {value[:90]!r} != {wanted[:90]!r}')
                    link='HYPERLINK("%s","%s")'%formula[k] if k in formula else None
                    check(fx==link,f'Link or formula mismatch {idx} {letter(i)}{n}')
                sheet_fx[tabs[idx-1]]+=len(formula)
        review=ET.fromstring(book.read('xl/worksheets/sheet5.xml'))
        dv=review.find(NS+'dataValidations')
        check(len(dv)==1 and dv[0].get('type')=='list' and dv[0].get('sqref')=='D2:D5100' and
              dv[0].findtext(NS+'formula1')=='"Pending,Approved,Declined,Deferred"','Decision list')
        def summary(z):
            spacers=(69,) if z==book and tabs[4]=='Decisions' else ()
            return {k+str(r):v for r,cells in sheet_rows(z,4,spacers=spacers) for k,v in read_cells(cells).items()}
        original=summary(previous)
        saved=summary(book)
        for addr,v in original.items():
            if 'Atlas Links' in tabs and addr in ('B38','B40','C51'):
                check(saved[addr][0]=={'B38':'Original links','B40':'Original GBIF links','C51':'Specimens preserves the original links. Atlas Links opens 19 records sharing 12 numbers. All records have cards.'}[addr],addr)
                continue
            if addr not in ('C3','C52'):
                check(saved[addr]==v,'Summary source changed '+addr)
        target={'C60':4128,'D60':66463,'D61':5084,'G56':4128,'H56':5099,
                'G60':4128,'H60':5099,'G61':0,'H61':0,'G6':4128,'C7':66463,'C8':126,'C11':0}
        for j,label in enumerate(['Proposed change','Needs review','Unresolved','No change'],56):
            target['C'+str(j)]=b.COUNTS[label]
            target['D'+str(j)]=sum(r['specimen_count'] for r in config['review'] if r['review_status']==label)
        for j in (57,58,59):
            target['G'+str(j)]=target['H'+str(j)]=0
        for addr,num in target.items():
            check(saved[addr][1] and float(saved[addr][0])==num,f'Bad summary {addr} {saved[addr]} vs {num}')
        sheet_fx['Summary']=sum(f is not None for v,f in saved.values())
        report.update(formula_counts=dict(sheet_fx),summary=target)
    print('All review fields, opinion links, decision cells, formulas, filters and original records verified.',flush=True)


def check_pair(database,book):
    b.verify_inputs()
    report={'snapshot':b.SNAPSHOT,'research_date':'2026-12-25','archive_sha256':b.EXPECTED,
            'source_sha256':p.SOURCE_HASH,'phase1_database_sha256':b.BASE['sha256'][p.DATABASE.name],
            'phase1_workbook_sha256':b.BASE['workbook_sha256'],'research_tables':b.TABLES,
            'group_assessments':b.COUNTS,'archive_payloads_verified':382}
    with closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as db,zipfile.ZipFile(b.ARCHIVE) as z:
        b.original_unchanged(db,b.phase1())
        inputs=b.read_return(z)
        groups=b.validate_research(db,z,inputs)
        config=b.workbook_data(db,inputs,groups)
        report.update(original_tables='All rows and original schema definitions match the validated Phase 1 database.',
                      sqlite_integrity='ok',foreign_key_errors=0,curator_decisions=0,approvals=0,
                      pending_opinions=len(config['choices']),catalogue_occurrences=sum(r['specimen_count'] for r in config['review']),
                      queue_groups=len(inputs[3]),scope=dict(Counter(r[5] for r in config['choices'])),
                      type_checks=dict(db.execute('SELECT kind,count(*) FROM type_checks GROUP BY kind')),
                      individual_checks=db.execute('SELECT count(*) FROM individual_checks').fetchone()[0])
    compare_book(book,config,report)
    report.update(database_sha256=digest(database),workbook_sha256=digest(book),
                  workbook=book.name,database=database.name,original_specimen_sheet='byte-identical',
                  review_fields_verified=len(config['review'])*len(p.RESEARCH),original_ambiguous_rows=126)
    return report


def install(report):
    # Only replace the original, fingerprinted, empty Phase 1 database.
    # Never reapply a batch to a live database or overwrite a returned workbook.
    check(not b.OUTPUT.exists() and not b.REPORT.exists(),'B008 is already present. Use --verify.')
    check(not list(p.DATABASE.parent.glob(p.DATABASE.name+'-*')),'Close the database before installing')
    check(digest(p.DATABASE)==report['phase1_database_sha256'],'Live database differs from Phase 1')
    with zipfile.ZipFile(p.ROOT/'transfer/CM_Mammal_Phase_1.zip') as sealed:
        check(hash_part(sealed,p.DATABASE.name)==digest(p.DATABASE),'Invalid database backup')
        check(hash_part(sealed,p.BOOK.relative_to(p.ROOT).as_posix())==digest(p.BOOK),'Invalid workbook backup')
    office=json.loads((b.STAGE/'office.json').read_bytes())
    check(office['workbook_sha256']==report['workbook_sha256'],'Stale office test')
    report['independent_read_only_recalculation']=office
    check(digest(b.CANDIDATE)==report['database_sha256'] and digest(b.BOOK)==report['workbook_sha256'],'Staging changed')
    # Create the workbook exclusively, then install via a same-volume atomic rename.
    with b.OUTPUT.open('xb') as dest,b.BOOK.open('rb') as src:
        shutil.copyfileobj(src,dest)
    check(digest(b.OUTPUT)==report['workbook_sha256'],'Copy mismatch')
    if digest(p.DATABASE)!=report['phase1_database_sha256'] or list(p.DATABASE.parent.glob(p.DATABASE.name+'-*')):
        raise RuntimeError('Database changed while copying the workbook')
    b.CANDIDATE.replace(p.DATABASE)
    p.json_write(b.REPORT,report)
    print('Installed validated B008 snapshot. No decisions applied.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    actions=ap.add_mutually_exclusive_group()
    actions.add_argument('--install',action='store_true',help='Install only after independent workbook testing')
    actions.add_argument('--verify',action='store_true',help='Read-only check of the pristine installed B008 outputs')
    args=ap.parse_args()
    if args.verify:
        result=check_pair(p.DATABASE,b.OUTPUT)
        saved=json.loads(b.REPORT.read_bytes())
        check(all(saved[k]==v for k,v in result.items()),'Installed validation report differs')
        print('Installed workbook and database match the validated pair.')
    elif args.install:
        install(check_pair(b.CANDIDATE,b.BOOK))
    else:
        b.verify_inputs()
        assemble()
        result=check_pair(b.CANDIDATE,b.BOOK)
        p.json_write(b.STAGE/'checks.json',result)
        print('Staged pair passed all checks.')
