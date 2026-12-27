"""Assemble the evidence review as a separate decision sheet, retaining the evidence trail."""
from collections import Counter
import json
import sys
import zipfile

import research_b013 as batch
import workbook_b012 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B013.xlsx')
STAGE=ROOT/'.work/B013/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B013.json'
TABS=prior.TABS+['Evidence Review']

def prepare():
    require(digest(prior.BOOK)=='618d954c9dac3f914c6fb0f08e83cdbccdaf48f276592d14908871f8160b8cd9',
            'Preserve edited B012 decisions first')
    cfg=prior.prepare()
    checks=batch.read()
    with batch.readonly(DB) as db:
        rows=batch.prior.prior.previous.raw(db)
    linked=set()
    for row in cfg['literature']:
        sid=row[22]
        x=checks.get(sid)
        if x:
            require((row[20],row[2],row[0])==(x['prior'],x['scope'],rows[sid]['cat']),'Prior result')
            linked.add(sid)
        row.extend([x['result'],x['id']] if x else [None,None])
    require(len(linked)==41 and linked==checks.keys(),'Evidence coverage')
    cfg.update(evidence=[],evidenceLinks=[])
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
        cfg['evidence'].append(row)
        cfg['evidenceLinks'].append(urls)
    return cfg


def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    report.update(batch='CMVP-B013',workbook=BOOK.name,B012_workbook_sha256=digest(prior.BOOK),
                  B013_sha256=digest(batch.OUT),B012_input_sha256=digest(batch.prior.INPUT),
                  input_sha256=digest(batch.INPUT),pending_evidence=len(cfg['evidence']))
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    def number(cell,value):
        got,formula=vals[cell]
        require(formula and float(got)==value,cell+' expected '+str(value)+' got '+got)
    counts={}
    for j,scope in enumerate(batch.SCOPES,135):
        outcomes=Counter(row[2] for row in cfg['evidence'] if row[5]==scope)
        require(vals['B'+str(j)][0]==scope and [outcomes[k] for k in batch.RESULTS]==batch.EXPECTED[scope],scope)
        for letter,state in zip('CDFG',batch.RESULTS):
            number(letter+str(j),outcomes[state])
        number('H'+str(j),sum(outcomes.values()))
        counts[scope]=dict(outcomes)
    report['evidence_by_prior_result']=counts
    for j,(letter,state) in enumerate(zip('CDFG',batch.RESULTS),128):
        number('C'+str(j),report['evidence'][state])
        number('G'+str(j),41 if j==128 else 0)
        number(letter+'138',report['evidence'][state])
    for cell,n in [('C132',41),('G132',41),('H138',41),('G133',0)]:
        number(cell,n)
    current={r[22]:r[2] for r in cfg['followups'] if r[5]!='Additional paratype'}
    current.update({r[22]:r[2] for r in cfg['literature']})
    current.update({r[22]:r[2] for r in cfg['evidence']})
    report['next_steps']=dict(Counter(r[26] for r in cfg['evidence']))
    report['current_95']=dict(Counter(current.values()))
    require([report['current_95'][k] for k in batch.RESULTS]==[67,7,17,4],'Current totals')
    print('B013 verified',counts)
    return report

if __name__=='__main__':
    STAGE.mkdir(exist_ok=True,parents=True)
    cfg=prepare()
    mode=sys.argv[1]
    if mode=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif mode=='assemble':
        require(not BOOK.exists(),'Preserve existing B013 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble or verify')
