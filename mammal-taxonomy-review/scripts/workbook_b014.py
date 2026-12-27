"""Assemble the source review as a separate decision sheet, retaining earlier findings."""
from collections import Counter
import json
import sys
import zipfile

import research_b014 as batch
import workbook_b013 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B014.xlsx')
STAGE=ROOT/'.work/B014/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B014.json'
TABS=prior.TABS+['Source Review']

def prepare():
    require(digest(prior.BOOK)=='0631fc3bab663f44acea5a089c040dcdfc862e26cf9786b726411c8b00166354',
            'Preserve edited B013 decisions first')
    cfg=prior.prepare()
    checks=batch.read()
    with batch.readonly(DB) as db:
        rows=batch.prior.prior.prior.previous.raw(db)
    linked=set()
    for row in cfg['evidence']:
        sid=row[22]
        x=checks.get(sid)
        if x:
            require((row[20],row[2],row[0])==(x['prior'],x['scope'],rows[sid]['cat']),'Prior result')
            linked.add(sid)
        row.extend([x['result'],x['id']] if x else [None,None])
    require(len(linked)==28 and linked==checks.keys(),'Source coverage')
    cfg.update(rechecks=[],recheckLinks=[])
    for sid,x in checks.items():
        s=rows[sid]
        require((s['gid'],s['op'])==(x['gid'],x['op']),'Workbook IDs')
        refs=[None]*3
        locs=[None]*3
        urls={'0':s['url']}
        for j,(label,_,url,loc,cit,doi) in enumerate(x['refs']):
            refs[j]=label
            # Excel's in-cell line breaks are LF. Preserve the source citation verbatim in SQLite.
            locs[j]=(cit+'\n'+loc).replace('\r\n','\n')
            urls[str(10+j)]=url
        row=[s['cat'],s['nam'],x['result'],x['decision'],None,x['scope'],x['topic'],x['finding'],x['follow'],
             x['method'],*refs,*locs,', '.join('CM '+rows[k]['cat'] for k in x['related']),
             s['prep'],s['loc'],s['flag'],x['id'],x['prior'],sid,s['gid'],s['op'],', '.join(x['related']),x['need']]
        require(len(row)==27 and all(not isinstance(c,str) or len(c)<32767 and not c.startswith('=') for c in row),'Columns')
        cfg['rechecks'].append(row)
        cfg['recheckLinks'].append(urls)
    return cfg


def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    report.update(batch='CMVP-B014',workbook=BOOK.name,B013_workbook_sha256=digest(prior.BOOK),
                  B014_sha256=digest(batch.OUT),B013_input_sha256=digest(batch.prior.INPUT),
                  input_sha256=digest(batch.INPUT),pending_rechecks=len(cfg['rechecks']))
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    def number(cell,value):
        got,formula=vals[cell]
        require(formula and float(got)==value,cell+' expected '+str(value)+' got '+got)
    counts={}
    for j,scope in enumerate(batch.SCOPES,150):
        outcomes=Counter(row[2] for row in cfg['rechecks'] if row[5]==scope)
        require(vals['B'+str(j)][0]==scope and [outcomes[k] for k in batch.RESULTS]==batch.EXPECTED[scope],scope)
        for letter,state in zip('CDFG',batch.RESULTS):
            number(letter+str(j),outcomes[state])
        number('H'+str(j),sum(outcomes.values()))
        counts[scope]=dict(outcomes)
    report['rechecks_by_prior_result']=counts
    for j,(letter,state) in enumerate(zip('CDFG',batch.RESULTS),143):
        number('C'+str(j),report['rechecks'][state])
        number('G'+str(j),28 if j==143 else 0)
        number(letter+'153',report['rechecks'][state])
    for cell,n in [('C147',28),('G147',28),('H153',28),('G148',0)]:
        number(cell,n)
    current={r[22]:r[2] for r in cfg['followups'] if r[5]!='Additional paratype'}
    current.update({r[22]:r[2] for r in cfg['literature']})
    current.update({r[22]:r[2] for r in cfg['evidence']})
    current.update({r[22]:r[2] for r in cfg['rechecks']})
    report['next_steps']=dict(Counter(r[26] for r in cfg['rechecks']))
    report['current_95']=dict(Counter(current.values()))
    require([report['current_95'][k] for k in batch.RESULTS]==[73,6,15,1],'Current totals')
    for col,state in zip('CDFG',batch.RESULTS):
        number(col+'155',report['current_95'][state])
    number('H155',95)
    report['source_review_hyperlinks']=sum(map(len,cfg['recheckLinks']))
    require(report['source_review_hyperlinks']==112,'Atlas and source links')
    print('B014 verified',counts)
    return report

def crosscheck():
    """Compare the actual three artifacts and the preserved earlier worksheet rows."""
    import base64
    import gzip
    import specimen_review
    raw=specimen_review.OUT.read_bytes().split(
        b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(raw,validate=True)))
    data=batch.read()
    require(reader['rechecks']==data,'SQLite and the embedded findings differ')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows'] if r[0] in data}
    require(len(records)==28,'Reader specimens')
    with zipfile.ZipFile(BOOK) as z, zipfile.ZipFile(prior.BOOK) as before:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Original specimen sheet changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:
                continue  # Summary is recalculated and checked in check().
            new,old=sheet_rows(z,i),sheet_rows(before,i)
            next(new)
            next(old)
            for (n,cells),(old_n,previous_cells) in zip(new,old,strict=True):
                current=read_cells(cells)
                require(n==old_n and all(current.get(k)==v for k,v in read_cells(previous_cells).items()),
                        f'Previous data changed in {prior.TABS[i-1]} row {n}')
        prior_rows={r['W'][0]:r for n,c in sheet_rows(z,11) if n>1 for r in [read_cells(c)]}
        seen=set()
        for n,c in sheet_rows(z,12):
            if n==1:
                continue
            r=read_cells(c)
            sid=r['W'][0]
            x=data[sid]
            old=prior_rows[sid]
            require(sid not in seen and old['AB'][0]==r['C'][0]==x['result']
                    and r['U'][0]==old['AC'][0]==x['id'] and old['U'][0]==x['prior']==r['V'][0],sid)
            seen.add(sid)
            row=records[sid]
            g=reader['groups'][row['gid']]
            require([r[k][0] for k in 'ABXY']==[row['cat'],g['name'],g['id'],g['opinion']],sid+' identity')
            require([r[k][0] for k in 'RST']==[reader['strings'][row[k]] for k in ('prep','locality','type')],
                    sid+' catalogue text')
            require([r[k][0] for k in ['C','D','F','G','H','I','J','AA']]==
                    [x[k] for k in ('result','decision','scope','topic','finding','follow','method','need')]
                    and not r.get('E',('',None))[0],sid+' finding or decision')
            for col,ref in zip('KLM',x['refs'],strict=True):
                require(r[col][1]=='HYPERLINK("'+ref[2]+'","'+ref[0]+'")',sid+' citation '+col)
        require(seen==data.keys(),'Source review coverage')
    print('Original specimen sheet identical. Earlier rows, all 28 findings and 84 citations agree.')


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
        require(not BOOK.exists(),'Preserve existing B014 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
