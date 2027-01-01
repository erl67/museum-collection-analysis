"""Evidence for the flagged records in the ORNIS 2026-08-20 snapshot.

Names in the crosswalk are literal. Range checks constrain specific historical
determinations. They are not a general geographic classifier.
"""
import csv
import re
from collections import Counter
from catalogue import ROOT, clean
from names import short,proposed_levels
from evidence import url
from subspecies import Subspecies
from skins import SkinReview
from largest import Largest
from priority import Priority,FOLLOWUP,QUEUE,RANKED481,NAMED481

RULES = ROOT/'scripts/research.tsv'
RESEARCH = ROOT/'research'
NORTH = {'United States','Canada'}
WEST = {'United States','Canada','Mexico','Cuba','Bahamas','Argentina','Bolivia','Colombia','Dominican Republic'}
MIXED = 'Hybrid or intergrade'
def assess(rule, g, r, layer):
    """Return scope, comparison, explanation, alternatives and hybrid flag."""
    name, scope, t, note, test = (rule[k] for k in ('name','scope','target','note','guard'))
    country, state, place, prev, remark = (clean(r[k]) for k in
        ['country','stateProvince','locality','previousIdentifications','occurrenceRemarks'])
    month = int(r['month'] or 0)
    county=clean(r['county'])
    additional = ()
    def keep(message, *alts):
        return 'Hold','',message,alts,False
    def species(candidate, message):
        return 'Species only',candidate,message,(),False
    if test=='typecase':
        # Trace individual type names to the v2026 original combination and
        # require independent support from the recorded locality or paper.
        cat=r['catalogNumber']
        assert layer=='skins' and 'Type conflict' in g['flags']
        origin=clean(r['typeStatus']).split(' of ',1)[1].split(',',1)[0]
        island=clean(r['island'])
        if cat=='P30908':
            assert state=='San Salvador' and country=='Bahamas' and r['fieldNumber']=='19651'
        elif cat in ('P142075','P143089','P143199','P144760','P144761'):
            assert island=='Cozumel' and prev==t
        elif cat in ('P138003','P138004'):
            assert island=='Panay'
        elif cat in ('P138005','P138006'):
            assert state=='Cebu' and place=='Toledo'
            t='Pachycephala homeyeri major'
            note='The original name Hyloterpe major (Bourns and Worcester, p. 22) corresponds to homeyeri major in AviList. The syntype entry and Cebu locality agree. The recorded plateni is restricted to Palawan.'
        elif cat in ('P138050','P138051'):
            assert island=='Tablas'
        elif cat in ('P138130','P138131'):
            assert state=='Cebu' and place=='Toledo'
        elif cat in ('P138132','P138133','P138134','P138135','P138136','P138137'):
            assert island in ('Sibuyan','Tablas','Romblon')
            return ('Hold',name,'The pallidior syntype was collected on '+island+'. AviList restricts pallidius to Cebu. Compare the original series and any later restriction of the type locality before assigning a subspecies. Preserve the species comparison.',(t,),False)
        elif cat=='P143040':
            assert island=='Cozumel' and 'Chancanab' in place
        elif cat=='P153718':
            assert island=='Nendo' and origin=='Halcyon chloris santoensis'
        else:raise AssertionError(cat)
        if scope=='Resolved':
            assert list(g['also'])==[t],(cat,t)
            additional=(g['t'],)
    elif test=='bermuda':
        assert layer=='skeletons' and country=='Bermuda' and 'Subfossil' in remark
        assert 'Puffinus boydi parvus' in r['typeStatus']
        if 'Possible paralectotype' in remark:
            note+=' ORNIS remarks explicitly question the paralectotype status.'
    elif test=='motmot' and re.search('hybrid|intergrade',remark+' '+prev,re.I):
        return ('Hold','', 'The ORNIS remarks explicitly record a hybrid and the earlier determination names goldmani and lessonii. Keep both forms under Momotus lessonii for comparison.',
                ('Momotus lessonii goldmani','Momotus lessonii lessonii'),True)
    elif 'ID uncertain' in remark:
        return keep('The catalogue explicitly questions the identification. Check the original field notes before interpreting the distribution.',t)
    elif test in ('pampusana','lory','whitespot'):
        # A previously identified form can change genus without using a wild range.
        if test=='whitespot' and prev!='Lonchura leucosticta':return None
        if re.search('hybrid|intergrade|uncertain',remark+' '+prev,re.I):return None
        if test=='pampusana' and prev!='Gallicolumba jobiensis':return None
        if test=='lory' and prev and prev!=name:return None
        note+=' Captive provenance is not used to infer a wild population.'
    elif scope=='Resolved' and (re.search(r'\b(hybrid|intergrade|intermediate|uncertain identification|species unclear|captive|zoo|aviary|domestic|escaped)\b',remark+' '+prev+' '+place,re.I) or ' x ' in prev):
        return None
    elif test=='pewee' and country not in {'Belize','Costa Rica','Venezuela','Mexico'}:return None
    elif test=='foliage' and not (country=='Belize' or state=='Veracruz'):return None
    elif test=='grouse' and (country!='United Kingdom' or place not in ('Kintyre','Ilkley Moor')):return None
    elif test in ('dovebz','bzrail') and country!='Belize':return None
    elif test=='pacrail' and state!='California':return None
    elif test=='blackcowl' and country!='Belize' and state!='Atlántida':return None
    elif test=='andros' and state!='Andros':return None
    elif test=='mesosalt' and country not in ('Belize','Mexico','Costa Rica'):return None
    elif test=='mexjay' and state not in ('Arizona','Texas'):return None
    elif test=='inlandjay' and (layer!='eggs' or state not in ('Utah','Colorado')):return None
    elif test=='amazon' and country=='Colombia':
        assert state=='Magdalena'
        t='Xenops mexicanus'
        note='AviList 1228 recognizes mexicanus for the northern Colombian population, including the Magdalena region. Retain species rank.'
    elif test=='baja' and country!='Mexico':return None
    elif test=='dacnis' and state!='Santander':return None
    elif test=='galapagos':
        assert 'Santiago Island' in place and 'Carmi' in remark and g['s'][2]=='nanus'
    elif test=='cape' and 'Cape York' not in place:
        return species('Trichoglossus moluccanus','The Brisbane locality lies well south of the listed range for septentrionalis. Retain the species and verify the population.')
    elif test=='sparrow' and state!='Tucumán':
        return keep('AviList restricts dabbenei to the northwest. The Entre Ríos series falls in the nonbreeding range of strigiceps. Verify the historical determination and season before choosing.', 'Rhynchospiza dabbenei','Rhynchospiza strigiceps')
    elif test=='roller' and state!='Shandong':return None
    elif test=='utila' and 'Utila' not in place:return None
    elif test=='bolivia' and country!='Bolivia':return None
    elif test=='locustella' and state=='Hokkaido':return None
    elif test=='bobwhite':
        if prev=='Colinus virginianus virginianus' and state:
            return 'Resolved',prev,'An earlier determination explicitly gives nominate virginianus, which AviList lists for this eastern US region. The two forms of evidence support that population. Preserve the later wording in ORNIS.',(),False
    elif test=='willet':
        if layer!='eggs' or month not in (4,5,6):return None
        if t=='Tringa inornata':
            if state!='Utah' or county not in ('Box Elder','Weber','Salt Lake'):return None
        elif county not in ('Chatham','Aransas','Brevard','San Patricio','Nueces','Saint Johns','Northhampton'):return None
    elif test=='plover' and (state not in ('Utah','California','Oklahoma') or month not in (4,5,6)):return None
    elif test=='eastern':
        if county=='Brewster' and prev=='Vireo gilvus swainsoni' and month==5:
            return keep('The previous identification suggests the western species under AviList 2026-021. The current name follows a distribution-based determination and the May date allows migration. Check the label and measurements against both species.', 'Vireo swainsoni','Vireo gilvus')
        if prev!='Vireo gilvus gilvus' or state not in ('Pennsylvania','New York','Ohio','Minnesota','Maryland','New Jersey','Wisconsin','Illinois','Oklahoma'):return None
        if state=='Oklahoma' and month not in (5,6,7):return None
    elif test=='shear':
        if prev=='Calonectris diomedea borealis':t='Calonectris borealis'
        elif prev=='Calonectris diomedea diomedea':t='Calonectris diomedea'
        else:return keep('AviList 0892 recognizes both Cory’s and Scopoli’s shearwaters. Their nonbreeding ranges overlap. Check primary pattern and measurements before using the Atlantic collecting site to infer a species.', 'Calonectris borealis','Calonectris diomedea')
    elif test=='whimbrel' and (country!='Canada' or month not in (6,7)):return None
    elif test=='gull' and (country not in NORTH or month not in (5,6,7) or layer!='eggs'):return None
    elif test=='harrier' and country not in NORTH:return None
    elif test=='magpie':
        if (t=='Pica hudsonia' and state not in ('Utah','Montana') or
                t=='Pica serica' and state!='Fujian' or t=='Pica mauritanica' and country!='Algeria'):return None
    elif test=='hermit' and country not in ('Belize','Mexico','Costa Rica'):return None
    elif test=='morelet' and country not in ('Belize','Honduras'):return None
    elif test=='kite' and (state!='California' or layer!='eggs'):return None
    elif test=='nxen' and country not in ('Belize','Panama'):return None
    elif test=='arctic' and prev!='Phylloscopus borealis borealis':
        return keep('The Arctic, Kamchatka and Japanese leaf warblers overlap in migration or winter. The earlier name is broad or uses a different epithet. Check the skin against the diagnostic characters in Alström and colleagues.', 'Phylloscopus borealis','Phylloscopus examinandus','Phylloscopus xanthodryas')
    elif test=='house' and country not in ('Bolivia','Venezuela','Colombia','Belize','Costa Rica'):return None
    elif test=='marsh' and (layer!='eggs' or state not in ('California','Utah','Washington','Oregon') or month not in (4,5,6)):return None
    elif test=='tanager':
        if not prev.startswith('Tangara cyanoptera') or country not in {'Colombia','Venezuela'}:return None
    elif test=='parula':
        if state=='Valle del Cauca':
            return species('Setophaga pitiayumi','AviList 0527 discusses elegans under the nominate form, but southwestern Colombia also has pacifica. Check the slope and determination before assigning the subspecies.')
        if prev!='Parula pitiayumi elegans':return None
    elif test=='seed':
        if state=='Veracruz' or prev:
            return species('Sporophila morelleti','The eastern species is supported. Check the limit of sharpei in Veracruz or the earlier identification before selecting the subspecies.')
    elif test=='manacus':
        if name.endswith(' candei') and country=='Panama':
            return keep('This Bocas del Toro series requires a locality and phenotype check against the documented candei–vitellinus contact zone. The earlier determination alone cannot rule out introgression.', 'Manacus candei','Manacus vitellinus')
        if name.endswith(' vitellinus') and country=='Costa Rica':
            return keep('The Pacific Costa Rica locality conflicts with the named vitellinus population. Recheck the label against aurantiacus.', 'Manacus vitellinus','Manacus aurantiacus')
        if prev!=t:return None
    elif test=='motmot':
        if not prev.endswith(' '+t.split()[-1]):return None
    elif test=='pachy':
        if 'decurtatus' not in g['s']:return None
        if 'Subspecies designation' in remark:
            return species('Pachysylvia decurtata','The species and genus agree with AviList 0226. Parkes explicitly questioned the subspecies in the ORNIS remarks. Retain that uncertainty.')
        if state in ('Belize','Cayo'):
            return species('Pachysylvia decurtata','AviList 0226 supports Pachysylvia. The Belize locality requires a check of the boundary between phillipsi in the north and decurtata in the south.')
    elif test=='gall':
        if country not in WEST:return None
    elif test=='goshawk':
        if country not in NORTH:return None
    elif test=='owl':
        if name.endswith(' tuidara') and country in ('Suriname','French Guiana'):
            return species('Tyto furcata','The American species is clear, but AviList places the Guianas in the range of hellmayri. Check the earlier identification against tuidara.')
    elif test=='barn':
        if country not in NORTH:return None
    elif test=='duck':
        if country not in NORTH|{'Mexico'}:return None
    elif test=='xenops':
        if t.endswith('ruficaudus') and (country=='Bolivia' or 'Tapajos' in place):
            return keep('The recorded site is outside the Guianan range of ruficaudus in AviList 0721. Check the population and river bank before assigning a taxon.','Xenops genibarbis','Xenops minutus')
        if t.endswith('genibarbis genibarbis') and state=='Amazonas':
            return keep('The recorded site is west of the Madeira. The v2026 nominate range starts farther east. Verify the locality and population.','Xenops genibarbis','Xenops minutus')
    elif test=='salt':
        if name.endswith(' plumbeus') and state=='La Guajira':
            return species('Saltator olivascens','The Caribbean species is supported. La Guajira lies near the transition between plumbeus and brewsteri. Check the subspecies against the original determination.')
    elif test=='nsalt':
        if country not in {'French Guiana','Venezuela','Colombia'}:return None
    elif test=='ant':
        if 'Purus' not in place:
            return keep('The Solimões series falls outside the specified Purus and Madeira drainages. Check the antwren determination and bank before choosing a species.', 'Epinecrophylla amazonica','Epinecrophylla haematonota')
    elif test=='tunch':
        if name.endswith(' viridior') and country=='Brazil':
            return species('Tunchiornis ferrugineifrons','AviList 0228 places viridior in eastern Peru and northern Bolivia. The Brazilian Purus series fits the species but the nominate form also needs comparison.')
        if name.endswith(' rubrifrons') and place!='Benevides':
            return species('Tunchiornis rubrifrons','AviList places the Tapajós region in the range of lutescens, west of nominate rubrifrons. Verify the subspecies on the label.')
        if name.endswith(' luteifrons') and place=='Benevides':
            return keep('Benevides is south of the Amazon, outside the v2026 range of luteifrons. Compare rubrifrons and verify the original determination.', 'Tunchiornis luteifrons','Tunchiornis rubrifrons')
    elif test=='chivi':
        if (name.endswith(' vividior') and (prev or state in ('Pará','Amapá') or country=='Curaçao')
           or name.endswith(' chivi') and (state not in ('Amazonas','Beni') or 'Tapajos' in place)
           or name.endswith(' solimoensis') and state!='Amazonas'):
            return species('Vireo chivi','The named form belongs with chivi in AviList. The prior identification or locality warrants a subspecies check against seasonal movements and adjacent populations.')
    elif test=='victoriae' and 'Sierra de la Laguna' not in place:
        return species('Vireo swainsoni','AviList 2026-021 supports the western species. The site is outside the listed southern Baja mountain range of victoriae. Check the historical use of that subspecies name.')
    elif test=='tolmo' and 'Purus' in place:
        return species('Tolmomyias viridiceps','AviList 0446 recognizes viridiceps. The Purus records need a check against the southwestern population subsimilis before assigning the nominate form.')
    elif test=='storm' and (state!='Baja California' or month!=7):
        return keep('The offshore April record does not distinguish summer from winter breeders. Check collection notes and measurements against Ainley’s study.', 'Hydrobates socorroensis','Hydrobates cheimomnestes','Hydrobates leucorhous')
    elif test=='rail' and state!='Virginia':
        return keep('The inland Pennsylvania record needs a provenance check before accepting the named Atlantic saltmarsh population.', 'Rallus crepitans')
    elif test=='east' and state not in {'Virginia','North Carolina','South Carolina','Georgia','Florida','New Jersey','San Salvador','Delaware'}:return None
    elif test=='myio' and country not in {'Belize','Honduras','Mexico'}:return None
    elif test=='yellow':
        if country not in NORTH or month not in (5,6,7) or state in {'Florida','Texas','Arizona','California','New Mexico','Louisiana','Hawaii'}:return None
    elif test=='jay':
        if county not in ('San Luis Obispo','San Diego','Santa Clara','Sonoma','San Mateo','Ventura','Napa','Santa Barbara') and not any(x in place for x in ('Red Bluff','Grants Pass','Gridley','Medford','Chico','Sacramento','Corvallis','Eugene','Portland')):return None
    elif test=='snipe':
        if state not in {'Pennsylvania','New York','Manitoba','Québec','Ohio','Michigan','Ontario','West Virginia','Newfoundland and Labrador'}:return None
    elif test=='corm' and country not in NORTH|{'Mexico','Honduras'}:
        return species('Nannopterum brasilianum','The species and gender change are supported. The locality falls outside the stated mainland range of mexicanum or near the Costa Rica transition. Check the subspecies.')
    elif test=='lorikeet' and prev!=t:return None
    elif test=='munia' and country!='Philippines':return None
    elif test=='rosy' and state!='Colorado':return None
    elif test=='prionops' and country!='Cameroon':return None
    elif test=='intermedia' and state not in {'Trujillo','Carabobo','Mérida','Miranda','Magdalena','La Guajira','Distrito Capital'}:return None
    elif test=='trogon' and state!='Guanacaste':return None
    elif test=='tinamou' and 'Market' in place:return None
    elif test=='guiana' and country!='French Guiana':return None
    elif test=='island' and country!='Puerto Rico':
        return keep('AviList restricts Chlorophonia musica to Hispaniola. These mainland sites contradict that candidate. Check cyanocephala and the original broad use of musica.', 'Chlorophonia cyanocephala')
    elif test=='vanikoro' and place!='Vanikoro':
        return keep('AviList restricts vanikorensis to Vanikoro. Check the Utupua series separately before assigning a species.')
    elif test=='treron' and state!='Oriental Mindoro':return None
    elif test=='niger' and state!='Palawan':
        return keep('The earlier name Copsychus niger suggests the Palawan shama, but the locality is Cebu. Verify the label and origin. The African chat suggested by the original comparison is unrelated.', 'Copsychus niger','Copsychus cebuensis')
    elif test=='yellowthroat' and country=='Argentina':
        if state=='Tucumán' and place=='Tafí Viejo':
            note='Capllonch and Ortiz (2007, locality 85) document velata at Tafí Viejo in January. Check the July date because of seasonal movements. Compare with the southern species of AviList 0529 and leave the unnamed form open.'
        elif state=='Santiago del Estero' and place=='Corral':
            note='Capllonch and Ortiz (2007, localities 96 and 125) document velata in the same province. These are regional records, not this specimen. Compare with the southern species in AviList 0529. No published subspecies name is supplied.'
        else:return None
    elif test=='parrot':
        assert r['catalogNumber']=='P39977' and ' '.join(g['s'])==t
    if name=='Buteo rufinus bannermani':additional=('Buteo buteo rothschildi','Buteo buteo bannermani')
    if name=='Vireo huttoni huttoni':additional=('Vireo huttoni huttoni','Vireo huttoni obscurus')
    if name=='Vireo olivaceus':additional=('Vireo olivaceus','Vireo chivi')
    if name.endswith(' multostriatus'):additional=('Campylorhamphus multostriatus','Campylorhamphus probatus probatus','Campylorhamphus probatus cardosoi')
    return scope,t,note,additional,False

