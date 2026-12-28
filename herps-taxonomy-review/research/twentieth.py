"""H020. North American names, restricted comparisons and evidence exceptions.

A specimen with a different later determination never inherits an unrelated
name change. Regional limits only withhold decisions. No range-based
redeterminations or additions of infraspecific names.
"""
from pathlib import Path
import re

BASE=Path(__file__).resolve().parents[1]/'private'
REP="""Aspidoscelis marmoratus
Aspidoscelis uniparens
Plestiodon fasciatus
Thamnophis sirtalis
Storeria occipitomaculata
Thamnophis brachystoma
Diadophis punctatus
Nerodia sipedon
Regina septemvittata
Crotalus horridus
Cophosaurus texanus
Scincella lateralis
Coluber constrictor
Tantilla gracilis
Urosaurus ornatus
Carphophis amoenus""".splitlines()
AMP="""Anura/Ranidae/Lithobates/Lithobates-sphenocephalus
Anura/Ranidae/Lithobates/Lithobates-sylvaticus
Anura/Ranidae/Lithobates/Lithobates-kauffeldi
Anura/Bufonidae/Anaxyrus/Anaxyrus-terrestris
Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-ochrophaeus
Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-monticola
Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-fuscus
Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-cinereus
Caudata/Ambystomatidae/Ambystoma/Ambystoma-maculatum
Caudata/Ambystomatidae/Ambystoma/Ambystoma-opacum
Anura/Hylidae/Dryophytes/Dryophytes-cinereus
Anura/Microhylidae/Gastrophryninae/Gastrophryne/Gastrophryne-carolinensis
Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-cheaha
Anura/Ranidae/Lithobates/Lithobates-pipiens
Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-conanti""".splitlines()


def sources(cite):
    for name in REP:
        key='rd20'+name.replace(' ','')
        assert (BASE/(key+'.txt')).read_text(encoding='utf8').startswith(name+' |')
        cite(key,'Uetz, P. et al., eds. The Reptile Database. '+name+'.',
             'https://reptile-database.reptarium.cz/'+name.replace(' ','/'),name+', classification, synonymy and subspecies')
    for path in AMP:
        name=path.split('/')[-1].replace('-',' ')
        key='as20'+name.replace(' ','')
        assert (BASE/(key+'.txt')).read_text(encoding='utf8').startswith(name+' ')
        cite(key,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',
             'https://amphibiansoftheworld.amnh.org/Amphibia/'+path,name+', name history and distribution')
    cite('fein20','Feinberg, J. A. et al. (2014). Cryptic diversity in metropolis. Confirmation of a new leopard frog species from New York City and surrounding Atlantic Coast regions. PLOS ONE 9, e108213.',
         'https://doi.org/10.1371/journal.pone.0108213','Diagnosis and morphometric comparisons')
    for key,number,table in [('fein20list','005','S1, specimens examined'),('fein20data','011','S7, morphometric data')]:
        cite(key,'Feinberg et al. (2014). Table '+table+'. PLOS ONE 9, e108213.',
             'https://doi.org/10.1371/journal.pone.0108213.s'+number,'CM entries')


