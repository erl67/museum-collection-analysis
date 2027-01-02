"""Read-only integrity check. Use --current for a comparison with the working register."""
import argparse
import gzip
import json
import re
from build import PRIVATE, SOURCE, SITE, ROUTE, MARK, VERSION, ICON, ATLAS, database, jd, sha

def verify(version, current=False):
    if not __debug__ or not re.fullmatch(r'\d+\.\d+(?:\.\d+)?', version):
        raise ValueError('Enable assertions and supply an edition number')
    root=PRIVATE/'checkpoints'/version
    manifest=root/'manifest.json'
    m=json.loads(manifest.read_text('utf8'))
    assert m['edition']==version
    for rel,digest in m['files'].items():
        assert sha(root/rel)==digest, rel
    inventory=json.loads((root/'sources.json').read_text('utf8'))
    for name,digest in inventory.items():
        assert sha(PRIVATE/'sources'/name)==digest, name
    def payload(path):
        return path.read_text('utf8').split(MARK,1)[1].split('</script>',1)[0]
    split=(root/'hosted/index.html').is_file()
    if split:
        from website import NAME
        from literature_files import register
        assets={f.name:f.read_bytes() for f in (root/'hosted/reader').iterdir() if f.is_file()}
        d=register(NAME,(root/'hosted/index.html').read_text('utf8'),assets=assets)
    else:
        data=payload(root/'portable.html')
        assert data==payload(root/'hosted.html')
        d=json.loads(data)
    assert d['totals']==m['totals'] and d['annual']==m['annual']
    assert len(d['ix'])==m['records'] and sorted(p['id'] for p in d['papers'])==m['ids']
    page='hosted/index.html' if split else 'hosted.html'
    checked=[('root',page),('parent',page)]
    if not split:checked.append(('portable','portable.html'))
    for mode,name in checked:
        assert m['checks'][mode]['sha256']==m['files'][name]
        if mode+'-qa.json' in m['files']:
            assert json.loads((root/(mode+'-qa.json')).read_text())==m['checks'][mode]
    if current:
        assert version==VERSION
        dist=SITE/'dist'
        from website import NAME
        from literature_files import MARK as INVENTORY, read_page
        hosted_split=INVENTORY in (dist/NAME).read_text("utf8")
        if split:
            assert hosted_split
            expected=(root/page).read_text('utf8')
            if version=='0.13.2':
                # The website heading changed after the research edition was sealed.
                expected=expected.replace('Amphibian and reptile specimens in published research',
                                          'Herpetology in published research')
                expected=expected.replace('amphibian and reptile records','herpetology records')
                expected=expected.replace('</span> Herpetology</div>','</span> Literature review</div>')
            assert (dist/NAME).read_text('utf8')==expected
        elif not hosted_split:
            assert sha(SOURCE)==m['files']['portable.html']
        if hosted_split:
            # An older seal still verifies the exact archived HTML. Compare the
            # presentation-only website migration by its entire public register.
            assert jd(read_page(dist/NAME,NAME))==jd(d)
        else:
            assert not split and sha(dist/NAME)==m['files'][page]
        assert sha(ICON)==m['icon'] and sha(ATLAS/'dist/data/records.json')==m['atlas']
        from website import discovery, NAME, SEARCH_CUTOFF
        assert m['search_cutoff']==SEARCH_CUTOFF
        maps=discovery.study_files(NAME,(dist/NAME).read_text('utf8'),(dist/'sitemap.xml').read_bytes())
        parts={n for n in m['files'] if re.fullmatch(r'sitemap-herps_studies-\d+\.xml',n)}
        assert parts and parts==set(maps)-{'sitemap.xml'}
        assert parts=={p.name for p in dist.glob('sitemap-herps_studies-*.xml')}
        for name in parts:
            assert sha(dist/name)==m['files'][name] and (dist/name).read_bytes()==maps[name]
        assert (dist/'sitemap.xml').read_bytes()==maps['sitemap.xml']
        if split or not hosted_split:
            for mode,_ in checked:
                assert json.loads((PRIVATE/(mode+'-qa.json')).read_text())==m['checks'][mode]
        else:
            print('Historical seal verified against archived files and QA. Current split website compared by full data.')
        c=database()
        c.execute('begin')
        assert not list(c.execute('pragma foreign_key_check'))
        assert {tuple(r[:3]) for r in d['ix']}==set(c.execute('select g,cat,urn from records'))
        excluded={'snapshot','headers','occurrence','verbatim','records','atlas'}
        tables=sorted(t for t, in c.execute("select name from sqlite_master where type='table'") if t not in excluded)
        count=0
        with gzip.open(root/'audit.jsonl.gz','rt',encoding='utf8') as frozen:
            for t in tables:
                assert re.fullmatch('[a-z_]+',t)
                for i,row in enumerate(c.execute('select * from '+t)):
                    assert frozen.readline()==jd([t,row])+'\n',(t,i)
                    count+=1
            assert frozen.read(1)==''
        c.close()
        print(len(tables),'tables and',count,'archived rows matched the current register in export order')
    print(version,len(m['files']),'files,',len(inventory),'source digests, totals',m['totals'],'manifest',sha(manifest))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version')
    parser.add_argument('--current',action='store_true')
    args=parser.parse_args()
    verify(args.version,args.current)
