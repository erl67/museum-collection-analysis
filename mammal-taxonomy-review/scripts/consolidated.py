"""Build the linked comparison indexes for the existing mammal workbook.

Read the saved B026 decision ledger and the offline browser export. Only
workbook.mjs authors Excel cells. Assembly uses the same verified specimen
block as the historical workbooks. No database is opened for writing.
"""
import base64
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import zipfile
from xml.etree import ElementTree as ET

import workbook_b026 as source
from verify import NS, sheet_rows, letter
from verify_b008 import read_cells, assemble, hash_part

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.work/consolidated'
HTML = ROOT / 'review/index.html'
OUTPUT = source.BOOK.with_name(source.BOOK.stem + '_Consolidated.xlsx')
REPORT = ROOT / 'validation_consolidated.json'
NEW = ['Review guide', 'Consolidated findings', 'Proposed changes', 'Finding details', 'References', 'Specimen finder']
BATCH = json.loads(source.REPORT.read_text('utf8'))


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inputs():
    assert sha(source.BOOK) == BATCH['workbook_sha256'], 'Reconcile any changed B026 decisions before building'
    bundle = json.loads((WORK/'comparisons.json').read_text('utf8'))
    assert sha(HTML) == bundle['reader'], 'Export the current standalone comparisons again'
    packed = HTML.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    return bundle, json.loads(gzip.decompress(base64.b64decode(packed)))


def ledger():
    owners = {}
    with zipfile.ZipFile(source.BOOK) as book:
        for sheet, title in enumerate(source.TABS, 1):
            if sheet < 5 or sheet in [25,29]:
                continue
            column = {6:'W', 7:'X', 8:'O', 30:'V', 31:'V'}.get(sheet,'U')
            records = sheet_rows(book,sheet)
            headings = read_cells(next(records)[1])
            assert headings['D'][0]=='Decision' and headings[column][0].endswith(' ID')
            for n, cells in records:
                rec = read_cells(cells)
                key = rec[column][0]
                assert key and key not in owners and rec['D'][0]=='Pending' and not rec.get('E',('',))[0]
                owners[key] = dict(sheet=title, column=column, row=n, decision=rec['D'][0])
    return owners


def join(items, sep='\n'):
    return sep.join(dict.fromkeys(x.strip() for x in items if x and x.strip()))


