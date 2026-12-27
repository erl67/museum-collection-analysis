"""Read-only checks for Phase 1, including every raw value, group, URL, and formula cache."""
from __future__ import annotations
import argparse, csv, json, re, sqlite3, zipfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import xml.etree.ElementTree as ET
import prepare as p
from prepare import ROOT, WORK, BOOK, check, digest

NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
CELL=NS+'c'
ROW=NS+'row'
VALUE=NS+'v'
FORMULA=NS+'f'
METRICS=json.loads((ROOT/'summary.json').read_bytes())
SCHEMA=json.loads((ROOT/'workbook_columns.json').read_bytes())


def inputs(filename):
    with (ROOT/filename).open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f,strict=True)


def verify_tables(source,atlas,result):
    check(digest(source)==p.SOURCE_HASH==METRICS['source_sha256'],'Source changed')
    db=sqlite3.connect(p.DATABASE.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    check(db.execute('PRAGMA integrity_check').fetchone()[0]=='ok','Failed SQLite integrity check')
    check(not db.execute('PRAGMA foreign_key_check').fetchall(),'Broken foreign keys')
    for t in p.RETURN:
        check(db.execute(f'SELECT count(*) FROM {t}').fetchone()[0]==0,'Findings present in research table')
        with (ROOT/'return_templates'/f'{t}.csv').open(encoding='utf-8-sig',newline='') as f:
            check(list(csv.reader(f))==[[r[1] for r in db.execute(f'PRAGMA table_info({t})')]],'Bad return header')
    cards=p.atlas_index(atlas/'dist/data')
    precise=atlas/'.local/atlas-precise/data'
    if precise.exists():
        check(p.atlas_index(precise)==cards,'Precise Atlas identity mismatch')
    src=db.execute('SELECT * FROM source_records ORDER BY source_row')
    columns=[c[0] for c in src.description][1:]
    profile=list(inputs('source_columns.csv'))
    check(len(columns)==231 and [r['field'] for r in profile]==columns,'Wrong column order')
    check([[str(v) for v in r] for r in db.execute('SELECT * FROM source_columns ORDER BY position')]==
          [list(r.values()) for r in profile],'Column profile differs')
    records={}
    counts=Counter()
    ledger=db.execute('SELECT * FROM screening ORDER BY source_row')
    allids=set()
    for (i,r),summary,dbrow in zip(p.records(source),inputs('screening.csv'),ledger,strict=True):
        check(list(r)==columns,'Wrong source column order')
        check(list(summary.values())==[str(v) for v in dbrow],f'Ledger mismatch at {i}')
        check(int(summary['source_row'])==i and all(r[k]==summary[k] for k in ['gbifID','occurrenceID','catalogNumber']),
              'Wrong screening identifiers')
        k=summary['specimen_id']
        check(k=='CMVP-'+r['gbifID'] and k not in allids,'Unstable or duplicate specimen ID')
        allids.add(k)
        top=r['higherClassification'].split('|')[0].strip().upper()
        check((summary['museum_class'],summary['gbif_class'])==(top,r['class']),'Wrong class')
        state=summary['disposition']
        counts[state]+=1
        check((state=='included')==(top=='MAMMALIA' and r['class'] in ('Mammalia','')),'Inclusion rule broken')
        check((state,summary['reason'])==p.screen(r),'Screening reason mismatch')
        if state=='excluded':
            check('MAMM' not in r['higherClassification'].upper() and r['class']!='Mammalia','Mammal signal lost')
        else:
            row=next(src)
            check(row[0]==i and row[1:]==tuple(r.values()),f'Original values differ in SQLite row {i}')
            records[i]=(state,k,tuple(r.values()))
    check(next(src,None) is None,'Unexpected database source row')
    check(counts==METRICS['count']==dict(included=66463,excluded=17720,ambiguous=126),'Partition totals')
    check(len(allids)==84309,'Source row count')
    result['source_rows']=len(allids)
    result['dispositions']=dict(counts)
    result['raw_columns_checked']=len(columns)
    indices={r['identification_id']:r for r in inputs(p.REVIEW)}
    check(len(indices)==sum(1 for _ in inputs(p.REVIEW))==4128,'Identification count')
    all_keys=set()
    wiki=Counter()
    for row in db.execute('SELECT * FROM identification_counts'):
        item=indices[row['identification_id']]
        check(all(str(row[k])==item[k] for k in row.keys()),'Identification differs between CSV and database')
        key=tuple(item[k] for k in p.ORIGINAL)
        all_keys.add(key)
        check(not any(item[c] for c in p.RESEARCH),'Nonblank research field')
        check(p.original_id(item)==item['identification_id'],'Wrong grouping ID')
        level=item['wiki_level']
        query=item['wiki_query']
        if level:
            url=urlsplit(item['wiki_url'])
            check((url.scheme,url.netloc,url.path,url.fragment)==('https','en.wikipedia.org','/wiki/Special:Search','')
                  and parse_qs(url.query)=={'search':[query]},'Incorrect Wikipedia search')
            if level=='Species':
                check(query==item['name_genus']+' '+item['name_epithet'] and
                      all(word in item['verbatimScientificName'].split() for word in query.split()),'Species query')
            elif level=='Genus':
                check(query==item['name_genus']==item['verbatimScientificName'].split()[0],'Genus query')
            else:
                check(level in ('Higher','Name') and query==item['verbatimScientificName'],'Other query')
        else:
            check(not item['wiki_url'] and not item['verbatimScientificName'] and not query,'Missing Wikipedia query')
        wiki[level or '(blank)']+=1
    check(len(all_keys)==len(indices) and wiki==METRICS['links'],'Group or Wikipedia counts')
    result['unique_original_identifications']=len(all_keys)
    result['distinct_nonblank_names']=len({r['verbatimScientificName'] for r in indices.values()}-{''})
    result['wikipedia']=dict(wiki)
    by_id=Counter()
    by_type=Counter()
    links=Counter()
    exceptions=set()
    for part,filename,t in [('included',p.SPEC,'specimens'),('ambiguous',p.AMBIG,'ambiguous_records')]:
        raw={r['specimen_id']:dict(r) for r in db.execute('SELECT * FROM '+t)}
        blank=Counter()
        check(len(raw)==counts[part],'Missing specimens')
        for r in inputs(filename):
            i=int(r['source_row'])
            state,sid,original=records.pop(i)
            check(list(r)[:231]==columns and tuple(r[k] for k in columns)==original,f'CSV raw mismatch at {i}')
            blank.update(k for k in columns if r[k]=='')
            check(state==part and sid==r['specimen_id'],'CSV partition')
            check(all(r[k]==v for k,v in raw.pop(sid).items()),'SQLite link differs')
            iid=p.original_id(r)
            if part=='included':
                check(iid==r['identification_id'] and all(r[k]==indices[iid][k] for k in p.ORIGINAL+p.GBIF_FIELDS),'Bad ID relationship')
                by_id[iid]+=1
                by_type[iid]+=bool(r['typeStatus'])
            else:
                check(iid==r['candidate_id'] and r['reason'] and r['detail'] and iid not in indices,'Invalid candidate')
            u=urlsplit(r['catalogue_url'])
            check(u.scheme=='https' and not u.fragment,'Invalid link')
            if r['gbifID'] in cards:
                number,layer=cards[r['gbifID']]
                check(u.netloc=='cmbirds.org' and u.path=='/atlas/paleo' and
                      number==r['catalogNumber'] and layer==r['atlas_layer'] and
                      parse_qs(u.query)=={'layer':[layer],'record':[number]},f'Wrong Atlas target {i}')
                links[part+'_atlas']+=1
            else:
                check(r['catalogue_url']==p.GBIF+r['gbifID'] and r['atlas_layer']=='','Wrong fallback')
                exceptions.add(sid)
                links[part+'_gbif']+=1
        check(not raw,'Unmatched specimens')
        check(all(int(col[part+'_blank'])==blank[col['field']] for col in profile),'Missing field counts')
    check(not records and sum(by_id.values())==66463,'Coverage gap')
    check(all(int(r['specimen_count'])==by_id[k]>0 and int(r['type_count'])==by_type[k] for k,r in indices.items()),
          'Review totals do not reconcile')
    check({r['specimen_id'] for r in inputs('atlas_exceptions.csv')}==exceptions and len(exceptions)==18,'Atlas exceptions')
    check(sum(by_type.values())==336,'Holotype count')
    result['catalogue_destinations']=dict(links)
    result['sqlite_integrity']='ok'
    result['raw_values_compared_per_format']=len(columns)*(counts['included']+counts['ambiguous'])
    result['research_fields_blank']=len(p.RESEARCH)*len(indices)
    result['unmatched_source_rows']=len(records)
    db.close()
    print('Source, SQLite, CSV, Atlas and grouping checks passed',flush=True)
    return indices


def letter(i):
    return '' if i==0 else letter((i-1)//26)+chr((i-1)%26+65)


def sheet_rows(book,index,*,spacers=()):
    path='xl/worksheets/sheet'+str(index)+'.xml'
    allowed='sheetPr dimension sheetViews sheetFormatPr cols sheetData autoFilter mergeCells conditionalFormatting dataValidations hyperlinks printOptions pageMargins pageSetup drawing tableParts'.split()
    stack=[]
    prev=-1
    seen=[]
    expected=1
    with book.open(path) as f:
        for event,el in ET.iterparse(f,events=('start','end')):
            if event=='start':
                if len(stack)==1:
                    local=el.tag.split('}')[-1]
                    check(local in allowed and allowed.index(local)>=prev,'Worksheet element order '+local)
                    check(local=='conditionalFormatting' or local not in seen,'Duplicate element '+local)
                    seen.append(local)
                    prev=allowed.index(local)
                stack.append(el)
                continue
            if el.tag==NS+'sheetView':
                pane=el.findall(NS+'pane')
                check(len(pane)==1 and pane[0].get('state')=='frozen' and
                      pane[0].get('topLeftCell')==('A4' if index==4 else 'C2'),'Incorrect freeze panes')
            if el.tag==ROW:
                rowid=int(el.get('r'))
                # Excel writers omit empty spacer rows on the summary. Data rows stay contiguous.
                if index==4 and expected in spacers and rowid==expected+1:
                    expected=rowid
                check(rowid==expected,'Nonsequential worksheet row')
                yield rowid,el
                stack[-2].remove(el)
                el.clear()
                expected+=1
            stack.pop()
    check('sheetViews' in seen and 'sheetData' in seen,'Missing XML data')


def verify_book(indices,result):
    formulas=Counter()
    with zipfile.ZipFile(BOOK) as z:
        check(z.testzip() is None,'Workbook CRC error')
        names=[r.get('name') for r in ET.fromstring(z.read('xl/workbook.xml')).findall('.//'+NS+'sheet')]
        check(names==['Specimens','Taxonomy Review','Ambiguous Records','Summary'],'Sheet order')
        for idx,filename,field,count in [(1,p.SPEC,'specKeys',66463),(2,p.REVIEW,'reviewKeys',4128),(3,p.AMBIG,'ambKeys',126)]:
            keys=SCHEMA[field]
            table=ET.fromstring(z.read('xl/tables/table'+str(idx)+'.xml'))
            filters=table.find(NS+'autoFilter')
            check(filters.get('ref')==table.get('ref')==f'A1:{letter(len(keys))}{count+1}','Table filter bounds')
            titles=[c.get('name') for c in table.find(NS+'tableColumns')]
            check(len(titles)==len(set(t.casefold() for t in titles))==len(keys),'Duplicate headers')
            letters=[letter(i+1) for i in range(len(keys))]
            gen=sheet_rows(z,idx)
            _,headers=next(gen)
            check([c.findtext(VALUE,'') for c in headers]==titles,'Table headings')
            if idx!=2:
                check(set(pf['field'] for pf in inputs('source_columns.csv'))<=set(titles),'Missing original columns')
            checked=0
            for (j,cells),r in zip(gen,inputs(filename),strict=True):
                checked+=1
                ref=str(j)
                if idx==2:
                    label=r['wiki_level']+' search' if r['wiki_url'] else ''
                    url=r['wiki_url']
                    r['wiki_level']=label
                    fcol='E'
                else:
                    if idx==1:
                        data=indices[r['identification_id']]
                        for k in ('name_genus','name_epithet','museum_family','museum_order','third_epithet','name_form'):
                            r[k]=data[k]
                    label=r['catalogNumber']
                    r['catalogue_link']=label
                    r['link_target']='Paleo Atlas' if r['atlas_layer'] else 'GBIF fallback'
                    url=r['catalogue_url']
                    fcol='A'
                expected=[r[k] for k in keys]
                values=['']*len(keys)
                fx={}
                for i,cell in enumerate(cells):
                    addr=cell.attrib['r']
                    col=i if addr==letters[i]+ref else letters.index(addr[:-len(ref)])
                    if addr!=letters[col]+ref or cell.get('t') in ('e','s','d'):
                        raise ValueError('Invalid cell or coercion '+str(idx)+':'+addr)
                    values[col]=cell.findtext(VALUE,'')
                    if (formula:=cell.findtext(FORMULA)) is not None:
                        fx[addr]=formula
                if values!=expected:
                    q=next(i for i,(x,y) in enumerate(zip(values,expected)) if x!=y)
                    raise ValueError(f'{names[idx-1]} {letters[q]}{j} {keys[q]} {values[q]!r} != {expected[q]!r}')
                wanted={fcol+ref:f'HYPERLINK("{url}","{label}")'} if url else {}
                check(fx==wanted,f'Broken hyperlink or unexpected formula {idx}/{j}')
                formulas[names[idx-1]]+=len(fx)
            check(checked==count,'Worksheet size')
            print(names[idx-1],checked,'rows match exactly',flush=True)
        summary={}
        for row,cells in sheet_rows(z,4):
            for cell in cells:
                check(cell.get('t')!='e','Summary error '+cell.get('r'))
                summary[cell.get('r')]=cell.findtext(VALUE,'')
                if cell.find(FORMULA) is not None:
                    check(summary[cell.get('r')]!='' and '#REF!' not in cell.findtext(FORMULA),'Missing result')
                    formulas['Summary']+=1
        for k,v in {'C6':84309,'C7':66463,'C8':126,'C9':17720,'C10':84309,'C11':0,
                    'G6':4128,'G7':3448,'G8':66456,'G9':336,'G10':231,'G11':603,
                    'C25':66463,'D25':4128,'G25':66463,'H25':4128,'C35':126,'C39':66445,'C40':18,'C41':66463}.items():
            check(float(summary[k])==v,'Incorrect Summary '+k)
        for fld,cols,stop in [('rank','BCD',25),('form','FGH',24)]:
            for row in range(14,stop):
                label=summary[cols[0]+str(row)]
                for i,t in enumerate(['_specimens','_ids'],1):
                    check(int(summary[cols[i]+str(row)])==METRICS[fld+t][label],f'Summary {label}')
        for j in range(28,35):
            check(int(summary['C'+str(j)])==METRICS['reasons']['ambiguous'][summary['D'+str(j)]],'Reason counts')
        for j in range(28,37):
            check(int(summary['G'+str(j)])==METRICS['blank'][summary['F'+str(j)]],'Blank counts')
    result['formula_counts']=dict(formulas)
    result['worksheet_validation']='All data rows, cached link labels, destinations, counts, table filters and panes verified.'
    print('Summary and workbook checks passed',flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--source',type=Path,default=p.SOURCE)
    a.add_argument('--atlas',type=Path,default=p.ATLAS)
    a.add_argument('--data-only',action='store_true')
    args=a.parse_args()
    report={'source_sha256':p.SOURCE_HASH}
    ids=verify_tables(args.source,args.atlas,report)
    if not args.data_only:
        verify_book(ids,report)
        report['workbook_sha256']=digest(BOOK)
        report['sha256']={f:digest(ROOT/f) for f in [p.SPEC,p.AMBIG,p.REVIEW,p.DATABASE.name,'screening.csv','source_columns.csv','summary.json','atlas_exceptions.csv']}
        if (WORK/'browser.json').is_file():
            cases=json.loads((WORK/'browser.json').read_bytes())['tested']
            check(cases==json.loads((WORK/'workbook.json').read_bytes())['sample_links'],'Stale browser report')
            report['loopback_card_tests']=cases
        if (WORK/'office.json').is_file():
            tests=json.loads((WORK/'office.json').read_bytes())
            if tests.get('workbook_sha256')==report['workbook_sha256']:
                report['libreoffice_read_only']=tests
        p.json_write(ROOT/'validation.json',report)
