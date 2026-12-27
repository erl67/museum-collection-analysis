"""Read only the public ORNIS release, the review workbooks and AviList."""
from pathlib import Path
import json,gzip,hashlib
ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'.work'
SITE=ROOT.parents[1]/'ericlaslo-website'/'dist'
ATLAS=ROOT.parents[1]/'museum-atlas'
ORNIS=SITE/'ornis'
def load(p):return json.loads(p.read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n):
    data=load(WORK/(n+'.json'))
    file=WORK/'AviList.xlsx' if n=='AviList' else ROOT/f'AviList_{n}_taxonomic_review.xlsx'
    assert data['sha']==digest(file),f'Refresh {n} extract'
    return data
man=load(ORNIS/'catalogue.json')
def obj(h):
    raw=gzip.decompress((ORNIS/'data'/(h+'.json.gz')).read_bytes())
    return json.loads(raw)
def clean(s):return ' '.join(str(s if s is not None else '').split())
def ornis():
    for h in man['records']:
        for row,_ in obj(h):
            yield dict(zip(man['headers'],row,strict=True))
def projects():
    return {k.removeprefix('project/'):v for h in man['projects'] for k,v in obj(h).items()}
def bird_names():
    data=read('AviList')
    taxa={clean(r[4]):[clean(x) for x in r] for r in data['AviList v2026'][1:]}
    assert len(taxa)==33698
    return taxa
