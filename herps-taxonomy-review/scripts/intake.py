"""Freeze the CM Herps GBIF download and compare, never merge, later CM sources."""
from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
import gzip, json, sqlite3, re, zipfile, unicodedata, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT/'private'
DB = PRIVATE/'herps.sqlite'
ATLAS = ROOT.parents[1]/'museum-atlas'
SITE = ROOT.parents[1]/'ericlaslo-website'
DWCA = Path(json.loads((ATLAS/'atlas.config.json').read_bytes())['layers']['herps']['file']).expanduser().parent
KEY = '76dd8f0d-2daa-4a69-9fcd-55e04230334a'
HASHES = {
    'occurrence.txt':'abf292e6407fd135d40e141d56d3795e541893c8018eb2c8f7372478f53dc9bb',
    'verbatim.txt':'40c2cfca1d104edd8218293e6e15e41b8e624420b72c900c34e25c025098ee46'
}
NEXT = 'b347931fb02aca91e0a679e619162ab088165c0349d6229efbba4d7c91c623d3'
FIELDS = ('scientificName verbatimIdentification identificationQualifier taxonRank verbatimTaxonRank '
          'scientificNameAuthorship higherClassification kingdom phylum class order superfamily family subfamily '
          'tribe subtribe genus genericName subgenus infragenericEpithet specificEpithet infraspecificEpithet '
          'cultivarEpithet nomenclaturalCode taxonRemarks nameAccordingTo nameAccordingToID taxonConceptID '
          'identificationRemarks identificationReferences').split()
TYPES = {'holotype':'types','syntype':'syntypes-paratypes','paratype':'syntypes-paratypes'}
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
def dump(d):
    return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def check(test, message):
    if not test:
        raise ValueError(message)
def atlas():
    root = ATLAS/'dist/data'
    schema = json.loads((root/'records.json').read_bytes())['herps']
    cards = {}
    for group, meta in schema['groups'].items():
        n = count = 0
        for file in meta['files']:
            buf=(root/'herps'/file).read_bytes()
            check(sha256(buf).hexdigest()[:24]+'.json.gz'==file,file)
            strings,rows,_=json.loads(gzip.decompress(buf))
            for number,lon,lat,k,_,_,*a in rows:
                gbif=str(k if isinstance(k,str) else k['gbif'])
                check(gbif not in cards,gbif)
                cards[gbif]=(number,group,lon is not None,strings[a[schema['labels'].index('Type status')]].lower())
                count+=1
                n+=lon is not None
        check((count,n)==(meta['count'],meta['mapped']),group)
    return cards

