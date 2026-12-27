"""Independently check the HTML payload, source fields, joins and browser downloads."""
import base64
import csv
import gzip
import json
import re
import sys
from collections import Counter
from urllib.parse import urlsplit

from catalogue import ROOT, SITE, WORK, clean, digest, load, ornis, read

html = ROOT / 'review/index.html'
stats = load(ROOT / 'validation.json')
assert stats['htmlSHA256'] == digest(html) and stats['htmlBytes'] == html.stat().st_size
page = html.read_text(encoding='utf8')
raw = re.search(r'id="payload">([^<]+)</script>', page)[1]
data = json.loads(gzip.decompress(base64.b64decode(raw, validate=True)))
assert all(stats[k] == v for k, v in data['stats'].items())
assert not re.search(r'<script[^>]*\bsrc=|<link\b(?! rel="icon")|<img[^>]+src="(?!data:)',page,re.I)
icon='data:image/svg+xml;base64,'+base64.b64encode((ROOT/'flamingo.svg').read_bytes()).decode()
assert page.count(icon)==2 and 'docs.google.com/spreadsheets' not in page and 'drive.google.com' not in page
assert not any('google.com' in v for v in map(str,data['sheets'].values()))
assert stats['researchSHA256']==digest(ROOT/'scripts/research.tsv')
assert stats['deepSHA256']==digest(ROOT/'scripts/deep.tsv')
assert stats['skinsSHA256']==digest(ROOT/'scripts/skins.tsv')
assert stats['revisitSHA256']==digest(ROOT/'scripts/revisit.tsv')
assert stats['subspeciesSHA256']==digest(ROOT/'scripts/subspecies.tsv')
source = (SITE / 'index.html').read_text(encoding='utf8')
disclaimer = re.search(r'<p class="independence">.*?</p>',source,re.S)[0]
assert page.count('<footer id="about">')==1 and 'This independent project is unofficial' not in page
assert page.count(disclaimer) == 1 and page.index('id="sources"') < page.index(disclaimer)
assert all(page.count(token)==0 for token in ('%SCRIPT%','%STYLE%','%PAYLOAD%','%FOOTER%'))

groups, strings = data['groups'], data['strings']
rows = {r[0]: r for r in data['rows']}
assert len(rows) == len(data['rows']) == stats['records'] == 207377
assert len(set(g['n'] for g in groups)) == stats['names']
assert set(r[1] for r in rows.values()) == set(range(len(groups)))
assert set(data['notes']) <= rows.keys()
assert all(x[0] in rows for x in data['typeNotes'].values() if x[0])
assert set(data['reassessed']) <= rows.keys()
assert len(set(data['reassessed'])) == stats['reassessedRecords']
assert len(data['labels']) == 9
earlier = {k for k,r in rows.items() if groups[r[1]]['legacy']}
assert len(earlier) == stats['earlierUniqueRecords'] == 17543
sheets={k:set(v) for k,v in data['sheets'].items()}
assert set.union(*sheets.values())==earlier
assert {k:len(v) for k,v in sheets.items()}=={'Eggs':10174,'Fluids':6836,'Types':534}
assert sheets['Types'] & sheets['Eggs']=={'E841'}
atlas_types={k for k,r in rows.items() if strings[r[3]]=='Types'}
assert data['otherLayers']=={'E841':'types'} and 'E841' not in atlas_types
assert sheets['Types']==atlas_types|{'E841'} and len(atlas_types)==533
assert stats['links']['atlasMemberships']==sum(stats['preparations'].values())==207378
assert '<meta name="cm-review" content="all-birds">' in page
assert Counter(strings[rows[k][16]] for k in atlas_types)=={'Holotype':520,'Syntype':13}
assert strings[rows['E841'][3]]=='Eggs' and not rows['E841'][14] and data['typeNotes']['E841'][0]=='P57348'
assert '57348' in data['individual']['E841'][0]
assert len([r for r in rows.values() if r[17]]) == 2196
for book in ['Eggs', 'Fluids', 'Types']:
    for i, row in enumerate(read(book)['Affected records'][5:], 6):
        record = rows[row[0]]
        assert record[17] == i and groups[record[1]]['legacy'] == [book, *row[2:5]]

# Compare against the physical worksheet, including names with repeated original names.
av = read('AviList')
taxa = data['taxa']
for n, t in taxa.items():
    a = list(map(clean, av['AviList v2026'][t[0]-1]))
    assert n == a[4] and t[1:6] == [a[0], a[1], a[2], a[3], a[5]]
    assert t[7:12] == [a[13],a[19],a[25],a[6],a[23]]
    assert a[1] not in ['species','subspecies'] or t[8]
