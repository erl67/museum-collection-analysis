"""Create a new review workbook and compare every earlier decision with its source."""
import base64, gzip, json, sys, zipfile
import atlas_links
import research_b025 as batch
import workbook_b024 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B025.xlsx')
STAGE=ROOT/'.work/B025/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B025.json'
TABS=prior.TABS+['Conflict Review']

def prepare():
    require(digest(prior.BOOK)=='dc549249403730decb1bfa54fed0e09e9a40da80095ff76b8087cc977fc6225d',
            'Reconcile existing workbook decisions first')
    batch.run(False)
    cfg=prior.prepare()
    cfg.update(reassessment=[],reassessmentLinks=[],reassessmentResults=batch.RESULTS)
    links=atlas_links.destinations()
    with batch.readonly(batch.OUT) as db:
        for row,r in batch.records(db):
            refs=r['refs']
            locators='\n'.join(f'{i}. {x[2]}' for i,x in enumerate(refs,1))
            comparison='\n'.join('  ·  '.join(line)for line in r['comparison'])
            cols=['cat','name','result','decision','notes','scope','level','proposed','title','evidence','limitation','need',
                  'prior_name','model','confidence','material','locality','formation','qualifier','original_type','sid',
                  'id','gid','previous','prior','occurrence','classification','field_number','historic','authority']
            values=[row[k] or None for k in cols]+[comparison]+[x[0]for x in refs]+[None]*(6-len(refs))+[locators]
            require(len(values)==38 and values[3]=='Pending' and not values[4] and
                    all(not isinstance(v,str) or (len(v)<32767 and not v.startswith('=')) for v in values),row['sid'])
            cfg['reassessment'].append(values)
            cfg['reassessmentLinks'].append({'0':links[row['sid'],row['cat']][1],**{str(31+i):x[1]for i,x in enumerate(refs)}})
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))if n>=371 for k,v in read_cells(cells).items()}
        for addr,n in dict(C372=2,C373=3,C374=1,C375=2,C376=2,C377=10,D377=1,G372=10,G373=0,G374=0,G375=0,G376=0).items():
            got,formula=vals[addr]
            require(formula and abs(float(got)-n)<1e-8,(addr,got,formula))
        ids={r[20]:r for r in cfg['reassessment']}
        require(len(ids)==10 and len({r[22]for r in ids.values()})==7,'Review coverage')
        previous={r[19]:r for r in cfg['familyRows'] if r[2] in ('Conflicting evidence','Cast lead')}
        require(set(previous)==set(ids),'Prior review scope')
        for sid,row in ids.items():
            earlier=previous[sid]
            require([row[i]for i in [0,1,13,22,23,24,25]]==[earlier[i]for i in [0,1,13,21,20,24,25]],sid)
        opinions={}
        for n,cells in sheet_rows(z,5):
            if n>1:
                row=read_cells(cells)
                opinions[row['U'][0]]=row
        for row in ids.values():
            if not row[24]:continue
            op=opinions[row[24]]
            require(row[20] in op['W'][0] and (row[12] or '')==op.get('B',('',None))[0] and
                    op['D'][0]=='Pending' and row[22]==op['V'][0],row[24])
    report.update(batch='CMVP-B025',workbook=BOOK.name,B024_workbook_sha256=digest(prior.BOOK),
        B025_sha256=digest(batch.OUT),B025_inputs=batch.manifest(),latest_review_groups=7,
        distinct_in_this_review=10,earlier_individual_opinions=6,earlier_named_opinions=4,
        new_specimen_proposals=2,pending_conflict_notes=8,confirmed_cast_models=0,
        approval_scope='Two specimen names and eight evidence notes. Earlier decisions remain independent.')
    return report

def crosscheck():
    import specimen_review
    batch.run(False)
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    d=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    require(d['familyStudy']==batch.previous.reader() and d['conflictReview']==batch.reader(),'Reader datasets')
    report=json.loads(REPORT.read_text('utf8'))
    require(digest(BOOK)==report['workbook_sha256'] and digest(batch.OUT)==report['B025_sha256'],'Release checksums')
    records={r[0]:r for r in d['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as old:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==old.read(file),'Source sheet changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:
                def earlier(f):
                    return {k+str(n):v for n,cells in sheet_rows(f,4,spacers=(69,))if n<=369
                            for k,v in read_cells(cells).items() if (n,k)!=(3,'C')}
                require(earlier(z)==earlier(old),'Previous summary')
                continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(old,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        for n,cells in sheet_rows(z,30):
            if n==1:continue
            row=read_cells(cells)
            sid=row['U'][0]
            v=records[sid]
            r=d['conflictReview'][sid]
            require(row['A']==(v[2],f'HYPERLINK("{v[23]}","{v[2]}")') and row['D'][0]=='Pending',sid)
            require(row['AE'][0]=='\n'.join('  ·  '.join(h) for h in r['comparison']),sid+' comparison')
            require(row['AL'][0]=='\n'.join(f'{i}. {x[2]}' for i,x in enumerate(r['refs'],1)),sid+' pages')
            require(all(row[col]==(label,f'HYPERLINK("{url}","{label}")') for col,(label,url,loc)
                        in zip(('AF','AG','AH','AI','AJ','AK'),r['refs'])),sid+' citations')
            require(row['W'][0]==d['groups'][v[1]]['id'] and all(row.get(k,('',None))[0]==r.get(field,'')
              for k,field in [('C','result'),('G','level'),('H','proposed'),('I','title'),('J','evidence'),('K','limitation'),
                              ('L','need'),('M','prior_name'),('N','model')]),sid)
    print('Original worksheet, all earlier data and decisions, citations, new specimen links and reader evidence agree.')

if __name__=='__main__':
    if sys.argv[1:]==['crosscheck']:
        crosscheck()
        sys.exit(0)
    STAGE.mkdir(exist_ok=True,parents=True)
    cfg=prepare()
    mode=sys.argv[1]
    if mode=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif mode=='assemble':
        require(not BOOK.exists(),'Keep existing B025 decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
        print('Verified',BOOK)
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
