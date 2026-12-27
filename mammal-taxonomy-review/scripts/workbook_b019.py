"""Build and check a new approval workbook for specimen rechecks and quarry evidence."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b019 as batch
import workbook_b018 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B019.xlsx')
STAGE=ROOT/'.work/B019/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B019.json'
TABS=prior.TABS+['Detailed Review']

def prepare():
    require(digest(prior.BOOK)=='9b2e9228127cda1b329f46637bb549ce0048c462251c00c54193e1ddacc495e4',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    site=batch.prior.site_notes()
    public=batch.names()
    with batch.readonly(DB)as db:
        rows=raw(db)
    old={x[22]:x[20] for x in cfg['reinvestigated']+cfg['quarry']}
    cfg.update(detailed=[],detailedLinks=[])
    for x in batch.read().values():
        sid=x['sid']
        v=rows[sid]
        require((x['op'],x['gid'],'',x['prior'])==(v['op'],v['gid'],v['flag'],old[sid]),sid)
        refs=[None]*6
        loc=[None]*6
        links={'0':v['url']}
        for j,(label,url,detail) in enumerate(x['refs']):
            refs[j]=label
            links[str(j+10 if j<3 else j+27)]=url
            loc[j]=detail
        if sid in site:
            links['40']=site[sid][-1]
        row=[v['cat'],v['nam'],x['result'],x['decision'],None,x['level'],x['material'],x['finding'],x['follow'],x['need'],
            *refs[:3],x['context'],x['limit'],x['topic'],', '.join('CM '+rows[p]['cat']for p in x['related']),v['prep'],v['loc'],v['field'],
            x['id'],x['prior'],sid,x['gid'],x['op'],', '.join(x['related']),v['hc'],x['qualifier'],v['oid'],x['scope'],
            *refs[3:],*loc,', '.join(x['opinions'])or None,site[sid][0]if sid in site else None]
        entry=public[sid]
        links.update({'41':entry['verbatim'],'42':entry['url']})
        row.extend([entry[k]for k in ['published','parsed','backbone','col','note']]+[str(entry['media'])]+
                   [entry[k]for k in ['gbRank','colRank','gbHigher','colHigher']])
        labels=[None]*5
        locations=[None]*5
        for j,(label,url,loc)in enumerate(entry['links']):
            links[str(51+j)]=url
            labels[j]=label
            locations[j]=loc
        row.extend(labels+locations)
        require(len(row)==61 and all(not isinstance(t,str)or len(t)<32767 and not t.startswith('=')for t in row),sid)
        cfg['detailed'].append(row)
        cfg['detailedLinks'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    items=cfg['detailed']
    require(Counter(r[5]for r in items)==dict(zip(batch.LEVELS,[37,3,3,2,5])) and
            len({r[22]for r in items})==50 and len({r[23]for r in items})==10,'Selection')
    report.update(batch='CMVP-B019',workbook=BOOK.name,B018_workbook_sha256=digest(prior.BOOK),
        B019_sha256=digest(batch.OUT),B019_inputs=batch.manifest(),pending_detailed=50,
        comparison_sets=dict(Counter(r[5]for r in items)),decision_scopes=dict(Counter(r[29]for r in items)),
        gbif_paired=50,gbif_media=0,backbone_higher_rank=sum(r[49]=='Yes'for r in items),
        col_higher_rank=sum(r[50]=='Yes'for r in items),name_source_links=sum(sum(bool(v)for v in r[51:56])for r in items),
        distinct_in_this_review=50,additional_links=sum(map(len,cfg['detailedLinks'])))
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    for addr,n in dict(C262=37,C263=3,C264=3,C265=2,C266=5,C267=50,G262=50,G263=0,G264=0,G265=0,G266=0).items():
        got,f=vals[addr]
        require(f and float(got)==n,(addr,got,f))
    require(float(vals['G267'][0])==10,'Identification groups')
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.by_specimen()
    require(reader['publicNames']==batch.names(),'Public comparisons')
    require(reader['detailed']==data,'Reader and database')
    require((reader['reinvestigated'],reader['quarry'])==batch.prior.sets(batch.prior.read()),'Earlier evidence')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as before:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for n,c in sheet_rows(z,21):
            if n==1:continue
            a=read_cells(c)
            get=lambda label:a.get(label,('',None))[0]
            k=get('W')
            x=data[k]
            row=records[k]
            group=reader['groups'][row['gid']]
            require([get(i)for i in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
            require(k not in ids and not get('E')and get('Z')==', '.join(x['related'])and get('AN')==', '.join(x['opinions']),k)
            ids.add(k)
            require([get(i)for i in [*'CDFGHIJNOPUV','AB','AD']]==[x[t] for t in
                 'result decision level material finding follow need context limit topic id prior qualifier scope'.split()],k)
            for col,loc,(label,url,note) in zip(['K','L','M','AE','AF','AG'],['AH','AI','AJ','AK','AL','AM'],x['refs']):
                require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")'and get(loc)==note,k)
            pub=reader['publicNames'][k]
            require([get(i)for i in ['AP','AQ','AR','AS','AT','AU','AV','AW','AX','AY']]==
                    [str(pub[j])for j in 'published parsed backbone col note media gbRank colRank gbHigher colHigher'.split()],k)
            for col,key in [('AP','verbatim'),('AQ','url')]:
                require(a[col][1]=='HYPERLINK("'+pub[key]+'","'+get(col)+'")',k)
            for col,loc,(label,url,note) in zip(['AZ','BA','BB','BC','BD'],['BE','BF','BG','BH','BI'],pub['links']):
                require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")'and get(loc)==note,k)
            require(get('AO')==reader['siteContext'].get(k,[''])[0] and get('AC')==reader['exportIds'][k],k)
        require(ids==data.keys(),'Incomplete review')
    guide=(batch.BASE/'README.md').read_text('utf8')
    cited={v[1]for v in batch.load('sources').values()}
    cited.update(v[1]for v in batch.public.references().values())
    cited.update(v[k]for v in batch.names().values() for k in ['url','verbatim'])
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
    print('Verified original specimen XML, prior decisions, 50 SQLite, workbook and reader comparisons, links and guide.')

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
        require(not BOOK.exists(),'Preserve existing B019 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
