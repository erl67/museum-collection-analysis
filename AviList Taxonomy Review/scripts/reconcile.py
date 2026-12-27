"""Specimen-level decisions, kept separate from taxon-level evidence."""
import csv,re
from functools import lru_cache
from collections import defaultdict
from catalogue import ROOT,clean
from names import binom,short,seq,formula
from descriptions import parse

with (ROOT/'scripts/candidates.tsv').open(encoding='utf8') as f:
    next(f)
    CHECKS={n:(t,why) for n,t,why in csv.reader(f,delimiter='\t')}

RANGES=defaultdict(list)
with (ROOT/'scripts/ranges.tsv').open(encoding='utf8') as f:
    next(f)
    for n,places,states,options,why in csv.reader(f,delimiter='\t'):
        names=tuple(filter(None,options.lstrip('?').split('|')))
        RANGES[n].append((places.split('|'),states.split('|') if states else [],
                          names[0] if not options.startswith('?') else ('' if names else n),
                          (n,*names),why))

# Historical names can themselves be current AviList names. Locality is a signal to
# inspect a determination, never a license to reidentify a specimen.
NORTH={'United States','Canada'}
SOUTH={'Bolivia','Brazil','Peru','Argentina','Paraguay','Uruguay','Chile','Colombia','Ecuador',
       'Venezuela','French Guiana','Guyana','Suriname','Trinidad and Tobago'}
AMERICA=NORTH|SOUTH|{'Mexico','Costa Rica','Guatemala','Honduras','Nicaragua','Belize','El Salvador',
                    'Panama','Jamaica','Puerto Rico','Cuba','Haiti','Dominican Republic','Bahamas'}
REGIONS={
    'Accipiter gentilis':(NORTH,'Astur atricapillus','Astur gentilis'),
    'Accipiter gentilis gentilis':(NORTH,'Astur atricapillus','Astur gentilis gentilis'),
    'Circus cyaneus':(NORTH,'Circus hudsonius','Circus cyaneus'),
    'Gallinago gallinago':(NORTH,'Gallinago delicata','Gallinago gallinago'),
    'Gallinula chloropus':(AMERICA,'Gallinula galeata','Gallinula chloropus'),
    'Charadrius alexandrinus':(AMERICA,'Anarhynchus nivosus','Anarhynchus alexandrinus'),
    'Tyto alba':(AMERICA,'Tyto furcata','Tyto alba'),
    'Larus canus':(NORTH,'Larus brachyrhynchus','Larus canus'),
    'Larus argentatus':(NORTH,'Larus smithsonianus','Larus argentatus'),
    'Numenius phaeopus':(NORTH,'Numenius hudsonicus','Numenius phaeopus'),
    'Troglodytes aedon':(SOUTH,'Troglodytes musculus','Troglodytes aedon'),
    'Setophaga petechia':(NORTH,'Setophaga aestiva','Setophaga petechia')
}
SPECIAL={
    'P72471':'The type is Pipra anomala. The museum interprets it as a hybrid of Heterocercus linteatus and Pipra aureola. Compare both parents and keep the historical name.',
    'E841':'The catalogue associates these eggs with P57348. The eggs have no type designation. The historical name abieticola is absent from AviList. Verify the subspecies using both records.',
    'P57348':'The original name is Buteo jamaicensis abieticola. AviList lists both calurus and borealis, but no separate abieticola entry. Check the Québec locality and the associated eggs E841.',
    'P58777':'The earlier proposal and the determination history place flammiceps in different subspecies. Compare both ranges before changing the identification.',
    'P34906':'The earlier placement of exiguus conflicts with the determination history. Check the original description and the specimen.',
    'A795':'Picidae is a family. The earlier review found a matching family entry, but the record does not specify a species.',
    'P94237':'ORNIS notes that the original name canescens had been used previously. Preserve the original designation and check its history separately from the current spelling.',
}
METHOD={
    'Exact':'The recorded name, structured name, family and order agree with AviList.',
    'Protonym':'AviList lists the recorded name as the original combination for this taxon.',
    'Case':'The spelling differs only in capitalization.',
    'Nominate':'ORNIS repeats the species epithet as the subspecies. AviList lists this species without subspecies.',
    'Alias':'The Atlas name index suggests this combination. Check the original identification and the AviList range before applying it.',
    'Earlier':'An earlier review proposed this combination for the same name. Check this specimen independently.',
    'Transfer':'One AviList entry in this family retains the epithet or epithets after allowing for grammatical endings. This comparison alone cannot establish the transfer.',
    'Moved':'AviList lists the last epithet in this genus under another species. Compare the original identification, range and relevant decisions before accepting that placement.',
    'Species':'The binomial occurs in AviList. The recorded subspecies does not appear under it. The comparison stops at species rank pending a check of the original determination.',
    'Parent':'This is a species-level comparison. Check the historical subspecies against the revised limits before assigning it.',
    'Mixed':'Preserve the hybrid or intergrade wording. Listed components are comparisons only. A mixed formula has no single AviList entry.',
    'Open':'The recorded identification does not establish a single species. Keep the original wording.',
    'Missing':'AviList has no direct match for this name. The original determination needs further review.',
    'Placeholder':'ORNIS marks this catalogue number as having no specimen. It is excluded from taxonomic conclusions.',
}
# The name of a component is only a lead. Keep hybrid formulas intact.
COMPONENTS={
    'Peucaea aestivalis bachmanii':'Peucaea aestivalis bachmani',
    'Ara cloropterus':'Ara chloropterus',
    'Platycercus eximus':'Platycercus eximius',
    'Athene cunicularia partridge':'Athene cunicularia partridgei',
    'Icterus bullockii':'Icterus bullockiorum',
    'Hylophilus decuratus decurtatus':'Pachysylvia decurtata decurtata',
}
def parts(n,ck,f):
    tokens=re.split(r'\s+(?:[x×X])\s+|\s*><\s*',n)
    result=[]
    if len(tokens)==1 and n.endswith(' hybrid'):
        tokens=[n.removesuffix(' hybrid')]
    for i,t in enumerate(tokens):
        if i and len(t.split())==1:t=' '.join(tokens[0].split()[:-1]+[t])
        elif i and t[0].islower():t=short(tokens[0])+' '+t
        if t in COMPONENTS:target=COMPONENTS[t]
        elif t in CHECKS:target=CHECKS[t][0]
        else:
            target,method=ck.find(t,f)
            if method in ('Species','Parent'):target=''
        if target:
            assert target in ck.av
            result.append(target)
    return tuple(dict.fromkeys(result))

