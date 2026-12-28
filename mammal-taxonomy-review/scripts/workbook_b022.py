"""Extend the approval workbook with seven evidence notes and a read-only change index."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b022 as batch
from change_levels import RANKS,LEVELS,MULTIPLE,index,counts,multiple
import xml.etree.ElementTree as ET
from verify import NS,letter
import workbook_b021 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B022.xlsx')
STAGE=ROOT/'.work/B022/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B022.json'
TABS=prior.TABS+['Specimen Evidence','Change Levels']

def prepare():
    require(digest(prior.BOOK)=='d88a87ead36611ba7d384942a31e67e85be5726422ec0548449bc340dc9c6380',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    with batch.readonly(DB) as db:
        rows=raw(db)
    old={r[22]:r[20] for r in cfg['tests']}
    cfg.update(investigations=[],investigationsLinks=[])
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
        cfg['investigations'].append(row)
        cfg['investigationsLinks'].append(links)
    cfg['levelRows'],cfg['levelCounts']=proposal_rows()
    return cfg

def proposal_rows():
    with batch.readonly(DB)as db:records,levels=index(db)
    require(levels==batch.by_group(),'Rank index differs')
    values=[]
    for x in sorted(records,key=lambda r:(r['name'].lower(),r['op'])):
        detail=levels[x['id']]
        row=[x['name'],' · '.join(detail),x['n'],x['new'],'\n'.join(k+'    '+' → '.join(v)for k,v in detail.items()),x['qual'],
             MULTIPLE if multiple(detail) else 'One rank' if set(detail)&set(RANKS) else 'Other',
             *[' → '.join(detail[key]) if key in detail else None for key in LEVELS],x['reason'],x['id'],x['op']]
        require(len(row)==19 and not any(str(i).startswith('=') for i in row),x['op'])
        values.append(row)
    return values,counts(records,levels)

def check_levels(z,rows):
    t=ET.fromstring(z.read('xl/tables/table24.xml'))
    require(t.get('ref')==t.find(NS+'autoFilter').get('ref')=='A1:S606','Change filter')
    labels=['Original name','Change level','Specimens','Proposed name','Recorded → proposed','Original qualifier','Scope',*LEVELS,
            'Nature of proposal','Identification ID','Group opinion ID']
    it=sheet_rows(z,25)
    require([v[0]for v in read_cells(next(it)[1]).values()]==labels==[x.get('name') for x in t.find(NS+'tableColumns')],'Rank columns')
    for (n,cells),row in zip(it,rows,strict=True):
        actual=read_cells(cells)
        for j,value in enumerate(row):
            got=actual.get(letter(j+1),('',None))
            require(got==('' if value is None else str(value),None),(n,j,value,got))

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    items=cfg['investigations']
    old={r[22]:r[20]for r in cfg['tests']if r[5]!='Camel teeth'}
    require({r[22]:r[21]for r in items}==old and all(r[29]=='Evidence note only'for r in items),'Scope')
    require(Counter(r[5]for r in items)==dict(zip(batch.LEVELS,[2,1,4])) and
            len({r[22]for r in items})==7 and len({r[23]for r in items})==5,'Selection')
    report.update(batch='CMVP-B022',workbook=BOOK.name,B021_workbook_sha256=digest(prior.BOOK),
            B022_sha256=digest(batch.OUT),B022_inputs=batch.manifest(),new_evidence_notes_pending=7,
            latest_review_groups=5,confirmed_specimen_matches=0,distinct_in_this_review=7,
            investigation_links=sum(map(len,cfg['investigationsLinks'])),changes_by_level=cfg['levelCounts'],
            indexed_group_proposals=605,indexed_records=5678,rank_index_new_decisions=0,cast_source_status='Unconfirmed')
    with zipfile.ZipFile(path)as z:
        check_levels(z,cfg['levelRows'])
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))for k,v in read_cells(cells).items()}
    for addr,n in dict(C316=2,C317=1,C318=4,C319=7,G316=7,G317=0,G318=0,G319=0,G320=0,D319=1,H316=1,
           C328=605,D328=5678).items():
        got,f=vals[addr]
        require(f and abs(float(got)-n)<1e-8,(addr,got,f))
    for i,(key,ns)in enumerate(cfg['levelCounts'].items()):
        r=str(323+i%5)
        fields='BCD' if i<5 else 'FGH'
        require([vals[c+r][0]for c in fields]==[key,*map(str,ns)],(key,ns))
    require(report['investigation_links']==50 and vals['C320'][0]=='5','Citation or group count')
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.by_specimen()
    require(reader['investigations']==data and reader['tests']==batch.prior.by_specimen(),'Reader and database')
    require(reader['changes']==batch.by_group(),'Website proposal details')
    rows,totals=proposal_rows()
    saved=json.loads(REPORT.read_text('utf8'))
    require(saved['changes_by_level']==totals and digest(BOOK)==saved['workbook_sha256'],'Workbook or report differs')
    counted=Counter(reader['groups'][r[1]]['id'] for r in reader['rows'])
    require(all(counted[r[17]]==r[2] for r in rows),'Proposal counts in reader')
    records={r[0]:dict(zip(reader['keys'],r,strict=True)) for r in reader['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as before:
        check_levels(z,rows)
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==before.read(file),'Specimens changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(before,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        ids=set()
        for n,c in sheet_rows(z,24):
            if n==1:continue
            a=read_cells(c)
            get=lambda label:a.get(label,('',None))[0]
            k=get('W')
            x=data[k]
            row=records[k]
            group=reader['groups'][row['gid']]
            require([get(i)for i in 'ABXY']==[row['cat'],group['name'],group['id'],group['opinion']],k)
            require(k not in ids and not get('E')and get('Z')==', '.join(x['related'])and get('V')==reader['tests'][k]['id'],k)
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
    print('Verified original specimen XML, prior decisions, 605 change proposals, seven SQLite and workbook findings, reader, links and guide.')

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
        require(not BOOK.exists(),'Preserve existing B022 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