def prepare():
    bundle,d = inputs()
    owners = ledger()
    rows = d['rows']
    groups = d['groups']
    current = {**d['familyStudy']['records'], **d['conflictReview']}
    counts = Counter(r[2] for r in rows)
    def label(row):
        return row[2] + (' / '+row[0][5:] if counts[row[2]]>1 else '')
    indexed, proposals, details, references, finder = [], {}, [], [], {}
    seen, visits, subjects = set(), Counter(), 0
    for comp in bundle['comparisons']:
        items, studies, works = comp['items'], comp['findings'], comp['works']
        first = rows[items[0][0]]
        sid,gi,cat = first[:3]
        g = groups[gi]
        gid = g['id']
        original = join([g['name'] or g['label'],g['qualifier']], ' · ')
        key = 'CM '+label(first)+(f' + {len(items)-1:,}' if len(items)>1 else '')
        assert key not in seen
        seen.add(key)
        for j,href in items:
            row = rows[j]
            assert row[1]==gi and row[0] not in finder and href.startswith('?record=')
            finder[row[0]]=[label(row),key,original,row[0][5:]]
        person = current.get(sid,{})
        specific = bool(person.get('proposed'))
        ranked = [k for k in d['changeLevels'] if k in d['changes'].get(gid,{})]
        if specific:
            assert len(items)==1 and not ranked
            ranked = ['Genus'] if person['level']=='Genus' else ['Genus','Species']
        assert comp['level']==('Change level'+' · '.join(ranked)+('Specimen only' if specific else '') if ranked else '—')
        delta = [v for f in studies for v in f['changes']]
        assert bool(delta)==bool(ranked), (key,delta,ranked)
        if specific:
            assert len(delta)==1 and delta[0][2]==person['proposed']
        elif ranked:
            assert delta==[[k,d['changes'][gid][k][0] or 'Not recorded',d['changes'][gid][k][1]] for k in ranked], (key,delta)
        def owner(f):
            kind, topic = f['kind'].strip().split(' ')[-1],f['topic']
            if f.get('key'):
                return f['key']
            if kind=='trace-study' or topic in ['Tooth measurements','Tooth position','Published figures','Accession 4985','Cast source']:
                return 'TR-'+sid[5:]
            if kind=='conflict-study':
                return 'CR-'+sid[5:]
            if kind=='family-study':
                return 'FS-'+sid[5:] if len(items)==1 and sid in d['familyStudy']['records'] else 'FG-'+gid[4:]
            if topic=='Holotype':
                return d['cases'][sid]['id']
            if topic=='Rock unit':
                return d['followups'][sid]['id']
            if kind=='specific-opinion':
                return next(limited,None)
            if kind=='name-study' or topic=='Name review':
                return g['opinion']
            return None
        limited = iter(d['individual'].get(sid,{}).get('limited',[]))
        def summary(f):
            return join([f['topic'],f['status']], ' · ')
        def narrative(f):
            return join([txt for typ,txt in f['paragraphs'] if typ not in ('next-step','implication')])
        def action(f):
            return join([txt for typ,txt in f['paragraphs'] if typ in ('next-step','implication')])
        def delta_text(changes):
            return join(f'{rank} · {old} → {new}' for rank,old,new in changes)
        primary = next((f for f in studies if f['topic']=='Name review'),None)
        name_status = primary['status'] if primary else 'Group · '+g['status']
        level = join(ranked,' · ')
        extra = [f for f in studies if f!=primary]
        head = primary or studies[0]
        # One row per approval no matter how many ranks, comparisons, or
        # supporting papers it covers. Retain all the other comparison keys.
        pid = None
        if ranked:
            assert primary and primary['changes']==delta
            pid = owner(primary)
            if specific:
                assert owners[pid]['sheet']==('Conflict Review' if sid in d['conflictReview'] else 'Family Specimens')
            else:
                assert pid==g['opinion'] and owners[pid]['sheet']=='Decisions'
            proposed_name = person['proposed'] if specific else d['opinions'][g['opinion']].get('name')
            if not specific and (not set(ranked).intersection(['Genus','Species','Subspecies']) or proposed_name==g['name']):
                proposed_name = ''
            main = [original,key,'Specimen only' if specific else 'Group',1 if specific else g['n'],level,
                    join(f'{rank} · {before}' for rank,before,_ in delta),join(f'{rank} · {after}' for rank,_,after in delta),
                    owners[pid]['decision'],owners[pid]['sheet'],proposed_name,narrative(primary),join(primary['cites'],' '),
                    primary['scope'],gid,pid]
            if pid not in proposals:
                proposals[pid] = main
            else:
                assert main[2:9]==proposals[pid][2:9] and main[13:]==proposals[pid][13:]
            visits[pid]+=len(items)
        indexed.append([key,original,len(items),name_status,level,delta_text(delta),
                        join(summary(f) for f in extra),f'{len(works)} source'+('s' if len(works)!=1 else ''),
                        narrative(head),join(action(f) for f in studies),comp['related'],gid,pid,g['opinion']])
        # Preserve each visible section, with history kept apart from current
        # findings. References share the same numbering even in the history.
        for phase,sections in [('Current',studies),('History',comp['history'])]:
            for f in sections:
                oid = owner(f)
                if oid:
                    assert oid in owners,(key,f['topic'],oid)
                subjects += len(f['cites'])
                assert set(f['cites'])<={w['number'] for w in works}
                extras = join(join([name,*values]) for name,values in f['detail'])
                details.append([key,f['topic'],phase,f['status'],narrative(f),action(f),join(f['cites'],' '),
                                owners[oid]['sheet'] if oid else '',f['scope'],delta_text(f['changes']),extras,oid,gid])
        for i,work in enumerate(works,1):
            assert work['number']==f'[{i}]'
            marks = work['mentions']
            assert marks and len(work['links'])<=7
            tags = {code: (f'Link {n}' if len(work['links'])>1 else '') for n,(_,url,code) in enumerate(work['links'],1)}
            loc = join(join([tags.get(code),note], ' · ') for note,code in work['notes'] if note not in (work['author'],work['title']))
            use = join([('History · ' if old else '')+topic for old,topic,_,_ in marks if topic])
            links = [[text,url]for text,url,_ in work['links']]
            assert all(url.startswith(('https://','http://')) and len(url)<=255 for _,url in links)
            links += [None]*(7-len(links))
            refs = [key,work['number'],join([work['author'],work['title']]),*links[:2],use,loc,*links[2:],
                    'History only' if all(m[0] for m in marks) else 'Current and history' if any(m[0] for m in marks) else 'Current']
            references.append(refs)
    assert len(finder)==len(rows)==66463 and len(set(x[0] for x in finder.values()))==len(rows)
    assert len(proposals)==610 and sum(visits.values())==5683 and all(x[3]==visits[k] for k,x in proposals.items())
    assert len(references)==bundle['works'] and subjects==bundle['markers'] and len(indexed)==7374
    assert len({r[11]for r in indexed})==4128
    data = dict(index=indexed,proposals=list(proposals.values()),details=details,refs=references,
                finder=[finder[r[0]]for r in rows],owners=owners)
    print('Validated comparison indexes', {k:len(v) for k,v in data.items()}, 'markers',subjects)
    (WORK/'tables.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    # Use the last completed version's inputs in a separate workspace.
    cfg = source.STAGE/'workbook.json'
    if cfg.exists():
        shutil.copyfile(cfg,WORK/'workbook.json')
    else:
        (WORK/'workbook.json').write_text(json.dumps(source.prepare(),ensure_ascii=False,separators=(',',':')),encoding='utf8')


def museum_matches(book, data):
    # Compare all source values by occurrence. The page and Specimens are
    # sorted differently, and seven catalogue numbers occur more than once.
    raw = {r[0]:r for r in data['rows']}
    records = sheet_rows(book,1)
    cols = {cell[0]:k for k,cell in read_cells(next(records)[1]).items()}
    names = {'typeStatus':'type','preparations':'prep','verbatimLocality':'locality','group':'rock',
             'formation':'formation','member':'member','bed':'bed','recordedBy':'person',
             'verbatimEventDate':'date','fieldNumber':'field','earliestEpochOrLowestSeries':'epoch',
             'earliestEraOrLowestErathem':'era','earliestPeriodOrLowestSystem':'period',
             'earliestAgeOrLowestStage':'stage','identificationRemarks':'idNote','identifiedBy':'identified',
             'occurrenceRemarks':'note','eventDate':'event','dateIdentified':'dateId'}
    positions={k:data['keys'].index(v)for k,v in names.items()}
    for _,cells in records:
        row=read_cells(cells)
        sid=row['W'][0]
        rec=raw.pop(sid)
        group=data['groups'][rec[1]]
        expected={'catalogNumber':rec[2],'gbifID':sid[5:],'Identification ID':group['id'],
                  'verbatimScientificName':group['name'],'higherClassification':group['classification'],
                  'identificationQualifier':group['qualifier']}
        expected.update({k:data['strings'][rec[v]]for k,v in positions.items()})
        for k,v in expected.items():
            assert row.get(cols[k],('',))[0]==v,(sid,k)
    assert not raw
    return list(expected)


def workbook_report(path):
    bundle,d = inputs()
    model=json.loads((WORK/'tables.json').read_text('utf8'))
    assert model['owners']==ledger()
    stats = {'base_workbook_sha256':sha(source.BOOK),'reader_sha256':bundle['reader'],
             'workbook':OUTPUT.name,'workbook_sha256':sha(path)}
    keys=['index','proposals','details','refs','finder']
    tables={k:len(model[k]) for k in keys}
    tables.update(current_findings=sum(x[2]=='Current' for x in model['details']),
                  history=sum(x[2]=='History' for x in model['details']),
                  pending_decisions=len(model['owners']),approved_decisions=0,
                  records_with_rank_proposals=sum(r[3]for r in model['proposals']),
                  group_proposals=sum(r[2]=='Group' for r in model['proposals']),
                  specimen_proposals=sum(r[2]=='Specimen only' for r in model['proposals']),
                  source_links=sum(isinstance(v,list)for r in model['refs']for v in r),
                  citation_markers=bundle['markers'],unlinked_references=sum(not r[3]for r in model['refs']))
    stats['counts']=tables
    tabs=source.TABS[:1]+NEW+source.TABS[1:]
    def xml(z,slot):
        return z.read(f'xl/worksheets/sheet{slot}.xml')
    def sheet_names(z):
        return [t.get('name') for t in ET.fromstring(z.read('xl/workbook.xml')).find(NS+'sheets')]
    class Part:
        def __init__(self,z,idx):
            self.z=z
            self.idx=idx
        def open(self,_):
            return self.z.open(f'xl/worksheets/sheet{self.idx}.xml')
    with zipfile.ZipFile(path) as z, zipfile.ZipFile(source.BOOK) as previous:
        assert z.testzip() is None and sheet_names(z)==tabs and sheet_names(previous)==source.TABS
        for name in ['xl/worksheets/sheet1.xml','xl/tables/table1.xml']:
            assert hash_part(z,name)==hash_part(previous,name),name
        stats['specimens_sha256']=hash_part(z,'xl/worksheets/sheet1.xml')
        stats['reader_fields_checked']=museum_matches(z,d)
        # Ignore the random relationship handle assigned to each table.
        def normal(part):
            return re.sub(rb'r:id="[^"]+"',b'r:id=""',part)
        for oldpos,title in enumerate(source.TABS[1:],2):
            now=tabs.index(title)+1
            oldxml,newxml=xml(previous,oldpos),xml(z,now)
            if normal(oldxml)==normal(newxml):
                continue
            # The layout can assign different style indexes, especially when
            # the runtime version changes. Check values, formulas and controls.
            spacers=(69,) if oldpos==4 else ()
            for old,new in zip(sheet_rows(previous,oldpos,spacers=spacers),
                               sheet_rows(Part(z,now),oldpos,spacers=spacers),strict=True):
                assert old[0]==new[0] and read_cells(old[1])==read_cells(new[1]),(title,old[0])
            for el in ['dataValidations','sheetViews','cols','mergeCells','sheetPr']:
                def piece(part):
                    return [ET.tostring(x) for x in ET.fromstring(part).findall(NS+el)]
                assert piece(oldxml)==piece(newxml),(title,el)
            assert oldxml.count(b'<x:conditionalFormatting ')==newxml.count(b'<x:conditionalFormatting '),title
        stats['unchanged_worksheets']=len(source.TABS)
        print('Confirmed all earlier sheets and decisions',flush=True)
        def tables_in(book):
            return {t.get('name'):t for t in (ET.fromstring(book.read(n)) for n in book.namelist() if n.startswith('xl/tables/') and n.endswith('.xml'))}
        filtered=tables_in(z)
        for name,t in tables_in(previous).items():
            u=filtered[name]
            assert t.get('ref')==u.get('ref')==u.find(NS+'autoFilter').get('ref')
            assert [x.get('name') for x in t.find(NS+'tableColumns')]==[x.get('name') for x in u.find(NS+'tableColumns')]
        assert len(filtered)==35
        page=ET.fromstring(xml(z,2))
        assert page.find('.//'+NS+'pane').get('topLeftCell')=='A3'
        summary={k+str(row.get('r')):v for row in page.find(NS+'sheetData')for k,v in read_cells(row).items()}
        for address,value in dict(A4=66463,B4=7374,C4=610,D4=5683,E4=610,C6='CM 12048',D6='Open findings',E6='Open sources').items():
            actual,formula=summary[address]
            assert formula and actual==str(value),(address,value,actual,formula)
        assert summary['B6'][0]=='12048'
        for actual,formula in summary.values():
            if formula and formula.startswith('HYPERLINK('):
                assert any("#'"+x+"'!A1" in formula for x in tabs),formula
        targets={'refs':{r[0] for r in model['refs']},'details':{r[0] for r in model['details']},
                 'index':{r[0] for r in model['index']},'proposals':{r[14]for r in model['proposals']}}
        assert targets['index']==targets['refs']==targets['details']=={r[1]for r in model['finder']}
        assert targets['proposals']=={r[12] for r in model['index'] if r[12]}
        assert len(targets['index'])==7374 and len(targets['proposals'])==610
        starts={}
        for name,field,position in [('Finding details','details',0),('References','refs',0),
                                    ('Proposed changes','proposals',14),('Consolidated findings','index',0)]:
            starts[name]={}
            for rowno,entry in enumerate(model[field],2):
                starts[name].setdefault(entry[position],rowno)
        jumps=0
        for i,(table,k)in enumerate(zip(['CMcomparisons','CMproposedChanges','CMfindingDetails','CMreferences','CMfinder'],keys),3):
            rows=model[k]
            tab=filtered[table]
            cols=len(rows[0])
            assert tab.get('ref')==tab.find(NS+'autoFilter').get('ref')==f'A1:{letter(cols)}{len(rows)+1}'
            nr=0
            # The imported 4th physical worksheet is a regular table here.
            for n,cells in sheet_rows(Part(z,i),32):
                row=read_cells(cells)
                if n==1:
                    assert [x.get('name') for x in tab.find(NS+'tableColumns')]==[v[0]for v in row.values()]
                    continue
                expected=rows[n-2]
                nr+=1
                for j,raw in enumerate(expected):
                    col=letter(j+1)
                    actual,formula=row.get(col,('',None))
                    text=raw[0] if isinstance(raw,list) else str(raw) if raw is not None else ''
                    assert actual==text,(k,n,col,actual[:140],text[:140],formula)
                    if isinstance(raw,list):
                        assert formula=='HYPERLINK("'+raw[1].replace('"','""')+'","'+text.replace('"','""')+'")',(n,col)
                    if not text:
                        continue
                    dest=None
                    if k=='index':
                        dest={'A':'Finding details','E':'Proposed changes','H':'References'}.get(col)
                    if k=='details':
                        dest={'G':'References','H':text}.get(col)
                    if k=='proposals':
                        dest={'B':'Consolidated findings','I':text,'L':'References'}.get(col)
                        if col=='H':
                            assert formula and 'INDEX('in formula and 'MATCH('in formula and text=='Pending' and expected[8]in formula
                    if dest:
                        assert formula and formula.startswith('HYPERLINK(')and "#'"+dest+"'!" in formula and 'MATCH(' in formula,(k,n,col,formula)
                        if (k,col) in [('details','H'),('proposals','I')]:
                            identity=expected[11 if k=='details'else 14]
                            owner=model['owners'][identity]
                            target,column=owner['row'],owner['column']
                            assert dest==owner['sheet'] and '!D' in formula
                            expr=('L' if k=='details' else 'O')+str(n)
                        else:
                            identity=expected[12] if dest=='Proposed changes' else expected[int(k=='proposals')]
                            target=starts[dest][identity]
                            column='O' if dest=='Proposed changes' else 'A'
                            expr=('"'+identity+'"') if dest in ('Finding details','Consolidated findings') else (
                                ('M' if dest=='Proposed changes' else 'B' if k=='proposals' else 'A')+str(n))
                        assert f"IF('{dest}'!${column}${target}={expr},{target-1},MATCH({expr},'{dest}'!${column}$2:" in formula, (n,col,dest,formula)
                        jumps+=1
                    if formula:
                        assert not any(error in formula for error in ['#REF!','#VALUE!','#DIV/0!','#NAME?','#N/A'])
            assert nr==len(rows)
            print('Verified',k,nr,flush=True)
        assert tables['records_with_rank_proposals']==5683
        tables['internal_row_links']=jumps
        assert tables['source_links']==sum(len(r['links']) for c in bundle['comparisons'] for r in c['works'])
    return stats


def finish(install=False):
    target=WORK/OUTPUT.name
    if not install:
        assemble(WORK,target)
    result=workbook_report(target)
    if install:
        # Never displace a version in which someone may have started decisions.
        assert not OUTPUT.exists() or sha(OUTPUT)==sha(target),'Preserve existing reviewed copy'
        if not OUTPUT.exists():
            shutil.copyfile(target,OUTPUT)
        assert sha(OUTPUT)==result['workbook_sha256']
        REPORT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(result)


if __name__=='__main__':
    if sys.argv[1:]==['prepare']:
        prepare()
    elif sys.argv[1:]==['assemble']:
        finish()
    elif sys.argv[1:]==['install']:
        finish(True)
    elif sys.argv[1:]==['verify']:
        assert workbook_report(OUTPUT)==json.loads(REPORT.read_text('utf8'))
    else:
        raise SystemExit('Use prepare, assemble, install or verify')
