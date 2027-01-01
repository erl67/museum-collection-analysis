"""Independently check the HTML payload, source fields, joins and browser downloads."""
import hashlib
import base64
import csv
import gzip
import json
import re
import sys
from collections import Counter
from urllib.parse import urlsplit

from catalogue import ATLAS, ROOT, SITE, WORK, clean, digest, load, ornis, read

html = ROOT / 'review/index.html'
stats = load(ROOT / 'validation.json')
assert stats['htmlSHA256'] == digest(html) and stats['htmlBytes'] == html.stat().st_size
page = html.read_text(encoding='utf8')
# Check the embedded partner index against the prepared literature review.
sys.path.insert(0,str(ROOT.parent/'review-style'))
from review_matches import component, declaration
partner = declaration(page)
assert partner == component('avilist')
# The two shared helpers must travel inside the offline file, in dependency order.
helpers = [ (ROOT.parent/'review-style'/name).read_text(encoding='utf8').strip()
            for name in ('specimen-links.js','taxonomy-links.js') ]
assert page.count('<script id="specimen-links">')==1
assert re.search(r'<script id="specimen-links">([\s\S]*?)</script>',page)[1].strip()=='\n'.join([partner,*helpers])
assert page.count((ROOT/'scripts/review.js').read_text(encoding='utf8').strip())==1
globe=(ATLAS/'dist/art/atlas-icon.svg').read_text(encoding='utf8').strip()
assert page.count('<template id="atlas-icon">'+globe+'</template>')==1
raw = re.search(r'id="payload">([^<]+)</script>', page)[1]
data = json.loads(gzip.decompress(base64.b64decode(raw, validate=True)))
assert all(stats[k] == v for k, v in data['stats'].items())
assert not re.search(r'<script[^>]*\bsrc=|<link\b(?! rel="icon")|<img[^>]+src="(?!data:)',page,re.I)
dodo=(ROOT/'favicon-options/dodo-mount.svg').read_bytes()
assert b'<title>Dodo skeleton</title>' in dodo and (ROOT/'flamingo.svg').read_bytes()==dodo
assert b'<title>Passenger pigeon skeleton</title>' in (ROOT/'favicon-options/pigeon-mount.svg').read_bytes()
icon='data:image/svg+xml;base64,'+base64.b64encode(dodo).decode()
assert page.count('five rank findings document this round')==1
assert page.count(icon)==2 and 'docs.google.com/spreadsheets' not in page and 'drive.google.com' not in page
assert not any('google.com' in v for v in map(str,data['sheets'].values()))
assert digest(WORK/'data.json')==hashlib.sha256(gzip.decompress(base64.b64decode(raw,validate=True))).hexdigest()
for stage in ('ranked481','named481'):
    assert stats[stage+'SHA256']==digest(ROOT/'scripts'/(stage+'.tsv'))
assert stats['studiesSHA256']==digest(ROOT/'scripts/studies.json')
assert stats['queueSHA256']==digest(ROOT/'scripts/queue.tsv')
assert stats['followupSHA256']==digest(ROOT/'scripts/followup.tsv')
assert stats['prioritySHA256']==digest(ROOT/'scripts/priority.tsv')
assert stats['largestSHA256']==digest(ROOT/'scripts/largest.tsv')
assert stats['researchSHA256']==digest(ROOT/'scripts/research.tsv')
assert stats['round35SHA256']==digest(ROOT/'scripts/round35.tsv')
assert stats['round27SHA256']==digest(ROOT/'scripts/round27.tsv')
assert stats['round29SHA256']==digest(ROOT/'scripts/round29.tsv')
assert stats['lakeSHA256']==digest(ROOT/'scripts/lake-county.tsv')
assert stats['round39SHA256']==digest(ROOT/'scripts/round39.tsv')
assert stats['round49SHA256']==digest(ROOT/'scripts/round49.tsv')
assert stats['round61SHA256']==digest(ROOT/'scripts/round61.tsv')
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
matched = json.loads(partner.split(' = ',1)[1].removesuffix(';'))['matches']
assert 'S11606' in matched and set(matched) <= rows.keys()
named={k for k,r in rows.items() if groups[r[1]]['n'] not in ('Unknown','No specimen')}
assert len(named)==stats['defaultRecords']==206753
assert Counter(groups[rows[k][1]]['n'] for k in rows.keys()-named)==stats['hiddenByDefault']=={'Unknown':392,'No specimen':232}
assert all(groups[rows[k][1]]['status'] in ('No specimen','Unresolved') for k in rows.keys()-named)
assert sum(not rows[k][2] for k in named)==7179
assert sum(not r[2] for r in rows.values())==stats['coverage']['undated']==7766
assert set(data['dateNotes'])=={'S2067'} and '1560' in data['dateNotes']['S2067']
assert sorted((r[2],k) for k,r in rows.items() if r[2] and r[2]<1859)==[(1842,'P165502'),(1845,'P152073')]
assert all(s not in page for s in ('%HEADER%','%ENDHEADER%'))
for resource in ('base.css','taxonomy.css','avilist.css','footer.html'):
    assert (ROOT.parent/'review-style'/resource).read_text(encoding='utf8').strip() in page, resource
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
rank_counts=Counter()
assert len(data['ranks'])==len(groups)
for g,levels in zip(groups,data['ranks']):
    expected=[]
    if g['status']=='Update':
        t=taxa[g['t']]
        for level,old,new in [('Order',g['o'],t[3]),('Family',g['f'],t[4])]:
            if old!=new:expected.append(level)
        for i,level in enumerate(('Genus','Species','Subspecies')):
            a=(g['n'].split(maxsplit=2)+[''])[i]
            b=(g['t'].split()+[''])[i]
            if a!=b or g['s'][i]!=b:expected.append(level)
        assert expected
    assert levels==expected,(g['n'],g['t'],expected,levels)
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
    if cat=='S2067':
        assert original['year']==1560 and original['OtherCatalogNumbers']=='CM Anthropology 36-AL-16'
        assert not row[2] and not strings[row[11]]
    else:assert row[2] == int(original['year'] or 0)
    if 'skinSource' in g:
        assert g['skinSource']==[clean(original[k]) for k in ('continent','AccessionNumber','OtherCatalogNumbers')],cat
    if 'round61Hold' in g:assert g['locationNote']==clean(original['georeferenceRemarks'])
    if 'deepSource' in g:
        assert g['deepSource']==[clean(original[k]) for k in ('verbatimElevation','fieldNotes','AgeComment','reproductiveCondition','disposition','TNumber','occurrenceRemarks')],cat
    if cat in {'P162460','P162461','P162462','P162463','P162464'}:
        index=int(cat[1:])-162460
        assert str(original['AccessionNumber'])=='17994' and original['OtherCatalogNumbers']=='CMNH '+str(13441+index)
        assert original['Collector']=='Peterson, Roger T.' and original['year']==1931 and original['month']==6
        assert original['day']==(3 if index<3 else 7)
        assert ('3 syllable song' if index<3 else '2 syllable song') in original['occurrenceRemarks']
        assert g['t']==('Empidonax alnorum' if index<3 else 'Empidonax traillii')
    if cat in ('P154589','S9770'):
        assert original['OtherCatalogNumbers']==('CM S9770' if cat=='P154589' else 'CM P154589')
        assert str(original['TNumber'])=='5647' and g['status']=='Review'
    acc=clean(original['AccessionNumber'])
    if acc in ('11202','8476','1739','3482'):
        accessions[acc,clean(original['stateProvince'])]+=1
    if 'deepSource' in g or acc in ('39','253','254','39254','21795','32741','12802','13751','20497') or original['genus']=='Trichoglossus' or cat in {'P171377','P171379','S5','P918','P12072','P72038','P145539','P145541','P148450','P148452','P172309','S15204','P80155','P80156','P80157','P119452','P104390','P104391','P120684','P102820','P8842'}:
        source_series[cat]=original
    assert [strings[row[i]] for i in [4,5,6,7,8,9,10,13,14]] == [clean(original[k]) for k in
        ['preparations','country','stateProvince','county','locality','Collector','fieldNumber','previousIdentifications','typeStatus']],cat
    assert bool(row[15]&4)==(cat in data['notes'])
    outcomes[g['status']]+=1
    flags.update(g['flags'])
    rank_counts.update(data['ranks'][row[1]])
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
assert rank_counts==stats['changeLevels']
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
    assert v['Proposed change levels']==' | '.join(data['ranks'][rows[k][1]])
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
    assert queued[k]['AviList comparison']=='Geothlypis velata' and queued[k]['Research result']=='Resolved'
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
assert sum(queued[k]['Research result']=='Resolved' for k in focus)==sub['skinResolved']+sub['skinMonotypicResolved']
assert sub['skinMonotypicResolved']==len(mono) and sub['skinResolved']==548 and sub['skinSpeciesonly']==122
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
assert len(waiting)==88 and not waiting_skins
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
    if g['research'][0]=='Hold':
        assert g['status']=='Review'
        if g.get('round39Basis')=='Species only':
            assert k in ('P94931','P143904') and g['t']=='Anarhynchus alexandrinus' and v['First candidate'] in g['also']
            assert 'Subspecies open' in g['flags']
        else:assert g['t']==v['First candidate']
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
assert queued['P104391']['Research result']=='Resolved' and data['typeNotes']['P104391'][0]=='P104390'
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
round61={k:g for k,g in deep.items() if 'round61Hold' in g}
assert len(round61)==61 and len({g['n'] for g in round61.values()})==24
assert round61.keys()=={k for k,g in deep.items() if g['deepBasis']=='Hold'}
with (ROOT/'research/round61.csv').open(encoding='utf-8-sig',newline='') as f:
    current=list(csv.DictReader(f))