def norm(s):
    return re.sub(r'(?<!\d)0+(?=\d)','',re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKC',s).casefold()))
def rows(path,size):
    check(digest(path)==HASHES[path.name],path)
    with path.open(encoding='utf-8',newline='') as stream:
        head=stream.readline().rstrip('\r\n').split('\t')
        check(len(set(head))==len(head)==size,head)
        yield head
        for i,line in enumerate(stream,2):
            raw=line.rstrip('\r\n')
            a=raw.split('\t')
            check(len(a)==size,i)
            yield dict(zip(head,a)),raw
def lock(db,tables):
    for t in tables:
        for op in ['update','delete','insert']:
            db.execute(f"create trigger fixed_{t}_{op} before {op} on {t} begin select raise(abort,'Frozen input'); end")
def main():
    PRIVATE.mkdir(exist_ok=True)
    check(not DB.exists(),'Frozen register already present. Build and compare in a clean private directory.')
    target=DB.with_suffix('.tmp')
    check(DWCA.name=='0007113-261203113834103',DWCA)
    metadata=ET.parse(DWCA/'metadata.xml')
    check(metadata.find('.//citation').get('identifier')==DWCA.name and KEY in ''.join(metadata.getroot().itertext()),'predicate')
    info=ET.parse(DWCA/'dataset'/f'{KEY}.xml')
    check(info.getroot().get('packageId')==KEY and '10.15468/lxe6h4' in ''.join(info.getroot().itertext()),KEY)
    headers={}
    for node in ET.parse(DWCA/'meta.xml').getroot():
        f=node.find('.//{*}location').text
        check(node.get('encoding')=='UTF-8' and node.get('fieldsTerminatedBy')==r'\t' and not node.get('fieldsEnclosedBy'),f)
        headers[f]=max(int(col.get('index','0')) for col in node.findall('{*}field'))+1
    check(headers['occurrence.txt']==231 and headers['verbatim.txt']==194,headers)
    report=dict(download=DWCA.name,doi='10.15468/dl.rdcpx2',date='2026-12-07',dataset=KEY,
        hashes={p.name:digest(p) for p in [*DWCA.glob('*.xml'),*DWCA.glob('dataset/*.xml'),*DWCA.glob('*.txt')]},columns=headers,group_fields=FIELDS)
    cards=atlas()
    con=sqlite3.connect(':memory:')
    con.executescript("""
    pragma foreign_keys=on;
    create table meta(k text primary key,v text);
    create table groups(gid text primary key, determination text unique, name text, family text, genus text, rank text, qualifier text);
    create table records(sid text primary key,gbif text unique not null,occ text not null,cat text not null,normalized text,
        gid text references groups, typ text, layer text, mapped integer, prep text, yr text, previous text,
        country text,region text,gbifname text,gbifrank text,gbifclass text,flags text,
        verbatim text not null,interpreted text not null,unique(gid,sid));
    create table later(rowid93 integer primary key,occ text,cat text,exact_sid text references records,comparison text,raw text);
    """)
    core=rows(DWCA/'occurrence.txt',231)
    head=next(core)
    con.execute("insert into meta values('interpreted',?)",(dump(head),))
    index={}
    for r,raw in core:
        k=r['gbifID']
        check(k.isdigit() and k not in index and r['datasetKey']==KEY and (r['institutionCode'],r['collectionCode'])==('CM','Herps'),k)
        index[k]=(r['occurrenceID'],r['catalogNumber'],r['typeStatus'].strip().lower(),r['scientificName'],r['taxonRank'],r['class'],raw)
    ver=rows(DWCA/'verbatim.txt',194)
    h=next(ver)
    con.execute("insert into meta values('verbatim',?)",(dump(h),))
    groups={}; counts=Counter(); types=Counter(); tprep=Counter(); roles=Counter(); hits=Counter()
    old={}
    for v,raw in ver:
        k=v['gbifID']; sid='CMH-'+k
        cat=v['catalogNumber']; occ=v['occurrenceID']; t=v['typeStatus'].strip().lower()
        o,c,status,bn,br,bc,row=index.pop(k)
        check((o,c,status)==(occ,cat,t) and (v['institutionCode'],v['collectionCode'])==('CM','Herps'),sid)
        num,layer,mapped,cardstatus=cards.pop(k)
        check(num==cat and t==cardstatus and TYPES.get(t,layer)==layer and bool(t)==(layer in TYPES.values()),(sid,cat,layer,t,cardstatus))
        det=dump({f:v[f] for f in FIELDS})
        if det not in groups:
            gid='CMHI-'+sha256(('cm-herps-1\n'+det).encode()).hexdigest()[:24]
            groups[det]=gid
            con.execute('insert into groups values (?,?,?,?,?,?,?)',(gid,det,v['scientificName'],v['family'],v['genus'],v['taxonRank'],v['identificationQualifier']))
        gid=groups[det]
        types[t]+=1; tprep[t,v['preparations']]+=1
        flags=[]
        for f in 'nameAccordingTo identificationReferences identifiedBy dateIdentified scientificNameAuthorship previousIdentifications identificationQualifier informationWithheld dataGeneralizations'.split():
            roles[f]+=bool(v[f])
        for flag,match in [('status lead',re.search(r'\b(?:holo|syn|para|lecto|paralecto|neo|co|topo|allo)?types?\b',v['occurrenceRemarks']+' '+v['fieldNotes'],re.I)),
                           ('multiple individuals',int(v['individualCount'])>1),('zero reported',v['individualCount']=='0'),
                           ('mixed lead',re.search(r'\bmixed\b',v['occurrenceRemarks'],re.I)),('class differs',v['class']!=bc),
                           ('qualifier',v['identificationQualifier']),('prior name',v['previousIdentifications']),
                           ('non-simple name',re.search(r'\?|\b(?:cf|aff|sensu|or|x)\b|×',v['scientificName'],re.I))]:
            if match: flags.append(flag);hits[flag]+=1
        con.execute('insert into records values('+','.join('?'*20)+')',(sid,k,occ,cat,norm(cat),gid,t,layer,int(mapped),v['preparations'],v['year'],v['previousIdentifications'],v['country'],v['stateProvince'],bn,br,bc,' | '.join(flags),raw,row))
        old[occ,cat]=(sid,)+tuple(v[f].strip().casefold() for f in ['scientificName','typeStatus','family','genus','order','class'])
        counts[layer]+=1
    check(not cards and not index and len(old)==170040 and types=={'':168044,'holotype':152,'syntype':22,'paratype':1822},types)
    con.executescript("""create index pergroup on records(gid); create index catalog on records(cat);
    create index normalized on records(normalized);
    create view coverage as select groups.*, count(*) n, sum(typ!='') types,sum(typ='holotype') holos,
        sum(typ='syntype') syntypes,sum(typ='paratype') paras,count(distinct gbifname) interpretations
        from groups join records using(gid) group by gid;""")
    report.update(records=len(old),groups=len(groups),types=types,by_layer=counts,fields=roles,leads=hits,
        counts=dict(zip('names type_groups mapped occurrences numbers normalized blank_cat blank_year'.split(),
          con.execute("select count(distinct name),count(distinct case when typ!='' then gid end),sum(mapped),count(distinct occ),count(distinct cat),count(distinct normalized),sum(cat=''),sum(yr='') from records join groups using(gid)").fetchone())))
    save(PRIVATE/'by_preparation.json',[[*k,v] for k,v in tprep.items()])
    archive=PRIVATE/'cm_herps_9.3.zip'
    if archive.exists():
        check(digest(archive)==NEXT,'different publisher snapshot')
        later=Counter()
        with zipfile.ZipFile(archive) as z, z.open('occurrence.txt') as stream:
            h=stream.readline().decode().rstrip('\r\n').split('\t')
            con.execute("insert into meta values('later',?)",(dump(h),))
            for i,b in enumerate(stream,2):
                raw=b.decode().rstrip('\r\n'); a=raw.split('\t')
                check(len(a)==len(h),i)
                v=dict(zip(h,a)); k=v['occurrenceID'],v['catalogNumber']
                orig=old.get(k); changes=[]
                later['rows']+=1
                if orig:
                    later['exact']+=1
                    for before,f in zip(orig[1:],['scientificName','typeStatus','family','genus','order','class']):
                        if v[f].strip().casefold()!=before:changes.append(f);later[f]+=1
                else:
                    changes=['unmatched']; later['unmatched']+=1
                con.execute('insert into later values(?,?,?,?,?,?)',(i,*k,orig[0] if orig else None,' '.join(changes),raw))
        con.execute('create index later_records on later(exact_sid)')
        later['unique_matches']=con.execute("select count(distinct exact_sid) from later").fetchone()[0]
        report.update(ipt93=later,ipt93_hash=NEXT)
    con.execute("insert into meta values('baseline',?)",(dump(report),))
    lock(con,['records','groups','meta','later'])
    con.commit()
    check(con.execute('pragma integrity_check').fetchone()==('ok',),'sqlite')
    dest=sqlite3.connect(target)
    con.backup(dest); dest.close(); con.close();target.rename(DB)
    save(ROOT/'baseline.json',report)
    print(dump(report))
if __name__=='__main__':
    main()
