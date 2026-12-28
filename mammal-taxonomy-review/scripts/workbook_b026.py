"""Create a new review workbook and compare every earlier decision with its source."""
import base64, gzip, json, sys, zipfile
import atlas_links
import research_b026 as batch
import workbook_b025 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B026.xlsx')
STAGE=ROOT/'.work/B026/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B026.json'
TABS=prior.TABS+['Teeth and Casts']

def prepare():
    require(digest(prior.BOOK)=='321ddb9ac0459ba252afd0bacda9a8f510088a8b160661372b39a70dd655d5a9',
            'Reconcile existing workbook decisions first')
    batch.run(False)
    cfg=prior.prepare()
    cfg.update(traces=[],traceLinks=[],traceResults=batch.RESULTS)
    links=atlas_links.destinations()
    with batch.readonly(batch.OUT) as db:
        for row,r in batch.records(db):
            refs=r['refs']
            locators='\n'.join(f'{i}. {x[2]}' for i,x in enumerate(refs,1))
            comparison='\n'.join('  ·  '.join(line)for line in r['comparison'])
            cols=['cat','name','result','decision','notes','scope','title','evidence','limitation','need','confidence',
                  'prior_name','model','prior_result','material','locality','formation','qualifier','original_type','field_number',
                  'sid','id','gid','previous','occurrence','classification']
            values=[row[k] or None for k in cols]+[comparison]+[x[0]for x in refs]+[None]*(6-len(refs))+[locators]
            require(len(values)==34 and values[3]=='Pending' and not values[4] and
                    all(not isinstance(v,str) or (len(v)<32767 and not v.startswith('=')) for v in values),row['sid'])
            cfg['traces'].append(values)
            cfg['traceLinks'].append({'0':links[row['sid'],row['cat']][1],**{str(27+i):x[1]for i,x in enumerate(refs)}})
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))if n>=386 for k,v in read_cells(cells).items()}
        for addr,n in dict(C387=1,C388=1,C389=2,C390=1,C391=1,C392=1,C393=7,D393=1,G387=7,G388=0,G389=0,G390=0,G391=0).items():
            got,formula=vals[addr]
            require(formula and abs(float(got)-n)<1e-8,(addr,got,formula))
        ids={r[20]:r for r in cfg['traces']}
        require(len(ids)==7 and len({r[22]for r in ids.values()})==6,'Review coverage')
        previous={r[20]:r for r in cfg['reassessment']}
        for sid,row in ids.items():
            if row[2]=='Type citation':
                record,=[r for r in cfg['holotypes'] if r[23]==sid]
                require((record[22],record[24],record[25])==(row[23],row[22],'CMVP-B002-O0007') and row[13]=='Agreement',sid)
                continue
            x=previous[sid]
            require([row[i]for i in [0,1,11,12,13,22,23,24]]==[x[0],x[1],x[7] or x[12],x[13],x[2],x[22],x[21],x[25]],sid)
    report.update(batch='CMVP-B026',workbook=BOOK.name,B025_workbook_sha256=digest(prior.BOOK),
        B026_sha256=digest(batch.OUT),B026_inputs=batch.manifest(),latest_review_groups=6,distinct_in_this_review=7,
        new_specimen_proposals=0,pending_evidence_notes=7,confirmed_cast_models=0,
        approval_scope='Six follow-ups and one type citation note only. All earlier approvals remain independent and pending.')
    return report

def crosscheck():
    import specimen_review
    batch.run(False)
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    d=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    require(d['conflictReview']==batch.previous.reader() and d['traceReview']==batch.reader(),'Reader datasets')
    report=json.loads(REPORT.read_text('utf8'))
    require(digest(BOOK)==report['workbook_sha256'] and digest(batch.OUT)==report['B026_sha256'],'Release checksums')
    records={r[0]:r for r in d['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as old:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==old.read(file),'Source sheet changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:
                def earlier(f):
                    return {k+str(n):v for n,cells in sheet_rows(f,4,spacers=(69,))if n<=385
                            for k,v in read_cells(cells).items() if (n,k)!=(3,'C')}
                require(earlier(z)==earlier(old),'Previous summary')
                continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(old,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        for n,cells in sheet_rows(z,31):
            if n==1:continue
            row=read_cells(cells)
            sid=row['U'][0]
            v=records[sid]
            r=d['traceReview'][sid]
            require(row['A']==(v[2],f'HYPERLINK("{v[23]}","{v[2]}")') and row['D'][0]=='Pending',sid)
            require(row['AA'][0]=='\n'.join('  ·  '.join(h) for h in r['comparison']),sid+' comparison')
            require(row['AH'][0]=='\n'.join(f'{i}. {x[2]}' for i,x in enumerate(r['refs'],1)),sid+' pages')
            require(all(row[col]==(label,f'HYPERLINK("{url}","{label}")') for col,(label,url,loc)
                        in zip(('AB','AC','AD','AE','AF','AG'),r['refs'])),sid+' citations')
            require(row['W'][0]==d['groups'][v[1]]['id'] and all(row.get(k,('',None))[0]==r.get(field,'')
              for k,field in [('C','result'),('G','title'),('H','evidence'),('I','limitation'),
                              ('J','need'),('K','confidence'),('L','prior_name'),('M','model')]),sid)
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
        require(not BOOK.exists(),'Keep existing B026 decisions')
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