assert len(current)==61 and {r['Catalog number']:r for r in current}=={k:queued[k] for k in round61}
assert Counter(g['priorNeed'] for g in round61.values())=={'Provenance':27,'Specimen comparison':26,'Population limits':8}
assert Counter(g['round61Basis'] for g in round61.values())==stats['skinRound61']=={'Hold':49,'Series':3,'Population':7,'Name mapping':2}
round49={k:g for k,g in round61.items() if 'round49Hold' in g}
assert len(round49)==49 and len({g['n'] for g in round49.values()})==19
assert round49.keys()=={k for k,g in round61.items() if g['round61Basis']=='Hold'}
with (ROOT/'research/round49.csv').open(encoding='utf-8-sig',newline='') as f:
    latest=list(csv.DictReader(f))
assert len(latest)==49 and {r['Catalog number']:r for r in latest}=={k:queued[k] for k in round49}
assert Counter(g['need61'] for g in round49.values())=={'Provenance':26,'Specimen comparison':18,'Population limits':5}
assert Counter(g['round49Basis'] for g in round49.values())==stats['skinRound49']=={'Population':6,'Name mapping':4,'Hold':39}
assert Counter(g['need'] for g in deep.values() if g['need'])==stats['skinNeeds']=={'Provenance':21,'Specimen comparison':6}
assert len({u for r in latest for u in r['Decisions'].split(' | ') if 'github.com' in u})==15
assert len({u for r in latest for u in r['Study links'].split(' | ') if u})==130
updates49={k for k,g in round49.items() if g['round49Basis']!='Hold'}
expected49={
    'Uropsila leucogastra leucogastra':('P133795 P133796 P126591','4069361','Subspecies'),
    'Megascops kennicottii aikeni':('P172274','CW69-14-18','Subspecies'),
    'Anarhynchus alexandrinus nihonensis':('P81967 P82033','biostor-103129','Genus | Subspecies'),
    'Melospiza melodia adusta':('P140392 P140393','4082717','Subspecies'),
    'Trichoglossus moluccanus moluccanus':('P481 P482','45992','Species')}
assert updates49=={k for cats,_,_ in expected49.values() for k in cats.split()}
for name,(cats,token,levels) in expected49.items():
    for k in cats.split():
        assert round49[k]['t']==name and token in queued[k]['Study links'],k
        assert queued[k]['Proposed change levels']==levels,k
        assert (round49[k]['round49Basis']=='Name mapping')==(k in ('P481','P482','P140392','P140393'))
for k,g in round49.items():
    assert g['why']!=g['round49Hold'] and g['need61']==queued[k]['61 evidence needed']
    assert g['round49Basis']==queued[k]['49 basis'] and queued[k]['61 basis']=='Hold'
    assert (k in updates49)==(g['round49Basis']!='Hold')==('round39Hold' not in g)
assert taxa['Uropsila leucogastra leucogastra'][13]=='Tamaulipas, Mexico.'
assert [source_series[k]['OtherCatalogNumbers'] for k in ['P133795','P133796']]==['CUMV 10363','CUMV 10364']
assert [str(source_series[k]['fieldNumber']) for k in ['P126591','P140392','P140393']]==['8090','9244','9246']
assert [(source_series[k]['month'],source_series[k]['locality']) for k in ['P81967','P82033']]==[(1,'Tokyo, Haneda'),(11,'Tsurumi')]
assert 'Verbatim Locality: Phoenix' in source_series['P172274']['georeferenceRemarks']
assert source_series['P172274']['infraspecificEpithet']=='cardonensis'
webster=[r for r in source_series.values() if r['AccessionNumber']==254 and r['scientificName']=='Trichoglossus haematodus moluccanus']
assert len(webster)==16 and all(str(r['SequenceNumber'])=='320.0138' for r in webster)
assert Counter(r['previousIdentifications'] for r in webster)=={'Trichoglossus moluccanus moluccanus':14,'':2}
assert {r['catalogNumber'] for r in webster if not r['previousIdentifications']}=={'P481','P482'}
assert {str(source_series['P'+str(i)]['SequenceNumber']) for i in range(35778,35781)}=={'320.0136','320.0137'}
assert [str(source_series[k]['TNumber']) for k in ['P166996','A4506','P166997']]==['7725','7726','7727']
assert all(data['typeNotes'][k][0]=='A4506' for k in ['P166996','P166997'])
print('Verified the 49-skin round, all ten proposals, ORNIS comparisons and 39 holds.')
round39={k:g for k,g in round49.items() if 'round39Hold' in g}
assert round39.keys()==round49.keys()-updates49 and len(round39)==39
with (ROOT/'research/round39.csv').open(encoding='utf-8-sig',newline='') as f:
    batch39=list(csv.DictReader(f))
assert len(batch39)==39 and {r['Catalog number']:r for r in batch39}=={k:queued[k] for k in round39}
assert Counter(g['need49'] for g in round39.values())=={'Provenance':23,'Specimen comparison':16}
assert Counter(g['round39Basis'] for g in round39.values())==stats['skinRound39']=={'Hold':33,'Population':2,'Name mapping':2,'Species only':2}
assert len({u for r in batch39 for u in r['Decisions'].split(' | ') if u})==13
assert len({u for r in batch39 for u in r['Study links'].split(' | ') if u})==113
assert all(g['round39Hold']!=g['why'] and g['round49Basis']=='Hold' for g in round39.values())
updates39={k for k,g in round39.items() if g['round39Basis'] in ('Population','Name mapping')}
partial39={k for k,g in round39.items() if g['round39Basis']=='Species only'}
assert partial39=={'P94931','P143904'}
assert all(round39[k]['need'] and round39[k]['status']=='Review' and not queued[k]['Proposed change levels'] for k in partial39)
expected39={
 'P4708':('Machaeropterus striolatus antioquiae','Population','136hell','Species | Subspecies'),
 'P102239':('Catharus guttatus guttatus','Population','13444','Subspecies'),
 'P149937':('Zosterops japonicus vulcani','Name mapping','724.1','Species'),
 'P150882':('Leptocoma brasiliana brasiliana','Name mapping','6e5b84a4','Species')}
assert updates39==expected39.keys()
for k,(n,basis,study,levels) in expected39.items():
    g=round39[k]
    assert (g['t'],g['round39Basis'],g['need'])==(n,basis,'') and study in queued[k]['Study links']
    assert queued[k]['Proposed change levels']==levels and g['research'][0]=='Resolved'
assert source_series['P102239']['lifeStage']=='Juvenile'
assert all(source_series[k]['typeStatus'].startswith('Topotype') for k in ('P108113','P108115'))
assert data['typeNotes']['P108115'][0]=='P108113'
assert all('ummz_birds' in queued[k]['Study links'] for k in ('P937','P939','P1041','P1806','P4708'))
print('Verified 39 rechecks, four proposed updates and 35 holds, including two partial placements.')
round35={k:g for k,g in round39.items() if 'round35Hold' in g}
assert round35.keys()==round39.keys()-updates39 and len(round35)==35
with (ROOT/'research/round35.csv').open(encoding='utf-8-sig',newline='') as f:
    batch35=list(csv.DictReader(f))
assert len(batch35)==35 and {v['Catalog number']:v for v in batch35}=={k:queued[k] for k in round35}
assert len({g['n'] for g in round35.values()})==12
assert Counter(g['need39'] for g in round35.values())=={'Provenance':21,'Specimen comparison':14}
assert Counter(g['round35Basis'] for g in round35.values())==stats['skinRound35']=={'Hold':27,'Species only':2,'Population':3,'Series':1,'Name mapping':2}
assert {k for k,g in round35.items() if g['round35Basis']=='Species only'}==partial39
assert len({u for v in batch35 for u in v['Decisions'].split(' | ') if u})==12
assert len({u for v in batch35 for u in v['Study links'].split(' | ') if u})==99
assert all(g['round35Hold']!=g['why'] and g['round39Basis'] in ('Hold','Species only') for g in round35.values())
updates35={k for k,g in round35.items() if g['round35Basis'] in ('Series','Population','Name mapping')}
assert updates35==set('P127212 P127249 P127250 P108113 P108115 P122881'.split())
for k in updates35:
    g=round35[k]
    assert not g['need'] and g['research'][0]=='Resolved'
    if k.startswith('P127'):
        assert g['round35Basis']=='Population' and g['t']=='Aphelocoma californica'
        assert 'MVZ:Bird:71937' in queued[k]['Study links'] and '/1099.md' in queued[k]['Decisions']
        assert source_series[k]['locality']=='9 mi S of Adel' and queued[k]['Proposed change levels']=='Species'
    elif k.startswith('P108'):
        assert g['round35Basis']=='Name mapping' and g['t']==source_series[k]['previousIdentifications']=='Manacus candei'
        assert 'tb01322.x' in queued[k]['Study links'] and queued[k]['Proposed change levels']=='Species | Subspecies'
        assert source_series[k]['locality']=='Almirante' and 'cerritus' in source_series[k]['typeStatus']
    else:
        assert g['round35Basis']=='Series' and g['t']=='Catharus guttatus polionotus'
        assert 'opmns/vol1/iss3' in queued[k]['Study links'] and queued[k]['Proposed change levels']=='Subspecies'
        assert tuple(source_series[k][field] for field in ('year','month','day','fieldNumber','sex'))==(1938,2,26,'GMS 8079','Male')