decisions, refs = data['decisions'], data['pubs']
urls = set()
index = load(ROOT / 'scripts/proposals.json')
for k,v in decisions.items():
    a = av['AviList v2026'][int(k)-1]
    assert clean(a[12]) == v['summary']
    assert clean(a[11]) == ', '.join(code for code,_ in v['codes'])
    assert set(v['cited']) <= refs.keys()
    for code,url in v['codes']+v['related']:
        if code == '2026-001':
            assert url.endswith('/checklist/errata/')
            continue
        m = re.fullmatch(r'https://github.com/aviantaxonomy/Proposals-Public/blob/main/(v\d+/\w+)/issues/(N?\d+)\.md',url)
        assert m and m[2] in index[m[1]], url
        urls.add(url)
assert len(urls) == stats['discussions']
with (ROOT/'research/discussions.tsv').open(encoding='utf-8-sig',newline='') as f:
    checked=list(csv.DictReader(f,delimiter='\t'))
assert len(checked)==len({v['GitHub source'] for v in checked})
for v in checked:
    assert v['GitHub source'] in urls and re.fullmatch('[0-9a-f]{40}',v['Git blob SHA-1'])
print(f'Checked {len(checked)} fetched discussions against linked GitHub paths.')
for key,(label,title,url) in refs.items():
    assert title and (not url or (urlsplit(url).hostname and urlsplit(url).scheme in ('http','https')))
    if url.startswith('https://doi.org/'):
        assert re.fullmatch(r'https://doi.org/10\.\d{4,9}/[^\s]+',url),url
    if key.isdigit():
        assert title == clean(av['References'][int(key)-1][1])
    if label == 'Carpenter et al. 2022':
        assert 'warbling vireo' in title.lower() and url.endswith('s41437-022-00529-x')
for g in groups:
    t = g['t']
    assert all(x in taxa and taxa[x][2] in ('species','subspecies') for x in [t,*g['also']] if x)
    assert set(g['refs']) <= refs.keys()
    for key,scope in g['dec']:
        assert decisions[key]['summary']==clean(av['AviList v2026'][taxa[scope][0]-1][12])
    if g['status'] == 'Match':
        assert t == g['n'] and not g['flags']
        assert [g['o'],g['f']] == taxa[t][3:5] and ' '.join(filter(None,g['s'])) == t
    if g['status'] == 'Update':assert t and g['flags']
    if 'Hybrid or intergrade' in g['flags']:assert not t and g['status']=='Review'
    if g['status'] in ['No specimen','Unresolved','Outside scope']:assert not t
    if 'Type citation' in g['flags']:assert g['status']=='Review'

holotypes = set()
seen = set()
outcomes,preps,flags = Counter(),Counter(),Counter()
accessions=Counter()
source_series={}
for original in ornis():
    cat = original['catalogNumber']
    assert cat not in seen
    seen.add(cat)
    row = rows[cat]
    g = groups[row[1]]
    assert [g['n'],g['o'],g['f'],*g['s']] == [clean(original[k]) for k in
        ['scientificName','order','family','genus','specificEpithet','infraspecificEpithet']],cat
    assert row[2] == int(original['year'] or 0)
    if 'skinSource' in g:
        assert g['skinSource']==[clean(original[k]) for k in ('continent','AccessionNumber','OtherCatalogNumbers')],cat
    if 'deepSource' in g:
        assert g['deepSource']==[clean(original[k]) for k in ('verbatimElevation','fieldNotes','AgeComment','reproductiveCondition','disposition','TNumber','occurrenceRemarks')],cat
    acc=clean(original['AccessionNumber'])
    if acc in ('11202','8476','1739','3482'):
        accessions[acc,clean(original['stateProvince'])]+=1
    if 'deepSource' in g or cat in {'P918','P72038','P145539','P145541','P148450','P148452','P172309','S15204','P80155','P80156','P80157','P119452','P104390','P104391','P120684','P102820','P8842'}:
        source_series[cat]=original
    assert [strings[row[i]] for i in [4,5,6,7,8,9,10,13,14]] == [clean(original[k]) for k in
        ['preparations','country','stateProvince','county','locality','Collector','fieldNumber','previousIdentifications','typeStatus']],cat
    assert bool(row[15]&4)==(cat in data['notes'])
    outcomes[g['status']]+=1
    flags.update(g['flags'])
    preps[strings[row[3]]]+=1
    if cat in data['otherLayers']:preps[data['labels'][data['otherLayers'][cat]]]+=1
    entry = strings[row[14]]
    if entry.startswith('Holotype of '):
        holotypes.add(cat)
        name,url,scope,sourceName,peer = data['types'][cat]
        assert entry.startswith('Holotype of '+name+',') and urlsplit(url).hostname
        if sourceName:assert sourceName in taxa
        if peer:assert peer!=cat and url==data['types'][peer][1]