# Only these independently checked comparisons also apply outside the skins.
MORE = {'pewee','foliage','grouse','dovebz','bzrail','pacrail','blackcowl','andros',
        'mesosalt','mexjay','inlandjay','whitespot','nsalt','willet','plover','eastern','shear','whimbrel','gull','harrier','magpie','hermit',
        'morelet','kite','nxen','house','marsh','lory','arctic','pampusana'}
SHARED = MORE | {'gall','goshawk','barn','yellow','snipe','east','jay','duck','myio','motmot',
          'manacus','bermuda'}
COMMON = {'Icterus bullockii','Pica nutalli','Acanthis hornemanni exilipes',
          'Acanthis hornemanni hornemanni','Melanitta fusca deglandi','Bubulcus ibis ibis'}
BOOK = MORE | {'gall','goshawk','yellow','snipe','east','jay','barn'}
def safe(v):
    s=str(v)
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s

class Research:
    def __init__(self,ck,ev):
        self.ck,self.ev = ck,ev
        self.rows=[]
        self.before=Counter()
        self.keys=set()
        self.follow=Subspecies(ck,ev)
        self.skins=SkinReview(ck,ev)
        self.largest=Largest(ck,ev)
        self.priority=Priority(ck,ev)
        self.followup=Priority(ck,ev,FOLLOWUP)
        self.queue=Priority(ck,ev,QUEUE)
        self.ranked481=Priority(ck,ev,RANKED481)
        self.named481=Priority(ck,ev,NAMED481)
        with RULES.open(encoding='utf-8-sig',newline='') as f:
            self.rules={}
            for rule in csv.DictReader(f,delimiter='\t'):
                k=(rule['name'],rule['prior'],rule['mode'])
                assert rule['scope'] in {'Resolved','Species only','Hold'},k
                assert k not in self.rules,k
                assert not rule['target'] or rule['target'] in ck.av,k
                assert all(q in ev.refs for q in rule['extra'].split()),k
                self.rules[k]=rule

    def review(self,g,r,layer,counts,label):
        if g['status'] not in ('Review','Unresolved'):return
        n,old,mode=g['n'],g['t'],g['mode']
        original=g['status']
        self.before[original]+=1
        key=(n,old,'Type conflict' if 'Type conflict' in g['flags'] else mode)
        rule=self.rules.get(key)
        if rule:self.keys.add(key)
        if mode=='Workbook' and not rule:
            rule=self.rules.get((n,old,'Species limits'))
            if rule and rule['guard'] not in BOOK:rule=None
        cat=r['catalogNumber']
        if rule and layer!='skins' and rule['guard'] not in SHARED and n not in COMMON:rule=None
        if g['legacy'] and (g['legacy'][0]=='Types' or not rule or rule['guard'] not in BOOK):rule=None
        typecase=rule and rule['guard']=='typecase' and 'Type conflict' in g['flags']
        if 'Type citation' in g['flags'] or ('Type conflict' in g['flags'] and not typecase):rule=None
        if 'Source disagreement' in g['flags']:
            # A newer combination was already used by the egg worksheet.
            # Keep both readings visible. Only consider well-localized nests.
            if not (rule and layer=='eggs' and g['legacy'][0]=='Eggs' and (
                    n=='Aphelocoma coerulescens' and old==g['legacy'][1] and old in ('Aphelocoma californica','Aphelocoma woodhouseii') or
                    n=='Aphelocoma ultramarina' and old==g['legacy'][1]=='Aphelocoma wollweberi' or
                    n=='Accipiter gentilis' and g['legacy'][1]=='Accipiter atricapillus')):rule=None
        if r['typeStatus'] and n!='Puffinus parvus' and not typecase and not (
                n=='Trogon aurantiiventris underwoodi' and r['typeStatus'].startswith('Topotype of Trogon underwoodi,')
                or n=='Manacus manacus candei' and r['typeStatus'].startswith('Topotype of Pipra candei,')):rule=None
        if rule and layer!='skins' and 'Structured fields' in g['flags']:rule=None
        result=assess(rule,g,r,layer) if rule else None
        scope='Pending'
        if result:
            scope,t,note,alts,hybrid=result
            assert scope in {'Resolved','Species only','Hold'}
            assert all(x in self.ck.av for x in alts),(cat,alts)
            assert not t or t in self.ck.av,(cat,t)
            assert scope!='Species only' or self.ck.av[t][1]=='species'
            assert scope!='Resolved' or t
            if MIXED in g['flags'] or hybrid:assert scope=='Hold' and not t
            g['research']=[scope,original,old,mode]
            g['status']='Update' if scope=='Resolved' else 'Review' if t else original
            if 'Source disagreement' in g['flags']:
                note+=' The egg sheet already uses the revised species concept. Preserve the different ORNIS reading and check the slip before editing.'
            g['why']=note
            g['mode']='Research'
            g['t']=t
            flags=[v for v in g['flags'] if v not in {'Name','Genus','Rank','Family','Order'}]
            if typecase and scope=='Resolved':
                assert self.ck.av[t][25]==clean(r['typeStatus']).split(' of ',1)[1].split(',',1)[0],(cat,t)
                flags.remove('Type conflict')
                flags.append('Type series reviewed')
            if hybrid:flags.append(MIXED)
            if t:
                ar=self.ck.av[t]
                if t!=n:flags.append('Name')
                if short(t)!=short(n):flags.append('Genus')
                if len(t.split())!=len(n.split()):flags.append('Rank')
                if g['f']!=ar[3]:flags.append('Family')
                if g['o']!=ar[2]:flags.append('Order')
            if scope=='Species only':flags.append('Subspecies open')
            g['flags']=flags
            g['also']=tuple(dict.fromkeys(x for x in (*alts,*g['also']) if x!=t))
            if scope=='Hold' and n=='Dinemellia dinemelli dinemelli':
                g['also']=(n,)
            g['dec'],g['refs']=self.ev.links(n,g['f'],g['o'],t,g['also'],(),tuple(rule['extra'].split()))
            if scope=='Resolved':
                if t==n and flags==['Species limits'] and ' '.join(filter(None,g['s']))==t:
                    g['flags']=[]
                    g['status']='Match'
                assert (g['flags'] or g['status']=='Match') and MIXED not in flags,(cat,g)
                evidence='AviList decision' if g['dec'] else 'Study and checklist' if g['refs'] else 'Checklist entry'
                counts['researchBasis'][evidence]+=1
        scope=self.follow.apply(g,r,layer,scope,counts)
        scope=self.skins.apply(g,r,layer,scope,counts)
        scope=self.largest.apply(g,r,scope,counts)
        scope=self.priority.apply(g,r,scope,counts)
        scope=self.followup.apply(g,r,scope,counts)
        scope=self.queue.apply(g,r,scope,counts)
        scope=self.ranked481.apply(g,r,scope,counts)
        scope=self.named481.apply(g,r,scope,counts)
        if scope=='Pending' and g['status']=='Review' and MIXED not in g['flags']:
            counts['pendingReview'][label]+=1
        counts['secondPass'][scope]+=1
        counts['researchByPreparation'][label+' · '+scope]+=1
        counts['transitions'][original+' → '+g['status']]+=1
        self.rows.append((cat,label,original,old,scope,g,clean(r['typeStatus']),clean(r['country']),clean(r['stateProvince']),
                          clean(r['locality']),' '.join(filter(None,map(clean,[r['day'],r['MonthCollected'] or r['month'],r['year']]))),
                          clean(r['previousIdentifications'])))

    def write(self,desc):
        assert self.before=={'Review':7676,'Unresolved':561},self.before
        assert len({x[0] for x in self.rows})==8237
        assert self.keys==self.rules.keys(),self.rules.keys()-self.keys
        RESEARCH.mkdir(exist_ok=True)
        with (RESEARCH/'records.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(['Catalog number','Preparation','Country','State or province','ORNIS name','First outcome','First candidate',
                'Research result','Current outcome','AviList comparison','AviList v2026 row','Taxon ID','Reason','Other comparisons','Decisions','Study links',
                'AviList original name link','Type entry','Type publication','ORNIS','Previous research result','Previous comparison','Previous reasoning',
                'Subspecies evidence','Locality','Collected','Previous identifications','AviList range','Alternative description links',
                'Initial hold reason','Recheck basis','Associated catalogue number',
                'Recheck continent','Recheck accession','Recheck other numbers',
                'Recheck hold reason','Latest basis','Evidence needed','Verbatim elevation','Catalogue field notes','Age comments','Reproductive condition','Disposition','T number','Catalogue remarks','79 basis','79 hold reason','79 evidence needed','61 basis','Georeference remarks','61 hold reason','61 evidence needed','49 basis','49 hold reason','49 evidence needed','39 basis','39 hold reason','39 evidence needed','35 basis','35 hold reason','35 evidence needed','29 basis','29 hold reason','29 evidence needed','27 basis','Earlier Lake County proposal','Earlier Lake County reasoning','Proposed change levels'])
            for cat,label,before,old,scope,g,typ,country,state,place,date,prior_id in sorted(self.rows,key=lambda x:(x[1]!='Skins',x[1],x[5]['n'],x[0])):
                t=g['t']
                decisions=[self.ev.proposals[i] for i,_ in g['dec']]
                refs=set(g['refs']).union(*(v['cited'] for v in decisions))
                links=' | '.join(dict.fromkeys(link for v in decisions for _,link in v['codes']+v['related']))
                studies=' | '.join(dict.fromkeys(self.ev.refs[q][2] or self.ev.refs[q][0] for q in sorted(refs)))
                alt_links=' | '.join(n+' '+u for n in g['also'] if (u:=url(self.ck.av[n][24])))
                writer.writerow(map(safe,[cat,label,country,state,g['n'],before,old,scope,g['status'],t,self.ev.rows.get(t,''),
                    self.ck.av[t][19] if t else '',g['why'],' | '.join(g['also']),links,studies,url(self.ck.av[t][24]) if t else '',
                    typ,desc[cat][1] if cat in desc else '','https://cmbirds.org/ornis/?'+cat,
                    *g.get('refinement',['Pending',old,g['skinPass'],''] if 'skinPass' in g else [scope,t,g['why'],'']),place,date,prior_id,self.ck.av[t][13] if t else '',alt_links,
                    g.get('initialHold',''),g.get('skinBasis',''),self.ev.notes.get(cat,[''])[0],*g.get('skinSource',['']*3),
                    g.get('deepHold',''),g.get('round27Basis') or g.get('round29Basis',g.get('round35Basis',g.get('round39Basis',g.get('round49Basis',g.get('round61Basis',g.get('deepBasis','')))))),g.get('need',''),*g.get('deepSource',['']*7),
                    g.get('deepBasis',''),g.get('round61Hold',''),g.get('priorNeed',''),g.get('round61Basis',''),g.get('locationNote',''),g.get('round49Hold',''),g.get('need61',''),g.get('round49Basis',''),g.get('round39Hold',''),g.get('need49',''),g.get('round39Basis',''),g.get('round35Hold',''),g.get('need39',''),g.get('round35Basis',''),g.get('round29Hold',''),g.get('need35',''),g.get('round29Basis',''),g.get('round27Hold',''),g.get('need29',''),g.get('round27Basis',''),*g.get('lakePrior',['','']),' | '.join(proposed_levels(g,self.ck.av))]))
        self.follow.write(RESEARCH/'records.csv')
        self.skins.write(RESEARCH/'records.csv')
        self.largest.write(RESEARCH/'records.csv')
        self.priority.write(RESEARCH/'records.csv',safe)
        self.followup.write(RESEARCH/'records.csv',safe)
        self.queue.write(RESEARCH/'records.csv',safe)
        self.ranked481.write(RESEARCH/'records.csv',safe)
        self.named481.write(RESEARCH/'records.csv',safe)