assert all(round35[k]['round35Basis']=='Hold' and 'MVZ:Bird:69141' in queued[k]['Study links'] for k in ('P127402','P127404'))
assert 'act3868.0025' in queued['P94931']['Study links'] and '4067712' in queued['P18509']['Study links']
assert '84b018de' in queued['P1556']['Study links']
print('Verified the 35-skin round, four conditional proposals, two name mappings and 29 holds.')
round29={k:g for k,g in round35.items() if 'round29Hold' in g}
assert round29.keys()==round35.keys()-updates35 and len(round29)==29
with (ROOT/'research/round29.csv').open(encoding='utf-8-sig',newline='') as f:
    batch29=list(csv.DictReader(f))
assert len(batch29)==29 and {r['Catalog number']:r for r in batch29}=={k:queued[k] for k in round29}
assert len({g['n'] for g in round29.values()})==11
assert Counter(g['need35'] for g in round29.values())=={'Provenance':21,'Specimen comparison':8}
assert Counter(g['round29Basis'] for g in round29.values())==stats['skinRound29']=={'Hold':25,'Species only':2,'Series':2}
assert {k for k,g in round29.items() if g['round29Basis']=='Species only'}==partial39
assert len({u for r in batch29 for u in r['Decisions'].split(' | ') if u})==12
assert len({u for r in batch29 for u in r['Study links'].split(' | ') if u})==85
assert all(g['round29Hold']!=g['why'] and g['round35Basis'] in ('Hold','Species only') for g in round29.values())
updates29={k for k,g in round29.items() if g['status']=='Update'}
assert updates29=={'P127402','P127404'}
earlier_jays={k for k,g in skin_pass.items() if 'lakePrior' in g}
assert earlier_jays==set('P127212 P127249 P127250 P127286 P127376'.split())
lake_jays=earlier_jays|updates29
changed_jays={k for k in earlier_jays if deep[k]['lakePrior'][0]!=deep[k]['t']}
assert changed_jays=={'P127286','P127376'}
assert all(deep[k]['lakePrior'][0]=='Aphelocoma woodhouseii' and deep[k]['lakePrior'][0] in deep[k]['also'] for k in changed_jays)
for k in lake_jays:
    g=deep[k]
    r=source_series[k]
    assert g['t']=='Aphelocoma californica' and g['n']=='Aphelocoma coerulescens' and not g['need']
    assert g['status']=='Update' and queued[k]['Proposed change levels']=='Species'
    assert '/1099.md' in queued[k]['Decisions'] and all('230014/page/n'+n in queued[k]['Study links'] for n in ['415','279','272'])
    assert (r['AccessionNumber'],r['year'],r['month'])==(12802,1941,6)
    if k in updates29:
        assert g['round29Basis']=='Series' and r['locality']=='5 mi NE of Lakeview, Warner Canyon' and r['day']==26 and r['sex']=='Male'
        assert r['fieldNumber']=={'P127402':'ACT 8702','P127404':'ACT 8704'}[k]
assert [source_series[k]['locality'] for k in sorted(changed_jays)]==['6 mi W of Adel, Warner Mountains','14 mi SW of Adel, Barley Camp']
assert 'changed to female by Pitelka' in source_series['P127250']['occurrenceRemarks']
assert '668087585' in queued['P94931']['Study links'] and '402001' in queued['P94931']['Reason']
assert 'Mar 1931' in source_series['P12072']['occurrenceRemarks'] and 'March 1931' in round29['P12071']['why']
assert source_series['S5']['disposition']=='Missing' and 'missing' in round29['P1835']['why']
assert Counter(source_series[k]['disposition'] for k in round29.keys()-updates29)=={'':6,'Given away':8,'Exchanged':7,'Destroyed or discarded':4,'Missing':2}

round27={k:g for k,g in round29.items() if 'round27Hold' in g}
assert round27.keys()==round29.keys()-updates29 and len(round27)==27
with (ROOT/'research/round27.csv').open(encoding='utf-8-sig',newline='') as f:
    batch27=list(csv.DictReader(f))
assert len(batch27)==27 and {v['Catalog number']:v for v in batch27}=={k:queued[k] for k in round27}
assert len({v['ORNIS name'] for v in batch27})==11
assert len({u for v in batch27 for u in v['Decisions'].split(' | ') if u})==12
assert len({u for v in batch27 for u in v['Study links'].split(' | ') if u})==73
assert Counter(g['round27Basis'] for g in round27.values())==stats['skinRound27']=={'Hold':23,'Species only':4}
assert all(g['why']!=g['round27Hold'] and g['need']==g['need29'] and g['status']=='Review'
           and not queued[k]['Proposed change levels'] for k,g in round27.items())
partial27={k for k,g in round27.items() if g['round27Basis']=='Species only'}
assert partial27==partial39|{'P18509','P130721'}
assert all(g['t']==('Catharus guttatus' if k not in partial39 else 'Anarhynchus alexandrinus')
           and 'Subspecies open' in g['flags'] for k,g in round27.items() if k in partial27)
blank27={k for k in round27 if not source_series[k]['disposition']}
missing27={k for k in round27 if source_series[k]['disposition'] in ('Destroyed or discarded','Missing')}
transfer27={k for k in round27 if source_series[k]['disposition'] in ('Given away','Exchanged')}
assert blank27==partial27|{'P166996','P166997'}
assert missing27=={'P89','P90','P1827','P1835','P12071','P106515'}
assert len(transfer27)==15 and blank27|missing27|transfer27==round27.keys()
assert {k for k in transfer27 if round27[k]['need']=='Specimen comparison'}=={'P938','P10149'}
assert set(round27['P1806']['also'])=={'Aphelocoma '+n for n in ('insularis','coerulescens','californica','woodhouseii')}
for k,ref in [('P1806','auk31886amer'),('P70','auk41887amer'),('P438','RODRIGUES.pdf'),
              ('P1827','qpaf129'),('P10149','1571701472'),('P1556','afonet.org'),('P166996','t001'),
              ('P130721','proceedingsofuni1241968unit'),('P94931','1317893941'),('P143904','1320929194')]:
    assert ref in queued[k]['Study links'],k
print('Verified 27 rechecks, four species-only comparisons, 23 open species and all ORNIS dispositions.')
assert Counter(g['status'] for g in deep.values())=={'Update':52,'Review':27}
print('Verified 29 rechecks, two new proposals and five earlier Lake County comparisons including two revised targets.')
assert Counter(g['status'] for g in deep.values() if g['deepBasis']!='Hold')=={'Update':18}
assert len({u for r in current for u in r['Decisions'].split(' | ') if 'github.com' in u})==16
assert len({u for r in current for u in r['Study links'].split(' | ')})==144
for k,g in round61.items():
    assert g['why']!=g['round61Hold'] and (g.get('round27Basis') or g.get('round29Basis',g.get('round35Basis',g.get('round39Basis',g.get('round49Basis',g['round61Basis'])))))==queued[k]['Latest basis']
    assert (g['status']=='Review')==(queued[k]['Latest basis'] in ('Hold','Species only'))==(g['research'][0]=='Hold')
    assert g['locationNote']==clean(source_series[k]['georeferenceRemarks'])
    assert g['deepBasis']=='Hold' and queued[k]['Study links']
proposed={k for k,g in round61.items() if g['round61Basis']!='Hold'}
assert proposed==set('P91468 P104391 P46315 P171378 P148451 P172273 P127286 P127376 P138382 P143896 P138324 P138953'.split())
for k,token in [('P127286','/1099.md'),('P127376','/1099.md'),('P138382','143514'),('P143896','143514'),
                ('P138324','143520'),('P138953','143520'),('P91468','1940_0001'),('P171378','Bonner-Zoologische'),
                ('P172273','Marshall'),('P148451','1632954'),('P104391','166111794'),('P46315','166111794')]:
    assert token in queued[k]['Study links']+queued[k]['Decisions'],k
for k,day,place in [('P138382',18,'Palo, 1 mi W'),('P143896',27,'Tacloban Airstrip')]:
    r=source_series[k]
    assert (r['year'],r['month'],r['day'],r['locality'],r['sex'])==(1945,11,day,place,'Male')
    assert 'Holder' in r['Collector'] and round61[k]['round61Basis']=='Series'
for k in ['P138324','P138953']:
    assert round61[k]['round61Basis']=='Name mapping' and '/905.md' in queued[k]['Decisions']
