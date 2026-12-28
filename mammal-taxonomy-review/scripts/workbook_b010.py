"""B010 inputs and saved-workbook audit. Retains the project's immutable specimen block."""
from collections import Counter
import json,sys,zipfile
import xml.etree.ElementTree as ET
import research_b010 as batch
import workbook_b009 as prior
from research_b009 import digest,display,require,ROOT,DB
from verify import NS,sheet_rows,letter

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B010.xlsx')
STAGE=ROOT/'.work/B010/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B010.json'
TABS=prior.TABS+['Age Review','Related Records']
def prepare():
    require(digest(prior.BOOK)=='835a40faeec4fdbd70a17d1477c85e4fb6e3eacc8d51620da50b5952a6a3a1ab','Preserve changed B009 decisions first')
    cfg=prior.prepare()
    with prior.readonly(DB) as b:
        rows=batch.raw(b)
    ps,items=batch.read()
    require(batch.load_ages(rows)==ps,'Publisher extract mismatch')
    for row in cfg['holotypes']:row.append('B009')
    ages=[];companions=[]
    for x in items.values():
        sid=x['sid']
        s=rows[sid]
        require(s['gid']==x['gid'] and s['op']==x['op'],'Inconsistent keys')
        a,*rest=x['refs']
        b=rest[0] if rest else ['']*6
        first=[s['cat'],s['nam'],x['result'],'Pending',None]
        if x['scope']=='Holotype':
            require(s['flag']=='Holotype','Missing type')
            values=first+[x['finding'],x['follow'],a[0],b[0],a[3]+((' / '+b[3]) if b[3] else ''),
              s['prep'],s['loc'],s['form'],s['member'],s['ep'],s['field'],s['family'],s['ord'],s['pos'],s['status'],
              s['flag'],x['method'],x['id'],sid,s['gid'],s['op'],', '.join(x['related']),a[4],b[4],'B010']
            cfg['holotypes'].append(values)
            cfg['urls'].append({'0':s['url'],'7':a[2],**({'8':b[2]} if b[2] else {})})
        elif x['scope']=='Related':
            parent=x['related'][0]
            companions.append((first+['CM '+rows[parent]['cat'],x['finding'],x['follow'],s['prep'],s['loc'],s['flag'],
              a[0],a[3],a[4],x['id'],sid,s['gid'],parent],{'0':s['url'],'11':a[2]}))
        else:
            pub=ps[sid]
            links={'0':s['url'],'17':a[2],'18':b[2]}
            if b[0]!='ics':links['19']=batch.CHART
            if s['cat']=='92180':links['20']=x['refs'][-1][2]
            ages.append((first+[x['scope'],s['ep'],s['ag'],pub[2],pub[3],x['follow'],x['finding'],x['method'],s['loc'],s['form'],
             s['per'],pub[1],'CM v4.5',b[0],'ICS chart' if '19' in links else None,'Utah survey' if '20' in links else None,
             b[4],s['oid'],x['id'],sid,s['gid'],s['op'],s['era'],pub[0],s['flag']],links))
    require(len(ages)==330 and len(companions)==10 and len(cfg['holotypes'])==336,'Review totals')
    require({r[23] for r in cfg['holotypes']}=={k for k,v in rows.items() if v['flag']},'Holotype union')
    require(len({r[24] for r in cfg['holotypes']})==332,'Groups')
    for tab,items in [('ages',ages),('companions',companions)]:
        items.sort(key=lambda x:(x[0][5]!='Original 95',x[0][2]!='Check identity',x[0][2],x[0][13 if tab=='ages' else 5],x[0][0]))
        cfg[tab]=[r for r,l in items]
        cfg[tab+'Links']=[l for r,l in items]
    for name in ('holotypes','ages','companions'):
        require(all(len(r)==len(cfg[name][0]) and r[3]=='Pending' and not r[4] and all(not isinstance(t,str) or len(t)<32767 and not t.startswith('=') for t in r) for r in cfg[name]),name)
        print(name,Counter(r[2] for r in cfg[name]))
    return cfg

