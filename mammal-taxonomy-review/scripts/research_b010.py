"""Mammal catalogue B010. Read-only baseline and a separately keyed evidence database.
Build from the pinned Carnegie export or the saved, occurrence-matched age extract.
"""
import collections, csv, gzip, io, json, re, sqlite3, sys, tempfile, zipfile
from contextlib import closing
from pathlib import Path
import research_b009 as old
from research_b009 import require, digest, display, ROOT, DB
import specimen_review as reader

BASE=ROOT/'research/B010'
WORK=ROOT/'.work/B010'
OUT=BASE/'CMVP-B010-evidence.sqlite'
EXTRACT=BASE/'publisher_ages.tsv.gz'
ZIP=WORK/'vert.zip'
ZIP_HASH='308d15ae7fb79c08c31859131b13d67779f36a955da3bb1a5eb8970317ce0ec5'
FIELDS=reader.GEO
PUBLISHER='https://ipt.vertnet.org/resource?r=cm_vertpaleo'
CHART='https://stratigraphy.org/ICSchart/ChronostratChart2024-12.pdf'
names={'a2':'Annals of the Carnegie Museum 2, Montana accounts and Peterson on Oxydactylus',
 'a4':'Annals of the Carnegie Museum 4, Peterson and Douglass on western mammals',
 'a5':'Annals of the Carnegie Museum 5, Douglass on Montana mammals',
 'a9':'Annals of the Carnegie Museum 9, Peterson on Uinta mammals',
 'a12':'Annals of the Carnegie Museum 12, Peterson on Uinta Basin material',
 'a19':'Annals of Carnegie Museum 19, Simpson on fossil mammals',
 'a20':'Annals of Carnegie Museum 20, Peterson on Diplobunops',
 'a21':'Annals of Carnegie Museum 21, Peterson on Uinta mammals',
 'a22':'Annals of Carnegie Museum 22, Peterson on Sthenodectes',
 'a23':'Annals of Carnegie Museum 23, Peterson and Burke',
 'a24':'Annals of Carnegie Museum 24, Wood on heteromyids',
 'a25':'Annals of Carnegie Museum 25, Burke on Uinta rodents',
 'a27':'Annals of Carnegie Museum 27, mammal type descriptions',
 'a38':'Annals of Carnegie Museum 38, rodent and multituberculate accounts',
 'a39':'Annals of Carnegie Museum 39, Eocene and Oligocene mammals',
 'a43':'Annals of Carnegie Museum 43, Guthrie on Lost Cabin and Black on Badwater',
 'a50':'Annals of Carnegie Museum 50, Korth on Oligocene rodents',
 'a52':'Annals of Carnegie Museum 52, Armintodelphys',
 'a61':'Annals of Carnegie Museum 61, primate and rodent descriptions',
 'a64':'Annals of Carnegie Museum 64, Sutton and Korth on Anceney rodents',
 '1005478_djvu':'Douglass, Fossil Mammalia of the White River Beds of Montana',
 'm2':'Memoirs of the Carnegie Museum 2, Peterson on beavers and Douglass on Montana',
 'm11':'Memoirs of the Carnegie Museum 11, Bassariscops willistoni',
 'clark':'Clark and Beerbower, Oligocene sedimentary rocks of the Big Badlands'}
new={'tal':('biostor-216723','Krishtalka (1976), Early Tertiary Adapisoricidae and Erinaceidae'),
 'seto':('biostor-216731','Setoguchi (1978), Badwater Creek, part 16, Cedar Ridge'),
 'korth':('biostor-216746','Korth (1984), Earliest Tertiary evolution and radiation of rodents in North America'),
 'beard':('annalsofcarnegi692000carn','Beard (2000), Carpocristes from the Bison Basin, Annals of Carnegie Museum 69'),
 'samos':('biostor-204544','Black, Krishtalka and Solounias (1980), Turolian rodents and insectivores of Samos')}