assert seen == rows.keys()
assert {key:stats['typeEntries'][key] for key in data['ornisTypes']}=={
    'Holotype':520,'Paratype':132,'Syntype':40,'Paratopotype':36,'Paralectotype':25,'Lectotype':2}
assert sum(strings[r[16]] in data['ornisTypes'] for r in rows.values())==stats['links']['ornisTypes']==755
assert len(holotypes) == sum(stats['holotypeSources'].values()) == 520
assert 'E841' not in holotypes and 'P57348' in holotypes
assert (outcomes,preps,flags) == (stats['status'],stats['preparations'],stats['flags'])
print(f'Verified {len(rows):,} ORNIS rows, {len(taxa):,} AviList entries, {len(urls)} GitHub paths and {len(holotypes)} holotype citations.')

# The audit file accounts for every previously pending record exactly once.
with (ROOT/'research/records.csv').open(encoding='utf-8-sig',newline='') as ledger:
    records=list(csv.DictReader(ledger))
queued={x['Catalog number']:x for x in records}
assert len(queued)==len(records)==8237
assert set(queued)=={k for k,r in rows.items() if groups[r[1]].get('research') or groups[r[1]]['status'] in ['Review','Unresolved']}
assert Counter(v['First outcome'] for v in records)=={'Review':7676,'Unresolved':561}
assert Counter(v['First outcome'] for v in records if v['Preparation']=='Skins')=={'Review':6436,'Unresolved':83}
assert Counter(v['Research result'] for v in records)==stats['secondPass']
assert Counter(v['First outcome']+' → '+v['Current outcome'] for v in records)==stats['transitions']
assert Counter(v['Preparation']+' · '+v['Research result'] for v in records)==stats['researchByPreparation']
for k,v in queued.items():
    g=groups[rows[k][1]]
    result=v['Research result']
    assert (v['Current outcome'],v['AviList comparison'],v['ORNIS name'])==(g['status'],g['t'],g['n'])
    assert result=='Pending' or g['research'][:3]==[result,v['First outcome'],v['First candidate']]
    if result=='Resolved':
        assert g['status'] in ('Match','Update') and g['t'] and v['Taxon ID']==taxa[g['t']][8]
        assert not set(g['flags']) & {'Type conflict','Type citation','Hybrid or intergrade','Subspecies open'}
    else:assert g['status'] in ('Review','Unresolved')
    if result=='Species only':assert g['status']=='Review' and taxa[g['t']][2]=='species' and 'Subspecies open' in g['flags']
    if result=='Pending':assert g['status']==v['First outcome'] and g['t']==v['First candidate']
assert sum(v['Research result']=='Resolved' for v in records)==8237-outcomes['Review']-outcomes['Unresolved']
for k in ['P'+str(i) for i in range(123768,123772)]:
    assert queued[k]['AviList comparison']=='Pyrocephalus nanus nanus'
    assert '467.md' in queued[k]['Decisions'] and '2016.05.029' in queued[k]['Study links']
for k in ('P137454','P152667'):
    assert queued[k]['AviList comparison']=='Geothlypis velata' and queued[k]['Research result']=='Species only'
    assert '529.md' in queued[k]['Decisions'] and '195-208.pdf' in queued[k]['Study links']
for k in ('P142075','P143089','P143199','P144760','P144761'):
    assert queued[k]['AviList comparison']==groups[rows['P143125'][1]]['t']=='Camptostoma imberbe thyellophilum'
    assert data['typeNotes'][k][0]=='P143125' and '107.md' in queued[k]['Decisions']
    assert 'ukae058' in queued[k]['Study links'] and 'ParkesPhillips_1999' in queued[k]['Study links']
assert queued['P30908']['AviList comparison']=='Nannopterum auritum heuretum'
assert stats['flags']['Type series reviewed']==15 and stats['flags']['Type conflict']==7
for k,v in queued.items():
    g=groups[rows[k][1]]
    if 'Type series reviewed' in g['flags']:
        assert data['types'][k][3]==g['t'] and g['status']=='Update'
    if 'Type conflict' in g['flags']:assert g['status']=='Review' and v['Research result']=='Hold'
