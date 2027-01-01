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
B036 = '--b036' in sys.argv
if B036:
    import research_b036 as follow_up
B035 = B036 or '--b035' in sys.argv
if B035:
    import review_terms as terms
    label = terms.display
else:
    label = lambda value: value
SELECTED = label('Approved')
B034 = B035 or '--b034' in sys.argv
B033 = B034 or '--b033' in sys.argv
B032 = B033 or '--b032' in sys.argv
B031 = B032 or '--b031' in sys.argv
B030 = B031 or '--b030' in sys.argv
B029 = B030 or '--b029' in sys.argv
B028 = B029 or '--b028' in sys.argv
B027 = B028 or '--b027' in sys.argv
MAX_LINKS = 11 if B036 else 7
COMPARISONS = 8136 if B036 else 7940 if B034 else 7383 if B030 else 7381 if B029 else 7375 if B027 else 7374
APPROVED = {}
if B027:
    if B034:
        import research_b034 as latest
    elif B033:
        import research_b033 as latest
    elif B032:
        import research_b032 as latest
    elif B031:
        import research_b031 as latest
    elif B030:
        import research_b030 as latest
    elif B029:
        import research_b029 as latest
    elif B028:
        import research_b028 as latest
    else:
        import research_b027 as latest
    WORK = latest.WORK
    OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B027.xlsx')
    REPORT = ROOT/'validation_B027.json'
    APPROVED = {m['pid']:m for m in latest.read(latest.REGISTER)['items'] if m['decision']=='Approved'}
    if B028:
        OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B028.xlsx')
        REPORT = ROOT/'validation_B028.json'
    if B029:
        OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B029.xlsx')
        REPORT = ROOT/'validation_B029.json'
    if B030:
        OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B030.xlsx')
        REPORT = ROOT/'validation_B030.json'
    if B031:
        OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B031.xlsx')
        REPORT = ROOT/'validation_B031.json'
    if B032:
        OUTPUT = source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B032.xlsx')
        REPORT = ROOT/'validation_B032.json'
    if B033:
        OUTPUT=source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B033.xlsx')
        REPORT=ROOT/'validation_B033.json'
    if B034:
        OUTPUT=source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B034.xlsx')
        REPORT=ROOT/'validation_B034.json'
    if B035:
        WORK=ROOT/'.work/B035'
        OUTPUT=source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B035.xlsx')
        REPORT=ROOT/'validation_B035.json'
    if B036:
        WORK=follow_up.WORK
        OUTPUT=source.BOOK.with_name('CM_Mammal_Taxonomy_Review_B036.xlsx')
        REPORT=ROOT/'validation_B036.json'
    assert len(APPROVED)==(54 if B032 else 50 if B030 else 49 if B029 else 48 if B028 else 38)


N_PROPOSALS=702 if B033 else 610
AFFECTED=7684 if B033 else 5682 if B029 else 5683