# Each row gives the precise concept, size, printed pages, authority, earlier
# usage, decision and evidentiary limit. Changes are explicit, never inferred
# from capitalization or from a later museum string.
TURTLES=[
('Lepidochelys olivacea',829,'115–116','(Eschscholtz, 1829)','Chelonia olivacea',
 'The olive ridley retains olivacea in Lepidochelys. The checklist separates the Kemp’s ridley, L. kempii.',
 'Use the species name only. Verify scute counts, developmental stage and any separate shell or egg association.'),
('Chelonia mydas',514,'117–119','(Linnaeus, 1758)','Testudo mydas',
 'TTWG includes the eastern Pacific names agassizii and carrinegra in the account for the green turtle.',
 'Keep species rank. Shell colour alone cannot select a regional taxon.'),
('Trachemys scripta',1053,'192–195','(Thunberg in Schoepff, 1792)','Testudo scripta',
 'The slider account distinguishes scripta, elegans and troostii within the species. The binomial fits this broader determination.',
 'Do not infer a subspecies from the collection site. Introductions and captive origin complicate population assignments.'),
('Trachemys scripta scripta',136,'192–194','(Thunberg in Schoepff, 1792)','Testudo scripta',
 'The yellow-bellied slider retains the nominate trinomial. TTWG treats the red-eared and Cumberland forms separately.',
 'Check head stripes and plastral markings for intergrades.'),
('Trachemys scripta elegans',793,'194–195','(Wied-Neuwied, 1839)','Emys elegans',
 'TTWG recognizes the red-eared subspecies and dates the original description to 1839. SSAR p. 63 uses 1838. The difference concerns attribution only.',
 'Check head and shell markings on possible crosses and released animals. The year here follows the specialist checklist.'),
('Terrapene carolina',229,'213–217','(Linnaeus, 1758)','Testudo carolina',
 'The eastern box turtle remains a species with several recognized geographic forms. TTWG treats triunguis separately.',
 'Keep the original species-level scope. Check historical western material and intergrades independently.'),
('Terrapene carolina carolina',1030,'213–216','(Linnaeus, 1758)','Testudo carolina',
 'TTWG retains the nominate woodland form within carolina and distinguishes baurii and major.',
 'Preserve the population label pending specific evidence of admixture. Check adult shell and limb characters together.'),
('Chrysemys picta',710,'157–160','(Schneider, 1783)','Testudo picta',
 'The binomial still covers picta, marginata and bellii. The later release includes more precise determinations and several intergrade labels. None is a reason to assign one subspecies across the series.',
 'Keep the species-level determination. Evaluate crosses involving the southern species separately.'),
('Chrysemys picta picta',319,'158–160','(Schneider, 1783)','Testudo picta',
 'The eastern painted turtle is the nominate form of picta. Both the specialist list and the later CM series retain this combination.',
 'Inspect shell seams and plastral pattern in contact areas with marginata.'),
('Chrysemys picta bellii',751,'158–160','(Gray, 1830)','Emys bellii',
 'The western painted turtle remains a subspecies of picta. Gray’s double i is retained.',
 'Check plastral pattern and intergradation before inferring a pure population.'),
('Chrysemys picta marginata',450,'158–160','Agassiz, 1857','Chrysemys marginata',
 'Agassiz described marginata in Chrysemys. TTWG retains the midland form at subspecies rank within picta.',
 'Compare shell pattern and seam alignment where ranges meet.'),
('Clemmys guttata',195,'203–204','(Schneider, 1792)','Testudo guttata',
 'The spotted turtle remains in Clemmys. The reassignment of wood and bog turtles leaves this name intact.',
 'Check worn or immature shells separately where spotting is reduced.'),
('Pseudemys concinna',249,'176–178','(Le Conte, 1830)','Testudo concinna',
 'TTWG retains concinna as a species encompassing the nominate and Suwannee forms.',
 'Keep to species rank. Check marginal markings and head stripes where related cooters overlap.'),
('Pseudemys concinna concinna',167,'176–178','(Le Conte, 1830)','Testudo concinna',
 'TTWG enumerates the nominate form separately from suwanniensis. The repeated epithet remains meaningful.',
 'Compare individual shell and head markings for possible intergrades.'),
('Apalone spinifera',629,'385–389','(LeSueur, 1827)','Trionyx spiniferus',
 'The specialist list retains six subspecies under spinifera. The binomial preserves the original level of resolution.',
 'Avoid extrapolating subspecies from drainage. Compare the leading carapace edge and nasal structures.'),
('Apalone spinifera spinifera',366,'385–386','(LeSueur, 1827)','Trionyx spiniferus',
 'TTWG retains the nominate spiny softshell and includes the older usage hartwegi in its account.',
 'Use the filed trinomial provisionally where populations intergrade.'),
('Apalone spinifera aspera',93,'386–387','(Agassiz, 1857)','Aspidonectes asper',
 'The Gulf Coast form aspera remains a subspecies of spinifera, with the ending agreeing with Apalone.',
 'Verify tuberculation and pattern on original material before revising contact-zone assignments.'),
('Apalone mutica',123,'383–385','(LeSueur, 1827)','Trionyx muticus',
 'The smooth softshell remains distinct from spinifera. The species concept includes mutica and calvata.',
 'Stay at species rank where head markings and original drainage evidence are incomplete.'),
('Apalone mutica mutica',194,'383–385','(LeSueur, 1827)','Trionyx muticus',
 'The nominate smooth softshell is retained separately from calvata.',
 'Verify pattern and original drainage before assigning intergrades.'),
('Kinosternon baurii',191,'146–147','(Garman, 1891)','Cinosternum baurii',
 'The striped mud turtle remains a species of Kinosternon. Thyrosternum is used as a subgenus.',
 'Check shell and head markings where the species overlaps subrubrum.'),
('Kinosternon leucostomum',172,'144–145','(Duméril & Bibron in Duméril & Duméril, 1851)','Cinosternon leucostomum',
 'The white-lipped mud turtle retains its combination. TTWG includes two subspecies in the subgenus Cryptochelys.',
 'Keep species rank without adding a geographic form.'),
('Kinosternon subrubrum',117,'148–151','(Bonnaterre, 1789)','Testudo subrubra',
 'TTWG treats subrubrum and hippocrepis under one species and separates steindachneri. The binomial can stand where the evidence supports only the parent species.',
 'Recheck Florida material for evidence of the separately recognized species.'),
('Kinosternon subrubrum subrubrum',251,'149–150','(Bonnaterre, 1789)','Testudo subrubra',
 'The eastern mud turtle retains the nominate subspecies in the restricted treatment of subrubrum.',
 'Check original identifications where older series might contain steindachneri.'),
('Kinosternon subrubrum hippocrepis',93,'149–151','Gray, 1856','Kinosternon hippocrepis',
 'TTWG keeps the Mississippi form in the same genus at subspecies rank. The epithet hippocrepis is unchanged.',
 'Verify isolated shell material against the nominate form.'),
('Claudius angustatus',131,'155–156','Cope, 1865','Claudius angustatus',
 'The narrow-bridged musk turtle remains in the genus in which Cope described it. TTWG places the name megalocephalus in the same account.',
 'Keep the original species rank. Check the shell bridge on disassociated material.'),
('Staurotypus triporcatus',99,'156–157','(Wiegmann, 1828)','Terrapene triporcata',
 'TTWG distinguishes the Mexican giant musk turtle from S. salvinii and retains the masculine ending triporcatus.',
 'Use adult head and shell characters before reconsidering any individual assignment.')]