assert queued['P39977']['AviList comparison']=='Amazona leucocephala leucocephala'
for k in ['S'+str(i) for i in range(16539,16559)]:
    assert queued[k]['AviList comparison']=='Puffinus boydi'
    assert '01393.x' in queued[k]['Study links'] and '889.md' in queued[k]['Decisions']
    assert 'tb07952.x' in queued[k]['Type publication'] and 'parvus' in queued[k]['Type entry']
for k in ['P171603','P171604','P171605']:assert queued[k]['Research result']=='Species only'
assert queued['A6515']['Current outcome']=='Review'
assert sum('Hybrid' in data['individual'].get(k,[''])[0] and v['ORNIS name']=='Momotus coeruliceps lessonii' and not v['AviList comparison'] for k,v in queued.items())==13
assert all(v['AviList comparison']!='Myrmecocichla nigra' for v in records if v['ORNIS name']=='Kittacincla nigra')
assert all(v['AviList comparison']!='Anthus chii parvus' for v in records if v['ORNIS name']=='Anthus lutescens parvus')
print('Checked all 8,237 original queue records, the 534 worksheet records and targeted evidence exceptions.')

# Independently recover the exact cohort from the audit trail and check the focused download.
reviewed={k:g for k,r in rows.items() if (g:=groups[r[1]]).get('refinement')}
focus={k for k,g in reviewed.items() if g['refinement'][0]=='Species only'}
related=reviewed.keys()-focus
sub=stats['subspecies']
assert len(focus)==sub['skins']==698 and len(related)==sub['related']
assert len({(reviewed[k]['n'],reviewed[k]['refinement'][1]) for k in focus})==49
assert all(queued[k]['Preparation']=='Skins' for k in focus)
assert Counter(g['refinement'][3] for g in reviewed.values())==stats['subspeciesBasis']
assert Counter(reviewed[k]['refinement'][3] for k in focus)==stats['skinBasis']
poly={' '.join(clean(row[4]).split()[:2]) for row in av['AviList v2026'][1:] if len(row)>4 and row[1]=='subspecies'}
mono={k for k in focus if reviewed[k]['refinement'][1] not in poly}
assert mono=={k for k in focus if reviewed[k].get('monotypic')}
assert len(mono)==sub['monotypic']==28 and all(reviewed[k]['t']=='Geothlypis velata' for k in mono)
assert sum(queued[k]['Research result']=='Resolved' for k in focus)==sub['skinResolved']
assert sum(queued[k]['Research result']=='Species only' for k in focus)==sub['skinSpeciesonly']
assert sum(queued[k]['Research result']=='Resolved' for k in related)==sub['otherResolved']
assert sum(queued[k]['Research result']=='Hold' for k in related)==sub['otherHold']
with (ROOT/'research/subspecies.csv').open(encoding='utf-8-sig',newline='') as f:
    subset=list(csv.DictReader(f))
assert len(subset)==len(reviewed) and {v['Catalog number'] for v in subset}==reviewed.keys()
assert {v['Catalog number'] for v in subset[:698]}==focus
waiting={k for k,v in queued.items() if v['Research result']=='Pending' and v['Current outcome']=='Review'
         and 'Hybrid or intergrade' not in groups[rows[k][1]]['flags']}
waiting_skins={k for k in waiting if queued[k]['Preparation']=='Skins'}
assert Counter(queued[k]['Preparation'] for k in waiting)==stats['pendingReview']
assert len(waiting)==413 and not waiting_skins
skin_pass={k:groups[r[1]] for k,r in rows.items() if 'skinPass' in groups[r[1]]}
with (ROOT/'research/skins.csv').open(encoding='utf-8-sig',newline='') as f:
    skin_rows=list(csv.DictReader(f))
assert len(skin_pass)==len(skin_rows)==465 and not (skin_pass.keys() & reviewed.keys())
assert {r['Catalog number']:r for r in skin_rows}=={k:queued[k] for k in skin_pass}
assert Counter(g['research'][0] for g in skin_pass.values())==stats['skinFollowup']
assert sum(stats['skinFollowupBasis'].values())==stats['skinFollowup']['Resolved']
assert len({g['n'] for g in skin_pass.values()})==234
for k,g in skin_pass.items():
    v=queued[k]
    assert v['Preparation']=='Skins' and v['First outcome']=='Review'
    assert v['Previous reasoning']==g['skinPass'] and v['Previous research result']=='Pending'
    assert v['Previous comparison']==v['First candidate'] and v['Reason']==g['why']
    assert g['research'][0] in {'Hold','Resolved'} and g['mode']=='Research'
    assert 'Hybrid or intergrade' not in g['flags']
    assert all(u in urls for u in v['Decisions'].split(' | ') if u)
    assert all(u in {d['GitHub source'] for d in checked} for u in v['Decisions'].split(' | ') if u)
    if g['research'][0]=='Hold':assert g['t']==v['First candidate'] and g['status']=='Review'