# These discrepancies concern citations, independently of the current determination.
PAGES={'P60680':(114,115),'P16981':(307,308),'P92645':(16,6),'P135261':(135,134),
       'P76152':(248,245),'P68969':(111,112),'P68568':(8,7)}
SPELLINGS={'P38692','P54977','P54898','P32421','P28271','P96399','P140201','P116257','P74615','P88019'}
def citation_checks(cat,entry,row,t):
    notes=[]
    if cat in PAGES:
        old,new=PAGES[cat]
        assert f'Page {old}' in t and f'p.{new}' in row[6]
        notes.append(f'ORNIS cites page {old} and AviList cites page {new}. Check where the description begins and where the type is designated.')
    if cat in SPELLINGS:
        assert entry[1] in row[5] and entry[0]!=row[25]
        notes.append('The original combination in ORNIS ('+entry[0]+') differs from the AviList original name ('+row[25]+'). Check the printed spelling and keep the original transcription.')
    if cat=='P116257':
        notes.append('The ORNIS citation contains both 198 and 189. AviList cites page 189.')
    if cat in ('P16981','P25254'):
        notes.append('The publication year in ORNIS differs from the AviList authority. Verify the issue date.')
    return ' '.join(notes)

@lru_cache(maxsize=None)
def region(name,country,state):
    for countries,states,target,options,why in RANGES.get(name,()):
        nation=country if country and country.lower() not in ('locality unknown','unknown') else '?'
        if nation in countries and (not states or (state or '?') in states):
            return target,options,why
    if name in REGIONS:
        area,new,old=REGIONS[name]
        if country in area:
            why='The recorded region suggests '+new+'. Check the narrower ranges, season and any evidence of a captive bird or a vagrant.'
            if name=='Setophaga petechia' and state in {'Florida','Hawaii',''}:
                why='Compare the ranges of the migratory and resident groups against the exact site and date. Both treatments need consideration.'
            return new,(old,),why
        if country in ('','Locality unknown','Unknown'):
            return '',(old,new),'The historical name covers more than one present-day species. The recorded provenance cannot distinguish them.'
    if name=='Aphelocoma coerulescens' and state!='Florida':
        new='Aphelocoma californica' if state in ('California','Oregon','Washington') else ''
        return new,('Aphelocoma californica','Aphelocoma woodhouseii','Aphelocoma coerulescens'),'The Florida species retains this name. Verify the locality and original identification against the separated scrub jays.'
    if name=='Aphelocoma ultramarina' and country=='United States':
        return 'Aphelocoma wollweberi',(name,),'Compare Mexican Jay with the restricted range of Transvolcanic Jay.'
    if name=='Vireo gilvus':
        west=state in ('California','Oregon','Washington','Utah','Arizona','Colorado','British Columbia','Nevada','New Mexico')
        return ('Vireo swainsoni' if west else name),('Vireo swainsoni',name),'AviList v2026 distinguishes eastern and western Warbling Vireos. Check the date, locality, migration and possible contact between the populations.'
    if name=='Vireo olivaceus' and country in SOUTH:
        return name,('Vireo chivi',),'South American localities can include migrants as well as resident vireos. Compare the collecting season and plumage with Vireo chivi.'
    if name=='Tringa semipalmata':
        return ('Tringa inornata' if state in ('Utah','Montana','North Dakota','South Dakota','Saskatchewan') else name),('Tringa inornata',name),'AviList v2026 separates the two Willets. Breeding and winter ranges differ. Verify the site, season and identification.'
    if name=='Xenops minutus':
        cand='Xenops mexicanus' if country in {'Mexico','Belize','Honduras','Costa Rica'} else 'Xenops genibarbis' if country in {'French Guiana','Venezuela'} else ''
        return cand,('Xenops minutus','Xenops mexicanus','Xenops genibarbis'),'The historical complex comprises several species. Compare the collecting site to the ranges of all three.'
    if name=='Empidonax [traillii]':
        return '',('Empidonax traillii','Empidonax alnorum'),'The brackets indicate an unresolved identification. Compare Willow and Alder Flycatchers. Keep the group wording until the identification can be verified.'
    if name=='Puffinus parvus':
        return '',('Puffinus boydi',),'The Bermuda material bears a historical name absent from AviList. Compare the original description of Puffinus boydi parvus. The shared word boydi does not establish its current placement.'

