"""Generate one portable reader from frozen input, versioned research and active Atlas."""
from review import *
import base64
sys.path.insert(0,str(ROOT.parent/'review-style'))
import review_layout, review_matches
from functools import lru_cache

PROJECT='herps_taxonomy'
SCRIPTS=ROOT/'scripts'
OUT=ROOT/'review/index.html'
KEYS='gbif cat g type layer material year date country region field collector other count sex stage prep previous gbifName gbifAccepted gbifRank gbifClass gbifOrder gbifFamily laterName sourceFlag cmp portion'.split()
MATERIAL={'alcohol':'Alcohol','skeleton':'Skeleton','partial':'Partial skeleton','formalin':'Formalin','dry':'Dried or skin','skull':'Skull','shell':'Shell','mount':'Mount or cast','cleared':'Cleared and stained','other':'Other or unspecified'}
GUARD=re.compile(r'@|http|°|(?<!\d)\d{1,3}\.\d{3,}|\b(?:address|email|latitude|longitude|mile[s]?|highway|kms?|mi|road|locality|ridge|mountains?|cave|stream|creek|house|river|lake|beach|pond|farm|forest|route|park|junction|bridge|station|township|trail|street|avenue|county|rd|coordinates?)\b',re.I)
@lru_cache(None)
def safe(s):
    return '' if len(s)>130 or GUARD.search(s) else s
@lru_cache(None)
def field(s):
    # Legacy fields can contain narrative site directions. Accept short codes only.
    return s if safe(s) and re.fullmatch(r"(?=.{1,46}$)(?=.*[0-9])[A-Za-z0-9. /#'\-(),+]+",s) and not re.search(r'[A-Za-z]{7,}',s) else ''
def read(name):return (SCRIPTS/name).read_text(encoding='utf8')
def sortkey(r):return tuple((1,int(x)) if x.isdigit() else (0,x) for x in re.split(r'(\d+)',r[1]))
def atlas_icon():
    svg=(ATLAS/'dist/art/atlas-icon.svg').read_text(encoding='utf8').strip()
    return svg.replace('<svg ','<svg aria-hidden="true" ',1).replace('\n',' ')
def unique_cards(cards):
    # Short Atlas addresses must identify the right occurrence even without the ID.
    check(len({c.casefold() for c,*_ in cards.values()})==len(cards)==170040,'ambiguous Atlas number')