def sources(b):
    src={r[0]:[display(r[1]),r[2],r[3]] for r in b.execute('select reference_id,citation,url,doi from publications')}
    arc={v['ocr_file'][:-4]:v['archive_item'] for v in json.loads((old.HERE/'sources.json').read_text('utf8')).values() if v.get('archive_item') and v.get('ocr_file')}
    for k,name in names.items():src[k]=[name,'https://archive.org/details/'+arc[k],'']
    for k,(vol,name) in new.items():src[k]=[name,'https://archive.org/details/'+vol,'']
    src['caravaca']=['Agustí, Garcés and Krijgsman (2006), Evidence for African–Iberian exchanges during the Messinian in the Spanish mammalian record. Gerbils section, Caravaca and Gorafe 1.',
                     'https://doi.org/10.1016/j.palaeo.2006.03.013','10.1016/j.palaeo.2006.03.013']
    for k,(name,url) in {
      'carnegie':('Carnegie Museums, CM Vertebrate Paleontology Collection, v4.5, occurrence.txt (25 Sep 2024)',PUBLISHER),
      'ics':('International Commission on Stratigraphy, International Chronostratigraphic Chart (2024/12)',CHART),
      'dwc':('Darwin Core, GeologicalContext terms and the boundaries of an interval','https://dwc.tdwg.org/terms/'),
      'veles':('Radović and colleagues (2013), Veles hipparions, introduction and table 1','https://www.nhmbeo.rs/wp-content/pdfovi/Bulletin-2013-01.pdf#page=2'),
      'mans':('IGME, IB219, Serie del Mioceno superior de Los Mansuetos','https://info.igme.es/ielig/LIGInfo.aspx?Codigo=IB219'),
      'concud':('IGME, IB218, Yacimiento de mamíferos del Mioceno en Concud','https://info.igme.es/ielig/LIGInfo.aspx?codigo=IB218'),
      'val':('Estudios Geológicos, Rambla de Valdecebro, VDC 5 only','https://estudiosgeol.revistas.csic.es/index.php/estudiosgeol/article/view/781'),
      'ore':('National Park Service, Oreodont, Ancient Grazer of the Badlands','https://home.nps.gov/articles/000/oreodont.htm'),
      'hal':('Utah Geological Survey, Elk Ridge and vicinity, lower Cutler beds, p. 7, regional context only','https://ugspub.nr.utah.gov/publications/misc_pubs/mp-11-1.pdf#page=11'),
      'erk':('Carnivores of Erkertshofen 2, Lower Miocene, regional comparison only','https://www.zobodat.at/pdf/Mitt-Bayer-Staatsslg-Pal-hist-Geol_29_0163-0205.pdf'),
      'vie':('Lartetomys revision, discussion of the age of Vieux-Collonges','https://link.springer.com/article/10.1007/s12549-021-00485-0'),
      'beni':('Miocene giraffids of Béni Mellal, historical local chronology','https://www.persee.fr/doc/geolm_0397-2844_1976_num_3_2_965'),
      'boom':('Geological Survey of Belgium, Boom Clay and historical subdivision of the Oligocene','https://biblio.naturalsciences.be/rbins-publications/memoirs-of-the-geological-survey-of-belgium/pdfs/msgb-2014-60.pdf#page=4')
    }.items():src[k]=[name,url,'']
    return src

def raw(b):
    select="""select s.specimen_id sid,s.identification_id gid,r.catalogNumber cat,r.occurrenceID oid,
    r.verbatimScientificName nam,r.higherClassification hc,r.typeStatus flag,r.verbatimLocality loc,r.preparations prep,r.formation form,
    r.member,r.fieldNumber field,r.recordedBy donor,r.issue,s.catalogue_url url,g.opinion_id op,g.queue_position pos,g.research_status status,
    g.museum_family family,g.museum_order ord,r.earliestEraOrLowestErathem era,r.earliestPeriodOrLowestSystem per,
    r.earliestEpochOrLowestSeries ep,r.earliestAgeOrLowestStage ag """
    return {r['sid']:dict(r) for r in b.execute(select+reader.SOURCE+' join group_review g using(identification_id) order by c.source_row')}

