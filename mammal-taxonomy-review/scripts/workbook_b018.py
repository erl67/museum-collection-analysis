"""Build and check a new approval workbook for specimen rechecks and quarry evidence."""
from collections import Counter
import json
import sys
import re
import zipfile

import research_b018 as batch
import workbook_b017 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B018.xlsx')
STAGE=ROOT/'.work/B018/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B018.json'
TABS=prior.TABS+['Specimen Rechecks','Verdigre Evidence']

def prepare():
    require(digest(prior.BOOK)=='2c05e8921f7b71e3c54a1c45a2aeb66e21b1601428f07218cfcb4cfed98e5a78',
            'Save existing decisions before producing a new workbook')
    cfg=prior.prepare()
    notes=batch.history_notes()
    site=batch.site_notes()
    alternative=batch.age_caveat()
    with batch.readonly(DB) as db:
        rows=raw(db)
    old={(x[22],x[29]=='Age'):x[20] for x in cfg['further']+cfg['verdigre']}
    cfg.update(reinvestigated=[],reinvestigatedLinks=[],quarry=[],quarryLinks=[])
    for x in batch.read().values():
        sid=x['sid']
        v=rows[sid]
        age=x['scope']=='Age'
        require((x['op'],x['gid'],'')==(v['op'],v['gid'],v['flag']) and old[sid,age]==x['prior'],sid)
        a='quarry' if age else 'reinvestigated'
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
        row.extend(batch.WITNESSES.get(v['cat'],(None,)*5)[1:])
        label,url,urn,explanation=notes[sid]
        links[str(len(row))]=url
        row.extend([label,urn,explanation])
        if age:
            if sid in site:
                number,usage,indexed,delta,source=site[sid]
                links[str(len(row))]=source
                row.extend([number,usage,indexed,delta or None])
            else:
                row.extend([None]*4)
            links[str(len(row))]=alternative[1]
            row.extend([alternative[0],alternative[3]])
        require(len(row)==(49 if age else 37) and all(not isinstance(t,str) or len(t)<32767 and not t.startswith('=')for t in row),sid)
        cfg[a].append(row)
        cfg[a+'Links'].append(links)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    detail=Counter(r[5]for r in cfg['reinvestigated'] if r[29]=='Comparison')
    require([detail[k]for k in batch.LEVELS]==[3,63,5] and [report['quarry'][k]for k in batch.AGE]==[7,2,121],'Coverage')
    require(Counter(r[29]for r in cfg['reinvestigated'])==dict(Account=2,Comparison=71),'Scope')
    require(len({r[22] for r in cfg['reinvestigated']+cfg['quarry']})==203,'Distinct specimens')
    report.update(batch='CMVP-B018',workbook=BOOK.name,B017_workbook_sha256=digest(prior.BOOK),
        B018_sha256=digest(batch.OUT),B018_inputs=batch.manifest(),pending_reinvestigated=73,pending_quarry=130,
        historical_matches={r[0]:r[-1] for r in batch.history.editions(batch.history.snapshot())},
        quarry_index_links=len(batch.site_notes()),quarry_index_differences=sum(bool(v[3]) for v in batch.site_notes().values()),
        current_name_totals=dict(numbered=50,published_context=693,possible_cast_source=5,catalogue=5),
        updated_comparison_levels=dict(detail),distinct_in_this_review=203,
        additional_links=sum(len(x)for a in ('reinvestigatedLinks','quarryLinks')for x in cfg[a]))
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,)) for k,v in read_cells(cells).items()}
    for addr,n in dict(C236=2,C237=3,C238=63,C239=5,C240=73,G236=73,G237=0,G238=0,G239=0,G240=0,
              C244=7,C245=2,C246=121,C247=130,G244=130,G245=0,G246=0,G247=0,G248=0,
              C252=50,C253=693,C254=5,C255=5,C256=753,G252=203,G253=203,G254=9,G255=71,G256=75).items():
        got,f=vals[addr]
        require(f and float(got)==n,(addr,got,f))
    for addr,n in dict(C241=44,C248=31).items():
        require(float(vals[addr][0])==n,addr)
    return report

def crosscheck():
    import base64
    import gzip
    import specimen_review
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    reader=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    data=batch.read()
    require((reader['reinvestigated'],reader['quarry'])==batch.sets(data),'Reader and database')
    require((reader['further'],reader['verdigre'])==batch.prior.sets(batch.prior.read()),'Earlier evidence')
    notes=batch.history_notes()
    require(reader["catalogueHistory"]==notes,"Catalogue histories")
    site=batch.site_notes()
    alternative=batch.age_caveat()
    require(reader['siteContext']==site and reader['ageCaveat']==alternative,'Site evidence')
    require(reader['quarrySources']==[batch.load('sources')[key][1] for key in ('vb','vcimg','vp')],'Age source links')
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
        for sheet in (19,20):
            for n,c in sheet_rows(z,sheet):
                if n==1:continue
                a=read_cells(c)
                get=lambda label:a.get(label,('',None))[0]
                k=get('W')
                x=data[get('U')]
                require(x['id'] not in ids and (x['scope']=='Age')==(sheet==20)and x['sid']==k and get('AD')==x['scope'],k)
                ids.add(x['id'])
                if sheet==20:
                    require([get(col)for col in ['AE','AF','AG','AH','AI','AJ']]==
                           ['Eocene','MIDDLE EOCENE','BARSTOVIAN','Middle Miocene','Barstovian','VALENTINE'],k)
                    require(a['AV']==(alternative[0],'HYPERLINK("'+alternative[1]+'","'+alternative[0]+'")')
                            and get('AW')==alternative[3],k)
                    if k in site:
                        number,usage,indexed,delta,source=site[k]
                        require(a['AR']==(number,'HYPERLINK("'+source+'","'+number+'")') and
                                [get(c)for c in ['AS','AT','AU']]==[usage,indexed,delta],k)
                    else:
                        require(not any(get(c)for c in ['AR','AS','AT','AU']),k)
                extra=['AK','AL','AM','AN'] if sheet==20 else ['AE','AF','AG','AH']
                require(tuple(get(col)for col in extra)==batch.WITNESSES.get(get('A'),('',)*5)[1:],x['id'])
                require(get('AC')==reader['exportIds'][k],k)
                label,url,urn,note=notes[k]
                a1,a2,a3=['AO','AP','AQ'] if sheet==20 else ['AI','AJ','AK']
                require(a[a1]==(label,'HYPERLINK("'+url+'","'+label+'")') and get(a2)==urn and get(a3)==note,k)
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
    cited.update(r[2]for r in batch.history.editions(batch.history.snapshot()))
    targets={x['sid'] for x in data.values() if x['level'] in ('Catalogue comparison','Open conflict','Possible cast source') or x['result']in batch.AGE[:2]}
    links=re.findall(r'\[CM (\d+)\]\(../../review/index.html#(CMVP-\d+)\)',guide)
    require(targets<={k for n,k in links},'Missing focus links')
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
    print('Earlier sheets preserved. All new records agree between SQLite, Excel and the page. Documentation links and the focus links verified.')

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
        require(not BOOK.exists(),'Preserve existing B018 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
