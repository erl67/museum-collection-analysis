"""Extend the approval workbook with six checks of cast sources."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b023 as batch
import workbook_b022 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B023.xlsx')
STAGE=ROOT/'.work/B023/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B023.json'
TABS=prior.TABS+['Cast Sources']

def prepare():
    require(digest(prior.BOOK)=='c3f20f301b4c4801a03420d6742835aa433142b7e20729c80394a557d951ae53',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    with batch.readonly(DB) as db:
        rows=raw(db)
    old={r[22]:r[20] for a in ('further','reinvestigated','investigations') for r in cfg[a]}
    cfg.update(casts=[],castsLinks=[])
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
        cfg['casts'].append(row)
        cfg['castsLinks'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    items=cfg['casts']
    old=batch.earlier()
    require({r[22]:r[21] for r in items}=={k:x['id']for k,x in old.items()} and
            all(r[29]==batch.SCOPE and r[3]=='Pending' and not r[4]for r in items),'Evidence scope')
    require(Counter(r[2]for r in items)==dict(zip(batch.LEVELS,[4,2])) and
            len({r[22]for r in items})==6 and len({r[23]for r in items})==5,'Coverage')
    report.update(batch='CMVP-B023',workbook=BOOK.name,B022_workbook_sha256=digest(prior.BOOK),
            B023_sha256=digest(batch.OUT),B023_inputs=batch.manifest(),new_evidence_notes_pending=6,
            latest_review_groups=5,confirmed_specimen_matches=0,distinct_in_this_review=6,
            cast_links=sum(map(len,cfg['castsLinks'])),cast_source_status='Unconfirmed',
            cast_sources=len(batch.load('sources')),cast_comparisons=sum(len(t)for t in batch.load('comparisons').values()))
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))for k,v in read_cells(cells).items()}
    for addr,n in dict(C334=4,C335=2,C336=6,C338=0,D336=1,G334=6,G335=0,G336=0,G337=0,G338=0,H334=1).items():
        got,f=vals[addr]
        require(f and abs(float(got)-n)<1e-8,(addr,got,f))
    require(report['cast_links']==41 and vals['C337'][0]=='5' and 'Rhinocerotidae' in vals['C344'][0],'Summary')
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.by_specimen()
    require(reader['castSources']==data and reader['investigations']==batch.prior.by_specimen(),'Reader and database')
    require(reader['changes']==batch.prior.by_group(),'Website proposal details')
    require(reader['castComparisons']==batch.load('comparisons')and
            base64.b64decode(reader['leidyPlate'])==batch.PLATE.read_bytes(),'Plate and comparisons')
    old={**reader['further'],**reader['reinvestigated'],**reader['investigations']}
    records_of_interest=[r for r in reader['groups'] if r['name']=='Aceratherium occidentalis']
    require(any(g['n']==3 and g['status']=='Needs review' and g['id']not in reader['changes']and
                reader['opinions'][g['opinion']]['name'].upper()==g['family']=='RHINOCEROTIDAE'
                for g in records_of_interest),'Rhinoceros group')
    rows,totals=prior.proposal_rows()
    saved=json.loads(REPORT.read_text('utf8'))
    require(saved['changes_by_level']==totals and digest(BOOK)==saved['workbook_sha256'],'Workbook or report differs')
    counted=Counter(reader['groups'][r[1]]['id'] for r in reader['rows'])
    require(all(counted[r[17]]==r[2] for r in rows),'Proposal counts in reader')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows']}
    with batch.readonly(batch.OUT) as db:
        occurrences=dict(db.execute('select specimen_id,occurrence_id from review'))
    archive=batch.load('extract')['events']
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as before:
        prior.check_levels(z,rows)
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for n,c in sheet_rows(z,26):
            if n==1:continue
            a=read_cells(c)
            get=lambda label:a.get(label,('',None))[0]
            k=get('W')
            x=data[k]
            row=records[k]
            group=reader['groups'][row['gid']]
            require([get(i)for i in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
            require(k not in ids and not get('E')and get('Z')==', '.join(x['related'])and get('V')==old[k]['id'],k)
            ids.add(k)
            require([get(i)for i in [*'CDFGHIJNOPUV','AB','AD']]==[x[t] for t in
                 'result decision level material finding follow need context limit topic id prior qualifier scope'.split()],k)
            for col,loc,(label,url,note) in zip(['K','L','M','AE','AF','AG','AN','AO'],['AH','AI','AJ','AK','AL','AM','AP','AQ'],x['refs']):
                require(a[col][1]=='HYPERLINK("'+url+'","'+label+'")'and get(loc)==note,k)
            # The reader keeps historical occurrence aliases for a subset that excludes the two Lautrec casts.
            require(get('AC')==occurrences[k]==archive[k][0],k)
            if k in reader['exportIds']:require(reader['exportIds'][k]==occurrences[k],k)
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
    print('Verified original specimen XML, prior decisions, 605 change proposals, six cast SQLite and workbook findings, reader, links and guide.')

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
        require(not BOOK.exists(),'Preserve existing B023 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