station=[r for r in source_series.values() if r['AccessionNumber']==21795 and '75' in r['locality'] and r['country']=='Botswana']
assert len(station)==99 and all(r['stateProvince']=='Ngamiland' for r in station)
assert [source_series[k]['locality'] for k in ('P172273','P172251','P172252')]==['Flagstaff','Page','Tusayan']
assert {source_series[k]['locality'] for k in ('P171377','P171378','P171379')}=={'Butwal'}
assert Counter(r['continent'] for r in source_series.values() if r['AccessionNumber']==39)=={'North America':140,'':45}
print('Verified all 61 skins and their original 12 proposals.')
assert len({u for r in deep_rows for u in r['Decisions'].split(' | ') if 'github.com' in u})==20
deep_links={u for r in deep_rows for u in r['Study links'].split(' | ')}
assert len(deep_links)==164 and all(urlsplit(u).hostname for u in deep_links)
for k,g in deep.items():
    assert bool(g['need'])==(g['status']=='Review'),k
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
assert deep['P171378']['t']=='Sitta cinnamoventris almorae' and queued['P72318']['Latest basis']=='Series'
assert source_series['P72038']['scientificName']==deep['P72318']['t']=='Gallinago delicata'
assert [source_series[k]['day'] for k in ('P72038','P72318')]==[14,25]
assert [str(source_series[k]['fieldNumber']) for k in ('P145539','P145540','P145541')]==['1234','1235','1236']
assert all(source_series[k]['occurrenceRemarks']==source_series['P918']['occurrenceRemarks'] for k in ['P937','P939'])
assert all(deep[k]['t']=='Patagioenas cayennensis andersoni' and not source_series[k]['typeStatus'] for k in ['P104391','P46315'])
assert all(deep[k]['round49Basis']=='Name mapping' and source_series[k]['typeStatus'].startswith('Paratopotype') for k in ['P140392','P140393'])
print('Checked the 79 rechecks, source labels, open evidence needs and 18 proposed updates.')
assert len({u for v in revisit_rows for u in v['Decisions'].split(' | ') if 'github.com' in u})==38
recheck_cols=['Initial hold reason','Recheck basis','Associated catalogue number','Recheck continent','Recheck accession','Recheck other numbers',
              'Recheck hold reason','Latest basis','Evidence needed','Verbatim elevation','Catalogue field notes','Age comments','Reproductive condition','Disposition','T number','Catalogue remarks','79 basis','79 hold reason','79 evidence needed','61 basis','Georeference remarks','61 hold reason','61 evidence needed','49 basis','49 hold reason','49 evidence needed','39 basis','39 hold reason','39 evidence needed','35 basis','35 hold reason','35 evidence needed','29 basis','29 hold reason','29 evidence needed','27 basis','Earlier Lake County proposal','Earlier Lake County reasoning']
def recheck_values(k,g):
    return [g.get('initialHold',''),g.get('skinBasis',''),data['typeNotes'].get(k,[''])[0],*g.get('skinSource',['']*3),
            g.get('deepHold',''),g.get('round27Basis') or g.get('round29Basis',g.get('round35Basis',g.get('round39Basis',g.get('round49Basis',g.get('round61Basis',g.get('deepBasis','')))))),g.get('need',''),*g.get('deepSource',['']*7),
            g.get('deepBasis',''),g.get('round61Hold',''),g.get('priorNeed',''),g.get('round61Basis',''),g.get('locationNote',''),g.get('round49Hold',''),g.get('need61',''),g.get('round49Basis',''),g.get('round39Hold',''),g.get('need49',''),g.get('round39Basis',''),g.get('round35Hold',''),g.get('need39',''),g.get('round35Basis',''),g.get('round29Hold',''),g.get('need35',''),g.get('round29Basis',''),g.get('round27Hold',''),g.get('need29',''),g.get('round27Basis',''),*g.get('lakePrior',['',''])]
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
        assert taxa[g['t']][2]==('species' if k in mono else 'subspecies') and v['AviList range']==taxa[g['t']][7]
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

# The priority pass operates on entire starting comparisons. Confirm the
# public record, evidence ledger and source provenance for every member.
batch={k:groups[r[1]] for k,r in rows.items() if 'large' in groups[r[1]]}
placements={k for k,g in batch.items() if g['large'][2]!='Hold'}
batch_links={url for g in batch.values() for i,_ in g['dec'] for _,url in decisions[i]['codes']+decisions[i]['related']}
assert len(batch_links)==15 and batch_links<={v['GitHub source'] for v in checked}
assert len(batch)==605 and len(placements)==175 and not placements&holotypes
assert Counter(g['large'][2] for g in batch.values())==stats['largeBasis']=={
    'Population':90,'Name mapping':16,'Egg slip':41,'Checklist rank':28,'Hold':430}
assert Counter(g['status'] for g in batch.values())=={'Review':347,'Match':12,'Update':246}
assert stats['largeReview']==dict(examined=605,placed=175,slips=44,held=430,Review=430,Match=12,Update=163,topTen=479)
ranks=Counter(g['large'][0] for g in batch.values())
assert len(ranks)==29 and sum(ranks[i] for i in range(1,11))==479
assert len([g for g in batch.values() if g['large'][2]!='Hold' and g['large'][0]<=10])==77
assert {k for k,g in batch.items() if g['large'][2]=='Checklist rank'}==mono
assert all(g['large'][1]==ranks[g['large'][0]] for g in batch.values())
with (ROOT/'research/largest.csv').open(encoding='utf-8-sig',newline='') as f:
    audit=list(csv.DictReader(f))
assert len(audit)==len(batch) and {v['Catalog number'] for v in audit}==batch.keys()
assert sum(bool(v['Egg slip']) for v in audit)==44
assert sum(len(v['Scan revisions'].split(' | ')) for v in audit if v['Scan revisions'])==59
for v in audit:
    k=v['Catalog number']
    g=batch[k]
    assert [str(a) for a in g['large']]==list(v.values())[:6],k
    assert all(v[field]==queued[k][field] for field in list(v)[6:23]),k
    assert g['research'][1]==('Unresolved' if k in mono else 'Review')
    if v['Egg slip']:assert v['Egg slip'].endswith('?e='+k) and v['Scan revisions'] and rows[k][15]&1
    if k in placements:
        assert g['large'][2]!='Hold' and (g['refs'] or g['dec']) and g['research'][0]=='Resolved'
        assert not strings[rows[k][14]]
    else:assert g['large'][2]=='Hold' and g.get('priority',[None]*4+[g['t']])[4]==g['large'][4]
for k,target,token in [
    ('P19409','Empidonax traillii','westernbirds'),('P162463','Empidonax traillii','wilsonbulletin'),
    ('P36660','','Myiochanes'),('P154589','','S9770'),('S9770','','P154589'),
    ('P71504','Campylorhamphus probatus cardosoi','/729.md'),
    ('E7957','Icterus bullockiorum','/N46.md'),('E942','Icterus galbula','Lockhart'),
    ('E8812','Prinia superciliaris','/480.md'),('E8819','Prinia inornata extensicauda','Caldwell'),
    ('E2162','Ortalis guttata subaffinis','Steinbach'),('E9774','','Buena Vista')]:
    assert batch[k]['t']==target and token in (queued[k]['Reason']+queued[k]['Decisions']+queued[k]['Study links']),k
print('Verified 605 records from 29 comparisons, 175 placements and 44 egg sets with 59 scans.')

# Current proposals are compared to the last release independently of older cohorts.
current={k:groups[r[1]] for k,r in rows.items() if 'priority' in groups[r[1]]}
added={k for k,g in current.items() if g['priority'][2]!='Hold'}
remaining={k for k,r in rows.items() if groups[r[1]]['status']=='Review'
           and 'Hybrid or intergrade' not in groups[r[1]]['flags']}