def export(rows):
    require(digest(ZIP)==ZIP_HASH,'The publisher file must be v4.5 as retrieved. Use the frozen extract if the live version changed.')
    ids={r['oid']:r for r in rows.values()}
    require(len(ids)==66463,'Occurrence keys')
    out=io.StringIO()
    w=csv.writer(out,delimiter='\t',lineterminator='\n')
    w.writerow(['specimen_id','occurrenceID']+FIELDS)
    norm=lambda x:' '.join(x.split())
    with zipfile.ZipFile(ZIP) as z,z.open('occurrence.txt') as f:
        require(b'6720aee6-2aad-446d-bb97-ba009d1b5666/v4.5' in z.read('eml.xml'),'Wrong publisher')
        matched=set()
        for n,p in enumerate(csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE),1):
            r=ids.get(p['occurrenceID'])
            if not r:continue
            require(r['sid'] not in matched,'Ambiguous occurrence key')
            matched.add(r['sid'])
            for a,c in [('cat','catalogNumber'),('nam','scientificName'),('hc','higherClassification'),('loc','verbatimLocality')]:
                require(norm(r[a])==norm(p[c]),r['sid']+' '+c)
            require(r['flag'].lower()==p['typeStatus'].lower(),'Publisher type disagreement')
            for a in FIELDS:
                require(p[a]==p[a.replace('earliest','latest').replace('Lowest','Highest')],'Unequal publisher boundaries')
            w.writerow([r['sid'],r['oid']]+[p[a] for a in FIELDS])
        require(n==84309 and matched==set(rows),'Incomplete export')
    EXTRACT.write_bytes(gzip.compress(out.getvalue().encode(),mtime=0))
    print('Age extract',digest(EXTRACT))

def load_ages(rows):
    require(digest(EXTRACT)=='cc4be211c50c78de25023cc0505cacc13a305860ccfeca561ed52572653d8b1f','Age extract checksum')
    with gzip.open(EXTRACT,'rt',encoding='utf8') as f:
        it=csv.reader(f,delimiter='\t')
        require(next(it)==['specimen_id','occurrenceID']+FIELDS,'Wrong age extract')
        data={}
        for sid,oid,*fields in it:
            require(sid not in data and rows[sid]['oid']==oid and len(fields)==4,'Source keys')
            data[sid]=fields
    require(data.keys()==rows.keys(),'Missing publisher ages')
    return data