SQUAMATES=[
('Diadophis punctatus edwardsii',1179,'41','(Merrem, 1820)','Coluber (Natrix) edwardsii',
 'Both lists retain the northern ring-necked snake under punctatus with the ending edwardsii.',
 'Check the neck ring, ventral pattern and provenance of possible intergrades.'),
('Nerodia sipedon sipedon',892,'48','(Linnaeus, 1758)','Coluber sipedon',
 'Both accounts distinguish the nominate northern watersnake from the other forms of sipedon.',
 'Retain the existing subspecies. Check banding and scalation where populations intergrade.'),
('Thamnophis sirtalis sirtalis',1440,'53–54','(Linnaeus, 1758)','Coluber sirtalis',
 'SSAR retains the eastern trinomial despite genomic lineages crossing traditional subspecies boundaries. The Reptile Database also lists it.',
 'Keep the filed name as a conventional subspecies label. It does not demonstrate ancestry. Check short-headed animals separately.'),
('Storeria occipitomaculata occipitomaculata',525,'52','(Storer, 1839)','Coluber occipito-maculata',
 'The Reptile Database retains the nominate form. SSAR lists the species and notes four genetic lineages with incomplete correspondence to the traditional subspecies.',
 'Keep the historical subspecies under the database treatment without assigning a genetic lineage. Compare neck pattern and scalation on contested specimens.'),
('Thamnophis brachystoma',440,'52','(Cope, 1892)','Eutaenia brachystoma',
 'Both lists recognize the short-headed gartersnake separately from sirtalis. The specialist account cautions that scale counts overlap.',
 'Use head proportions, colour pattern and voucher history together.'),
('Regina septemvittata',679,'50','(Say, 1825)','Coluber septemvittatus',
 'SSAR and the specialist account retain the queensnake in Regina. The feminine ending follows the genus.',
 'Check the head scales and ventral stripes on doubtful material.'),
('Crotalus horridus',589,'40','Linnaeus, 1758','Crotalus horridus',
 'The timber rattlesnake remains in the original genus. Neither account requires a subspecies for this determination.',
 'Do not promote colour forms or the former canebrake designation from locality alone.'),
('Coluber constrictor constrictor',436,'39','Linnaeus, 1758','Coluber constrictor',
 'Both treatments retain the northern black racer. CM later used the species alone for 99 entries. That lower precision provides no competing subspecies.',
 'Use the historical trinomial for comparison. Check chin and labial colour on animals with uncertain population assignments.'),
('Cophosaurus texanus scitulus',482,'27','(Peters, 1951)','Holbrookia texana scitula',
 'Both treatments retain scitulus under texanus in Cophosaurus. Peters used the feminine form under Holbrookia.',
 'Check the ear opening, abdominal bars and original jar assignments before using the subspecies in geographic analysis.'),
('Tantilla gracilis',420,'52','Baird & Girard, 1853','Tantilla gracilis',
 'The flat-headed snake retains its original binomial. No additional subspecies is required.',
 'Compare head pattern and scale contacts where other Tantilla occur.'),
('Scincella lateralis',482,'36','(Say in James, 1822)','Scincus lateralis',
 'The ground skink remains in Scincella. SSAR cites the publication as 1822 with 1823 on the work. The database also uses 1822.',
 'Keep species rank without inferring a regional lineage.'),
('Urosaurus ornatus',357,'37','(Baird & Girard, 1852)','Uta ornata',
 'The accepted tree lizard species encompasses several named forms. The combination in Urosaurus retains the masculine ending.',
 'Do not add a geographic form to material from uncertain or mixed jars.'),
('Carphophis amoenus amoenus',343,'38','(Say, 1825)','Coluber amoenus',
 'The nominate eastern wormsnake remains a recognized form of amoenus in both accounts.',
 'Retain the filed trinomial. Check the head shields in possible contact with helenae.')]


