"""Separate approval controls for the nine continued checks and 753 newly examined specimens."""
from collections import Counter
import json
import sys
import zipfile

import research_b016 as batch
import workbook_b015 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B016.xlsx')
STAGE=ROOT/'.work/B016/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B016.json'
TABS=prior.TABS+['Priority Records','Unresolved Names']

def prepare():
    require(digest(prior.BOOK)=='745e735c17444aedd93a9d3d4a59756d33e1b80fd9a80337ec9aeec6a6c5ff65',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    with batch.prior.readonly(DB) as db:
        rows=raw(db)
    old={x[22]:x[20] for x in cfg['otherRecords']}
    cfg.update(priority=[],priorityLinks=[],unresolved=[],unresolvedLinks=[])
    for sid,x in batch.read().items():
        v=rows[sid]
        require((x['op'],x['gid'],'')==(v['op'],v['gid'],v['flag']) and old.get(sid,'')==x['prior'],sid)
        a='priority' if x['prior'] else 'unresolved'
        refs=[None]*3
        loc=[None]*3
        links={'0':v['url']}
        for j,(label,url,detail) in enumerate(x['refs']):
            refs[j]=label
            links[str(j+10)]=url
            loc[j]=detail.replace('\r\n','\n')
        row=[v['cat'],v['nam'],x['result'],x['decision'],None,x['level'],x['topic'],x['finding'],x['follow'],x['need'],
            *refs,*loc,', '.join('CM '+rows[p]['cat']for p in x['related']),v['prep'],v['loc'],v['field'],x['id'],x['prior'],
            sid,x['gid'],x['op'],', '.join(x['related']),v['hc'],x['qualifier'],v['oid']]
        require(len(row)==29 and all(not isinstance(t,str) or len(t)<32767 and not t.startswith('=')for t in row),sid)
        cfg[a].append(row)
        cfg[a+'Links'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    detail=Counter(x[5] for x in cfg['unresolved'])
    groups=len({x[23]for x in cfg['unresolved']})
    require(groups==148 and report['priority']==dict(Supported=5,Likely=3,Partial=1) and list(map(detail.get,batch.LEVELS))==[34,248,471],'Population')
    report.update(batch='CMVP-B016',workbook=BOOK.name,B015_workbook_sha256=digest(prior.BOOK),
        B016_sha256=digest(batch.OUT),B016_inputs=batch.manifest(),pending_priority=9,pending_unresolved=753,
        evidence_levels=dict(detail),unresolved_groups=groups,
        new_links=sum(len(x) for a in ('priorityLinks','unresolvedLinks')for x in cfg[a]),
        earlier_screen_only=report['screen_only'],screen_only=64593,distinct_followed_up=1479)
    with zipfile.ZipFile(path) as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    for addr,n in dict(C192=5,C193=3,C194=1,C195=9,G192=9,G193=0,G194=0,G195=0,G196=0,
              C199=34,C200=248,C201=471,C202=753,G199=753,G200=0,G201=0,G202=0,G203=0,C205=1479,C206=64593).items():
        got,f=vals[addr]
        require(f and float(got)==n,(addr,got,f))
    require(float(vals['C203'][0])==groups,'Group total')
    require(report['unresolved']['Synonym proposal']==4 and report['unresolved']['Conflicting accounts']==10,'Evidence details')
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.read()
    require(reader['revisit']==data,'Reader and database')
    records={r[0]:dict(zip(reader['keys'],r,strict=True))for r in reader['rows']if r[0] in data}
    with zipfile.ZipFile(BOOK) as z,zipfile.ZipFile(prior.BOOK) as before:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for sheet in (15,16):
            for n,c in sheet_rows(z,sheet):
                if n==1:continue
                a=read_cells(c)
                get=lambda label:a.get(label,('',None))[0]
                k=get('W')
                x=data[k]
                require(k not in ids and bool(x['prior'])==(sheet==15),k)
                ids.add(k)
                row=records[k]
                group=reader['groups'][row['gid']]
                require([get(c)for c in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
                require([get(c)for c in 'CDFGHIJUV']==[x[q]for q in ['result','decision','level','topic','finding','follow','need','id','prior']],k)
                require(not get('E') and get('Z')==', '.join(x['related']),k)
                for col,(label,url,loc) in zip('KLM',x['refs']):
                    require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")',k)
        require(ids==data.keys(),'Incomplete rows')
    print('Earlier sheets preserved. All new records agree between SQLite, Excel and the page.')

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
        require(not BOOK.exists(),'Preserve existing B016 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
