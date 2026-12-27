"""Assemble the publication and other specimen checks as separate decision sheets, retaining earlier findings."""
from collections import Counter
import json
import sys
import zipfile

import research_b015 as batch
import workbook_b014 as prior
from research_b010 import raw
import other_specimens as other
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B015.xlsx')
STAGE=ROOT/'.work/B015/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B015.json'
TABS=prior.TABS+['Publication Checks','Other Specimens']

def prepare():
    require(digest(prior.BOOK)=='b904e50cdb7a9ef71e010c8673feb1eff8eeb5ea32f7ad5df7959c594bcce588',
            'Preserve edited B014 decisions first')
    cfg=prior.prepare()
    checks=batch.read()
    with batch.readonly(DB) as db:
        rows=raw(db)
    linked=set()
    for row in cfg['rechecks']:
        sid=row[22]
        x=checks.get(sid)
        if x:
            require((row[20],row[2],row[0])==(x['prior'],x['scope'],rows[sid]['cat']),'Prior result')
            linked.add(sid)
        row.extend([x['result'],x['id']] if x else [None,None])
    require(len(linked)==22 and linked==checks.keys(),'Source coverage')
    cfg.update(publications=[],publicationLinks=[])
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
        cfg['publications'].append(row)
        cfg['publicationLinks'].append(urls)
    more=other.read()
    cfg.update(otherRecords=[],otherLinks=[],reasons=other.ORDER)
    def order(k):
        return other.ORDER.index(more['matches'][k]['result']),int(rows[k]['cat'].split()[0]),k
    for sid in sorted(more['matches'],key=order):
        x=more['matches'][sid]
        r=rows[sid]
        refs=[None]*3
        loc=[None]*3
        links={'0':r['url']}
        for j,(label,url,detail) in enumerate(x['refs']):
            refs[j]=label
            links[str(j+10)]=url
            loc[j]=detail
        require((r['gid'],r['op'],r['flag'])==(x['gid'],x['op'],''),sid)
        new=[r['cat'],r['nam'],x['result'],x['decision'],None,x['published'],x['part'],x['finding'],x['follow'],r['status'],
            *refs,*loc,', '.join('CM '+rows[a]['cat'] for a in x['related']),r['prep'],r['loc'],r['field'],x['id'],r['oid'],sid,x['gid'],x['op'],', '.join(x['related'])]
        require(len(new)==26 and not any(isinstance(a,str) and (a.startswith('=') or len(a)>32767) for a in new),sid)
        cfg['otherRecords'].append(new)
        cfg['otherLinks'].append(links)
    return cfg


def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    report.update(batch='CMVP-B015',workbook=BOOK.name,B014_workbook_sha256=digest(prior.BOOK),
                  B015_sha256=digest(batch.OUT),B014_input_sha256=digest(batch.prior.INPUT),
                  input_sha256=digest(batch.INPUT),pending_publications=len(cfg['publications']))
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    def number(cell,value):
        got,formula=vals[cell]
        require(formula and float(got)==value,cell+' expected '+str(value)+' got '+got)
    counts={}
    for j,scope in enumerate(batch.SCOPES,166):
        outcomes=Counter(row[2] for row in cfg['publications'] if row[5]==scope)
        require(vals['B'+str(j)][0]==scope and [outcomes[k] for k in batch.RESULTS]==batch.EXPECTED[scope],scope)
        for letter,state in zip('CDFG',batch.RESULTS):
            number(letter+str(j),outcomes[state])
        number('H'+str(j),sum(outcomes.values()))
        counts[scope]=dict(outcomes)
    report['publication_checks_by_prior_result']=counts
    for j,(letter,state) in enumerate(zip('CDFG',batch.RESULTS),159):
        number('C'+str(j),report['publications'].get(state,0))
        number('G'+str(j),22 if j==159 else 0)
        number(letter+'169',report['publications'].get(state,0))
    for cell,n in [('C163',22),('G163',22),('H169',22),('G164',0),('C187',726),('G174',726),('G178',726),('G179',0),('G181',66127),('G183',66072),('G185',65346)]:
        number(cell,n)
    for i,reason in enumerate(other.ORDER,174):
        number('C'+str(i),report['otherRecords'][reason])
    current={r[22]:r[2] for r in cfg['followups'] if r[5]!='Additional paratype'}
    current.update({r[22]:r[2] for r in cfg['literature']})
    current.update({r[22]:r[2] for r in cfg['evidence']})
    current.update({r[22]:r[2] for r in cfg['rechecks']})
    current.update({r[22]:r[2] for r in cfg['publications']})
    report['publication_next_steps']=dict(Counter(r[26] for r in cfg['publications']))
    report['current_95']={k:Counter(current.values())[k] for k in batch.RESULTS}
    require([report['current_95'].get(k,0) for k in batch.RESULTS]==[82,1,12,0],'Current totals')
    for col,state in zip('CDFG',batch.RESULTS):
        number(col+'171',report['current_95'].get(state,0))
    number('H171',95)
    report['publication_hyperlinks']=sum(map(len,cfg['publicationLinks']))
    require(report['publication_hyperlinks']==88,'Atlas and source links')
    report.update(other_supplement=digest(other.OUT),other_checks=digest(other.LIST),other_groups=digest(other.GROUPS),pending_other_records=726)
    report.update(printed_numbers=578,prior_type_records=55,screen_only=65346,other_identifications=len({r[23] for r in cfg['otherRecords']}),badwater=dict(listed=27,outside_list=41))
    print('B015 verified',counts)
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
    require(reader['publications']==data,'SQLite and the embedded findings differ')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows'] if r[0] in data}
    require(len(records)==22,'Reader specimens')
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
        prior_rows={r['W'][0]:r for n,c in sheet_rows(z,12) if n>1 for r in [read_cells(c)]}
        seen=set()
        for n,c in sheet_rows(z,13):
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
        more=other.read()
        require(reader['other']==more,'Other findings differ')
        seen=set()
        for n,c in sheet_rows(z,14):
            if n==1:continue
            r=read_cells(c)
            sid=r['W'][0]
            x=more['matches'][sid]
            require(sid not in seen and [r[k][0] for k in ('C','D','H','I','U','W','X','Y')]==
                [x[k] for k in ('result','decision','finding','follow','id','sid','gid','op')],sid)
            for col,ref in zip('KLM',x['refs']):
                require(r[col][1]=='HYPERLINK("'+ref[1]+'","'+ref[0]+'")',sid)
            seen.add(sid)
        require(seen==more['matches'].keys(),'Other coverage')
    print('Specimen sheet unchanged. Prior rows, 22 type checks and 726 unmarked record checks agree.')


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
        require(not BOOK.exists(),'Preserve existing B015 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
