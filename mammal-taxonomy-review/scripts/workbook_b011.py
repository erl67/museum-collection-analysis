"""Prepare and validate the type follow-up edition of the mammal workbook."""
from collections import Counter
import json
import sys
import zipfile

import research_b011 as batch
import workbook_b010 as prior
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B011.xlsx')
STAGE=ROOT/'.work/B011/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B011.json'
TABS=prior.TABS+['Type Follow-up']

def prepare():
    require(digest(prior.BOOK)=='1085dc55cbcbd4b0466a212ac0fb55b604eb29f4b060b5e14a8d772fc68a6b53',
            'Preserve edited B010 decisions first')
    cfg=prior.prepare()
    checks=batch.read()
    with batch.readonly(DB) as db:
        rows=batch.previous.raw(db)
    linked=set()
    for tab,at in [('holotypes',23),('companions',15)]:
        for row in cfg[tab]:
            x=checks.get(row[at])
            if x:
                require((row[0],row[at-1],row[2])==(rows[x['sid']]['cat'],x['prior'],x['scope']),'Parent')
                linked.add(row[at])
            row.extend([x['result'],x['id']] if x else [None,None])
    require(linked=={sid for sid,x in checks.items() if x['scope']!='Additional paratype'} and len(linked)==95,
            'Worksheet coverage')
    cfg.update(followups=[],followupLinks=[])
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
        cfg['followups'].append(row)
        cfg['followupLinks'].append(urls)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check_book(path,cfg,tabs=tabs)
    report.update(batch='CMVP-B011',workbook=BOOK.name,B010_workbook_sha256=digest(prior.BOOK),
                  B011_sha256=digest(batch.OUT),input_sha256=digest(batch.INPUT),pending_followups=102)
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    def number(cell,value):
        got,formula=vals[cell]
        require(formula and float(got)==value,cell+' expected '+str(value)+' got '+got)
    scope_counts={}
    all_rows=cfg['followups']
    for j,(scope,count) in enumerate(batch.SCOPES.items(),104):
        outcomes=Counter(row[2] for row in all_rows if row[5]==scope)
        require(sum(outcomes.values())==count and vals['B'+str(j)][0]==scope,'Scope '+scope)
        for letter,state in zip('CDFG',batch.RESULTS):
            number(letter+str(j),outcomes[state])
        number('H'+str(j),count)
        scope_counts[scope]=dict(outcomes)
    report['by_prior_result']=scope_counts
    requested=Counter(r[2] for r in all_rows if r[5]!='Additional paratype')
    for j,(letter,state) in enumerate(zip('CDFG',batch.RESULTS),97):
        number('C'+str(j),requested[state])
        number('G'+str(j),102 if j==97 else 0)
        number(letter+'108',report['followups'][state])
    for cell,n in [('C101',95),('G101',102),('H108',102),('G102',0)]:
        number(cell,n)
    report['requested']=dict(requested)
    print('B011 verified',requested,'plus 7 additional paratypes')
    return report

if __name__=='__main__':
    STAGE.mkdir(exist_ok=True,parents=True)
    cfg=prepare()
    mode=sys.argv[1]
    if mode=='prepare':
        (STAGE/'workbook.json').write_text(json.dumps(cfg,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    elif mode=='assemble':
        require(not BOOK.exists(),'Preserve existing B011 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble or verify')
