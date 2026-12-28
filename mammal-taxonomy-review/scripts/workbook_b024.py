"""Build and verify the family evidence sheets without altering prior decisions."""
from collections import Counter
import json
import sys
import zipfile
import gzip
import base64
import xml.etree.ElementTree as ET

import atlas_links
import research_b024 as batch
import workbook_b023 as prior
from research_b010 import raw
from verify_b008 import read_cells, assemble
from verify import sheet_rows
from research_b009 import ROOT, DB, digest, require, write_json

BOOK=prior.BOOK.with_name('CM_Mammal_Taxonomy_Review_B024.xlsx')
STAGE=ROOT/'.work/B024/excel'
TEMP=STAGE/BOOK.name
REPORT=ROOT/'validation_B024.json'
TABS=prior.TABS+['Family Review','Family Specimens','Atlas Links']

def prepare():
    require(digest(prior.BOOK)=='ff5173b6b4dc68a3a306455441f72bbab624864934e68571409dca679859bb20',
            'Reconcile any existing decisions before producing a new workbook')
    cfg=prior.prepare()
    cfg.update(familyGroups=[],familyGroupsLinks=[],familyRows=[],familyRowsLinks=[],sharedCards=[],
               familyCategories=batch.GROUPS,familyResults=batch.RESULTS)
    with batch.readonly(DB) as db:
        rows=raw(db)
    links=atlas_links.destinations()
    for sid,v in rows.items():
        layer,url=links[sid,v['cat']]
        if '&gbif=' in url:
            cfg['sharedCards'].append([v['cat'],sid[5:],layer[13:],v['nam'],v['flag'] or None,v['prep'],sid,url])
    cfg['sharedCards'].sort(key=lambda r:(int(r[0]),r[1]))
    require(len({r[0]for r in cfg['sharedCards']})==12 and len(cfg['sharedCards'])==19,'Atlas coverage')
    with batch.readonly(batch.OUT) as db:
        for g in db.execute('select * from group_checks order by rowid'):
            sources=list(db.execute('select * from group_sources join sources using(ref) where gid=? order by position',(g['gid'],)))
            labels=[r['label']for r in sources]+[None]*(3-len(sources))
            positions=[r['locator']for r in sources]+[None]*(3-len(sources))
            records=list(db.execute('select * from review where gid=?',(g['gid'],)))
            records.sort(key=lambda x:(int(x['cat'].split()[0]),x['cat']))
            numbered=sum(x['basis'] in ('Published range','Individual number')for x in records)
            cfg['familyGroups'].append([g['name'],g['n'],g['category'],g['decision'],None,g['family'],g['title'],g['reason'],g['need'],
              numbered,sum(bool(x['proposed'])for x in records),g['status'],g['qualifier']or None,g['original_order'],
              g['classification'],'Group evidence only',*labels,g['gid'],g['id'],g['op'],*positions,', '.join(x['cat'] for x in records)])
            cfg['familyGroupsLinks'].append({str(16+i):r['url'] for i,r in enumerate(sources)})
            for r in records:
                sid=r['sid']
                cfg['familyRows'].append([r['cat'],r['name'],r['result'],r['decision'],None,r['scope'],r['level'] or None,
                  r['proposed'] or None,r['detail'] or r['title'],r['need'],r['basis'],r['label'],r['locator'],r['model'] or None,
                  r['material'] or None,r['locality'] or None,r['formation']or None,r['qualifier']or None,r['original_type']or None,
                  sid,r['id'],r['gid'],r['group_check_id'],r['op'],r['prior']or None,r['occurrence'],r['classification'],r['field_number']or None])
                cfg['familyRowsLinks'].append({'0':links[sid,r['cat']][1],'11':r['url']})
    for key in ('familyGroups','familyRows'):
        require(all(r[3]=='Pending' and not r[4] and all(not isinstance(t,str) or
               len(t)<32767 and not t.startswith('=') for t in r)for r in cfg[key]),key)
    return cfg