def names(add,refs,NO,PRO,HOLD):
    for name,n,pp,author,history,why,limit in TURTLES:
        extra={'Trachemys scripta elegans':['ss p. 63, elegans'], 'Chrysemys picta':['ss p. 56, painted turtles']}.get(name,[])
        add(name.upper(),n,NO,why,limit,refs('tt pp. '+pp+', '+name,'ipt',*extra),author,history=history if history!=name else '')
    for name,n,pp,author,history,why,limit in SQUAMATES:
        src='rd20'+''.join(name.split()[:2])
        add(name.upper(),n,NO,why,limit,refs(src,'ss p. '+pp+', '+name,'ipt'),author,history=history if history!=name else '')
    for name,n,pp,author,history,why,limit in [
        ('Ambystoma maculatum',745,'10','(Shaw, 1802)','Lacerta maculata',
         'Frost traces the older punctata usages and retains Shaw’s maculatum. SSAR lists the spotted salamander in the same genus.',
         'Check life stage and larval evidence independently where the adult spot pattern is unavailable.'),
        ('Ambystoma opacum',503,'11','(Gravenhorst, 1807)','Salamandra opaca',
         'Both sources retain the marbled salamander as opacum, with the ending adjusted from the original opaca.',
         'Check banding, stage and original lot association for uncertain juveniles.'),
        ('Gastrophryne carolinensis',449,'4–5','(Holbrook, 1835)','Engystoma carolinense',
         'Both sources retain the eastern narrow-mouthed toad. Frost cites the 1835 illustrated notice before the 1836 volume used for the date by SSAR.',
         'Use the earlier date as indexed by Frost. Compare calls or voucher-linked characters in areas of contact with olivacea.')]:
        add(name.upper(),n,NO,why,limit,refs('as20'+name.replace(' ',''),'ss p. '+pp+', '+name,'ipt'),author,history=history)
    for old,n,new,author,origin,why,limit,sources in [
        ('Cnemidophorus marmoratus',869,'Aspidoscelis marmoratus','(Baird & Girard, 1852)','Cnemidophorus marmoratus',
         'Both accounts recognize the marbled whiptail as a species in Aspidoscelis. The older subspecies combination under tigris is in the synonymy.',
         'Transfer the genus only. Document hybridization with tigris separately from the name mapping.',['rd20Aspidoscelismarmoratus','ss p. 25']),
        ('Cnemidophorus uniparens',405,'Aspidoscelis uniparens','(Wright & Lowe, 1965)','Cnemidophorus uniparens',
         'The desert grassland whiptail retains uniparens in Aspidoscelis. Both lists and the later museum treatment agree.',
         'This does not establish clonal identity. Check uncertain jars against field tags and voucher-linked genetic data.',['rd20Aspidoscelisuniparens','ss p. 26']),
        ('Eumeces fasciatus',554,'Plestiodon fasciatus','(Linnaeus, 1758)','Lacerta fasciata → Eumeces fasciatus',
         'The synonymy connects the older Eumeces usage to the common five-lined skink in Plestiodon. The species epithet is unchanged.',
         'Compare labial and postlabial scales with P. laticeps and P. inexpectatus for doubtful individuals.',['rd20Plestiodonfasciatus','ss p. 32']),
        ('Clemmys insculpta',256,'Glyptemys insculpta','(Le Conte, 1830)','Testudo insculpta → Clemmys insculpta',
         'TTWG places the wood turtle with the bog turtle in Glyptemys and retains guttata in Clemmys.',
         'The change concerns genus only. Check ambiguous isolated shell elements independently.',['tt pp. 203 and 211–212, Clemmys and Glyptemys']),
        ('Rana sylvatica',1086,'Lithobates sylvaticus','(LeConte, 1825)','Rana sylvatica',
         'Frost and SSAR use Lithobates for the wood frog. The adjectival ending becomes masculine. CM retains Rana, a broader generic treatment.',
         'This maps the same species under the working classification. It implies no new population assignment.',['ss pp. 5–9, ranid genera and wood frog','as20Lithobatessylvaticus']),
        ('Hyla cinerea',685,'Dryophytes cinereus','(Schneider, 1799)','Calamita cinereus → Hyla cinerea',
         'Frost and SSAR place the green treefrog in Dryophytes. The masculine form cinereus restores the original ending. CM retains the broader Hyla.',
         'Keep this as a recombination. Check calls and diagnostic characters independently for possible hybrids.',['ss p. 4, Dryophytes','as20Dryophytescinereus']),
        ('Rana sphenocephala',2165,'Lithobates sphenocephalus','(Cope, 1886)','Rana halecina sphenocephala → Rana sphenocephala',
         'Frost cites Opinion 1685 for precedence when the older name utricularius competes. SSAR and Frost agree on Lithobates sphenocephalus. The later CM combination retains a feminine ending.',
         'Change the combination and agreement only. Distinguish the Atlantic Coast species by diagnostic evidence. The two later kauffeldi determinations are excluded.',['as20Lithobatessphenocephalus','ss p. 7, southern and Atlantic Coast leopard frogs','fein20'])]:
        change={'Genus':new.split()[0]}
        if new.split()[1]!=old.split()[1]:change['Species']=new.split()[1]
        add(old.upper(),n,PRO,why,limit,refs('ipt',*sources),author,new,change,history=origin if origin!=old else '')
    for old,n,new,author,origin,why,limit,sources in [
        ('Chrysemys picta dorsalis',365,'Chrysemys dorsalis','Agassiz, 1857','Chrysemys dorsalis',
         'SSAR and the main TTWG account recognize the southern painted turtle as a species. TTWG also records the subspecies alternative. All 365 later museum names use species rank.',
         'This restores the original rank. Check shell pattern and evidence of intergradation individually.',['tt pp. 157–158, southern painted turtle','ss p. 56']),
        ('Terrapene carolina triunguis',98,'Terrapene triunguis','(Agassiz, 1857)','Cistudo triunguis',
         'SSAR recognizes the three-toed box turtle at species rank after reviewing admixture and competing treatments. TTWG leads with that species and also records the trinomial retained by CM.',
         'Apply the rank change to the name. An individual’s toe count alone cannot rule out admixture.',['tt p. 220, three-toed box turtle','ss pp. 62–63']),
        ('Trachemys scripta venusta',112,'Trachemys venusta','(Gray, 1856)','Emys venusta',
         'TTWG recognizes venusta as a species of Central American slider with four subspecies. The later publisher also separates it from scripta.',
         'Propose species rank without adding a subspecies. Check historical geographic limits against related sliders.',['tt pp. 198–201, Trachemys venusta'])]:
        add(old.upper(),n,PRO,why,limit,refs('ipt',*sources),author,new,{'Species':new.split()[1],'Subspecies':'Raised to species'},history=origin+' → '+old)


