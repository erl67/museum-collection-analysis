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
    data=payload(root/'portable.html')
    assert data==payload(root/'hosted.html')
    d=json.loads(data)
    assert d['totals']==m['totals'] and d['annual']==m['annual']
    assert len(d['ix'])==m['records'] and sorted(p['id'] for p in d['papers'])==m['ids']
    for mode,name in [('portable','portable.html'),('root','hosted.html'),('parent','hosted.html')]:
        assert m['checks'][mode]['sha256']==m['files'][name]
    if current:
        assert version==VERSION
        dist=SITE/'dist'
        assert sha(SOURCE)==m['files']['portable.html']
        assert sha(dist/ROUTE/'index.html')==m['files']['hosted.html']
        assert sha(ICON)==m['icon'] and sha(ATLAS/'dist/data/records.json')==m['atlas']
        name='sitemap-herps_studies-1.xml'
        assert sha(dist/name)==m['files'][name]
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
