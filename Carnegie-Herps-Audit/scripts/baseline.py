"""Freeze both full primary tables privately and reconcile every record against Atlas."""
import collections, gzip, hashlib, json, re, sqlite3, xml.etree.ElementTree as ET
from pathlib import Path
HOME=Path(__file__).resolve().parents[1]
PRIVATE=HOME/'private'
ATLAS=HOME.parents[1]/'museum-atlas'
DB=PRIVATE/'audit.sqlite'
KEY='76dd8f0d-2daa-4a69-9fcd-55e04230334a'
TABLES={'occurrence':(231,'abf292e6407fd135d40e141d56d3795e541893c8018eb2c8f7372478f53dc9bb'),
        'verbatim':(194,'40c2cfca1d104edd8218293e6e15e41b8e624420b72c900c34e25c025098ee46')}
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def atlas():
    root=ATLAS/'dist/data'
    for group,d in read(root/'records.json')['herps']['groups'].items():
        for name in d['files']:
            with gzip.open(root/'herps'/name) as f:
                strings,rows,_=json.load(f)
                for row in rows:
                    yield str(row[3]),str(row[0]),group,int(row[1] is not None and row[2] is not None)
def norm(cat):return re.sub(r'\W','',cat.casefold())
def build():
    PRIVATE.mkdir(exist_ok=True)
    source=Path(read(ATLAS/'atlas.config.json')['layers']['herps']['file']).expanduser().parent
    meta=ET.parse(source/'metadata.xml')
    schema=ET.parse(source/'meta.xml')
    assert KEY in meta.findtext('dataset/abstract') and source.name in meta.findtext('dataset/title')
    assert ET.parse(next((source/'dataset').glob('*.xml'))).getroot().get('packageId')==KEY
    doi=read(PRIVATE/'sources/download.json')
    assert doi['key']==source.name and doi['predicate']['value']==KEY and doi['totalRecords']==170040 and doi['numberDatasets']==1 and doi['doi']=='10.15468/dl.rdcpx2'
    assert read(PRIVATE/'sources/herps.json')['data']['attributes']['url'].endswith('/'+source.name)
    manifest={str(f.relative_to(source)):sha(f) for f in source.rglob('*') if f.is_file()}
    for name,(n,digest) in TABLES.items():
        assert manifest[name+'.txt']==digest
    assert not DB.exists(), 'Use the existing register. Never replace a cumulative database.'
    tmp=PRIVATE/'baseline.tmp'
    c=sqlite3.connect(tmp)
    c.executescript("""
    pragma cache_size=-190000;
    create table snapshot(archive text primary key, dataset text, download text, hashes text);
    create table headers(name primary key, raw text);
    create table occurrence(g text primary key, urn text, cat text, kind text, cl text, accepted text, original text);
    create table verbatim(g text primary key, original text);
    create table records(id text unique, g text primary key, urn text, cat text, normalized text, numeric text,
       taxon text, cl text, family text, kind text, prep text, field text, other text, remarks text, refs text,
       collector text, event text, country text, locality text, qty text, layer text, mapped int);
    create table atlas(g text primary key,cat text,layer text,mapped int);
    """)
    c.execute('insert into snapshot values(?,?,?,?)',(source.name,KEY,json.dumps(doi),json.dumps(manifest)))
    c.executemany('insert into atlas values(?,?,?,?)',atlas())
    for tab,(n,digest) in TABLES.items():
        with (source/(tab+'.txt')).open(encoding='utf8',newline='') as f:
            head=next(f)
            cols=head.rstrip('\r\n').split('\t')
            assert len(cols)==n and len(cols)==len(set(cols))
            c.execute('insert into headers values (?,?)',(tab,head))
            for raw in f:
                row=raw.rstrip('\r\n').split('\t')
                assert len(row)==n
                d=dict(zip(cols,row))
                assert (d['institutionCode'],d['collectionCode'])==('CM','Herps')
                g,urn,cat=d['gbifID'],d['occurrenceID'],d['catalogNumber']
                status=d['typeStatus'].strip().casefold()
                if tab=='occurrence':
                    assert d['datasetKey']==KEY
                    c.execute('insert into occurrence values(?,?,?,?,?,?,?)',(g,urn,cat,status,d['class'],d['species'],raw))
                else:
                    c.execute('insert into verbatim values(?,?)',(g,raw))
                    c.execute('insert into records values ('+','.join('?'*22)+')',
                      ('H'+g,g,urn,cat,norm(cat),re.sub(r'\D','',cat).lstrip('0'),d['scientificName'],d['class'],d['family'],status,d['preparations'],d['fieldNumber'],d['otherCatalogNumbers'],d['occurrenceRemarks'],d['associatedReferences'],d['recordedBy'],d['eventDate'],d['country'],d['locality'],d['individualCount'],None,None))
    def scalar(q):return c.execute(q).fetchone()[0]
    assert scalar('select count(*) from records join occurrence using(g,urn,cat,kind)')==scalar('select count(*) from occurrence')==scalar('select count(*) from verbatim')==170040
    c.execute('update records as r set (layer,mapped)=(select layer,mapped from atlas a where a.g=r.g and a.cat=r.cat)')
    for field in ('cat','normalized','numeric','kind','taxon','field'):
        c.execute(f'create index by_{field} on records({field})')
    result={k:dict(c.execute(f'select {k},count(*) from records group by {k}')) for k in ('kind','cl','layer','mapped')}
    result['collisions']={k:scalar(f'select count(*) from (select {k} from records group by {k} having count(*)>1)') for k in ('urn','cat','normalized','numeric')}
    result['types-by-preparation']=list(c.execute("select kind,prep,count(*) from records where kind<>'' group by kind,prep"))
    result['sha256']=manifest
    assert result['kind']=={'':168044,'holotype':152,'syntype':22,'paratype':1822}
    assert scalar("select g from records where cat='157606' and layer='alcohol'")=='1143471717'
    print({k:v for k,v in result.items() if k not in ('sha256','types-by-preparation')})
    c.commit()
    assert scalar('pragma quick_check')=='ok'
    c.close()
    tmp.rename(DB)
    (PRIVATE/'baseline.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':build()