def check_book(path,cfg,*,tabs=TABS):
    report={'batch':'CMVP-B010','workbook':BOOK.name,'workbook_sha256':digest(path),'B009_sha256':digest(prior.BOOK),
        'original_database':digest(DB),'B010_sha256':digest(batch.OUT),'publisher_extract':digest(batch.EXTRACT),
        'pending_opinions':5099,'pending_holotypes':336,'pending_ages':330,'pending_related':10,'approved':0,'identification_groups':332,
        'original_specimens':66463,'specimen_sheet':'unchanged'}
    prior.prior.compare_book(path,cfg,report,tabs=tabs)
    checks=[(6,'holotypes','urls'),(7,'ages','agesLinks'),(8,'companions','companionsLinks')]
    if 'followups' in cfg:
        checks.append((9,'followups','followupLinks'))
    if 'literature' in cfg:
        checks.append((10,'literature','literatureLinks'))
    if 'evidence' in cfg:
        checks.append((11,'evidence','evidenceLinks'))
    if 'rechecks' in cfg:
        checks.append((12,'rechecks','recheckLinks'))
    if 'priority' in cfg:
        checks.extend([(15,'priority','priorityLinks'),(16,'unresolved','unresolvedLinks')])
    if 'traces' in cfg:
        checks.append((31,'traces','traceLinks'))
    if 'reassessment' in cfg:
        checks.append((30,'reassessment','reassessmentLinks'))
    if 'familyGroups' in cfg:
        checks.extend([(27,'familyGroups','familyGroupsLinks'),(28,'familyRows','familyRowsLinks')])
    if 'casts' in cfg:
        checks.append((26,'casts','castsLinks'))
    if 'investigations' in cfg:
        checks.append((24,'investigations','investigationsLinks'))
    if 'tests' in cfg:
        checks.append((23,'tests','testsLinks'))
    if 'focused' in cfg:
        checks.append((22,'focused','focusedLinks'))
    if 'detailed' in cfg:
        checks.append((21,'detailed','detailedLinks'))
    if 'reinvestigated' in cfg:
        checks.extend([(19,'reinvestigated','reinvestigatedLinks'),(20,'quarry','quarryLinks')])
    if 'further' in cfg:
        checks.extend([(17,'further','furtherLinks'),(18,'verdigre','verdigreLinks')])
    if 'publications' in cfg:
        checks.extend([(13,'publications','publicationLinks'),(14,'otherRecords','otherLinks')])
    with zipfile.ZipFile(path) as z:
        for i in range(1,len(tabs)+1):
            with z.open(f'xl/worksheets/sheet{i}.xml') as f:head=f.read(1200)
            require(b'state="frozen"' in head and (b'ySplit="3"' if i==4 else b'ySplit="1"') in head,'Headers '+str(i))
            if i>1:
                xml=z.read(f'xl/worksheets/sheet{i}.xml')
                require(b'curator' not in xml.lower() and b' t="e"' not in xml and b'#REF!' not in xml,'Text check '+str(i))
        for i,k,l in checks:
            rows=cfg[k]; n=len(rows)+1
            t=ET.fromstring(z.read(f'xl/tables/table{i-1}.xml'))
            require(t.get('ref')==t.find(NS+'autoFilter').get('ref')==f'A1:{letter(len(rows[0]))}{n}','Filters '+k)
            body=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            dv=body.find(NS+'dataValidations')
            require(len(dv)==1 and dv[0].get('sqref')==f'D2:D{n}' and dv[0].findtext(NS+'formula1')=='"Pending,Approved,Declined,Deferred"','Decision validation')
            require(body.find('.//'+NS+'pane').get('xSplit')=='2','Frozen labels')
            it=sheet_rows(z,i)
            labels=[v[0] for v in prior.prior.read_cells(next(it)[1]).values()]
            require(labels==[x.get('name') for x in t.find(NS+'tableColumns')],'Headings')
            for (num,cells),r,links in zip(it,rows,cfg[l],strict=True):
                actual=prior.prior.read_cells(cells)
                for j,v in enumerate(r):
                    url=links.get(str(j))
                    expected=('' if v is None else str(v),f'HYPERLINK("{url}","{v}")' if url else None)
                    got=actual.get(letter(j+1),('',None))
                    require(expected==got,f'{k} {letter(j+1)}{num} {str(expected)[:60]} {str(got)[:60]}')
            report[k]=dict(Counter(r[2] for r in rows))
            report['formula_counts'][tabs[i-1]]=sum(map(len,cfg[l]))
        saved={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in prior.prior.read_cells(cells).items()}
        for base,k,states in [(71,'holotypes',['Agreement','Partial match','Discrepancy','Needs review']),
          (79,'ages',['Restore wording','Keep alternatives','Check interval','Check identity','Keep period']),
          (88,'companions',['Possible paratype','Number conflict','Site conflict','Caption conflict','Historical wording'])]:
            for j,state in enumerate(states):
                require(saved['B'+str(base+j)][0]==state and int(saved['C'+str(base+j)][0])==report[k][state],'Count '+state)
                if j<4:require(int(saved['G'+str(base+j)][0])==(0 if j else len(cfg[k])),'Pending '+k)
            t=base+len(states)
            require(all(int(saved[c+str(t)][0])==len(cfg[k]) for c in 'CG'),'Totals '+k)
        for cell,want in {'C85':95,'G85':235,'C94':179,'G94':157}.items():require(int(saved[cell][0])==want,cell)
    return report

if __name__=='__main__':
    STAGE.mkdir(exist_ok=True,parents=True)
    cfg=prepare()
    if sys.argv[1]=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif sys.argv[1]=='assemble':
        require(not BOOK.exists(),'Preserve any existing B010 decisions before a new edition')
        prior.prior.assemble(STAGE,TEMP)
        report=check_book(TEMP,cfg)
        TEMP.replace(BOOK)
        prior.batch.write_json(REPORT,report)
        print('Saved and checked',BOOK)
    elif sys.argv[1]=='verify':
        require(check_book(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved validation changed')
        print('B010 workbook verified')