for k in ('P142326','P145253','P145316'):
    assert queued[k]['AviList comparison']=='Dicrurus sharpei '+('occidentalis' if k=='P142326' else 'sharpei')
    assert '/698.md' in queued[k]['Decisions']
assert all(queued[k]['AviList comparison']=='Atlapetes taczanowskii' for k in ('P136563','P136564'))
assert all('4442.4.4' in queued[k]['Study links'] for k in skin_pass if queued[k]['ORNIS name']=='Sporophila maximiliani parkesi')
assert queued['P35931']['AviList comparison']=='Edolisoma tenuirostre tenuirostre'
assert '317858' in queued['P35931']['Study links'] and '/87.md' in queued['P35931']['Decisions']
assert queued['P92646']['AviList comparison']=='Lepidocolaptes fatimalimae'
assert queued['P137855']['Research result']=='Resolved' and queued['P153548']['Research result']=='Resolved'
assert queued['P153548']['AviList comparison']=='Ptilinopus porphyraceus fasciatus'
assert '/424.md' in queued['P153548']['Decisions'] and 'chronologicalsu' in queued['P153548']['Study links']
assert queued['P35307']['AviList comparison']=='Megascops roraimae pallidus'
assert '505424' in queued['P35307']['Study links'] and '/382.md' in queued['P35307']['Decisions']
assert queued['P104391']['Research result']=='Hold' and data['typeNotes']['P104391'][0]=='P104390'
assert queued['P137850']['AviList comparison']=='Lonchura hunsteini'
assert queued['P137850']['Latest basis']=='Name mapping' and '/560.md' in queued['P137850']['Decisions']
assert queued['P170399']['Recheck basis']=='Name mapping'
assert all(queued[k]['Current outcome']=='Match' for k in ('P112','P113'))
assert all(queued[k]['Research result']=='Hold' for k in ('P1827','P1835','P12071','P106515'))
revisited={k:g for k,g in skin_pass.items() if 'initialHold' in g}
with (ROOT/'research/revisit.csv').open(encoding='utf-8-sig',newline='') as f:
    revisit_rows=list(csv.DictReader(f))
assert len(revisited)==len(revisit_rows)==141 and len({g['n'] for g in revisited.values()})==60
assert {r['Catalog number']:r for r in revisit_rows}=={k:queued[k] for k in revisited}
assert Counter(g['skinBasis'] for g in revisited.values())==stats['skinRevisit']
assert Counter(g['status'] for g in revisited.values() if g['skinBasis']!='Hold')=={'Update':57,'Match':5}
deep={k:g for k,g in revisited.items() if 'deepHold' in g}
assert len(deep)==79 and len({g['n'] for g in deep.values()})==31
with (ROOT/'research/deep.csv').open(encoding='utf-8-sig',newline='') as f:
    deep_rows=list(csv.DictReader(f))
assert len(deep_rows)==79 and {r['Catalog number']:r for r in deep_rows}=={k:queued[k] for k in deep}
assert Counter(g['deepBasis'] for g in deep.values())==stats['skinDeep']=={'Hold':61,'Population':10,'Series':1,'Name mapping':7}
assert Counter(g['need'] for g in deep.values() if g['need'])==stats['skinNeeds']=={'Provenance':27,'Specimen comparison':26,'Population limits':8}
assert Counter(g['status'] for g in deep.values())=={'Update':18,'Review':61}
assert len({u for r in deep_rows for u in r['Decisions'].split(' | ') if 'github.com' in u})==20
deep_links={u for r in deep_rows for u in r['Study links'].split(' | ')}
assert len(deep_links)==86 and all(urlsplit(u).hostname for u in deep_links)
for k,g in deep.items():
    assert bool(g['need'])==(g['deepBasis']=='Hold')==(g['status']=='Review'),k
    assert g['why']!=g['deepHold'] and g['deepSource'][-1]==data['individual'][k][0],k
    assert g['skinBasis']=='Hold' and g['initialHold'] and g['deepHold']
    if g['status']=='Update':assert queued[k]['Taxon ID'] and queued[k]['Study links']
    assert all(url in queued[k]['Study links'] for url in (refs[j][2] for j in g['refs'] if refs[j][2]))