def public():
    sys.path.insert(0,str(ATLAS))
    from importer.herps import preparation_group
    con=source()
    con.execute('attach database ? as review',((WORK/'assessment.sqlite').as_uri()+'?mode=ro',))
    g={}; groups=[]
    for x in con.execute('select * from crosswalk order by gid'):
        d=json.loads(x['original'])
        g[x['gid']]=len(groups)
        v={k:d[k] for k in ('scientificName','taxonRank','identificationQualifier','higherClassification','scientificNameAuthorship','class','order','family','genus','specificEpithet','infraspecificEpithet') if d[k]}
        v.update(n=x['n'],op=json.loads(x['opinion']),changes=json.loads(x['rank_changes']))
        groups.append(v)
    for x in con.execute('select * from review.portion'):
        groups[g[x['gid']]]['portion']=dict(op=json.loads(x['opinion']),changes=json.loads(x['rank_changes']))
    for x in con.execute('select * from review.subset'):
        groups[g[x['gid']]]['subset']=dict(op=json.loads(x['opinion']),changes=json.loads(x['rank_changes']))
    for gid,profile in con.execute('select * from review.rank_review'):
        groups[g[gid]]['ranks']=json.loads(profile)
    included=dict(con.execute('select sid,segment from comparison_scope'))
    notes={}
    for x in con.execute('select finding.*,gbif from finding join review.record using(sid,gid)'):
        refs={r['ref']:r['locator'] for r in con.execute('select * from citation where subject=?',(x['sid'],))}
        notes[x['gbif']]=dict(kind=x['kind'],original=x['original_type_name'],text=x['evidence'],related=x['related'],specific=json.loads(x['restricted_opinion']),changes=json.loads(x['rank_changes']),refs=refs)
    for gbif,profile in con.execute('select gbif,profile from review.rank_exception join review.record using(sid)'):
        notes[gbif]['ranks']=json.loads(profile)
    sources={x['ref']:list(x)[1:] for x in con.execute('select * from publication')}
    h,b=[json.loads(con.execute('select v from meta where k=?',(k,)).fetchone()[0]) for k in ('verbatim','interpreted')]
    cards=atlas()
    unique_cards(cards)
    partner=review_matches.targets('herps_literature')
    data=[]; comp={}
    for x in con.execute('select r.*,a.later_name,a.flags as lead from records r join review.record a using(sid,gid,occ,cat,gbif)'):
        k,c,t=x['gbif'],x['cat'],x['typ']
        number,layer,mapped,status=cards.pop(k)
        check((number,status)==(c,t) and (not t or TYPES[t]==layer),(c,k))
        if c in LINK_KEYS:check((k,layer)==LINK_KEYS[c],c)
        v=dict(zip(h,x['verbatim'].split('\t')))
        core=dict(zip(b,x['interpreted'].split('\t')))
        check(not any(z[f] for z in [v,core] for f in ['informationWithheld','dataGeneralizations']),k)
        i=g[x['gid']]
        material=MATERIAL[preparation_group(v['preparations'])]
        previous=safe(v['previousIdentifications'])
        later=safe(x['later_name'])
        lead='Later type lead' if 'unflagged type lead' in x['lead'] else 'Mixed lot lead' if 'mixed lead' in x['lead'] else 'Remark to check' if 'status lead' in x['lead'] and not t else ''
        # A different interpretation, prior determination or documented exception breaks equivalence.
        portion=included.get(x['sid'],0)
        comparison=(i,portion,previous,core['scientificName'],core['acceptedScientificName'],core['taxonRank'],later,lead)
        if t or lead or k in notes or k+'/'+c in partner: comparison=(k,)
        compid=comp.setdefault(comparison,len(comp))
        row=[k,c,i,t.capitalize(),layer,material,int(x['yr'] or 0),v['eventDate'],safe(x['country']),safe(x['region']),
             field(v['fieldNumber']),safe(v['recordedBy']),field(v['recordNumber']) or field(v['otherCatalogNumbers']),
             v['individualCount'],v['sex'],v['lifeStage'],safe(v['preparations']),previous,
             core['scientificName'],core['acceptedScientificName'],core['taxonRank'],core['class'],core['order'],core['family'],later,lead,compid,portion]
        check(len(row)==len(KEYS),k)
        data.append(row)
    check(not cards and len(data)==170040,len(cards))
    data.sort(key=sortkey)
    return dict(version=ev.VERSION,asOf=ev.DATE,keys=KEYS,rows=data,groups=groups,notes=notes,sources=sources,comparisons=len(comp))
def build(refresh=True):
    cache=WORK/'reader.gz'
    if refresh:
        data=public()
        print(len(data['rows']),len(data['groups']),len(data['notes']),data['comparisons'])
        cache.write_bytes(gzip.compress(dump(data).encode(),compresslevel=6,mtime=0))
    html=read('specimen.html').replace('%RELEASE%',ev.VERSION).replace('%ICON%',base64.b64encode(TURTLE.read_bytes()).decode())
    html=review_layout.taxonomy(html,PROJECT)
    with sqlite3.connect((WORK/'assessment.sqlite').as_uri()+'?mode=ro',uri=True) as assessment:
        count,covered=assessment.execute("select count(*),sum(n) from crosswalk where status!='Unreviewed'").fetchone()
        individuals=assessment.execute("select count(*) from finding").fetchone()[0]
    from datetime import date
    day=date.fromisoformat(ev.DATE)
    guide=read('guide.html').replace('%REVIEWDATE%',f'{day.day} {day:%B %Y}').replace('%GROUPS%',f'{count:,}').replace('%COVERED%',f'{covered:,}').replace('%CHECKED%',f'{individuals:,}')
    html=html.replace('%GUIDE%',guide).replace('%SCRIPT%',read('references.js')+'\n'+read('reader.js')).replace('%ATLASICON%',atlas_icon()).replace('%PAYLOAD%',base64.b64encode(cache.read_bytes()).decode())
    check(html.count(atlas_icon())==1,'embedded Atlas artwork')
    check(html.count(review_matches.component(PROJECT))==1 and not re.findall(r'%[A-Z]{4,}%',html),'template')
    dest=OUT.with_suffix('.tmp')
    dest.write_bytes(html.encode('utf8'));dest.replace(OUT)
    print(OUT,OUT.stat().st_size,digest(OUT))
if __name__=='__main__':build('--shell' not in sys.argv)