def reassess(groups,opinions,refs,opinion,NO,PRO):
    def replace(label,n,*args,**kwargs):
        gid,=[k for k,x in groups.items() if x['name']==label and x['n']==n]
        assert opinions[gid]['status']=='Needs review'
        opinions[gid]=opinion(*args,**kwargs)
    replace('PLETHODON CINEREUS',5499,NO,
        'The eastern red-backed salamander retains the combination cinereus in Plethodon. The two later incompatible determinations are handled individually.',
        'Review atypical animals against related species. Colour morph alone does not assign a new species.',
        refs('ss pp. 18–19, Plethodon','as20Plethodoncinereus','ipt'),'(Green, 1818)',history='Salamandra cinerea Green, 1818')
    replace('BUFO TERRESTRIS',711,PRO,
        'SSAR and Frost recognize the southern toad as Anaxyrus terrestris. The remaining 710 determinations in the later release agree on that combination.',
        'Transfer only the genus. An old americanus determination at CM 26330 requires a separate comparison.',
        refs('ss p. 3','as20Anaxyrusterrestris','ipt'),'(Bonnaterre, 1789)','Anaxyrus terrestris',{'Genus':'Anaxyrus'},history='Rana terrestris → Bufo terrestris')
    replace('NOTOPHTHALMUS VIRIDESCENS VIRIDESCENS',3497,NO,
        'SSAR lists the red-spotted form at subspecies rank. Keep this conventional name where recorded consistently. Gabor and Nice found that genetic structure did not follow the four morphological subspecies.',
        'Use the trinomial as a morphological label. Compare dorsal pattern and stage before changing population assignments.',
        refs('ss p. 18, Notophthalmus','vir','gn','ipt'),'(Rafinesque, 1820)')
    replace('EURYCEA CIRRIGERA',472,NO,
        'Frost and SSAR retain the southern two-lined salamander. The later release retains all 472 under cirrigera. Reported genetic structure does not supply a replacement name for these records.',
        'Keep the recognized species pending voucher-based evidence. Check contact with wilderae and any voucher-linked lineages separately.',
        refs('ss p. 15','cir','ipt'),'(Green, 1831)',history='Salamandra cirrigera Green, 1831')