followup={k:groups[r[1]] for k,r in rows.items() if 'followup' in groups[r[1]]}
placed683={k for k,g in followup.items() if g['followup'][2]!='Hold'}
queue={k:groups[r[1]] for k,r in rows.items() if 'queue' in groups[r[1]]}
placed560={k for k,g in queue.items() if g['queue'][2]!='Hold'}
ranked481={k:groups[r[1]] for k,r in rows.items() if 'ranked481' in groups[r[1]]}
named481={k:groups[r[1]] for k,r in rows.items() if 'named481' in groups[r[1]]}
placed481={k for k,g in ranked481.items() if g['ranked481'][2]!='Hold'}
remain481=remaining|placed481
assert len(remaining)==436 and len(placed481)==45 and not remaining&placed481
assert stats['ranked481Review']==dict(examined=325,held=280,Review=280,Update=45,placed=45)
assert stats['ranked481Basis']=={'Name mapping':21,'Population':1,'Series':20,'Published number':3,'Hold':280}
assert stats['named481Review']==dict(examined=6,held=6,Unresolved=6)
assert set(named481)==set('A1245 A1258 A1311 A1328 A1433 A1436'.split())
assert not named481.keys()&remain481 and not (named481.keys()|ranked481.keys())&holotypes
assert Counter(queued[c]['Preparation'] for c in placed481)==dict(Skins=37,Flatskins=1,Skeletons=7)
assert Counter(l for c in placed481 for l in data['ranks'][rows[c][1]])==dict(Species=24,Genus=2,Subspecies=22)
levels481=['Order','Family','Genus','Species','Subspecies']
for stage,case481 in [('ranked481',ranked481),('named481',named481)]:
    assert Counter(g[stage][2] for g in case481.values())==stats[stage+'Basis']
    with (ROOT/'research'/(stage+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        ledger481=list(csv.DictReader(f))
    assert len(case481)==len(ledger481) and {v['Catalog number'] for v in ledger481}==case481.keys()
    totals=Counter()
    for v in ledger481:
        k=v['Catalog number']
        g=case481[k]
        assert [str(a) for a in g[stage]]==list(v.values())[:6]
        assert all(v[field]==queued[k][field] for field in list(v)[6:23]),k
        assert not any(field.lstrip().startswith(('=','+','-','@')) for field in v.values()),k
        assert not strings[rows[k][14]] and 'Hybrid or intergrade' not in g['flags'] and 'skinPass' not in g
        assert g['status']==('Update' if k in placed481 else 'Review' if stage=='ranked481' else 'Unresolved')
        assert (g['refs'] or g['dec']) and g['why']!=g[stage][5]
        findings=g['assessment']
        assert [v[l] for l in levels481]==findings
        rowno,key,aid=g['assessmentRow']
        assert [str(rowno),key,aid]==[v['Support row'],v['Support name'],v['Support ID']]
        assert [*g['prior481'][:2],*[json.dumps(x,ensure_ascii=False) for x in g['prior481'][2:]]]==list(v.values())[-6:]
        a=list(map(clean,av['AviList v2026'][rowno-1]))
        assert key==a[4] and aid==a[19] and findings[:2]==a[2:4]
        expected=[a[2],a[3],'Open','Open','Open']
        if a[1]!='family':expected[2]=key.split()[0]
        if a[1] in ('species','subspecies'):
            expected[3]=' '.join(key.split()[:2])
            assert aid
        if k in placed481:
            assert key==g['t'] and g['research'][0]=='Resolved'
            expected[4]=key if a[1]=='subspecies' else 'Not proposed' if key in poly else 'Monotypic'
        else:
            for alt in filter(None,[g['t'],*g['also']]):
                assert findings[:2]==taxa[alt][3:5]
                if findings[2]!='Open':assert findings[2]==alt.split()[0]
                if findings[3]!='Open':assert findings[3]==' '.join(alt.split()[:2])
        assert findings==expected,k
        totals.update(l for l,x in zip(levels481,findings) if x not in ('Open','Not proposed'))
    assert totals==stats[stage+'Ranks']
assert stats['ranked481Ranks']==dict(Order=325,Family=325,Genus=323,Species=154,Subspecies=24)
assert stats['named481Ranks']==dict(Order=6,Family=6,Genus=6)
assert all(g['assessment'][1:] == ['Furnariidae','Xiphorhynchus','Open','Open'] and not g['t'] for g in named481.values())
assert {c for c,g in ranked481.items() if g['assessment'][2]=='Open'}=={'P36660','P36661'}
assert all(ranked481[k]['status']=='Review' and 'fly22' in ranked481[k]['refs'] for k in ('P49506','P49576','P9018'))
assert len([k for k,g in ranked481.items() if g['n']=='Empidonax [traillii]' and not g['t']])==76
assert sum(g['ranked481'][0]==2 and strings[rows[c][4]]=='Skeleton and wing' for c,g in ranked481.items())==17
for c,t,token in [('P8941','Vireo flavoviridis','MHHS 8941'),('P53192','Vireo chivi chivi','74.5'),
                  ('P41971','Vireo chivi','11650'),('P69101','Tunchiornis rubrifrons rubrifrons','17782'),
                  ('P138304','Copsychus cebuensis','18855'),('P54772','Patagioenas plumbea bogotensis','anolaimae')]:
    assert ranked481[c]['t']==t and token in ranked481[c]['why']
assert all(not ranked481[c]['t'] and 'N46.md' in queued[c]['Decisions'] for c in ['A3434','A2199','A4785','A4786'])
assert len({ranked481[k]['ranked481'][0] for k in placed481})==13
assert {k for k,g in ranked481.items() if g['ranked481'][2]=='Published number'}=={'P8941','P68087','P105437'}
for key,token,ref in [('P68087','16312','mcz236652'),('P105437','3376','usledger'),('P72186','8922','ripley55')]:
    assert ranked481[key]['t']=='Vireo chivi' and token in ranked481[key]['why'] and ref in ranked481[key]['refs']
for key in ['P84019','P55870','P77599','P93694','P8920','P43108','P43111']:
    assert key in remaining and ranked481[key]['assessment'][3]=='Open'
    assert any(k.startswith('occ') for k in ranked481[key]['refs'])
assert all('Vireo flavoviridis' in ranked481[k]['also'] for k in ('P8920','P43108','P43111'))
remain560=remain481|placed560
assert len(remain481)==481 and len(placed560)==79 and not (placed560&remaining or queue.keys()&holotypes)
assert stats['queueReview']==dict(examined=339,placed=79,Update=79,held=260,Review=260,slips=25)
assert stats['queueBasis']==Counter(g['queue'][2] for g in queue.values())=={
    'Population':35,'Name mapping':18,'Linked preparation':2,'Series':2,'Slip transcription':22,'Hold':260}
assert Counter(queued[k]['Preparation'] for k in placed560)=={
    'Skins':43,'Eggs':23,'Skeletons':6,'Fluids':4,'Taxidermy':2,'Flatskins':1}
with (ROOT/'research/queue.csv').open(encoding='utf-8-sig',newline='') as f:
    queue_rows=list(csv.DictReader(f))
assert len(queue_rows)==339 and {v['Catalog number'] for v in queue_rows}==queue.keys()
assert sum(bool(v['Egg slip']) for v in queue_rows)==25
assert sum(len(v['Scan revisions'].split(' | ')) for v in queue_rows if v['Scan revisions'])==36
for v in queue_rows:
    k=v['Catalog number']
    g=queue[k]
    assert [str(a) for a in g['queue']]==list(v.values())[:6]
    assert all(v[field]==queued[k][field] for field in list(v)[6:23]),k
    assert not any(field.lstrip().startswith(('=','+','-','@')) for field in v.values()),k
    assert not strings[rows[k][14]] and 'Hybrid or intergrade' not in g['flags']
    if k in placed560:
        assert g['status']=='Update' and g['research'][0]=='Resolved' and (g['dec'] or g['refs'])
    else:assert k in remain481 and g['status']==('Update' if k in placed481 else 'Review')
    if g['queue'][2]=='Slip transcription':assert v['Egg slip'].endswith('?e='+k) and v['Scan revisions']
    if g['queue'][2]=='Linked preparation':
        other=re.search(r'CM (P[0-9]+)',v['Other numbers'])[1]
        assert other in g['why'] and groups[rows[other][1]]['t']==g['t']
assert all(queue[c]['t']=='Vireo swainsoni' and 'brew82' in queue[c]['refs'] for c in ('P117384','P117452'))
assert all(queue[c]['t']=='Nannopterum brasilianum mexicanum' and 'wat91' in queue[c]['refs'] for c in ('P39489','P138842','P138893'))
assert all(queue[c]['t']=='Cercotrichas galactotes' and 'jour37' in queue[c]['refs'] for c in ('E9028','E9840'))
assert queue['E9141']['t']=='Bocagia minuta' and all(k in queue['E9141']['why'] for k in ('A324','P107377'))
assert queue['E708']['t']=='Trogon tenellus' and '3546' in queue['E708']['why'] and '3545' in queue['E708']['why']
assert queue['E3654']['t']=='Aphelocoma woodhouseii' and 'Source disagreement' in queue['E3654']['flags']
assert {'P37454','P91458','P21001','P117425','P166640','E8793','E9439'}<=remaining
assert len({g['queue'][0] for g in queue.values() if g['queue'][2]!='Hold'})==42
print('Verified the prior 339 checks and 79 proposals. The new 325 checks add 45 proposals and leave 436 in Review outside hybrids and intergrades.')
was683=remain560|placed683
assert len(remain560)==560 and len(placed683)==123 and len(followup)==401
assert stats['followupReview']==dict(examined=401,placed=123,Update=123,held=278,Review=278)
assert stats['followupBasis']==Counter(g['followup'][2] for g in followup.values())=={
    'Population':64,'Name mapping':51,'Linked preparation':7,'Published number':1,'Hold':278}
assert not placed683&holotypes and not remaining&placed683
assert Counter(queued[c]['Preparation'] for c in placed683)=={
    'Skins':48,'Skeletons':54,'Fluids':8,'Flatskins':2,'Taxidermy':10,'Misc / Other':1}
with (ROOT/'research/followup.csv').open(encoding='utf-8-sig',newline='') as f:
    follow_rows=list(csv.DictReader(f))
assert len(follow_rows)==401 and {v['Catalog number'] for v in follow_rows}==followup.keys()
for v in follow_rows:
    k=v['Catalog number']
    g=followup[k]
    assert [str(a) for a in g['followup']]==list(v.values())[:6]
    assert all(v[field]==queued[k][field] for field in list(v)[6:23]),k
    assert not any(field.lstrip().startswith(('=','+','-','@')) for field in v.values()),k
    assert not strings[rows[k][14]] and 'Hybrid or intergrade' not in g['flags']
    if k in placed683:
        assert g['status']=='Update' and g['research'][0]=='Resolved' and (g['dec'] or g['refs'])
    else:assert k in remain560
    if g['followup'][2]=='Linked preparation':
        counterpart=re.search(r'CM (P[0-9]+|A[0-9]+)',v['Other numbers'])[1]
        assert g['t']==groups[rows[counterpart][1]]['t'] and counterpart in g['why']
    if g['t']=='Buteo buteo rothschildi':assert v['Island'] in ('Pico','Faial')
assert {k for k in placed683 if followup[k]['t']=='Buteo buteo rothschildi'}=={'P86213','P86235','P166022','P166023'}
assert sum(followup[k]['t']=='Empidonax traillii' for k in placed683)==31
assert {'S15390','P19403','P144689','S7344','P166640'}<=remaining
assert followup['S15380']['t']=='Sporophila americana murallae'
assert followup['P13714']['t']=='Acanthis flammea'
assert 'HWI_raw.txt#L1457' in queued['P14993']['Study links']
print('Verified 401 rechecks, 123 proposals and 560 remaining numbers outside hybrids and intergrades.')
assert len(current)==554 and len(added)==199 and len(was683)==683
assert len(was683&current.keys())==355 and not (added&holotypes or added&remaining)
assert stats['priorityReview']==dict(examined=554,placed=199,held=355,Review=355,Update=199,slips=18)
assert Counter(g['priority'][2] for g in current.values())==stats['priorityBasis']=={
    'Population':127,'Name mapping':34,'Series':13,'Published number':5,'Song':4,'Egg slip':16,'Hold':355}
assert Counter(queued[c]['Preparation'] for c in added)==dict(Skins=125,Skeletons=31,Fluids=18,Eggs=18,Taxidermy=7)
linked={url for g in current.values() for i,_ in g['dec'] for _,url in decisions[i]['codes']+decisions[i]['related']}
assert len(linked)==29 and linked<={item['GitHub source'] for item in checked}
with (ROOT/'research/priority.csv').open(encoding='utf-8-sig',newline='') as f:
    events=list(csv.DictReader(f))
assert len(events)==len(current) and {v['Catalog number'] for v in events}==current.keys()
assert sum(len(v['Scan revisions'].split(' | ')) for v in events if v['Scan revisions'])==19
assert sum(bool(v['Egg slip']) for v in events)==18
for v in events:
    k=v['Catalog number']
    g=current[k]
    assert not any(field.lstrip().startswith(('=','+','-','@')) for field in v.values()),k
    basis=g['priority'][2]
    assert [str(a) for a in g['priority']]==list(v.values())[:6]
    assert all(v[field]==queued[k][field] for field in list(v)[6:23]),k
    assert (basis=='Hold')==(k in was683)
    assert 'Hybrid or intergrade' not in g['flags'] and not strings[rows[k][14]]
    if basis=='Egg slip':assert v['Egg slip'].endswith('?e='+k) and v['Scan revisions']
    if k in added:assert (g['refs'] or g['dec']) and g['research'][0]=='Resolved' and g['t'] in taxa
    if basis=='Song':
        assert 'fitz-bew' in v['Catalogue notes'] and g['t']=='Empidonax traillii' and 'hal25' in g['refs']
    if basis=='Published number':
        if k in ('P168450','S12186'):
            assert v['T number']=='12297' and ('S12186' if k=='P168450' else 'P168450') in v['Other numbers']
            assert g['t']=='Rallus crepitans' and 'lat89' in g['refs']
        else:
            assert v['Other numbers']==dict(P123187='AMNH 215978',P123188='AMNH 214311',P123189='AMNH 214302')[k]
            assert 'lec35' in g['refs'] and g['t']=='Pachycephala utupuae'
assert {k for k in added if current[k]['priority'][2]=='Song'}=={'P166242','P166561','P166562','P166596'}
assert all(k in was683 for k in ('P124978','P166563','E6285','E6286','P43111','P19425','P137210'))
assert current['E2864']['t']=='Cistothorus paludicola' and current['P137125']['t']=='Phylloscopus borealis'
assert current['P121524']['t']=='Aphelocoma woodhouseii woodhouseii'
assert current['P21001']['status']=='Review' and current['P31979']['status']=='Review'
print('Verified all 554 rechecks, 199 placements, 18 sets with 19 scan revisions and 683 remaining numbers.')

def check_ranked(prior,stage,cohort,open_ids,other=None):
    allowed={'groups','pubs','stats','rows','ranks','taxa','individual','reassessed'}
    if other:
        assert stage=='ranked481'
        allowed.add('decisions')
        assert data['decisions'].keys()-prior['decisions'].keys()=={'7174'}
        assert all(data['decisions'][k]==v for k,v in prior['decisions'].items())
    members=cohort.keys()|set(other or {})
    assert data.keys()==prior.keys()
    for field in prior.keys()-allowed:assert prior[field]==data[field],field
    for field in ('pubs','taxa','individual'):
        assert all(data[field][k]==v for k,v in prior[field].items())
    assert set(data['individual'])-set(prior['individual'])<=members
    assert set(data['reassessed'])^set(prior['reassessed'])<=members
    before={r[0]:r for r in prior['rows']}
    assert before.keys()==rows.keys()
    comparisons={}
    for k,r in before.items():
        now=rows[k]
        prev=prior['groups'][r[1]]
        g=groups[now[1]]
        assert r[2:]==now[2:],k
        if prev['status']=='Review' and 'Hybrid or intergrade' not in prev['flags']:
            key=json.dumps([prev[q] for q in ('n','o','f','s','t','status','mode','flags','why','also','dec','refs')]+[prior['ranks'][r[1]]])
            comparisons.setdefault(key,[]).append(k)
        if k not in members:
            assert prev==g and prior['ranks'][r[1]]==data['ranks'][now[1]],k
            continue
        local='named481' if other and k in other else stage
        assert prev['status']==('Unresolved' if local=='named481' else 'Review') and 'Hybrid or intergrade' not in prev['flags']
        if other:
            assert g['prior481']==[prev[a] for a in ('status','mode','refs','dec','also','flags')]
            assert {i for i,n in prev['dec']}<={i for i,n in g['dec']}
        assert g[local][3:]==[prev.get('research',['Pending'])[0],prev['t'],prev['why']],k
        assert g['research'][1:]==prev.get('research',['Pending',prev['status'],prev['t'],prev['mode']])[1:]
        assert set(prev['refs'])<=set(g['refs']) and set(prev['also'])-{g['t']}<=set(g['also'])
        for field in set(prev)-{'why','refs','status','flags','t','research','mode','also','refinement','dec'}:
            assert g[field]==prev[field],(k,field)
        if k in open_ids:
            assert g['t']==prev['t'] and g['flags']==prev['flags'] and data['ranks'][now[1]]==prior['ranks'][r[1]]
    order=sorted(comparisons.values(),key=lambda ids:(-len(ids),ids[0]))
    targets={g[stage][0] for g in cohort.values()}
    for rank,ids in enumerate(order,1):
        if rank in targets:assert all(cohort[k][stage][:2]==[rank,len(ids)] for k in ids),rank
    return order,targets,before

# Optional comparison with the frozen decoded inputs from the preceding releases.
if '--baseline' in sys.argv:
    # Compare catalogue numbers, not interned group indices. Then run the
    # existing historical checks against their own unchanged checkpoint.
    assert digest(WORK/'thirteenth.json')=='0c6f8945c3c5dd24e7bd8cf19257372c7995c591d49d8e2a3f862ce40c6a5b2f'
    latest=data,groups,rows
    assert digest(WORK/'sixteenth.json')=='131dd38aff2d522c14ac1b4046465fe474a8629fc75fa58cb0184183d9193beb'
    prior=load(WORK/'sixteenth.json')
    order,targeted,before=check_ranked(prior,'ranked481',ranked481,remaining|named481.keys(),named481)
    assert len(order)==203 and {k for ids in order for k in ids}==remain481
    assert len({prior['groups'][before[k][1]]['n'] for k in remain481})==142
    assert len(targeted)==61 and set(range(1,34))<=targeted and sum(map(len,order[:33]))==281
    assert {k for rank in targeted for k in order[rank-1]}==ranked481.keys()
    urls481={url for k in remain481 for i,_ in prior['groups'][before[k][1]]['dec']
             for _,url in decisions[i]['codes']+decisions[i]['related']}
    assert len(urls481)==66 and urls481<={v['GitHub source'] for v in checked}
    assert prior['stats']['subspecies']['skinResolved']==534 and prior['stats']['subspecies']['skinSpeciesonly']==136
    assert sum(prior['stats']['pendingReview'].values())==114
    assert Counter(prior['groups'][before[k][1]]['status'] for k in batch)=={'Review':368,'Match':12,'Update':225}
    print('Verified snapshot 16, all 203 comparisons, 325 rechecks, 6 named unresolved and 207,046 unchanged records.')
    data,groups,rows=prior,prior['groups'],before
    assert digest(WORK/'fifteenth.json')=='127e1799d39b52c1c03a0596ddfbe2904ce4333f1026104719f1f64910bf9671'
    prior=load(WORK/'fifteenth.json')
    order,targeted,before=check_ranked(prior,'queue',queue,remain481)
    assert len(order)==240 and sum(map(len,order))==560 and len(order[24])==5 and len(order[25])==4
    assert {k for ids in order for k in ids}==remain560 and sum(map(len,order[:25]))==267
    assert len(targeted)==69 and set(range(1,26))<=targeted
    urls560={url for ids in order for k in ids for i,_ in prior['groups'][before[k][1]]['dec']
             for _,url in decisions[i]['codes']+decisions[i]['related']}
    assert len(urls560)==83 and urls560<={v['GitHub source'] for v in checked}
    print('Verified 83 discussion links, all 240 starting groups and all 207,038 untouched records.')
    data,groups,rows=prior,prior['groups'],before
    assert digest(WORK/'fourteenth.json')=='1bc965af41ff56948a600d60945e1229072bb3b7bbb4d5a4f073b52a80f16bd5'
    prior=load(WORK/'fourteenth.json')
    order,targeted,before=check_ranked(prior,'followup',followup,remain560)
    assert len(order)==304 and sum(map(len,order))==683 and len(order[24])==5 and len(order[25])==4
    assert {k for ids in order for k in ids}==was683
    assert len(targeted)==95 and set(range(1,26))<=targeted
    urls683={url for ids in order for k in ids for i,_ in prior['groups'][before[k][1]]['dec']
             for _,url in decisions[i]['codes']+decisions[i]['related']}
    assert len(urls683)==111 and urls683<={v['GitHub source'] for v in checked}
    print('Verified 111 discussion links, all 304 starting groups and all 206,976 untouched records.')
    data,groups,rows=prior,prior['groups'],before
    prior=load(WORK/'thirteenth.json')
    order,targeted,before=check_ranked(prior,'priority',current,was683)
    assert len(order)==322 and sum(map(len,order))==882 and len(order[35])==5 and len(order[36])==4
    assert {k for ids in order for k in ids}==added|was683
    assert len(targeted)==61 and set(range(1,37))<=targeted
    data,groups,rows=prior,prior['groups'],before
    assert digest(WORK/'twelfth.json')=='db739156041f9c3ba4dd7921f4f8102815524c8b8ba00775e0c8e6b2e9068299'
    last=load(WORK/'twelfth.json')
    assert last.keys()==data.keys()
    changes={'groups','pubs','stats','rows','ranks','taxa','individual','reassessed'}
    assert all(last[key]==data[key] for key in last.keys()-changes)
    assert set(last['reassessed'])^set(data['reassessed'])<=batch.keys()
    assert set(data['individual'])-set(last['individual'])<=batch.keys()
    for k,v in last['individual'].items():assert data['individual'][k]==v
    assert all(v==data['taxa'][k] for k,v in last['taxa'].items() if k!='Prinia khasiana')
    assert 'Prinia khasiana' not in data['taxa']
    for k,v in last['pubs'].items():
        if k in ('551','569','1322'):
            assert v[:2]==refs[k][:2] and not v[2] and refs[k][2].startswith('https://www.diva-portal.org/' if k=='569' else 'https://doi.org/')
        else:assert v==refs[k]
    oldrows={r[0]:r for r in last['rows']}
    assert rows.keys()==oldrows.keys()
    comparisons={}
    for k,r in oldrows.items():
        now=rows[k]
        prev=last['groups'][r[1]]
        g=groups[now[1]]
        assert r[2:]==now[2:],k
        if prev['status']=='Review':
            key=json.dumps([prev[q] for q in ('n','o','f','s','t','status','mode','flags','why','also','dec','refs')]+[last['ranks'][r[1]]])
            comparisons.setdefault(key,[]).append(k)
        if k not in batch:
            assert g==prev and data['ranks'][now[1]]==last['ranks'][r[1]],k
            continue
        assert prev['status']=='Review'
        assert g['large'][3:]==[prev.get('research',['Pending'])[0],prev['t'],prev['why']],k
        assert g['research'][1:]==prev.get('research',['Pending',prev['status'],prev['t'],prev['mode']])[1:]
        assert set(prev['refs'])<=set(g['refs'])
        for field in set(prev)-{'why','refs','status','flags','t','research','mode','also','refinement','dec'}:
            assert g[field]==prev[field],(k,field)
        if k not in placements:
            assert g['flags']==prev['flags'] and data['ranks'][now[1]]==last['ranks'][r[1]]
    assert len(comparisons)==544 and sum(map(len,comparisons.values()))==2124
    order=sorted(comparisons.values(),key=lambda ids:(-len(ids),ids[0]))
    assert len(order[9])>=25 and len(order[10])<25
    for rank,ids in enumerate(order,1):
        if rank not in ranks:continue
        assert all(k in batch and batch[k]['large'][:2]==[rank,len(ids)] for k in ids),rank
    data,groups,rows=last,last['groups'],oldrows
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
    del last,prior
    last=load(WORK/'sixth.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert round61.keys()=={k for k,g in prior.items() if g.get('deepBasis')=='Hold'}
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in round61:
            assert prev['why']==g['round61Hold'] and prev['need']==g['priorNeed']
            assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
            assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
            for field in ('n','s','skinSource','skinPass','skinBasis','deepSource','deepHold','deepBasis','initialHold'):
                assert g[field]==prev[field],k
        else:assert g==prev,k
    assert all(last[key]==data[key] for key in ('types','sheets','individual'))
    assert all(last['typeNotes'].get(k)==data['typeNotes'].get(k) for k in rows if k not in round49)
    del last,prior
    last=load(WORK/'seventh.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert round49.keys()=={k for k,g in prior.items() if g.get('round61Basis')=='Hold'}
    for k,r in rows.items():
        g,prev=groups[r[1]],prior[k]
        if k in round49:
            assert prev['status']=='Review' and prev['why']==g['round49Hold'] and prev['need']==g['need61'],k
            assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
            assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
            for name in set(prev)-{'need','why','refs','also','t','flags','status','research','dec'}:
                assert prev[name]==g[name],(k,name)
            if k not in updates49 and k not in updates39|partial39|updates35|updates29:assert g['t']==prev['t'] and g['status']==prev['status']
        elif k not in earlier_jays:assert g==prev and last['typeNotes'].get(k)==data['typeNotes'].get(k),k
    assert all(last[key]==data[key] for key in ('types','sheets','individual'))
    assert all(data['typeNotes'][k]==v for k,v in last['typeNotes'].items())
    del last,prior
    last=load(WORK/'eighth.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert round39.keys()=={k for k,g in prior.items() if g.get('round49Basis')=='Hold'}
    for prev_row in last['rows']:
        k=prev_row[0]
        r=rows[k]
        g,prev=groups[r[1]],prior[k]
        if k!='S2067':
            assert (r[2],strings[r[11]])==(prev_row[2],last['strings'][prev_row[11]])
        else:assert prev_row[2]==1560 and not r[2]
        if k not in round39:
            if k in earlier_jays:continue
            assert g==prev and last['typeNotes'].get(k)==data['typeNotes'].get(k),k
            continue
        assert prev['why']==g['round39Hold'] and prev['need']==g['need49']
        assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
        assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
        for field in set(prev)-{'need','why','refs','also','t','flags','status','research','dec'}:
            assert g[field]==prev[field],(k,field)
        if k not in updates39|partial39|updates35|updates29:assert g['t']==prev['t'] and g['status']==prev['status']
    assert all(last[key]==data[key] for key in ('types','sheets','individual'))
    assert all(data['typeNotes'][k]==v for k,v in last['typeNotes'].items())
    del last,prior
    last=load(WORK/'ninth.json')
    prior={r[0]:last['groups'][r[1]] for r in last['rows']}
    assert prior.keys()==rows.keys()
    assert round35.keys()=={k for k,g in prior.items() if g.get('round39Basis') in ('Hold','Species only')}
    for prev_row in last['rows']:
        k=prev_row[0]
        r=rows[k]
        g,prev=groups[r[1]],prior[k]
        assert r[2:]==prev_row[2:],k
        if k not in round35:
            if k in earlier_jays:continue
            assert g==prev and last['typeNotes'].get(k)==data['typeNotes'].get(k),k
            continue
        assert prev['why']==g['round35Hold'] and prev['need']==g['need39']
        assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
        assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
        for field in set(prev)-{'need','why','refs','also','t','flags','status','research','dec'}:
            assert g[field]==prev[field],(k,field)
        if k not in updates35|updates29:assert g['t']==prev['t'] and g['status']==prev['status']
    assert all(last[key]==data[key] for key in ('strings','types','sheets','individual','dateNotes'))
    assert all(data['typeNotes'][k]==v for k,v in last['typeNotes'].items())
    del last,prior
    last=load(WORK/'tenth.json')
    assert round29.keys()=={r[0] for r in last['rows'] if last['groups'][r[1]].get('round35Basis') in ('Hold','Species only')}
    assert len(rows)==len(last['rows'])==207377
    changed=set()
    for prev_row in last['rows']:
        k=prev_row[0]
        r=rows[k]
        g,prev=groups[r[1]],last['groups'][prev_row[1]]
        assert r[2:]==prev_row[2:],k
        if k not in round29 and k not in earlier_jays:
            assert g==prev and last['typeNotes'].get(k)==data['typeNotes'].get(k),k
            continue
        if k in earlier_jays:
            assert g['lakePrior']==[prev['t'],prev['why']] and g['status']==prev['status']=='Update'
        else:
            assert prev['why']==g['round29Hold'] and prev['need']==g['need35']
        if (g['t'],g['status'])!=(prev['t'],prev['status']):changed.add(k)
        assert prev['research'][1:]==g['research'][1:] and set(prev['refs'])<=set(g['refs'])
        assert set(prev['also']+[prev['t']])-{''}<=set(g['also']+[g['t']])
        for field in set(prev)-{'need','why','refs','also','t','flags','status','research','dec'}:
            assert g[field]==prev[field],(k,field)
    assert changed==updates29|changed_jays
    assert all(last[key]==data[key] for key in ('strings','types','sheets','individual','dateNotes'))
    assert all(data['typeNotes'][k]==v for k,v in last['typeNotes'].items())
    print('Verified ten snapshots. All 207,343 records outside the 29 and five related jays retain their full comparison. Only four proposed placements changed.')

    del last
    last=load(WORK/'eleventh.json')
    assert len(last['rows'])==207377 and last['rows']==data['rows']
    assert last.keys()==data.keys()
    assert all(last[key]==data[key] for key in set(last)-{'groups','pubs','stats'})
    assert len(data['pubs'])==len(last['pubs'])+18 and all(data['pubs'][k]==v for k,v in last['pubs'].items())
    assert round27.keys()=={r[0] for r in last['rows'] if last['groups'][r[1]].get('round29Basis') in ('Hold','Species only')}
    for cat,i,*_ in last['rows']:
        prev,g=last['groups'][i],groups[i]
        if cat not in round27:
            assert g==prev,cat
            continue
        assert prev['why']==g['round27Hold'] and prev['need']==g['need29']==g['need']
        assert set(g)-set(prev)=={'round27Hold','need29','round27Basis'}
        assert set(prev['refs'])<=set(g['refs'])
        assert prev['flags']+(['Subspecies open'] if cat in partial27-partial39 else [])==g['flags']
        assert set(g['also'])==set(prev['also'])|({'Aphelocoma insularis'} if cat=='P1806' else set())
        assert [a[0] for a in g['dec']]==[a[0] for a in prev['dec']]
        for field in set(prev)-{'why','refs','flags','also','dec'}:
            assert g[field]==prev[field],(cat,field)
    print('Verified eleven snapshots. All 207,350 other comparisons, every outcome and every proposed name and rank were preserved.')
    data,groups,rows=latest
    print('Verified thirteenth snapshot. Preserved all 206,823 other comparisons, all hybrids and every source field.')
    print('Verified twelfth snapshot. Preserved all 206,772 other comparisons and all source fields.')

def verify_csv(expected,export_id=None):
    done = set()
    with (WORK / f'check-{export_id or len(expected)}.csv').open(encoding='utf-8-sig',newline='') as csv_file:
        reader = csv.DictReader(csv_file)
        assert len(set(reader.fieldnames)) == len(reader.fieldnames) == 142
        for record in reader:
            cat = record['Catalog number']
            assert cat in expected and cat not in done
            done.add(cat)
            g = groups[rows[cat][1]]
            assert record['Proposed change levels']==' | '.join(data['ranks'][rows[cat][1]]), (csv_file.name,cat,record['Proposed change levels'],data['ranks'][rows[cat][1]])
            assert record['ORNIS name'] == g['n'] and record['AviList comparison'] == g['t']
            assert record['Date note']==data['dateNotes'].get(cat,'')
            if cat=='S2067':assert not record['Year'] and not record['Date collected']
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
            assert [record[col] for col in ["Starting group","Starting size","Large group evidence","Prior result in group","Prior comparison in group","Prior reasoning in group"]]==[str(a) for a in g.get('large',['']*6)]
            assert [record[col] for col in ["683 review starting group","683 review starting size","683 review evidence","Prior result before 683 review","Prior comparison before 683 review","Prior reasoning before 683 review"]]==[str(a) for a in g.get('followup',['']*6)]
            assert [record[col] for col in ["Latest starting group","Latest starting size","Latest evidence","Prior result before latest review","Prior comparison before latest review","Prior reasoning before latest review"]]==[str(a) for a in g.get('queue',['']*6)]
            assert [record[col] for col in ["882 review group","882 review size","882 review evidence","Result before 882 review","Comparison before 882 review","Reasoning before 882 review"]]==[str(a) for a in g.get('priority',['']*6)]
            cohort481=g.get('ranked481') or g.get('named481')
            assert record['481 review cohort']==('Review' if cat in ranked481 else 'Named unresolved' if cat in named481 else '')
            assert [record[col] for col in ['481 review group','481 review size','481 review evidence','Result before 481 review','Comparison before 481 review','Reasoning before 481 review']]==[str(a) for a in (cohort481 or ['']*6)]
            assert [record[x+' finding'] for x in levels481]==g.get('assessment',['']*5)
            assert [record['Support '+x] for x in ['row','name','ID']]==[str(a) for a in g.get('assessmentRow',['']*3)]
            history=g.get('prior481')
            assert [record['Prior '+x+' 481'] for x in ['outcome','method','sources','decisions','alternatives','flags']]==([*history[:2],*[json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in history[2:]]] if history else ['']*6)
            if cohort481 or cat in deep or cat in batch or cat in current or cat in followup or cat in queue:
                v=queued[cat]
                assert record['Reason']==v['Reason']
                assert set(record['GitHub or errata'].split(' | '))==set(v['Decisions'].split(' | ')),cat
                # The ledger uses a short label when a link is unavailable.
                # The standalone CSV prints the full reference in that case.
                cited=set(g['refs']).union(*(decisions[j]['cited'] for j,_ in g['dec']))
                assert set(filter(None,record['Related studies'].split(' | ')))=={refs[j][2] or refs[j][1] for j in cited},cat
                assert set(filter(None,v['Study links'].split(' | ')))=={refs[j][2] or refs[j][0] for j in cited},cat
            if cat in holotypes:assert record['Original publication link'] == data['types'][cat][1]
            assert None not in record and all(x is not None and not x.lstrip().startswith(('=','+','-','@')) for x in record.values())
    assert done == expected
    print(f'Checked {len(done):,} unique CSV records and {len(reader.fieldnames)} columns.')
if '--csv' in sys.argv:
    verify_csv(ranked481.keys(),'ranked481')
    verify_csv(placed481,'placed481')
    verify_csv(ranked481.keys()-placed481,'held481')
    verify_csv({k for k,g in ranked481.items() if k not in placed481 and g['assessment'][3]!='Open'},'species481')
    verify_csv(named481.keys(),'named481')
    verify_csv(queue.keys(),'ranked')
    verify_csv(placed560,'rankedplaced')
    verify_csv(followup.keys(),'followup')
    verify_csv(placed683,'followplaced')
    verify_csv(current.keys(),'priority')
    verify_csv(added,'priorityplaced')
    verify_csv(remaining,'nonmixed')
    verify_csv(batch.keys(),'largest')
    verify_csv(placements,'largeplaced')
    verify_csv(round27.keys(),'skins27')
    verify_csv(partial27,'partial27')
    verify_csv(round27.keys()-partial27,'species27')
    for cohort,label in [(blank27,'blank27'),(missing27,'missing27'),(transfer27,'transfer27')]:
        verify_csv(cohort,label)
    verify_csv(round29.keys(),'skins29')
    verify_csv(updates29,'placed29')
    verify_csv(lake_jays,'lakejays')
    verify_csv(round35.keys(),'skins35')
    verify_csv(updates35,'placed35')
    verify_csv({k for k in updates35 if round35[k]['round35Basis']=='Name mapping'},'names35')
    verify_csv({k for k in updates35 if round35[k]['round35Basis'] in ('Series','Population')},'records35')
    verify_csv(round39.keys(),'skins39')
    verify_csv(updates39,'placed39')
    verify_csv(partial39,'partial39')
    verify_csv({k for k in updates39 if round39[k]['round39Basis']=='Name mapping'},'names39')
    verify_csv({k for k in updates39 if round39[k]['round39Basis']=='Population'},'records39')
    verify_csv({'S2067'},'s2067')
    verify_csv(named,'named')
    verify_csv(round49.keys(),'skins49')
    verify_csv(updates49,'placed49')
    verify_csv({k for k in updates49 if round49[k]['round49Basis']=='Name mapping'},'names49')
    verify_csv({k for k in updates49 if round49[k]['round49Basis']=='Population'},'records49')
    verify_csv(round61.keys())
    verify_csv(proposed)
    verify_csv({k for k in proposed if round61[k]['round61Basis']=='Name mapping'})
    verify_csv({k for k in proposed if round61[k]['round61Basis']!='Name mapping'})
    verify_csv(deep.keys())
    verify_csv({k for k,g in deep.items() if g['deepBasis']!='Hold'})
    verify_csv({k for k,g in deep.items() if g['deepBasis']=='Name mapping'},'deepnames')
    verify_csv({k for k,g in deep.items() if g['deepBasis'] in ('Series','Population')},'deeprecords')
    for need in stats['skinNeeds']:
        verify_csv({k for k,g in deep.items() if g['need']==need},{'Provenance':'deeporigin','Specimen comparison':'deepcheck','Population limits':'deeplimits'}[need])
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