# Each rule is tested against the unedited GBIF row and the exact publisher wording.
def age_review(r,p):
    loc=r['loc'].split('|')[-1].strip()
    ep,ag,iss=r['ep'],r['ag'],r['issue']
    sites={
      'SAMOS ISLAND, LOCALITY S-3':('samos','Black and colleagues describe the fossiliferous clay at S-3. Its regional age fits the museum wording.'),
      'SAMOS ISLAND, LOCALITY S-2':('samos','S-2 is the marl below S-3. The paper mentions a Samotherium molar, whereas this record is a phalanx. Only the horizon is compared.'),
      'PIKERMI':('samos','Black and colleagues identify the classic Pikermi fauna as Turolian. No quarry number is recorded.'),
      'VELES, MACEDONIA':('veles','The Veles hipparion literature supports a Turolian fauna in present-day North Macedonia. The label starts with Greece. Check provenance separately before assigning a country or quarry.'),
      'LOS MANSUETOS':('mans','The Spanish geological inventory places the Los Mansuetos section in the upper Miocene.'),
      'CONCUD, TERUEL, CERRO DE LA GARITTA':('concud','The IGME entry for Cerro de la Garita at Concud supports a late Miocene site. Preserve the original locality spelling.'),
      'VALDECEBRO 11, TERUEL':('val','The regional paper concerns a different site, VDC 5. Only the museum export supports the wording for locality 11.')}
    if ag=='Turonian':
        require('EPOCH_OR_SERIES_AND_AGE_OR_STAGE_MISMATCH' in iss,'GBIF issue missing')
        if loc=='CARAVACA':
            require(ep=='Pliocene' and p[2:]==['MIDDLE PLIOCENE','EARLY RUSCINIAN OR LATE TUROLIAN'],'Caravaca')
            require(r['donor']=='HANS DE BRUIJN, UTRECHT: GIFT' and not r['field'] and 29317<=int(r['cat'])<=29321,'Caravaca gift')
            return ('Original 95','Keep alternatives','Keep “Early Ruscinian or Late Turolian” as regional age text. Leave the formal stage open. Check the Utrecht gift register for CM 29317–29321 and the original sampling layer.',
             'GBIF gives Turonian. Carnegie gives Middle Pliocene and two regional alternatives. Agustí and colleagues place de Bruijn’s Caravaca gerbil site in the Early Ruscinian. De Bruijn gave these five other rodent teeth to Carnegie. No field number ties them to the same layer.','caravaca','Early Ruscinian is a lead. Exact age open.')
        require(ep=='Miocene' and p[2:]==['LATE MIOCENE','TUROLIAN'],'Turolian')
        source,evidence=sites[loc]
        if r['cat']=='36305':evidence='The original designation and fig. 8c identify 36305 at S-3, a right first lower molar. The paper explicitly calls the fauna Turolian.'
        return ('Original 95','Restore wording','Retain Miocene. Show Late Miocene and Turolian as the museum age and regional mammal age. Leave the formal stage unassigned.',
          'GBIF shows Turonian, a Cretaceous stage. Carnegie supplied Turolian, a regional mammal age. '+evidence,source,'High for the wording. No finer stage inferred.')
    if r['cat']=='92180':
        return ('Other checks','Check identity','Hold any group name change for this specimen. Check the specimen label, field lot and association with Lime Ridge East 1.',
         'The Permian assignment already occurs in the Carnegie export with Halgaito and Wolfcampian. Oreodonts are Cenozoic mammals. A time-field fix alone cannot establish which material or locality belongs here.','ore','Strong conflict. Correct identification unknown.')
    if loc=='PIKERMI' and ep=='Pliocene':
        return ('Other checks','Check interval','Consider Late Miocene only if this specimen belongs to the classic Pikermi fauna. Retain the supplied epoch in the meantime.',
        'The historical label gives Pliocene. The published Pikermi fauna is Turolian. Eight other records with this locality give Miocene, four explicitly Turolian. No specific quarry is given for this record.','samos','Locality evidence only.')
    if ag=='Burdigalian' and 'MIDDLE' in p[2]:
        source,context={'ERKERTSHOFEN / EICHSTATT':('erk','Erkertshofen 2 has been treated as early Miocene. The label omits the site number.'),
           'VIEUX COLLONGES':('vie','Published work cautions about age assignments for this karst filling.'),
           'BENI MELLAL':('beni','Local age interpretations need checking against the original bed and chronology.')}[loc]
        return ('Other checks','Check interval','Use Miocene at broad resolution. Keep the historical subepoch and stage visible for comparison.',
         'Burdigalian belongs to the early Miocene on the international chart. The museum epoch includes Middle Miocene. '+context,source,'Subdivision open.')
    if ag=='Rupelian' and p[2]=='LATE OLIGOCENE':
        return ('Other checks','Check interval','Use Oligocene broadly. Check the original bed before using an early or late subdivision.',
          'The current chart places Rupelian in the early Oligocene. The museum gives Late Oligocene. Historical subdivisions varied and the place name Boom cannot establish the precise bed.','boom','Subdivision open.')
    if 'AGE_OR_STAGE_RANK_MISMATCH' in iss:
        require(p[2:] == ['LATE PLEISTOCENE','WISCONSINAN/HOLOCENE; RANCHOLABREAN'],'Mixed cave ages')
        return ('Other checks','Keep alternatives','Keep Quaternary as the broad interval. Retain the mixed cave-age text without assigning a single epoch.',
          'The epoch field says Late Pleistocene but the age text also mentions Holocene. The locality alone cannot distinguish a mixed deposit from a single layer. Verify the stratigraphic lot.','dwc','Mixed wording verified. Layer uncertain.')
    if 'EPOCH_OR_SERIES_RANK_MISMATCH' in iss:
        require(p[2].title()==r['per'] and not ep,'Repeated period')
        return ('Other checks','Keep period','Keep '+r['per']+' at period rank. Leave the interpreted epoch blank.',
           'The publisher repeated the period in the epoch field. The GBIF period already expresses that information. There is no evidence here for a narrower epoch.','dwc','High for rank. No redating.')
    if 'PERIOD_OR_SYSTEM_INFERRED_FROM_PARENT_RANK' in iss:
        require(p[1].title()==ep and r['per'] in ('Paleogene','Neogene'),'Parent rank')
        return ('Other checks','Keep period','Keep the interpreted '+r['per']+' period and '+ep+' epoch.',
          'The museum placed an epoch in the period field. GBIF supplied its correct parent period. The two values are compatible on the international chart.','ics','High for rank. No redating.')