# Limit comparisons within broader historical concepts. Never move an
# occurrence to another species on the basis of a state or province.
def portions(opinion,refs,NO,PRO):
    return {
        'DESMOGNATHUS OCHROPHAEUS':opinion(NO,
            'The name ochrophaeus remains available for the Allegheny species under the narrower treatment. Retain the existing determination for comparison in the northern series where CM also retains it.',
            'This covers the filed name only. Isolate the southern mountain complex and type-linked exceptions for separate diagnosis.',
            refs('ss pp. 13–14','as20Desmognathusochrophaeus','pyr22','ipt'),'Cope, 1859',history='Desmognathus ochrophaea Cope, 1859'),
        'DESMOGNATHUS FUSCUS FUSCUS':opinion(PRO,
            'Frost records the nominate trinomial as historical usage. SSAR lists fuscus as a species without that subspecies, and the later CM release uses the binomial. Retain the same species at the supported rank.',
            'Withdraw the repeated subspecies epithet for this comparison. Check southern and contact-zone series against the newly delimited species separately.',
            refs('ss pp. 12–14','as20Desmognathusfuscus','ipt'),'(Green, 1818)','Desmognathus fuscus',
            {'Subspecies':'Species only'},history='Salamandra fusca Green, 1818 → Desmognathus fuscus fuscus'),
        'DESMOGNATHUS MONTICOLA':opinion(NO,
            'The northern seal salamander retains Dunn’s name. The distinction from D. cheaha leaves the existing monticola determination usable for these northern comparisons.',
            'Set aside the southeastern series and separate records later called fuscus. Verify diagnoses and any genetic association before revising an individual.',
            refs('ss pp. 13–14','as20Desmognathusmonticola','as20Desmognathuscheaha','ipt'),'Dunn, 1916'),
        'EURYCEA BISLINEATA':opinion(NO,
            'Frost and SSAR retain the northern two-lined salamander under bislineata. The northern series continues under the same species name in the later CM release.',
            'Retain the name as recorded. Do not extend this conclusion to the southern complex, contact areas or discordant historical identifications.',
            refs('bis','cir','ss pp. 15–16','ipt'),'(Green, 1818)',history='Salamandra bislineata Green, 1818'),
        'RANA PIPIENS':opinion(PRO,
            'The northern leopard frog retains pipiens under the working genus Lithobates. CM uses the broader Rana. Restrict this recombination to the northern series with consistent identification history.',
            'This is a genus change only. Leave historical southern records, laboratory animals and possible hybrids for separate diagnosis.',
            refs('ss p. 7','sixx6pipi','ipt'),'(Schreber, 1782)','Lithobates pipiens',{'Genus':'Lithobates'})}


NORTH={
    'DESMOGNATHUS OCHROPHAEUS':{'Pennsylvania','New York','Maryland','Ohio','West Virginia'},
    'DESMOGNATHUS FUSCUS FUSCUS':{'Pennsylvania','New York','Ohio','Québec','Vermont','Maine','New Hampshire','Connecticut','Massachusetts','New Jersey'},
    'DESMOGNATHUS MONTICOLA':{'Pennsylvania','Maryland','Virginia','West Virginia','Tennessee','Kentucky','North Carolina'},
    'EURYCEA BISLINEATA':{'Pennsylvania','New York','Maine','New Jersey','Vermont','Québec','Massachusetts','New Hampshire','Connecticut'},
    'RANA PIPIENS':{'Minnesota','Ontario','Wisconsin','Québec','Newfoundland and Labrador','Maine','Vermont','Michigan','New Hampshire','Montana','North Dakota','South Dakota','Wyoming','Alberta','Manitoba','Saskatchewan'}}