for k,n,link in [('P35930','Cacomantis variolosus infaustus','/1036.md'),('P139256','Treron axillaris axillaris','370402.pdf'),
                 ('P149950','Zosterops japonicus pectoralis','1364706'),('P145540','Prionops rufiventris mentalis','irscnb_'),
                 ('P2108','Cicinnurus regius regius','00667.x'),('P140303','Caprimulgus fossii welwitschii','Vernay_Lang')]:
    assert deep[k]['t']==n and link in queued[k]['Study links']+queued[k]['Decisions'],k
for k,peer in [('P171378','S15204'),('P72318','P72038'),('P145540','P145539'),('P937','P918'),('P939','P918')]:
    assert data['typeNotes'][k][0]==peer
    a,b=source_series[k],source_series[peer]
    assert a['locality']==b['locality'],k
    if k=='P171378':
        # The parts have reciprocal identifiers but were received separately.
        assert (a['AccessionNumber'],b['AccessionNumber'])==(36272,35900)
        assert all(a[f]==b[f] for f in ('year','month','day','Collector','sex','fieldNumber'))
    else:assert a['AccessionNumber']==b['AccessionNumber'],k
assert source_series['S15204']['fieldNumber']==source_series['P171378']['fieldNumber']=='JRJ 304'
assert all(peer in source_series[k]['OtherCatalogNumbers'] for k,peer in [('P171378','S15204'),('S15204','P171378')])
assert deep['P171378']['status']=='Review' and queued['P72318']['Latest basis']=='Series'
assert source_series['P72038']['scientificName']==deep['P72318']['t']=='Gallinago delicata'
assert [source_series[k]['day'] for k in ('P72038','P72318')]==[14,25]
assert [str(source_series[k]['fieldNumber']) for k in ('P145539','P145540','P145541')]==['1234','1235','1236']
assert all(source_series[k]['occurrenceRemarks']==source_series['P918']['occurrenceRemarks'] for k in ['P937','P939'])
assert all(deep[k]['status']=='Review' and not source_series[k]['typeStatus'] for k in ['P104391','P46315'])
assert all(deep[k]['status']=='Review' and source_series[k]['typeStatus'].startswith('Paratopotype') for k in ['P140392','P140393'])
print('Checked the 79 rechecks, source labels, open evidence needs and 18 proposed updates.')
assert len({u for v in revisit_rows for u in v['Decisions'].split(' | ') if 'github.com' in u})==38
recheck_cols=['Initial hold reason','Recheck basis','Associated catalogue number','Recheck continent','Recheck accession','Recheck other numbers',
              'Recheck hold reason','Latest basis','Evidence needed','Verbatim elevation','Catalogue field notes','Age comments','Reproductive condition','Disposition','T number','Catalogue remarks']
def recheck_values(k,g):
    return [g.get('initialHold',''),g.get('skinBasis',''),data['typeNotes'].get(k,[''])[0],*g.get('skinSource',['']*3),
            g.get('deepHold',''),g.get('deepBasis',''),g.get('need',''),*g.get('deepSource',['']*7)]
for k,v in queued.items():
    g=groups[rows[k][1]]
    assert [v[c] for c in recheck_cols]==recheck_values(k,g),k
    if k not in revisited:continue
    assert (g['skinBasis']=='Hold')==(k in deep)
    assert 'https://' in v['Study links'],k
    if g['skinBasis']!='Hold':assert v['Taxon ID'],k
    if 'Structured fields' in g['flags']:assert g['status']!='Match'
for acc,size,states in [('11202',66,{'Pennsylvania':58}),('8476',82,{'Pennsylvania':81}),('1739',319,{'Magdalena':318}),
                        ('3482',247,{'Shandong':169,'Hainan':26,'Zhejiang':14,'Hubei':8,'Guangdong':2})]:
    assert sum(n for (a,s),n in accessions.items() if a==acc)==size
    assert {s:n for (a,s),n in accessions.items() if a==acc and s}==states
palmarito={'P80155','P80156','P80157','P119452'}
assert {int(source_series[k]['fieldNumber']) for k in palmarito}==set(range(7888,7892))
for cat in palmarito:
    r=source_series[cat]
    assert (r['year'],r['month'],r['day'],r['locality'],r['infraspecificEpithet'])==(1918,5,23,'Palmarito','viridicata')
    if cat!='P80155':
        assert data['typeNotes'][cat][0]=='P80155' and not r['typeStatus']
        assert queued[cat]['AviList comparison']=='Pyrrhura molinae restricta'