# Only explicitly cross-checked companions receive their own linked finding.
links=[
('10177','10178','Possible paratype','Wood names the right upper premolar 10178 as paratype. The number, element and Agate site match.','Check the label before adding paratype status.'),
('10177','10179','Possible paratype','Wood names 10179 as a paratype. The right second lower molar and Agate site match.','Check the label before adding paratype status.'),
('11801 A','11801','Possible paratype','Peterson distinguishes the unsuffixed paratype from the holotype with suffix A. Both are Leota Ranch skeletons. The catalogue groups them under different names.','Check the original name ultimus and the skeleton inventory before adding a type designation.'),
('2925','2926','Possible paratype','Peterson explicitly calls 2926 the paratype of robustus. A measurements table elsewhere uses the same number for an unrelated animal.','Verify the left jaw and label independently of the contradictory table for 2335.'),
('2335','2944','Number conflict','Peterson names 2944 in the paratype paragraph but prints 2926 in the table. The 2944 entry has jaw and dental material, while 2926 is a rodent.','Check the accession ledger and inventory before adding a paratype.'),
('1217','1208','Historical wording','Peterson calls 1208 a cotype in comparisons and explicitly selects 1217 as type. The catalogue lists a separate skeleton in a burrow.','Keep the historical wording. Do not infer a modern type category from that word alone.'),
('3007 A','3007','Number conflict','The adult postcranial inventory aligns with 3007 and Myton Pocket, although the paper also prints 3097.','Keep the adult and juvenile apart and verify the original lot markings.'),
('3007 A','3097','Number conflict','The skull and teeth at Well 2 differ from the vertebrae, shoulder blades and upper arm printed under 3097. Those parts fit 3007.','Check whether the published number was a misprint. Do not renumber.'),
('38762','38763','Site conflict','Korth lists the left molars at Almagre 4. The catalogue gives 3. The right type jaw also has a different station in print.','Compare the two field seasons and station maps separately.'),
('89343','89346','Caption conflict','The figure calls this upper jaw holotype but the type paragraph selects the lower jaw 89343. The upper jaw is listed as referred material.','Retain both readings and withhold a type change pending label verification.')]