def check(path,cfg,*,tabs=TABS):
    report=prior.check(path,cfg,tabs=tabs)
    groups,rows=cfg['familyGroups'],cfg['familyRows']
    require(Counter(x[21] for x in rows)=={x[19]:x[1]for x in groups},'Group coverage')
    require(len({x[19]for x in rows})==784 and sum(x[9]for x in groups)==44 and sum(x[10]for x in groups)==3,
            'Family specimen checks')
    with zipfile.ZipFile(path)as z:
        vals={k+str(n):v for n,cells in sheet_rows(z,4,spacers=(69,))for k,v in read_cells(cells).items()}
        for addr,n in dict(C347=13,C348=22,C349=25,C350=6,C351=66,D351=1,G347=66,G351=0,
                           C354=3,C355=33,C356=8,C357=2,C358=25,C359=713,C360=784,G354=784,G358=0,D360=1,
                           C361=44,C362=3,C363=19).items():
            got,formula=vals[addr]
            require(formula and abs(float(got)-n)<1e-8,(addr,got,formula))
        tab=ET.fromstring(z.read('xl/tables/table28.xml'))
        require(tab.get('ref')=='A1:G20' and list(tab)[0].get('ref')=='A1:G20','Atlas filter')
        cards=(read_cells(cells) for n,cells in sheet_rows(z,29) if n>1)
        for a,r in zip(cards,cfg['sharedCards'],strict=True):
            require(a['A']==(r[0],f'HYPERLINK("{r[7]}","{r[0]}")') and
              [a.get(k,('',None))[0]for k in 'BCDEFG']==[y or '' for y in r[1:7]],r[6])
    report.update(batch='CMVP-B024',workbook=BOOK.name,B023_workbook_sha256=digest(prior.BOOK),
            B024_sha256=digest(batch.OUT),B024_inputs=batch.manifest(),latest_review_groups=66,
            distinct_in_this_review=784,earlier_individual_opinions=11,individual_numbers=27,
            numbered_range=17,new_specimen_proposals=3,pending_family_notes=847,atlas_links=66463,
            shared_catalogue_numbers=12,shared_number_links=19,restored_cards=18,approval_scope='Three individual names and 847 evidence notes')
    report['formula_counts']['Atlas Links']=19
    return report

def crosscheck():
    import specimen_review
    batch.run(False)
    blob=specimen_review.OUT.read_bytes().split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    d=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    require(d['familyStudy']==batch.reader()and d['castSources']==batch.previous.by_specimen(),'Reader datasets')
    report=json.loads(REPORT.read_text('utf8'))
    require(digest(BOOK)==report['workbook_sha256'] and digest(batch.OUT)==report['B024_sha256'],'Release checksums')
    records={r[0]:r for r in d['rows']}
    with zipfile.ZipFile(BOOK)as z,zipfile.ZipFile(prior.BOOK)as old:
        for file in ('xl/worksheets/sheet1.xml','xl/tables/table1.xml'):
            require(z.read(file)==old.read(file),'Source sheet changed')
        for i in range(2,len(prior.TABS)+1):
            if i==4:continue
            for (n,cells),(m,prev) in zip(sheet_rows(z,i),sheet_rows(old,i),strict=True):
                require(n==m and read_cells(cells)==read_cells(prev),f'Changed earlier sheet {i}, row {n}')
        for i in (28,29):
            for n,cells in sheet_rows(z,i):
                if n==1:continue
                row=read_cells(cells)
                sid=row['T' if i==28 else 'G'][0]
                v=records[sid]
                require(row['A']==(v[2],f'HYPERLINK("{v[23]}","{v[2]}")'),sid)
                if i==28:
                    gid=d['groups'][v[1]]['id']
                    x=d['familyStudy']['records'].get(sid,{})
                    require(gid==row['V'][0] and row['C'][0]==x.get('result','Group evidence') and
                      row.get('H',('',None))[0]==x.get('proposed','') and row['D'][0]=='Pending',sid)
    print('All source and previous decision rows, specimen links, evidence and pending proposals agree.')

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
        require(not BOOK.exists(),'Preserve existing B024 workbook decisions')
        assemble(STAGE,TEMP)
        report=check(TEMP,cfg)
        TEMP.replace(BOOK)
        write_json(REPORT,report)
        print(BOOK)
    elif mode=='verify':
        require(check(BOOK,cfg)==json.loads(REPORT.read_text('utf8')),'Saved workbook differs')
    else:
        raise ValueError('Use prepare, assemble, verify or crosscheck')