def review(ck,ev,r):
    a=ck.av
    cat=r['catalogNumber']
    n,f,o=[clean(r[x]) for x in ['scientificName','family','order']]
    fields=tuple(clean(r[x]) for x in ['genus','specificEpithet','infraspecificEpithet'])
    s=' '.join(filter(None,fields))
    target,method=ck.find(n,f)
    status='Review'
    why=METHOD[method]
    also=earlier=extra=()
    prior=None
    flags=[]
    legacy=ev.prior.get(cat)
    area=region(n,r['country'],r['stateProvince'])
    if legacy:
        k,i,old,proposed,action,why,earlier,extra=legacy
        prior=[k,old,proposed,action]
        target=proposed if proposed in a else ''
        method='Workbook'
        status=action
        if '×' in proposed:also=parts(proposed,ck,f)
        if old!=n:
            flags.append('Source disagreement')
            status='Review'
            why='The earlier '+k.lower()+' sheet uses '+old+' where ORNIS gives '+n+'. '+why
        if why.startswith('The earlier review proposed this placement'):
            status='Review'
        if area and not also and status=='Review':
            also=area[1]
        if n=='Cistothorus palustris' and target=='Cistothorus paludicola':
            why='The western breeding locality favors Western Marsh Wren after the v2026 split. Check the original slip and possible contact between populations.'
    elif method=='Placeholder':status='No specimen'
    elif area:
        target,also,why=area
        method='Species limits'
        if not target and n=='Puffinus parvus':status='Unresolved'
    elif n in CHECKS:
        target,why=CHECKS[n]
        method='Name check'
    elif method=='Exact':
        status='Match'
        if f!=a[n][3] or o!=a[n][2]:
            status='Update'
            why='The scientific name matches. The higher classification differs in the fields highlighted below.'
    elif method in ('Protonym','Case','Nominate'):
        status='Update'
    elif method in ('Alias','Transfer','Earlier','Moved'):
        p=binom(n)
        q=binom(target)
        # A within-species synonym or changed species limits cannot be proved by a
        # unique epithet. Restrict update proposals to supported combinations.
        link=ck.alias.get(n)==target
        prev=ck.old.get(n)=={target}
        if len(n.split())==len(target.split()) and seq(n)==seq(target) and (link or prev):
            status='Update'
            why='The '+('earlier review' if prev else 'Atlas cross-reference')+' and AviList agree on the combination. The epithets correspond, allowing for gender agreement.'
        elif len(n.split())==3 and n.split()[1]==n.split()[2] and p==target and not ck.sub[p]:
            status='Update'
            why=METHOD['Nominate']
        elif p in a and p!=q and a[p][11] and a[p][11]==a[q][11] and len(n.split())==3 and n.split()[-1] in target.split()[1:]:
            status='Update'
            why='AviList covers both species in the same decision and retains the last epithet in the proposed placement.'
        elif prev and link and (len(n.split())==3 or (p!=q and short(n)!=short(q))):
            status='Review'
            why='The earlier review and Atlas suggest this AviList entry. Check the original limits and population before applying the change.'
        elif method=='Transfer' and short(n) in a and a[short(n)][11] and a[short(n)][11]==a[short(target)][11]:
            status='Update'
            why='Both genera are covered by the same AviList decision. The recorded epithets lead to one combination in this family after gender agreement.'
    elif method=='Mixed':also=parts(n,ck,f)
    elif method in ('Open','Missing'):
        status='Unresolved'
        if binom(n) in a and len(n.split())>2:also=(binom(n),)
    if n=='Aepyornis maximus':
        status='Outside scope'
        why='AviList v2026 has no entry for this elephant bird. Retain the recorded name without assigning a checklist identifier.'
    if cat in SPECIAL:
        why=SPECIAL[cat]
        if cat=='P94237':status='Review'
    if cat in ev.only_types:
        old=ev.only_types[cat]
        assert old[1]==n
        if not prior:prior=['Types',n,old[4],old[2]]
    if cat in ev.original and not prior:
        prior=[ev.original[cat][0][0],n,n,'No change']
    if (entry:=parse(clean(r['typeStatus']))):
        if target and (warning:=citation_checks(cat,entry,a[target],clean(r['typeStatus']))):
            flags.append('Type citation')
            if status=='Match':why='The current name and classification match AviList.'
            elif status=='Update':why='The earlier review proposed an update to '+target+'. Check the type citation before acting on the proposal.'
            why+=' '+warning
            status='Review'
        if (prot:=ck.protonym(entry[0])) and target and prot!=target and not target.startswith(prot+' '):
            also=(*also,prot)
            status='Review'
            why+=' The original type name points to a different AviList entry, '+prot+'. Compare the type citation.'
            flags.append('Type conflict')
    if method!='Placeholder' and (s!=n or (len(n.split())<=3 and tuple(n.split())!=tuple(x for x in fields if x))):
        flags.append('Structured fields')
        if status in ('Match','Update') and not legacy:
            if s.lower()!=n.lower():
                status='Review'
                why='The scientific name and separate genus or epithet fields disagree. Verify the label and determination history.'
            elif status=='Match':
                status='Update'
                why='The separate fields use different capitalization from the AviList spelling.'
        if s in a and s!=n and len(s.split())>=2:also=(*also,s)
    if formula(n) or '><' in n or method=='Mixed':
        flags.append('Hybrid or intergrade')
        target=''
        status='Review'
        if not also or method=='Open':also=parts(n,ck,f)
        if not legacy:
            method='Mixed'
            why=METHOD['Mixed']
    if target:
        assert target in a and a[target][1] in ('species','subspecies'), (cat,target)
        if target!=n:flags.append('Name')
        if short(target)!=short(n):flags.append('Genus')
        if len(target.split())!=len(n.split()):flags.append('Rank')
        if f!=a[target][3]:flags.append('Family')
        if o!=a[target][2]:flags.append('Order')
        if status=='Match':assert target==n and not flags,(cat,flags)
    if method=='Species limits' or area:flags.append('Species limits')
    also=tuple(x for x in dict.fromkeys(also) if x!=target and x in a)
    decisions,papers=ev.links(n,f,o,target,also,earlier,extra)
    return dict(n=n,f=f,o=o,s=fields,t=target,status=status,why=why,mode=method,
                flags=flags,also=also,legacy=prior,dec=decisions,refs=papers)