RISK=re.compile(r'\b(?:HYBRID\w*|INTERGRAD\w*|MIXED JAR|MIXED WITH|CAPTIV\w*|LAB\w*|EXPERIMENT\w*|DOUBTFUL|UNCERTAIN|UNVERIFIED|MISIDENTIFIED|POSSIBLY|CF|AFF)\b|\?',re.I)


def within(name,v,later,flags):
    if name not in NORTH or v['stateProvince'] not in NORTH[name]:return False
    if v['typeStatus'] or 'status lead' in flags or 'class differs' in flags:return False
    target='Desmognathus fuscus' if name=='DESMOGNATHUS FUSCUS FUSCUS' else name.capitalize()
    if later!=target or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    return not RISK.search(' '.join(v[k] for k in ('occurrenceRemarks','identificationRemarks','organismRemarks','eventRemarks','locality')))


# A different later combination in each of these entries is a question of
# identification or precision. Hold it out of the group result.
HOLDS={
 '26330':('BUFO TERRESTRIS','Anaxyrus americanus americanus'),
 '32664':('RANA SPHENOCEPHALA','Rana kauffeldi'),
 '32665':('RANA SPHENOCEPHALA','Rana kauffeldi'),
 '127720':('PLETHODON CINEREUS','Plethodon punctatus'),
 '149166':('PLETHODON CINEREUS','Anaxyrus americanus americanus'),
 '136509':('STORERIA OCCIPITOMACULATA OCCIPITOMACULATA','Thamnophis sirtalis sirtalis'),
 '144071':('THAMNOPHIS SIRTALIS SIRTALIS','Thamnophis brachystoma'),
 '83892':('CHRYSEMYS PICTA','Chrysemys picta dorsalis x marginata'),
 '87746':('KINOSTERNON SUBRUBRUM','Kinosternon steindachneri'),
 **{str(c):('DESMOGNATHUS MONTICOLA','Desmognathus fuscus') for c in (143869,143870,143872)},
 **{str(c):('NOTOPHTHALMUS VIRIDESCENS VIRIDESCENS','Notophthalmus viridescens'+(' dorsalis' if c==10996 else ' louisianensis' if c in (38813,38814) else '')) for c in (10996,38813,38814,*range(72001,72009),72012,72160)}}


