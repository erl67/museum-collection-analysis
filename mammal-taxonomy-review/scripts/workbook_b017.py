"""Continue conflicting accounts, vole comparisons, other evidence and the independent age review."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b017 as batch
import workbook_b016 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B017.xlsx')
STAGE=ROOT/'.work/B017/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B017.json'
TABS=prior.TABS+['Further Evidence','Verdigre Age']

def prepare():
    require(digest(prior.BOOK)=='a10d9c311d642b87c27495c61adcb0e2e0e76bc06334ddb76be477922021c70f',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    with batch.readonly(DB) as db:
        rows=raw(db)
    old={x[22]:x[20] for x in cfg['unresolved']}
    cfg.update(further=[],furtherLinks=[],verdigre=[],verdigreLinks=[])
    for x in batch.read().values():
        sid=x['sid']
        v=rows[sid]
        age=x['scope']=='Age'
        require((x['op'],x['gid'],'')==(v['op'],v['gid'],v['flag']) and (age or old[sid]==x['prior']),sid)
        a='verdigre' if age else 'further'
        refs=[None]*3
        loc=[None]*3
        links={'0':v['url']}
        for j,(label,url,detail) in enumerate(x['refs']):
            refs[j]=label
            links[str(j+10)]=url
            loc[j]=detail.replace('\r\n','\n')
        row=[v['cat'],v['nam'],x['result'],x['decision'],None,x['level'],x['topic'],x['finding'],x['follow'],x['need'],
            *refs,*loc,', '.join('CM '+rows[p]['cat']for p in x['related']),v['prep'],v['loc'],v['field'],x['id'],x['prior'],
            sid,x['gid'],x['op'],', '.join(x['related']),v['hc'],x['qualifier'],v['oid'],x['scope']]
        if age:
            row.extend([v['ep'],'MIDDLE EOCENE','BARSTOVIAN','Middle Miocene','Barstovian',v['form']])
        require(len(row)==(36 if age else 30) and all(not isinstance(t,str) or len(t)<32767 and not t.startswith('=')for t in row),sid)
        cfg[a].append(row)
        cfg[a+'Links'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    detail=Counter(r[5]for r in cfg['further'] if r[29]=='Comparison')
    require([detail[k]for k in batch.LEVELS]==[16,384,71] and [report['verdigre'][k]for k in batch.AGE]==[3,2,125],'Coverage')
    require(Counter(r[29]for r in cfg['further'])==dict(Account=10,Vole=4,Comparison=471),'Scope')
    require(len({r[22] for r in cfg['further']+cfg['verdigre']})==611,'Distinct specimens')
    report.update(batch='CMVP-B017',workbook=BOOK.name,B016_workbook_sha256=digest(prior.BOOK),
        B017_sha256=digest(batch.OUT),B017_inputs=batch.manifest(),pending_further=485,pending_verdigre=130,
        updated_comparison_levels=dict(detail),distinct_in_this_review=611,
        additional_links=sum(len(x)for a in ('furtherLinks','verdigreLinks')for x in cfg[a]))
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    for addr,n in dict(C213=10,C214=4,C215=471,C216=485,G213=485,G214=0,G215=0,G216=0,G217=0,
              C221=3,C222=2,C223=125,C224=130,G221=130,G222=0,G223=0,G224=0,G225=0,
              C229=16,C230=384,C231=71,C232=471,G229=615,G231=611,G232=615).items():
        got,f=vals[addr]
        require(f and float(got)==n,(addr,got,f))
    for addr,n in dict(C217=123,C225=31,G230=4).items():
        require(float(vals[addr][0])==n,addr)
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.read()
    require((reader['further'],reader['verdigre'])==batch.sets(data),'Reader and database')
    require(reader['revisit']==batch.prior.read(),'Earlier evidence')
    keys={x['sid']for x in data.values()}
    records={r[0]:dict(zip(reader['keys'],r,strict=True))for r in reader['rows']if r[0] in keys}
    with zipfile.ZipFile(BOOK) as z,zipfile.ZipFile(prior.BOOK) as before:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for sheet in (17,18):
            for n,c in sheet_rows(z,sheet):
                if n==1:continue
                a=read_cells(c)
                get=lambda label:a.get(label,('',None))[0]
                k=get('W')
                x=data[get('U')]
                require(x['id'] not in ids and (x['scope']=='Age')==(sheet==18)and x['sid']==k and get('AD')==x['scope'],k)
                ids.add(x['id'])
                if sheet==18:
                    require([get(col)for col in ['AE','AF','AG','AH','AI','AJ']]==
                           ['Eocene','MIDDLE EOCENE','BARSTOVIAN','Middle Miocene','Barstovian','VALENTINE'],k)
                row=records[k]
                group=reader['groups'][row['gid']]
                require([get(c)for c in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
                require([get(c)for c in 'CDFGHIJUV']==[x[q]for q in ['result','decision','level','topic','finding','follow','need','id','prior']],k)
                require(not get('E') and get('Z')==', '.join(x['related']),k)
                for col,(label,url,loc) in zip('KLM',x['refs']):
                    require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")',k)
        require(ids==data.keys(),'Incomplete rows')
    guide=(batch.BASE/'README.md').read_text('utf8')
    cited={a[1]for a in batch.load('sources').values()}
    catalogue={x['sid'] for x in data.values() if x['level']=='Catalogue comparison'}
    checklist=guide.split('### Catalogue-only checklist',1)[1].split('## Independent age proposal',1)[0]
    links=re.findall(r'\[(\d+)\]\(../../review/index.html#(CMVP-\d+)\)',checklist)
    require(len(links)==71 and {k for n,k in links}==catalogue,'Catalogue-only checklist')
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
    print('Earlier sheets preserved. All new records agree between SQLite, Excel and the page. Documentation links and the 71-record checklist verified.')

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
        require(not BOOK.exists(),'Preserve existing B017 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
