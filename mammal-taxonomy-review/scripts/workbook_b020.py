"""Build and check a new approval workbook for ten specimen comparisons."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b020 as batch
import workbook_b019 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B020.xlsx')
STAGE=ROOT/'.work/B020/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B020.json'
TABS=prior.TABS+['Evidence Follow-up']

def prepare():
    require(digest(prior.BOOK)=='562a61a73ddc017b395c0a83baf952c7ea8dc3463761e2aea6db8cd91260c057',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    with batch.readonly(DB) as db:
        rows=raw(db)
    old={r[22]:r[20] for r in cfg['detailed']}
    cfg.update(focused=[],focusedLinks=[])
    for sid,x in batch.by_specimen().items():
        v=rows[sid]
        require((x['op'],x['gid'],'',x['prior'])==(v['op'],v['gid'],v['flag'],old[sid]),sid)
        names=[None]*8
        locations=[None]*8
        links={'0':v['url']}
        for j,(label,url,locator) in enumerate(x['refs']):
            names[j]=label
            locations[j]=locator
            links[str((10 if j<3 else 27 if j<6 else 33)+j)]=url
        row=[v['cat'],v['nam'],x['result'],x['decision'],None,x['level'],x['material'],x['finding'],x['follow'],x['need'],
             *names[:3],x['context'],x['limit'],x['topic'],', '.join('CM '+rows[k]['cat']for k in x['related']),v['prep'],v['loc'],v['field'],
             x['id'],x['prior'],sid,x['gid'],x['op'],', '.join(x['related']),v['hc'],x['qualifier'],v['oid'],x['scope'],
             *names[3:6],*locations[:6],*names[6:],*locations[6:]]
        require(len(row)==43 and all(not isinstance(t,str)or len(t)<32767 and not t.startswith('=')for t in row),sid)
        cfg['focused'].append(row)
        cfg['focusedLinks'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    items=cfg['focused']
    require(Counter(r[5]for r in items)==dict(zip(batch.LEVELS,[3,2,5])) and
            len({r[22]for r in items})==10 and len({r[23]for r in items})==7,'Selection')
    report.update(batch='CMVP-B020',workbook=BOOK.name,B019_workbook_sha256=digest(prior.BOOK),
            B020_sha256=digest(batch.OUT),B020_inputs=batch.manifest(),pending_follow_up=10,
            focus_sets=dict(Counter(r[5]for r in items)),focus_groups=7,
            distinct_in_this_review=10,focus_links=sum(map(len,cfg['focusedLinks'])),focus_references=65,
            new_specimen_determinations=0,chapter_access='Chapters 1 and 2 checked, including table 1 on pp. 15 and 17. Chapter 9 indexed only.')
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))for k,v in read_cells(cells).items()}
    for addr,n in dict(C279=3,C280=2,C281=5,C282=10,G279=10,G280=0,G281=0,G282=0,G283=0,D282=1,H279=1).items():
        got,f=vals[addr]
        require(f and abs(float(got)-n)<1e-8,(addr,got,f))
    require(float(vals['C283'][0])==7 and report['focus_links']==75,'Identification groups or links')
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.by_specimen()
    require(reader['focused']==data and reader['detailed']==batch.prior.by_specimen(),'Reader and database')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as before:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for n,c in sheet_rows(z,22):
            if n==1:continue
            a=read_cells(c)
            get=lambda label:a.get(label,('',None))[0]
            k=get('W')
            x=data[k]
            row=records[k]
            group=reader['groups'][row['gid']]
            require([get(i)for i in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
            require(k not in ids and not get('E')and get('Z')==', '.join(x['related'])and get('V')==reader['detailed'][k]['id'],k)
            ids.add(k)
            require([get(i)for i in [*'CDFGHIJNOPUV','AB','AD']]==[x[t] for t in
                 'result decision level material finding follow need context limit topic id prior qualifier scope'.split()],k)
            for col,loc,(label,url,note) in zip(['K','L','M','AE','AF','AG','AN','AO'],['AH','AI','AJ','AK','AL','AM','AP','AQ'],x['refs']):
                require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")'and get(loc)==note,k)
            require(get('AC')==reader['exportIds'][k],k)
        require(ids==data.keys(),'Incomplete review')
    guide=(batch.BASE/'README.md').read_text('utf8')
    cited={v[1]for v in batch.load('sources').values()}
    for title,href in re.findall(r'\[([^]]+)\]\(([^)]+)\)',guide):
        if href.startswith('https:'):
            require(href in cited,href)
            continue
        file,_,target=href.partition('#')
        require((batch.BASE/file).exists(),file)
        if target.startswith('CMVP-'):
            require(records[target]['cat']==title.removeprefix('CM '),target)
        elif target:
            require('data-view="'+target+'"' in specimen_review.TEMPLATE.read_text('utf8'),target)
    print('Verified original specimen XML, prior decisions, 10 SQLite, workbook and reader comparisons, links and guide.')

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
        require(not BOOK.exists(),'Preserve existing B020 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