def cases(item,refs,opinion,HOLD):
    seen=set()
    def hold(c,proof,action,*papers,related='',label='Identification conflict'):
        assert str(c) in HOLDS
        seen.add(str(c))
        src=refs('ipt',*papers)
        specific=opinion(HOLD,'',action,src)
        item(c,label,proof,src,related=related,specific=specific)
    hold(149166,'The later release switches from a salamander to a toad and preserves the salamander in its history. The female record gives a 4.00 cm snout–vent length, a 4.26 cm tail and follicles. That tail measurement contradicts the adult toad identification.',
         'The evidence favours a salamander. Trace field tag 972-29 and its measurements to the jar before deciding the species.','as20Plethodoncinereus','ss pp. 2–3 and 18')
    hold(127720,'The later release substitutes P. punctatus without a named determiner or determination date. Both species are recognized. The collection association alone cannot distinguish them.',
         'Recover CMFS 62834 and check the original label, body proportions, costal grooves and spotting.','ss pp. 18–19','as20Plethodoncinereus')
    hold(26330,'The later history supplies the formerly omitted epithet americanus in Bufo terrestris americanus. Its placement under Anaxyrus americanus therefore changes the species concept as well as the genus.',
         'Check Stiles number 8, its card and the cranial crests before accepting either toad.','ss pp. 2–3','as20Anaxyrusterrestris')
    for c in (32664,32665):
        hold(c,'The later determination credits Allegra Mitchell on 6 June 2017 with identifying this male as Rana kauffeldi. The original name is retained in the identification history. Neither of the two males from this event occurs among the CM specimens in Feinberg’s Table S1.',
             'Check the 2017 determination slip against the diagnosis, including dorsal spotting and the hind thigh pattern. Withhold the southern leopard frog recombination.','as20Lithobateskauffeldi','fein20','fein20list',related=65329-c)
    hold(136509,'The later entry moves this animal from Storeria to Thamnophis and lists the original name as a previous determination. The record points to field measurements.',
         'Trace DAY 496. Compare dorsal scale rows, neck markings and stripe position before accepting the change of genus.','rd20Storeriaoccipitomaculata','rd20Thamnophissirtalis')
    hold(144071,'Ian Fisher’s 2025 determination changes the common gartersnake to the short-headed species. The earlier trinomial survives in the history. The specialist diagnosis warns that scale counts overlap.',
         'Compare CMFS 68638, head proportions and pattern with the determination slip.','rd20Thamnophisbrachystoma','ss pp. 52–54')
    hold(83892,'The original remarks and the later determination both record a dorsalis × marginata cross. With dorsalis at species rank, a simple assignment to picta would discard part of the determination.',
         'Preserve both parental labels. Check CJM 11039, shell pattern and supporting evidence of hybrid origin.','tt pp. 157–160','ss p. 56',label='Reported hybrid')
    hold(87746,'The female is represented by a shell only. The later history supplies the old trinomial with steindachneri, and the later determination uses that name at species rank.',
         'Compare the Ewert shell and its tag with the diagnosis. The original species-only entry is too broad to select the split.','tt pp. 148–151')
    for c in (143869,143870,143872):
        hold(c,'The later record calls this animal fuscus. The field sequence includes CM 143871, already filed as fuscus in the original archive. Consecutive tags cannot settle the other three identifications.',
             'Examine CMFS '+str(c-75478)+' and compare its tail profile and flank pattern with the separately tagged animals.','as20Desmognathusmonticola','as20Desmognathusfuscus',related=143871)
    item(143871,'Series comparison','CMFS 68393 falls between two animals first called monticola. Both releases place this specimen in fuscus. The second omits the subspecies. It is a comparison animal for the three changed determinations.',refs('ipt','as20Desmognathusfuscus','ss p. 13'),related=143870)
    hold(10996,'The original remarks explicitly mention an earlier dorsalis determination. CM has returned to that form without a new date or determiner.',
         'Retain the species. Compare the dorsolateral markings with the historical label before settling the subspecies.','ss p. 18','vir','gn')
    for c in (38813,38814):
        hold(c,'The later record revises the filed form to louisianensis. The two Dolan specimens have consecutive field numbers and the same collection day, without independent subspecies determinations.',
             'Keep N. viridescens. Check JD '+str(c-38744)+' and the spot pattern separately from its neighbour.','ss p. 18','vir','gn',related=77627-c)
    for c in (*range(72001,72009),72012,72160):
        tag=c-37567 if c<=72008 else 34462 if c==72012 else 34931
        hold(c,'The later determination stops at N. viridescens. This agrees on the species and leaves the nominate subspecies unconfirmed.',
             'Use species rank for comparison. Check CMFS '+str(tag)+' for the original stage and adult pattern before restoring a trinomial.','ss p. 18','vir','gn',label='Subspecies to check')
    assert seen==set(HOLDS)
    for c,other,tag in [(145300,145301,1428),(145301,145300,1429)]:
        item(c,'Mixed preparation',f'Both Gans entries report their half-articulated skeletons mixed with each other. The identifications agree. Reconcile CG {tag} and its companion before attributing individual bones or measurements.',refs('ipt','rd20Thamnophissirtalis'),related=other)
    import openpyxl
    book=openpyxl.load_workbook(BASE/'fein2011.xlsx',read_only=True,data_only=True)
    table=[x for x in book.active.values if str(x[1]).strip()=='CM']
    book.close()
    register=(BASE/'fein20.doc').read_bytes().decode('cp1252',errors='replace')
    listed=re.findall(r'R\. sphenocephala\x07CM \x07(\d+)\x07\x07NJ\x07(\w+)\x07M\x07',register)
    assert len(listed)==len(table)==13 and {int(c) for c,_ in listed}=={x[2] for x in table}
    for n,_,cat,label,state,county,svl,*rest in table:
        assert (str(cat),county) in listed and label=='R. sphenocephala' and state=='NJ'
        item(cat,'Measured voucher',f'Feinberg and colleagues examined this animal as R. sphenocephala. Its CM number and county agree. Table S7, row identifier {n}, reports a snout–vent length of {svl:g} mm. This was a morphological comparison.',
             refs('fein20list CM '+str(cat)+', morphometry','fein20data Record '+str(n)+', specimen number and snout–vent length','ipt'))