def build(b,rs,ps):
    src=sources(b)
    bycat=collections.defaultdict(list)
    for sid,r in rs.items():bycat[r['cat']].append(sid)
    def single(cat):
        require(len(bycat[cat])==1,'Ambiguous catalogue lookup '+cat)
        return bycat[cat][0]
    flags={sid for sid,r in rs.items() if r['flag']=='Holotype'}
    earlier={sid for sid in flags if rs[sid]['status'] in ('Needs review','Unresolved')}
    with closing(sqlite3.connect(reader.EVIDENCE.as_uri()+'?mode=ro',uri=True)) as e:
        require(earlier=={r[0] for r in e.execute('select specimen_id from b009_findings')},'B009 coverage')
    history={r[0]:r[1:] for r in b.execute('select specimen_id,identification_id,opinion_id,reference_locators from type_checks where kind="Flagged holotype"')}
    individual={r[0] for r in b.execute('select specimen_id from individual_checks')}
    independent={r[0] for r in b.execute('select specimen_id from independent_checks')}
    require(set(history)==flags and flags<=individual and len(independent&(flags-earlier))==30,'Previous type checks')
    checks=[];cit=[];related=[];type_ids={}
    def add(kind,key,sid,result,reading,follow,basis,refs):
        checks.append((key,sid,kind,result,display(reading),display(follow),basis,'Pending',None))
        for i,(ref,loc) in enumerate(refs):
            require(loc and src[ref][1].startswith('https://') and len(src[ref][1])<=255,key+' reference '+ref)
            cit.append((key,i,ref,display(loc)))
    records=json.loads((BASE/'types.json').read_text('utf8'))
    for a in records:
        key,sid=a['id'],a['sid']
        r=rs[sid]
        require((r['cat'],r['nam'])==(a['cat'],a['nam']) and history[sid][:2]==(r['gid'],r['op']),'Identity '+key)
        require(sid not in type_ids,'Repeated type')
        type_ids[sid]=a
        locs={x[:15]:x[16:] for x in history[sid][2].split(' | ') if x.startswith('CMVP-')}
        direct=bool(a['locator'])
        refs=[]
        for i,ref in enumerate(a['sources']):
            if i==0 and direct: loc=a['locator']
            elif ref.startswith('CMVP-'):loc=locs.get(ref,'')
            else:loc={'1005478_djvu':'Eumys minor, no. 37, pp. 252–253','clark':'Mesohippus latidens, type entry','a4':'Peterson, Canidae, fig. 6, CM 1603'}[ref]
            refs.append((ref,loc))
        add('Holotype',key,sid,a['result'],a['finding'],a['follow'],
            'Digitized publication text and catalogue' if direct else 'B008 cited evidence and catalogue',refs)
        for cat in a['related']:related.append((key,single(cat)))
    require(set(type_ids)==flags-earlier and len(type_ids)==157,'157 additional types')
    require(collections.Counter(rs[s]['status'] for s in type_ids)=={'Proposed change':86,'No change':71},'Type status')
    for sid,r in rs.items():
        note=age_review(r,ps[sid])
        if not note:continue
        kind,result,follow,why,ref,basis=note
        key='CMVP-B010-A'+sid.split('-')[1]
        refs=[('carnegie',r['oid']+' in occurrence.txt, epoch and stage fields'),(ref,src[ref][0])]
        if ref!='ics':refs.append(('ics','Chart, rank and sequence of the intervals'))
        if r['cat']=='92180':refs.append(('hal','Lower Cutler beds in the region'))
        add(kind,key,sid,result,why,follow,basis,refs)
    for parent,cat,status,reading,follow in links:
        sid=single(cat);typ=single(parent)
        a=type_ids[typ];key='CMVP-B010-L'+sid.split('-')[1]
        require(not rs[sid]['flag'] and (a['id'],sid) in related,'Related record coverage')
        refs=[(ref,loc) for k,i,ref,loc in cit if k==a['id'] and i==0]
        add('Related',key,sid,status,reading,follow,'Compared with CM '+parent,refs)
        related.append((key,typ))
    counter=collections.Counter(t[2] for t in checks)
    require(counter=={'Original 95':95,'Other checks':235,'Related':10,'Holotype':157},str(counter))
    used=sorted(set(t[2] for t in cit))
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)/OUT.name
        with closing(sqlite3.connect(path)) as d:
            d.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE publisher_ages(specimen_id TEXT PRIMARY KEY,identification_id TEXT NOT NULL,opinion_id TEXT NOT NULL,
             occurrenceID TEXT UNIQUE NOT NULL,catalogNumber TEXT,era TEXT,period TEXT,epoch TEXT,stage TEXT) WITHOUT ROWID;
            CREATE TABLE findings(finding_id TEXT PRIMARY KEY,specimen_id TEXT NOT NULL REFERENCES publisher_ages,
             scope TEXT NOT NULL, result TEXT NOT NULL,evidence TEXT NOT NULL,proposal TEXT NOT NULL,basis TEXT NOT NULL,
             decision TEXT NOT NULL DEFAULT 'Pending' CHECK(decision IN ('Pending','Approved','Declined','Deferred')),notes TEXT,
             UNIQUE(specimen_id,scope)) WITHOUT ROWID;
            CREATE TABLE sources(reference_id TEXT PRIMARY KEY,citation TEXT,url TEXT,doi TEXT) WITHOUT ROWID;
            CREATE TABLE citations(finding_id TEXT REFERENCES findings,priority INTEGER,reference_id TEXT REFERENCES sources,locator TEXT,PRIMARY KEY(finding_id,priority)) WITHOUT ROWID;
            CREATE TABLE related(finding_id TEXT REFERENCES findings,specimen_id TEXT REFERENCES publisher_ages,PRIMARY KEY(finding_id,specimen_id)) WITHOUT ROWID;
            CREATE TABLE provenance(item TEXT PRIMARY KEY,value TEXT) WITHOUT ROWID;
            CREATE VIEW review AS SELECT * FROM findings JOIN publisher_ages USING(specimen_id);
            """)
            d.executemany('insert into publisher_ages values(?,?,?,?,?,?,?,?,?)',
                 [(sid,r['gid'],r['op'],r['oid'],r['cat'],*ps[sid]) for sid,r in rs.items()])
            d.executemany('insert into findings values(?,?,?,?,?,?,?,?,?)',checks)
            d.executemany('insert into sources values(?,?,?,?)',[(k,*src[k]) for k in used])
            d.executemany('insert into citations values(?,?,?,?)',cit)
            d.executemany('insert into related values(?,?)',related)
            d.executemany('insert into provenance values(?,?)',[
              ('GBIF baseline SHA256',digest(DB)),('B009 SHA256',digest(reader.EVIDENCE)),('publisher',PUBLISHER),
              ('publisher ZIP SHA256',ZIP_HASH),('publisher extract SHA256',digest(EXTRACT)),('reviewed UTC','2026-12-26'),
              ('source columns','Both raw endpoints were equal for each of the four ranks. No time conversions.'),
              ('type decisions SHA256',digest(BASE/'types.json'))])
            d.commit()
            require(d.execute('pragma integrity_check').fetchone()[0]=='ok' and not list(d.execute('pragma foreign_key_check')),'SQLite')
        if OUT.exists():
            require(digest(OUT)==digest(path),'Existing file differs. Preserve decisions by creating a versioned supplement.')
        else:path.replace(OUT)
    print(dict(counter),len(cit),'citations',digest(OUT))

def read():
    with closing(sqlite3.connect(OUT.as_uri()+'?mode=ro',uri=True)) as d:
        d.row_factory=sqlite3.Row
        require(d.execute('pragma integrity_check').fetchone()[0]=='ok' and not list(d.execute('pragma foreign_key_check')),'B010 integrity')
        items={x['id']:dict(x,refs=[],related=[]) for x in d.execute("""select finding_id id,specimen_id sid,identification_id gid,opinion_id op,
          scope,result,evidence finding,proposal follow,basis method,decision,notes from review order by finding_id""")}
        for key,i,k,l,title,url,doi in d.execute('select finding_id,priority,reference_id,locator,citation,url,doi from citations join sources using(reference_id) order by finding_id,priority'):
            items[key]['refs'].append([k,'Main' if i==0 else 'Comparison',url,l,title,doi])
        for key,sid in d.execute('select * from related order by 1,2'):items[key]['related'].append(sid)
        require(len(items)==497 and all(x['refs'] and x['decision']=='Pending' and not x['notes'] for x in items.values()),'Pending findings')
        ps={r[0]:list(r[1:]) for r in d.execute('select specimen_id,era,period,epoch,stage from publisher_ages')}
        require(len(ps)==66463,'Publisher coverage')
        return ps,items

if __name__=='__main__':
    WORK.mkdir(exist_ok=True,parents=True)
    old.original_state()
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        rows=raw(db)
        if '--extract' in sys.argv:export(rows)
        build(db,rows,load_ages(rows))
    read()
