"""Assemble the literature review as a separate decision sheet, retaining the evidence trail."""
from collections import Counter
import json
import sys
import zipfile

import research_b012 as batch
import workbook_b011 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B012.xlsx')
STAGE=ROOT/'.work/B012/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B012.json'
TABS=prior.TABS+['Literature Review']

def prepare():
    require(digest(prior.BOOK)=='f87f56ec50eb02b046a427d6702a63271ad8ac57d5fa3c06fb18335d5ae4a8b8',
            'Preserve edited B011 decisions first')
    cfg=prior.prepare()
    checks=batch.read()
    with batch.readonly(DB) as db:
        rows=batch.prior.previous.raw(db)
    linked=set()
    for row in cfg['followups']:
        sid=row[22]
        x=checks.get(sid)
        if x:
            require((row[20],row[2],row[0])==(x['prior'],x['scope'],rows[sid]['cat']),'Prior result')
            linked.add(sid)
        row.extend([x['result'],x['id']] if x else [None,None])
    require(len(linked)==64 and linked==checks.keys(),'Literature coverage')
    cfg.update(literature=[],literatureLinks=[])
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
             s['prep'],s['loc'],s['flag'],x['id'],x['prior'],sid,s['gid'],s['op'],', '.join(x['related'])]
        require(len(row)==26 and all(not isinstance(c,str) or len(c)<32767 and not c.startswith('=') for c in row),'Columns')
        cfg['literature'].append(row)
        cfg['literatureLinks'].append(urls)
    return cfg


def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    report.update(batch='CMVP-B012',workbook=BOOK.name,B011_workbook_sha256=digest(prior.BOOK),
                  B012_sha256=digest(batch.OUT),B011_input_sha256=digest(batch.prior.INPUT),
                  input_sha256=digest(batch.INPUT),pending_literature=64)
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    def number(cell,value):
        got,formula=vals[cell]
        require(formula and float(got)==value,cell+' expected '+str(value)+' got '+got)
    counts={}
    for j,scope in enumerate(batch.SCOPES,120):
        outcomes=Counter(row[2] for row in cfg['literature'] if row[5]==scope)
        require(vals['B'+str(j)][0]==scope and [outcomes[k] for k in batch.RESULTS]==batch.EXPECTED[scope],scope)
        for letter,state in zip('CDFG',batch.RESULTS):
            number(letter+str(j),outcomes[state])
        number('H'+str(j),sum(outcomes.values()))
        counts[scope]=dict(outcomes)
    report['literature_by_prior_result']=counts
    for j,(letter,state) in enumerate(zip('CDFG',batch.RESULTS),113):
        number('C'+str(j),report['literature'][state])
        number('G'+str(j),64 if j==113 else 0)
        number(letter+'123',report['literature'][state])
    for cell,n in [('C117',64),('G117',64),('H123',64),('G118',0)]:
        number(cell,n)
    current={r[22]:r[2] for r in cfg['followups'] if r[5]!='Additional paratype'}
    current.update({r[22]:r[2] for r in cfg['literature']})
    report['current_95']=dict(Counter(current.values()))
    require([report['current_95'][k] for k in batch.RESULTS]==[54,8,28,5],'Current totals')
    print('B012 verified',counts)
    return report

if __name__=='__main__':
    STAGE.mkdir(exist_ok=True,parents=True)
    cfg=prepare()
    mode=sys.argv[1]
    if mode=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif mode=='assemble':
        require(not BOOK.exists(),'Preserve existing B012 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble or verify')