def rank_note(v):
    return f"Rank proposal only. {v['rank']} · {v['before']} → {v['target']}. All other questions and qualifiers stay open. See Proposed changes."

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inputs():
    assert sha(source.BOOK) == BATCH['workbook_sha256'], 'Reconcile any changed B026 decisions before building'
    bundle = json.loads((WORK/'comparisons.json').read_text('utf8'))
    if sha(HTML) != bundle['reader']:
        # Only read-only verification may use the archived B036 export after a link refresh.
        assert B036 and sys.argv[1:] == ['verify'], 'Export the current standalone comparisons again'
        from check_mammal_links import check_b036_refresh
        check_b036_refresh(HTML, bundle['reader'])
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
    if B029:
        owners[latest.OP]=dict(sheet='Decisions',column='U',row=5101,decision='Pending')
    for pid,item in APPROVED.items():
        entry=owners[pid]
        assert entry['sheet']=='Decisions' and item['cell']=='Decisions!D'+str(entry['row'])
        entry['decision']=SELECTED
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
    def finder_label(row):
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
        key = 'CM '+finder_label(first)+(f' + {len(items)-1:,}' if len(items)>1 else '')
        assert key not in seen
        seen.add(key)
        for j,href in items:
            row = rows[j]
            assert row[1]==gi and row[0] not in finder and href.startswith('?record=')
            finder[row[0]]=[finder_label(row),key,original,row[0][5:]]
        person = current.get(sid,{})
        specific = bool(person.get('proposed'))
        audit=d.get('rankAudit',{}).get(gid,{})
        if audit.get('rank'):
            d['changes'][gid]={audit['rank']:[audit['before'],audit['target']]}
        ranked = [k for k in d['changeLevels'] if k in d['changes'].get(gid,{})]
        held=B029 and sid==latest.EXCEPT
        subset=B029 and sid in d['restrictedApproval']
        if B029 and gid==latest.GID:
            assert all((rows[i][0] in d['restrictedApproval'])==subset for i,_ in items)
            assert held!=subset
        if held:ranked=[]
        if specific:
            assert len(items)==1 and not ranked
            ranked = ['Genus'] if person['level']=='Genus' else ['Genus','Species']
        if B033:
            assert comp['level']==' · '.join(ranked),(cat,ranked,comp['level'])
            assert set(audit.get('checks',[]))<=set(comp['checks'].split(' · '))
            if audit or held:assert comp['checks']
        else:assert comp['level']==('Change level'+' · '.join(ranked)+('Specimen only' if specific else '') if ranked else '—')
        delta = [v for f in studies for v in f['changes']]
        assert bool(delta)==bool(ranked), (key,delta,ranked)
        if specific:
            assert len(delta)==1 and delta[0][2]==person['proposed']
        elif ranked:
            assert delta==[[k,d['changes'][gid][k][0] or 'Not recorded',d['changes'][gid][k][1]] for k in ranked], (key,delta)
        def owner(f):
            kind, topic = f['kind'].strip().split(' ')[-1],f['topic']
            if topic=='Name review' and subset:return latest.OP
            if topic=='Name review' and held:return None
            if f.get('key'):
                return f['key']
            if B034 and topic in ('Independent recommendation','Earlier recommendation for this proposal','Previous rank recommendation'):
                return g['opinion']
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
        assessment = next((f for f in studies if f['topic']=='Independent recommendation'),None) if B034 else None
        if assessment:
            assert ranked and assessment['cites']
            head=assessment
        # One row per approval no matter how many ranks, comparisons, or
        # supporting papers it covers. Retain all the other comparison keys.
        pid = None
        if ranked:
            assert primary and primary['changes']==delta
            pid = owner(primary)
            if specific:
                assert owners[pid]['sheet']==('Conflict Review' if sid in d['conflictReview'] else 'Family Specimens')
            else:
                assert pid==(latest.OP if subset else g['opinion']) and owners[pid]['sheet']=='Decisions'
            proposed_name = person['proposed'] if specific else d['opinions'][g['opinion']].get('name')
            if not specific and (not set(ranked).intersection(['Genus','Species','Subspecies']) or proposed_name==g['name']):
                proposed_name = ''
            if audit.get('rank'):proposed_name=''
            main = [original,key,'Montana only' if subset else 'Specimen only' if specific else 'Group',62 if subset else 1 if specific else g['n'],level,
                    join(f'{rank} · {before}' for rank,before,_ in delta),join(f'{rank} · {after}' for rank,_,after in delta),
                    owners[pid]['decision'],owners[pid]['sheet'],proposed_name,narrative(primary),join(primary['cites'],' '),
                    primary['scope'],gid,pid]
            if assessment:
                main[10:13]=[narrative(assessment),join(assessment['cites'],' '),assessment['scope']]
            if pid not in proposals:
                proposals[pid] = main
            else:
                assert main[2:9]==proposals[pid][2:9] and main[13:]==proposals[pid][13:]
            visits[pid]+=len(items)
        indexed.append([key,original,len(items),name_status,level,delta_text(delta),
                        join(summary(f) for f in extra),f'{len(works)} source'+('s' if len(works)!=1 else ''),
                        narrative(head),join(action(f) for f in studies),comp['related'],gid,pid,g['opinion']])
        if B033:
            indexed[-1].extend([comp['checks'],*audit.get('assessment',dict.fromkeys(latest.RANKS,'')).values(),
                               ('Needs review' if held else g['status']) if audit or held else ''])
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
            assert marks and len(work['links'])<=MAX_LINKS
            tags = {code: (f'Link {n}' if len(work['links'])>1 else '') for n,(_,url,code) in enumerate(work['links'],1)}
            loc = join(join([tags.get(code),note], ' · ') for note,code in work['notes'] if note not in (work['author'],work['title']))
            use = join([('History · ' if old else '')+topic for old,topic,_,_ in marks if topic])
            links = [[text,url]for text,url,_ in work['links']]
            assert all(url.startswith(('https://','http://')) and len(url)<=255 for _,url in links)
            links += [None]*(MAX_LINKS-len(links))
            refs = [key,work['number'],join([work['author'],work['title']]),*links[:2],use,loc,*links[2:],
                    'History only' if all(m[0] for m in marks) else 'Current and history' if any(m[0] for m in marks) else 'Current']
            references.append(refs)
    assert len(finder)==len(rows)==66463 and len(set(x[0] for x in finder.values()))==len(rows)
    assert len(proposals)==N_PROPOSALS and sum(visits.values())==AFFECTED and all(x[3]==visits[k] for k,x in proposals.items())
    assert len(references)==bundle['works'] and subjects==bundle['markers'] and len(indexed)==COMPARISONS
    if B027:
        latest.inputs()
        assert {k for k,x in d['opinions'].items() if x['decision']==SELECTED}==APPROVED.keys()
        items={x['pid']:x for x in latest.read(latest.REGISTER)['items']}
        for pid,row in proposals.items():
            q=d['priorityReview'].get(row[13])
            if pid in items:
                x=items[pid]
                assert [row[j]for j in (3,4,5,6,7,13)]==[label(x[k])for k in ('count','level','before','after','decision','gid')],pid
            assert bool(q)==(pid in items and (items[pid]['action']!='Retain' if B028 else pid not in APPROVED))
            row.extend([q['title'],q['result'],q['action']] if q else ['','',''])
        assert sum(bool(row[15])for row in proposals.values())==22
        assert sum(row[3]for row in proposals.values()if row[15])==(582 if B029 else 583)
        assert next(row[1] for row in finder.values() if row[0]=='51890')=='CM 51890'
    assert len({r[11]for r in indexed})==4128
    if B033:
        # Preserve the previous change sheet order and append the new controls.
        new={g['opinion'] for g in groups if d['rankAudit'].get(g['id'],{}).get('rank')}
        assert len(new)==92 and sum(proposals[k][3] for k in new)==2002
        proposals=dict(sorted(proposals.items(),key=lambda row:row[0]in new))
        for k in new:
            item=proposals[k]
            assert item[7]=='Pending'
            item[2]='Rank only'
            item[16:18]=['Propose '+item[4].lower()+' only',d['rankAudit'][item[13]].get('note') or 'Preserve every qualifier. The proposal changes only the indicated rank on the name.']
    if B034:
        # Keep every previous row stable even when a printed number splits off.
        baseline=latest.read(latest.SNAP/'tables.json')['proposals']
        assert set(proposals)=={item[14] for item in baseline}
        proposals={item[14]:proposals[item[14]] for item in baseline}
        for row in baseline:
            item=proposals[row[14]]
            assert row[0]==item[0] and label(row[2:10])==item[2:10] and row[13:16]==item[13:16]
            x=d.get('caseAdvice',{}).get(item[13]) or d['independentReview'].get(item[13])
            if x and x['scope'] in ('Rank only','Priority','Earlier proposal'):
                assert item[7]=='Pending' and x['text'] in item[10]
                item[16:18]=[x['rating'],x['action']]
        assert sum(item[16]==label('Recommend approval') for item in list(proposals.values())[610:])==(86 if B036 else 83)
    data = dict(index=indexed,proposals=list(proposals.values()),details=details,refs=references,
                finder=[finder[r[0]]for r in rows],owners=owners)
    print('Validated comparison indexes', {k:len(v) for k,v in data.items()}, 'markers',subjects)
    (WORK/'tables.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    # Use the last completed version's inputs in a separate workspace.
    cfg = source.STAGE/'workbook.json'
    if B027:
        payload=latest.read(cfg) if cfg.exists() else source.prepare()
        if B029:
            choices=payload['choices']
            assert len(choices)==5099 and choices[182][20]==latest.PARENT
            scoped=choices[182].copy()
            choices[182][4]=latest.ARCHIVE
            members=latest.read(latest.REGISTER)['members']
            scoped[5:8]=['Specimen only',None,'Montana only']
            scoped[13:16]=[len(members),1,', '.join(r['cat'] for r in members)]
            scoped[18:21]=[latest.SCOPE,latest.EVIDENCE,latest.OP]
            scoped[22:24]=[', '.join(r['sid'] for r in members),latest.PARENT]
            scoped[27]=latest.MONTANA if B031 else latest.prior.DATE if B030 else latest.DATE
            choices.append(scoped)
        if B033:
            for pid in new:
                control=payload['choices'][owners[pid]['row']-2]
                assert control[20]==pid and not control[4] and control[3]=='Pending'
                control[4]=rank_note(d['rankAudit'][control[21]])
        for pid,item in APPROVED.items():
            control=payload['choices'][owners[pid]['row']-2]
            assert control[20:22]==[pid,item['gid']] and control[3]=='Pending' and not control[4]
            control[3:5]=['Approved',item['note']]
        assert Counter(row[3] for row in payload['choices'])=={'Approved':len(APPROVED),'Pending':5099+int(B029)-len(APPROVED)}
        if B034:
            assert payload==latest.read(latest.prior.WORK/'workbook.json'), 'B033 source sheets, decisions and notes must match'
        if B035:
            assert payload==latest.read(latest.WORK/'workbook.json')
            terms.workbook(payload)
        (WORK/'workbook.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif cfg.exists():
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
                  pending_decisions=len(model['owners'])-len(APPROVED),approved_decisions=len(APPROVED),
                  records_with_rank_proposals=sum(r[3]for r in model['proposals']),
                  group_proposals=sum(r[2]=='Group' for r in model['proposals']),
                  specimen_proposals=sum(r[2]=='Specimen only' for r in model['proposals']),
                  source_links=sum(isinstance(v,list)for r in model['refs']for v in r),
                  citation_markers=bundle['markers'],unlinked_references=sum(not r[3]for r in model['refs']))
    stats['counts']=tables
    if B027:
        stats.update(database_sha256=sha(latest.DB),inputs=latest.inputs())
        stats['B034_sha256' if B034 else 'B033_sha256' if B033 else 'B032_sha256' if B032 else 'B031_sha256' if B031 else 'B030_sha256' if B030 else 'B029_sha256' if B029 else 'B028_sha256' if B028 else 'B027_sha256']=sha(latest.OUT)
        if B035:
            stats['B035_sha256']=sha(terms.TERMS)
            stats['prior_workbook_sha256']=latest.read(follow_up.LAST if B036 else ROOT/'validation_B034.json')['workbook_sha256']
        if B036:
            stats['inputs'].update(follow_up.inputs())
            stats['B036_sha256']=sha(follow_up.OUT)
        if B029:
            tables.update(new_approvals=1,new_approvals_records=37 if B030 else 62,restricted_proposals=1,exceptions=1,
                          individual_wolf_checks=len(set(d['wolfIds'])&d['recordChecks'].keys()) if B030 else len(d['recordChecks']),
                          open_priorities=10 if B030 else 11,open_priorities_records=296 if B030 else 333)
            if B031:
                tables.update(new_approvals=0,new_approvals_records=0,reexamined=10,reexamined_records=296)
                assert len(d['lastQuestions'])==10
                if B032:
                    assert len(d['priorAssessments'])==10
                    tables.update(new_approvals=4,new_approvals_records=136,reexamined=6,reexamined_records=160,
                                  open_priorities=6,open_priorities_records=160)
            if B033:
                a=d['rankAudit']
                assert len(a)==2024 and sum(bool(x.get('rank'))for x in a.values())==92
                assert sum(r[2] for r in model['index'] if r[11] in a)==23708
                assert all(r[14] and len(r)==21 for r in model['index']if r[11]in a or r[0]=='CM 51890')
                assert all(r[7]=='Pending' and r[2]=='Rank only' for r in model['proposals'][610:])
                assert sum(r[3] for r in model['proposals'][610:])==2002
                tables.update(new_approvals=0,new_approvals_records=0,reexamined=2024,reexamined_records=23708,
                    rank_suggestions=92,rank_suggestion_records=2002,group_proposals=696)
            if B034:
                examined=[x for x in model['proposals'] if x[7]=='Pending' and (x[2]=='Rank only' or x[15] or x[13] in d.get('caseAdvice',{}))]
                assert (len(examined),sum(x[3] for x in examined))==((106,2254) if B036 else (98,2162))
                assert len(d['numberReview'])==589 and len(d['independentReview'])==106
                totals={k:[len(q),sum(x[3] for x in q)] for k in map(label,latest.RATING.values())
                        if (q:=[x for x in examined if x[16]==k])}
                assert list(totals.values())==([[96,2079],[9,172],[1,3]] if B036 else [[86,1986],[11,173],[1,3]])
                tables.update(reexamined=98,reexamined_records=2162,rank_recommendations=83,
                    rank_recommendation_records=1947,rank_checks=9,rank_check_records=55,
                    reassessed_proposals=totals,numbered_records=589,numbered_links=607,
                    additional_individual_checks=558,dedicated_checks=7492)
                if B036:
                    checks=d['caseReview']
                    ranked=[x for x in examined if x[2]=='Rank only']
                    promote=[x for x in ranked if x[16]=='Recommend adoption']
                    assert (len(promote),sum(x[3] for x in promote))==(86,1953)
                    assert len(checks)==299 and len(checks.keys() & d['numberReview'].keys())==27
                    assert sum(row[1]=='Specimen follow-up' for row in model['details'])==len(checks)
                    tables.update(reexamined=106,reexamined_records=2254,rank_recommendations=86,
                        rank_recommendation_records=1953,rank_checks=6,rank_check_records=49,
                        B036_cases=len(checks),B036_proposals=len(d['caseAdvice']),
                        B036_records=sum(x[3] for x in examined if x[13] in d['caseAdvice']),
                        B036_follow_ups=sum(x['kind']=='Earlier follow-ups' for x in checks.values()),
                        additional_individual_checks=169,dedicated_checks=7661)
            assert len(d['restrictedApproval'])==62 and latest.EXCEPT not in d['restrictedApproval']
            assert len(d['recordChecks'])==(11 if B030 else 8)
            if B030:
                assert tables['individual_wolf_checks']==10 and model['proposals'][126][14]==latest.WOLF
                assert model['owners'][latest.WOLF]['row']==2126
            assert model['proposals'][23][2:4]==['Montana only',62] and model['proposals'][23][14]==latest.OP
            assert set(row[14]for row in model['proposals'] if row[7]==SELECTED)==set(APPROVED)
            for status,scope in [(SELECTED,(16,422) if B032 else (12,286) if B030 else (11,249)),('Pending',(6,160) if B032 else (10,296) if B030 else (11,333))]:
                selection=[x for x in model['proposals']if x[15] and x[7]==status]
                assert (len(selection),sum(x[3]for x in selection))==scope
        elif B028:
            for name,status,scope in [('new_approvals','Approved',(10,187)),('open_priorities','Pending',(12,396))]:
                selection=[x for x in model['proposals']if x[15] and x[7]==status]
                tables[name]=len(selection)
                tables[name+'_records']=sum(x[3]for x in selection)
                assert (tables[name],tables[name+'_records'])==scope
        tables.update(approved_records=sum(x[3] for x in model['proposals'] if x[7]==SELECTED),
                      pending_proposals=sum(x[7]=='Pending'for x in model['proposals']),
                      pending_records=sum(x[3]for x in model['proposals'] if x[7]=='Pending'),
                      priority_questions=len({x[15]for x in model['proposals']if x[15]}),
                      priority_proposals=sum(bool(x[15]) for x in model['proposals']),
                      priority_records=sum(x[3]for x in model['proposals']if x[15]))
        assert [tables[k]for k in ('approved_records','pending_proposals','pending_records','priority_questions',
                 'priority_proposals','priority_records')]==([2153,648,5531,8,22,582] if B033 else [2153,556,3529,8,22,582] if B032 else [2017,560,3665,8,22,582] if B030 else [1980,561,3702,8,22,582] if B029 else [1918,562,3765,8,22,583] if B028 else [1731,572,3952,8,22,583])
    targets_new={r[14]for r in model['proposals'][610:]}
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
            current=iter(sheet_rows(Part(z,now),oldpos,spacers=spacers))
            extra=B029 and title=='Decisions'
            for old in sheet_rows(previous,oldpos,spacers=spacers):
                new=next(current)
                a,b=read_cells(old[1]),read_cells(new[1])
                if extra and old[0]==184:
                    assert a['U'][0]==latest.PARENT and not a.get('E',('',))[0]
                    a['E']=(latest.ARCHIVE,None)
                if B027 and title=='Decisions' and a.get('U',('',))[0] in APPROVED:
                    item=APPROVED[a['U'][0]]
                    assert a['D'][0]=='Pending' and not a.get('E',('',))[0] and item['cell']=='Decisions!D'+str(old[0])
                    a['D']=('Approved',None)
                    a['E']=(item['note'],None)
                if B033 and title=='Decisions':
                    v=d['rankAudit'].get(a.get('V',('',))[0],{})
                    if v.get('rank') and a['U'][0] in targets_new:
                        assert a['D'][0]=='Pending' and not a.get('E',('',))[0]
                        a['E']=(rank_note(v),None)
                if B027 and title=='Summary':
                    if old[0]==3:
                        a['C']=(follow_up.SUMMARY if B036 else latest.SUMMARY,None)
                    if B029:
                        a={col:(v,f.replace('$5100','$5101') if f else f)for col,(v,f)in a.items()}
                        if old[0]==60:a['H']=('5100',a['H'][1])
                    if old[0] in (56,57):
                        group_approved=len(APPROVED)-int(B029)
                        for col,v in zip('GH',([4128-group_approved,5099+int(B029)-len(APPROVED)] if old[0]==56 else [group_approved,len(APPROVED)])):
                            a[col]=(str(v),a[col][1])
                if B035:
                    a={col:(label(v),label(f)) for col,(v,f) in a.items()}
                assert old[0]==new[0] and a==b,(title,old[0],[(k,a.get(k),b.get(k))for k in a.keys()|b.keys() if a.get(k)!=b.get(k)][:3])
            if extra:
                from datetime import date
                n,row=next(current)
                control=read_cells(row)
                assert n==5101 and control['U'][0]==latest.OP
                vals=latest.read(WORK/'workbook.json')['choices'][-1]
                columns=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')+['AA','AB','AC','AD','AE']
                vals[27]=(date.fromisoformat(latest.MONTANA if B031 else latest.prior.DATE if B030 else latest.DATE)-date(1899,12,30)).days
                for k,v in zip(columns,vals,strict=True):
                    assert control.get(k,('',None))==('' if v is None else str(v),None), (k,control.get(k),v)
                assert control['W'][0].split(', ')==[x['sid'] for x in latest.read(latest.REGISTER)['members']]
            assert next(current,None) is None
            for el in ['dataValidations','sheetViews','cols','mergeCells','sheetPr']:
                def piece(part):
                    return [ET.tostring(x) for x in ET.fromstring(part).findall(NS+el)]
                expected=piece(oldxml)
                if extra and el=='dataValidations':
                    expected=[v.replace(b'D2:D5100',b'D2:D5101')for v in expected]
                if B035 and el=='dataValidations':
                    expected=[v.replace(b'Approved',SELECTED.encode()) for v in expected]
                assert expected==piece(newxml),(title,el)
            assert oldxml.count(b'<x:conditionalFormatting ')==newxml.count(b'<x:conditionalFormatting '),title
        stats['unchanged_worksheets']=len(source.TABS)-(2 if B027 else 0)
        print('Confirmed all earlier sheets and decisions',flush=True)
        def tables_in(book):
            return {t.get('name'):t for t in (ET.fromstring(book.read(n)) for n in book.namelist() if n.startswith('xl/tables/') and n.endswith('.xml'))}
        filtered=tables_in(z)
        for name,t in tables_in(previous).items():
            u=filtered[name]
            expected=t.get('ref')
            if B029 and expected=='A1:AE5100':expected='A1:AE5101'
            assert expected==u.get('ref')==u.find(NS+'autoFilter').get('ref')
            assert [x.get('name') for x in t.find(NS+'tableColumns')]==[x.get('name') for x in u.find(NS+'tableColumns')]
        assert len(filtered)==35
        page=ET.fromstring(xml(z,2))
        assert page.find('.//'+NS+'pane').get('topLeftCell')=='A3'
        summary={k+str(row.get('r')):v for row in page.find(NS+'sheetData')for k,v in read_cells(row).items()}
        for address,value in dict(A4=66463,B4=COMPARISONS,C4=N_PROPOSALS,D4=AFFECTED,E4=N_PROPOSALS-len(APPROVED),C6='CM 12048',D6='Open findings',E6='Open sources').items():
            actual,formula=summary[address]
            assert formula and actual==str(value),(address,value,actual,formula)
        assert summary['B6'][0]=='12048'
        if B027:
            assert [summary['B'+str(j)][0]for j in range(25,33)]==list(map(str,[140,134 if B029 else 135,74,65,53,41,38,37]))
            assert [summary[k][0]for k in ['A22','B22','C22','D22','E22']]==(['54','2153','5531','6','160'] if B033 else ['54','2153','3529','6','160'] if B032 else ['50','2017','3665','10','296'] if B030 else ['49','1980','3702','11','333'] if B029 else ['48','1918','3765','12','396'] if B028 else ['38','1731','3952','22','583'])
        for actual,formula in summary.values():
            if formula and formula.startswith('HYPERLINK('):
                assert any("#'"+x+"'!A1" in formula for x in tabs) or (B027 and "#'Proposed changes'!A" in formula and
                       "MATCH(" in formula and f"'Proposed changes'!$P$2:$P${N_PROPOSALS+1}" in formula),formula
        targets={'refs':{r[0] for r in model['refs']},'details':{r[0] for r in model['details']},
                 'index':{r[0] for r in model['index']},'proposals':{r[14]for r in model['proposals']}}
        assert targets['index']==targets['refs']==targets['details']=={r[1]for r in model['finder']}
        assert targets['proposals']=={r[12] for r in model['index'] if r[12]}
        assert len(targets['index'])==COMPARISONS and len(targets['proposals'])==N_PROPOSALS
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
                            assert formula and 'INDEX('in formula and 'MATCH('in formula and text==model['owners'][expected[14]]['decision'] and expected[8]in formula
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
        assert tables['records_with_rank_proposals']==AFFECTED
        tables['internal_row_links']=jumps
        assert tables['source_links']==sum(len(r['links']) for c in bundle['comparisons'] for r in c['works'])
    if B035:
        # This is a change of vocabulary, including the lists on the older research sheets.
        del stats['unchanged_worksheets']
        stats['preserved_source_worksheets']=len(source.TABS)
        stats['decision_controls']=len(model['owners'])
        for old,new in [('approved_records','preferred_records'),('approved_decisions','preferred_decisions'),
                        ('new_approvals','new_preferences'),('new_approvals_records','new_preference_records')]:
            tables[new]=tables.pop(old)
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
    if B027:
        sys.argv.remove('--b036' if B036 else '--b035' if B035 else '--b034' if B034 else '--b033' if B033 else '--b032' if B032 else '--b031' if B031 else '--b030' if B030 else '--b029' if B029 else '--b028' if B028 else '--b027')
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