for cat,peer,acc in [('P120680','P120684',11202),('P9033','P8842',1739),('P102821','P102820',8476),('P104391','P104390',None)]:
    assert data['typeNotes'][cat][0]==peer
    if acc:
        assert str(source_series[peer]['AccessionNumber'])==revisited[cat]['skinSource'][1]==str(acc)
assert source_series['P104390']['fieldNumber']=='EGH 2231' and source_series['P104391']['fieldNumber']=='EGH 2232'
assert all(source_series['P104390'][k]==source_series['P104391'][k] for k in ['year','month','day','locality'])
print('Verified the 141 rechecks, original fields, series evidence and individual references.')
print('Checked the 465 additional skins and their discussion links.')
trail=['Previous research result','Previous comparison','Previous reasoning','Subspecies evidence']
for v in subset:
    k=v['Catalog number']
    g=reviewed[k]
    assert all(val==queued[k][col] for col,val in v.items())
    assert [v[col] for col in trail]==g['refinement']
    if g['research'][0]=='Resolved':
        assert taxa[g['t']][2]=='subspecies' and v['AviList range']==taxa[g['t']][7]
        assert v['Subspecies evidence']!='Open'
    else:
        assert v['Subspecies evidence']=='Open' and v['Previous comparison']==g['t']
assert queued['P57348']['AviList comparison']==queued['E841']['AviList comparison']=='Buteo jamaicensis borealis'
assert queued['P23891']['AviList comparison']==queued['P23940']['AviList comparison']=='Baryphthengus martii semirufus'
assert queued['P115833']['AviList comparison']=='Anthus rubescens rubescens'
assert queued['P107416']['Research result']=='Species only'
assert queued['P139593']['AviList comparison']=='Ptyonoprogne rufigula rufigula'
cohort_links={url for k in focus for i,_ in reviewed[k]['dec'] for _,url in decisions[i]['codes']+decisions[i]['related']}
assert cohort_links<={item['GitHub source'] for item in checked}
assert all(g['refs'] or g['dec'] for g in reviewed.values() if g['research'][0]=='Resolved')
print(f'Checked {len(focus)} skins in 49 groups and {len(related)} related records.')

# Optional comparison with the frozen decoded inputs from the preceding releases.
if '--baseline' in sys.argv:
    base=load(WORK/'first.json')
    original={r[0]:base['groups'][r[1]] for r in base['rows']}
    assert original.keys()==rows.keys()
    assert queued.keys()=={k for k,g in original.items() if g['status'] in ('Review','Unresolved')}
    for k,r in rows.items():
        prev=original[k]
        g=groups[r[1]]
        if g.get('research'):
            assert g['research'][1:]==[prev[q] for q in ('status','t','mode')]
        elif k=='P143125':
            assert {q for q in prev if g[q]!=prev[q]}=={'why','refs'} and 'camptype' in g['refs']
        else:
            assert g==prev,k
    del base,original
    baseline=load(WORK/'second.json')
    prior={r[0]:baseline['groups'][r[1]] for r in baseline['rows']}
    assert prior.keys()==rows.keys()
    assert focus=={k for k,g in prior.items() if g.get('research',[''])[0]=='Species only'}
    assert sum(g['status']=='Review' for g in prior.values())==2965
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in reviewed:
            assert prev['status']=='Review'
            assert g['refinement'][:3]==[prev.get('research',['Pending'])[0],prev['t'],prev['why']],k
            assert g['n']==prev['n'] and set(g['refs'])>=set(prev['refs'])
        elif k not in skin_pass:
            assert g==prev,k
    del baseline,prior
    last=load(WORK/'third.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert skin_pass.keys()=={r[0] for r in last['rows'] if last['strings'][r[3]]=='Skins'
        and (prev:=prior[r[0]])['status']=='Review' and not prev.get('research') and 'Hybrid or intergrade' not in prev['flags']}
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in skin_pass:
            assert g['skinPass']==prev['why'] and g['n']==prev['n']
            assert set(g['refs'])>=set(prev['refs'])
        else:assert g==prev,k
    del last,prior
    last=load(WORK/'fourth.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert revisited.keys()=={k for k,g in prior.items() if g.get('skinPass') and g['research'][0]=='Hold'}
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in revisited:
            assert prev['why']==g['initialHold'] and prev['skinPass']==g['skinPass']
            assert prev['n']==g['n'] and prev['s']==g['s'] and prev['research'][1:]==g['research'][1:]
            assert set(prev['refs'])<=set(g['refs'])
            assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
        else:assert g==prev,k
    assert last['types']==data['types'] and last['sheets']==data['sheets']
    del last,prior
    last=load(WORK/'fifth.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert deep.keys()=={k for k,g in prior.items() if g.get('skinBasis')=='Hold'}
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in deep:
            assert prev['status']=='Review' and prev['research'][0]=='Hold' and prev['why']==g['deepHold']
            assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
            assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
            for field in ('n','s','skinPass','skinBasis','skinSource','initialHold'):assert g[field]==prev[field],k
        else:
            assert g==prev and last['typeNotes'].get(k)==data['typeNotes'].get(k),k
    assert all(last[key]==data[key] for key in ('types','sheets','individual'))
    print('Verified five snapshots and unchanged comparisons outside each cohort.')

def verify_csv(expected):
    done = set()
    with (WORK / f'check-{len(expected)}.csv').open(encoding='utf-8-sig',newline='') as csv_file:
        reader = csv.DictReader(csv_file)
        assert len(set(reader.fieldnames)) == len(reader.fieldnames)
        for record in reader:
            cat = record['Catalog number']
            assert cat in expected and cat not in done
            done.add(cat)
            g = groups[rows[cat][1]]
            assert record['ORNIS name'] == g['n'] and record['AviList comparison'] == g['t']
            assert record['Outcome'] == g['status'] and record['ORNIS'].endswith('/ornis/?'+cat)
            assert record['Atlas'].endswith('&record='+cat)
            if cat=='E841':
                assert record['Additional Atlas link'].endswith('layer=types&record=E841')
                assert record['Preparation group']=='Eggs · Types' and record['Atlas'].endswith('layer=eggs&record=E841')
            else:assert not record['Additional Atlas link']
            if cat in queued:
                v=queued[cat]
                assert record['Research result']==v['Research result'] and record['Original queue outcome']==v['First outcome']
                assert record['Original queue candidate']==v['First candidate']
            assert [record[col] for col in trail]==g.get('refinement',['Pending',g['research'][2],g['skinPass'],''] if 'skinPass' in g else ['']*4),cat
            assert [record[c] for c in recheck_cols]==recheck_values(cat,g),cat
            descriptions=' | '.join(n+' '+taxa[n][12] for n in g['also'] if taxa[n][12])
            assert record['Alternative description links']==descriptions,cat
            if cat in queued:assert queued[cat]['Alternative description links']==descriptions,cat
            if cat in deep:
                v=queued[cat]
                assert record['Reason']==v['Reason']
                assert set(record['GitHub or errata'].split(' | '))==set(v['Decisions'].split(' | ')),cat
                # The ledger uses a short label when a link is unavailable.
                # The standalone CSV prints the full reference in that case.
                cited=set(g['refs']).union(*(decisions[j]['cited'] for j,_ in g['dec']))
                assert set(record['Related studies'].split(' | '))=={refs[j][2] or refs[j][1] for j in cited},cat
                assert set(v['Study links'].split(' | '))=={refs[j][2] or refs[j][0] for j in cited},cat
            if cat in holotypes:assert record['Original publication link'] == data['types'][cat][1]
            assert None not in record and all(x is not None and not x.lstrip().startswith(('=','+','-','@')) for x in record.values())
    assert done == expected
    print(f'Checked {len(done):,} unique CSV records and {len(reader.fieldnames)} columns.')
if '--csv' in sys.argv:
    verify_csv(deep.keys())
    verify_csv({k for k,g in deep.items() if g['deepBasis']!='Hold'})
    verify_csv({k for k,g in deep.items() if g['deepBasis']=='Name mapping'})
    verify_csv({k for k,g in deep.items() if g['deepBasis'] in ('Series','Population')})
    for need in stats['skinNeeds']:
        verify_csv({k for k,g in deep.items() if g['need']==need})
    verify_csv(revisited.keys())
    verify_csv({k for k,g in revisited.items() if g['skinBasis']!='Hold'})
    verify_csv({k for k,g in revisited.items() if g['skinBasis']=='Name mapping'})
    verify_csv({k for k,g in revisited.items() if g['skinBasis'] in ('Series','Population')})
    verify_csv(skin_pass.keys())
    for result in ('Hold','Resolved'):
        verify_csv({k for k,g in skin_pass.items() if g['research'][0]==result})
    verify_csv(focus)
    verify_csv(holotypes)
    verify_csv(sheets['Types'])
    verify_csv(rows.keys())
