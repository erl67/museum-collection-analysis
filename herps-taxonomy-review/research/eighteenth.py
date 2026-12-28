"""H018. Read the actual ledger rows alongside the numbers and measurements.
Griffin gives historic bare Ophidia numbers. Never strip prefixes in a join.
"""
import re
from supplement import BASE
from fourteenth import record
from seventh import accounts

LEDGER={
    17298:'Reptiles p. 155, R-11851–65, original number, date, receipt and remarks',
    17662:'Reptiles R-17624, original number and outgoing exchange note',
    17664:'Reptiles R-17699, amended locality and collector, incoming exchange note',
    19552:'Reptiles R-46119–21, field numbers and collecting dates',
    19559:'Reptiles R-46681, original number and receipt',
    19674:'Reptiles R-48773–74, collected and received columns',
    15219:'Amphibians A-24584–85, original numbers, names and dates',
    36685:'Reptiles R-20076–91, original numbers and dates',
    17728:'Reptiles R-20101–06, collector numbers and paratype marks',
    36686:'Reptiles R-20126–45, original numbers, preparation and later identifications',
    14725:'Amphibians A-10469–74, collecting dates and remarks',
    14726:'Amphibians A-10482–84, original numbers and order notation'
}
MC={11851:'R166',11852:'R152',11853:'R83',11854:'R105',11855:'R11',
    11856:'R90',11857:'R50',11858:'R193',11859:'R140',11860:'R93',
    11861:'R142',11862:'R148',11863:'R323',11864:'R210',11865:'R198'}
EXTRA=['A-24585','R-20142','R-20143','A-10469','A-10470','A-10471','A-10472']
NAMES={
    "w18Phimophisguianensis": "https://reptile-database.reptarium.cz/Phimophis/guianensis",
    "w18Porthidiumlansbergii": "https://reptile-database.reptarium.cz/Porthidium/lansbergii",
    "w18Leptodeiraannulata": "https://reptile-database.reptarium.cz/Leptodeira/annulata",
    "w18Leptodeirapulchriceps": "https://reptile-database.reptarium.cz/Leptodeira/pulchriceps",
    "w18Leptodeirarhombifera": "https://reptile-database.reptarium.cz/Leptodeira/rhombifera",
    "w18Leptodeiraashmeadii": "https://reptile-database.reptarium.cz/Leptodeira/ashmeadii",
    "w18Erythrolampruspoecilogyrus": "https://reptile-database.reptarium.cz/Erythrolamprus/poecilogyrus",
    "w18Oxyrhopusrhombifer": "https://reptile-database.reptarium.cz/Oxyrhopus/rhombifer",
    "w18Xenodonsemicinctus": "https://reptile-database.reptarium.cz/Xenodon/semicinctus",
    "w18Xenodonpulcher": "https://reptile-database.reptarium.cz/Xenodon/pulcher",
    "w18Bothropsneuwiedi": "https://reptile-database.reptarium.cz/Bothrops/neuwiedi",
    "w18Bothropscotiara": "https://reptile-database.reptarium.cz/Bothrops/cotiara",
    "w18Leptophisoccidentalis": "https://reptile-database.reptarium.cz/Leptophis/occidentalis",
    "w18Leptophisahaetulla": "https://reptile-database.reptarium.cz/Leptophis/ahaetulla",
    "w18Corallushortulana": "https://reptile-database.reptarium.cz/Corallus/hortulana",
    "w18Coralluscookii": "https://reptile-database.reptarium.cz/Corallus/cookii",
    "w18Corallusruschenbergerii": "https://reptile-database.reptarium.cz/Corallus/ruschenbergerii",
    "w18Spilotespullatus": "https://reptile-database.reptarium.cz/Spilotes/pullatus",
    "w18Helicopsleopardinus": "https://reptile-database.reptarium.cz/Helicops/leopardinus",
    "w18Tantillasemicincta": "https://reptile-database.reptarium.cz/Tantilla/semicincta",
    "w18Philodryasolfersii": "https://reptile-database.reptarium.cz/Philodryas/olfersii"
}

def sources(cite):
    accounts(cite,NAMES)
    for n,loc in LEDGER.items():
        path=BASE/('mc18scan.jpg' if n==17298 else f'led18{n}.jpg')
        assert path.stat().st_size>200000 and path.read_bytes()[:2]==bytes.fromhex('ffd8')
        cite('led'+str(n),'Museum of Comparative Zoology, Harvard University. Herpetology accession ledger.',
             f'https://mczbase.mcz.harvard.edu/media/{n}',loc)
    for num,case in MC.items():
        if num==11865:continue
        s=(BASE/f'mc18{num}.txt').read_text(encoding='utf8')
        assert f'R-{num}' in s and 'Carnegie Mus' in s and re.search(r'collector number:\s*'+case[1:]+r'\b',s)
        cite('ms18'+str(num),f'Museum of Comparative Zoology. MCZbase, Herpetology R-{num}.',
             f'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-{num}','Catalogue, original identifier, determination and exchange remarks')
    for n in EXTRA:
        s=(BASE/f'mc18{n}.txt').read_text(encoding='utf8')
        assert n in s and 'Carnegie Mus' in s and 'Paratype' in s
        if n.startswith('A-104'):assert '3308, 3309, 3311, and 3319' in s
        cite('ms18'+n,f'Museum of Comparative Zoology. MCZbase, Herpetology {n}.',
             f'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A{n}','Type citation, identifiers, collection event and ledger remarks')
    cite('gr18','Griffin, L. E. (1916). A catalog of the Ophidia from South America. Memoirs of the Carnegie Museum 7.',
         'https://archive.org/details/memoirsofcarnegi07carn/page/188/mode/1up','pp. 188 and 213, both tables for comparison with 101')
    cite('goin18','Goin, C. J. (1955). Description of a new subspecies of the frog Eleutherodactylus ricordi from the Bahama Islands. American Museum Novitates 1708.',
         'https://archive.org/details/descriptionnews1708goin/page/2/mode/1up','pp. 1–2, type, 48 paratypes and diagnosis')
    cite('ab18','De Albuquerque, N. R. & D. S. Fernandes (2022). Revision of Leptophis ahaetulla. Zootaxa 5153, 1–69.',
         'https://doi.org/10.11646/zootaxa.5153.1.1','Abstract, elevation of occidentalis. Diagnosis consulted via the reptile account')
    cite('um18','University of Michigan Museum of Zoology. UMMZ 63920. Verbatim record via GBIF.',
         'https://www.gbif.org/occurrence/1987122472/verbatim','Identification, station and record of previous name')

def names(add,refs,NO,PRO,HOLD):
    add('PHIMOPHIS GUIANENSE',22,PRO,'The species account traces guianensis to Heterodon. Griffin used the ending guianense in Rhinostoma. Harvard now uses guianensis. The later Carnegie spelling also reverses two vowels.',
        'Correct the epithet only. Do not derive new locality or sex data from the source tables.',refs('w18Phimophisguianensis','griff p. 214','ms1811851','ipt'),
        '(Troschel, 1848)','Phimophis guianensis',{'Species':'guianensis'},history='Heterodon guianensis Troschel, 1848 → Rhinostoma guianense')
    add('PORTHIDIUM LANSBERGII',17,NO,'The current treatment retains the original double i in Porthidium. Griffin used Lachesis lansbergi. His series includes a separately redetermined number.',
        'Verify the scale counts and labels independently. Leave the identification of R1093 separate.',refs('w18Porthidiumlansbergii','griff pp. 223–224','ipt'),'(Schlegel, 1841)')
    add('PORTHIDIUM NEUWIEDII',1,HOLD,'Griffin lists this exact number as lansbergi. The working accounts distinguish Porthidium lansbergii from Bothrops neuwiedi. Neither accounts for the literal export combination without further interpretation.',
        'Examine the two later determination slips and rostral and head characters. Avoid an epithet correction that presupposes the genus.',
        refs('w18Porthidiumlansbergii','w18Bothropsneuwiedi','griff pp. 223–224','ipt'),alternative='The published comparison supports a historical lansbergi determination, without establishing the current identity.')
    cat=refs('w18Leptodeiraannulata','w18Leptodeirapulchriceps','w18Leptodeirarhombifera','w18Leptodeiraashmeadii','griff pp. 210–211','ipt')
    add('LEPTODEIRA ANNULATA ANNULATA',18,HOLD,'The accounts separate pulchriceps following Costa and colleagues. Several of the historical determinations explicitly combine it with nominate annulata.',
        'Recheck each specimen for dorsal scale rows, head pattern and ventral counts. The cross notation does not establish genetic admixture.',cat,
        alternative='Earlier treatments include pulchriceps within annulata. Retain the intermediate identifications in the evidence.')
    add('LEPTODEIRA ANNULATA RHOMBIFERA',20,HOLD,'The accounts separate rhombifera and ashmeadii. These records include old intermediate determinations and two different geographic concepts.',
        'Review each population and the original 1958 determinations. Compare head scales, dorsal blotches and ventrals before assigning species.',cat,
        alternative='The northern Colombian material requires comparison with ashmeadii. Elevating every rhombifera entry would lose the intermediate determinations.')
    add('LEPTODEIRA ANNULATA PULCHRICEPS',8,PRO,'The specialist accounts retain pulchriceps as a species after its separation from annulata. Duellman used it as a subspecies.',
        'Apply the rank change to that historical name only. Check intergrades and the boundaries of the revised populations separately.',cat,'Duellman, 1958','Leptodeira pulchriceps',
        {'Species':'pulchriceps','Subspecies':'Raised to species'},alternative='Some authors included pulchriceps in annulata.',history='Leptodeira annulata pulchriceps Duellman, 1958')
    add('LIOPHIS POECILOGYRUS',55,PRO,'The current account transfers poecilogyrus to Erythrolamprus. Griffin included snakes of different colours under Liophis.',
        'Change genus only. Check population assignments and any proposed subspecies separately.',refs('w18Erythrolampruspoecilogyrus','griff pp. 190–191','ipt'),'(Wied-Neuwied, 1824)','Erythrolamprus poecilogyrus',{'Genus':'Erythrolamprus'},history='Coluber poecilogyrus Wied-Neuwied, 1824')
    add('PSEUDOBOA RHOMBIFER',1,PRO,'The treatment places rhombifer in the original genus Oxyrhopus. The Carnegie release and Harvard agree for the exchanged specimen that Griffin called Clelia.',
        'Verify the head pattern and labials before considering subspecies.',refs('w18Oxyrhopusrhombifer','griff pp. 205–206','ms1811855','ipt'),
        'Duméril, Bibron & Duméril, 1854','Oxyrhopus rhombifer',{'Genus':'Oxyrhopus'},history='Oxyrhopus rhombifer Duméril, Bibron & Duméril, 1854 → Clelia rhombifer')
    add('LYSTROPHIS SEMICINCTUS',47,HOLD,'The current account places semicinctus in Xenodon and distinguishes pulcher. The old Bolivian series was identified under a broader concept.',
        'Check snout shape, band pattern and original specimens before using either name.',refs('w18Xenodonsemicinctus','w18Xenodonpulcher','griff pp. 193–194','ipt'),
        alternative='Xenodon semicinctus is the direct generic comparison. Xenodon pulcher is an alternative for the Bolivian series.')
    add('BOTHROPS NEUWIEDI',17,HOLD,'The narrow accounts separate neuwiedi and mattogrossensis. The later museum release retreats to genus for two of Griffin’s animals. Harvard questions one identification.',
        'Recheck supralabial pigmentation and dorsal pattern, preserving individual exclusions.',refs('w18Bothropsneuwiedi','repBothropsmattogrossensis','bol p. 64, pattern E','ms1811857','griff pp. 224–226','ipt'),alternative='Bothrops mattogrossensis is a candidate for R50. The earlier name alone cannot place this series.')
    add('BOTHROPS COTIARA',1,HOLD,'Griffin placed this number in his broad neuwiedi. The later cotiara determination needs checking against the narrower range and diagnosis.',
        'Verify the field label and Burger’s identification against labial pigmentation and body pattern.',refs('w18Bothropscotiara','w18Bothropsneuwiedi','griff pp. 225–226','ipt'),
        alternative='Retain Bothrops pending comparison. The published neuwiedi predates recognition of several segregates.')
    add('LEPTOPHIS AHAETULLA OCCIDENTALIS',14,HOLD,'De Albuquerque and Fernandes restored occidentalis to species rank. The number of ventrals in a female exchanged with Harvard is one above the range given in the current account.',
        'Check sex and counting method on R140. Compare head pattern, keels and loreal condition across the series.',refs('ab18','w18Leptophisoccidentalis','w18Leptophisahaetulla','griff pp. 185–186','ipt'),
        alternative='Leptophis occidentalis (Günther, 1859) is the species-level comparison. Individual application remains open.')
    add('CORALLUS HORTULANUS',14,HOLD,'The online account uses hortulana. Historical cooki records also require comparison with ruschenbergerii. The latter better fits several published scale counts.',
        'Confirm that counts are maxima and compare head scales and colour. Defer any spelling change until the species concept is settled.',refs('w18Corallushortulana','w18Coralluscookii','w18Corallusruschenbergerii','griff p. 167','ipt'),
        alternative='Griffin’s Boa cooki does not imply the present Saint Vincent species. The mainland series may include Corallus ruschenbergerii.')
    add('CORALLUS SP',12,HOLD,'Griffin reported one specimen as cooki with a tentative provenance. His dimensions identify the voucher but cannot restore its locality.',
        'Retain genus. Resolve original labels and check scalation before assigning any species.',refs('w18Corallushortulana','w18Corallusruschenbergerii','w18Coralluscookii','griff p. 167','ipt'))
    add('SPILOTES PULLATUS',19,NO,'The account retains pullatus in Spilotes. Griffin used this combination and Harvard retains it with a subspecies.',
        'Do not extend the Harvard subspecies across all populations. Check labials and pattern per specimen.',refs('w18Spilotespullatus','griff p. 197','ms1811862','ipt'),'(Linnaeus, 1758)')
    add('HELICOPS LEOPARDINUS',26,NO,'The specialist account uses leopardinus following transfer from Homalopsis. The later museum and recipient records agree at species rank.',
        'Check ventral counts and variation in the loreals. Griffin reports exceptions within this series.',refs('w18Helicopsleopardinus','griff p. 180','ms1811863','ipt'),'(Schlegel, 1837)',history='Homalopsis leopardina Schlegel, 1837')
    add('TANTILLA SEMICINCTA',6,NO,'The modern account and Griffin use semicincta in Tantilla. Harvard’s Homalocranium entry reflects the original combination.',
        'Check damaged tails before using subcaudal counts. Resolve the collection date of R210 independently.',refs('w18Tantillasemicincta','griff pp. 209–210','ms1811864','ipt'),'(Duméril, Bibron & Duméril, 1854)')
    add('PHILODRYAS OLFERSII HERBEUS',1,HOLD,'The current account recognizes herbeus. Griffin used the species alone. Thomas subsequently applied the subspecies to this Brazilian specimen.',
        'Check the original label and compare head and colour characters. The broad country attribution cannot settle subspecies.',refs('w18Philodryasolfersii','gr18 p. 213','ipt'))
    add('ELEUTHERODACTYLUS PLANIROSTRIS',27,HOLD,'Frost separates planirostris and rogersi. One Carnegie record matches a paratype explicitly named by its Harvard number.',
        'Check the preserved pigmentation, labels and toe pads separately in each series. Retain the restricted comparison only for the exchanged specimen.',refs('w17planirostris','sixrogers','goin18','ms18A-24585','led15219','ipt'),alternative='Earlier combinations included rogersi within planirostris. The paratype does not determine the other island populations.')

def reassess(groups,opinions,refs):
    gid,=[k for k,x in groups.items() if x['name']=='PHILODRYAS OLFERSII LATIROSTRIS' and x['n']==19]
    o=opinions[gid]
    assert 'Liophis elaeoides' in o['why'] and o['status']=='Needs review'
    o.update(why='The specialist account retains latirostris. Griffin tabulated 101 under Philodryas with the same dimensions as CM, despite a contradictory range in the elaeoides description.',
             limit='Compare Thomas’s assignments and the scale and colour characters independently. Do not infer the subspecies or type role from a number range.',
             alternative='The original measurement tables favour Philodryas for R101. A separate examination is needed to confirm the later subspecies.')
    o['refs'].update(refs('w18Philodryasolfersii','gr18','orig72 Articles 72.4.1 and 72.4.1.1'))

# Original CM numbers in publication order, then ventrals, total and tail
# length in mm. None = no reliable entry in the printed table.
# 'R' is checked against CM's verbatim values.
TABLES={
    '166':('Rhinostoma guianense','214',[
        (163,200,916,151),(164,196,835,134),(165,201,825,140),(166,199,836,140),(167,191,611,124),
        (168,206,956,157),(169,185,553,114),(170,197,554,86),(211,199,375,58),(212,192,344,62),
        (1856,201,540,83),(1857,193,442,80),(1858,None,335,65)]),
    '152':('Lachesis lansbergi','223–224',[
        (151,158,376,45),(152,152,412,49),(153,155,317,38),(154,153,440,56),(155,147,374,44),
        (156,147,288,27),(157,159,301,32),(158,153,399,47),(160,153,254,24),(185,154,452,53),
        (1093,152,570,62),(1851,None,None,None),(1852,158,290,26),(1853,151,409,41),(1855,151,196,19),
        (2016,154,436,55),(2017,154,225,23),(2018,151,420,50)]),
    '83':('Leptodeira annulata','210–211',[
        (9,188,675,138),(37,189,413,85),(70,191,502,122),(71,187,645,138),(72,189,680,150),
        (73,170,680,148),(74,186,245,49),(76,196,603,105),(77,196,485,111),(78,190,610,150),
        (79,184,555,52),(80,189,705,178),(81,191,700,140),(82,191,480,118),(83,191,616,155),
        (191,180,561,154),(192,178,502,71),(193,178,491,132),(194,173,520,75),(205,177,404,103),(2023,176,805,181)]),
    '105':('Liophis poecilogyrus','190–191',[
        (7,149,277,42),(53,148,510,71),(105,142,535,77),(106,146,512,80),(111,148,251,39),(113,146,225,33),
        (274,160,697,142),(275,174,882,145),(277,157,480,83),(312,141,494,69),(332,162,275,52),
        (333,153,285,40),(351,167,513,90),(359,153,800,132)]),
    '11':('Clelia rhombifer','205–206',[(11,196,580,125)]),
    '90':('Lystrophis semicinctus','193–194',[
        (12,151,416,45),(14,154,426,58),(15,151,488,65),(31,155,516,57),(33,151,178,17),
        (36,154,488,53),(39,155,175,19),(51,154,270,32),(84,149,237,25),(85,153,148,18),
        (86,156,235,27),(87,150,178,19),(88,140,217,22),(89,158,526,59),(90,150,500,70)]),
    '50':('Lachesis neuwiedi','224–226',[
        (1,169,442,61),(4,170,827,93),(34,172,288,40),(35,171,467,55),(38,178,775,83),(40,180,438,52),
        (46,166,438,48),(49,177,410,53),(50,175,558,84),(54,174,548,70),(55,179,264,34),(58,183,502,53),
        (60,180,580,83),(61,181,630,82),(67,170,365,50),(68,171,334,45),(69,179,277,33),(119,184,455,57),
        (120,176,334,29),(122,167,897,109),(123,175,314,40),(317,174,380,52),(318,184,425,49),(364,171,815,80)]),
    '140':('Leptophis occidentalis','185–186',[
        (140,184,1323,460),(141,177,1486,575),(1095,176,1463,505),(1869,168,1800,621),(1870,183,1475,504)]),
    '142':('Boa cooki','167',[(137,270,904,170),(139,269,1596,328),(142,270,1395,290),(204,272,567,112),(1860,271,593,110)]),
    '148':('Spilotes pullatus','197',[
        (145,None,1930,527),(146,226,1880,450),(147,215,2135,571),(148,210,1875,528),
        (187,223,760,184),(1781,213,2010,562),(2039,231,532,125),(2040,220,520,116)]),
    '323':('Helicops leopardina','180',[
        (321,114,430,136),(322,115,245,65),(323,112,420,129),(324,119,196,48),(325,116,295,82),
        (326,112,261,72),(327,119,365,97),(338,120,294,95),(357,117,568,201),(358,115,354,105),(25,122,300,96)]),
    '210':('Tantilla semicincta','209–210',[
        (200,178,482,98),(210,170,465,110),(1094,170,425,95),(1844,180,437,22),(2024,175,448,17),(2037,172,200,41)]),
    '101':('Philodryas olfersi','213',[
        (10,189,491,138),(13,193,1275,299),(16,188,570,166),(62,185,496,120),(101,192,407,99),
        (103,188,960,282),(269,176,900,255),(374,189,480,108)])
}

# The printed inclusive range covers 15 numbers. The 14-row table skips 101.
GREEN=[(32,163,612,102),(44,164,400,69),(59,160,615,109),(91,162,255,41),
       (92,162,541,95),(93,165,522,94),(94,167,680,106),(95,163,315,50),
       (96,164,475,83),(97,163,425,73),(98,161,393,65),(99,162,612,97),
       (100,162,297,48),(102,161,242,40)]

def measurements(v):
    a=v['occurrenceRemarks']
    def get(k):
        m=re.search(k,a)
        return int(m[1]) if m else None
    return (get(r'\bV[. ]+([0-9]+)'),get(r'TOTAL LENGTH[ .:-]+([0-9]+)'),get(r'TAIL(?: LENGTH)?[ .:-]+([0-9]+)'))

def cases(item,refs,numbers,out):
    def revise(c,txt,*sources,kind=None,append=False):
        a=out[c]
        a['refs'].update(refs(*sources))
        a['text']=(a['text']+' ' if append else '')+txt
        if kind:a['kind']=kind
    def loc(n,c):
        return f'led{n} '+LEDGER[n]+', '+c
    # The original-number column was read before consulting the reciprocal
    # record. A blank collection date is independent of the receipt date.
    inverse={c:n for n,c in MC.items()}
    def ledger(c):
        n=inverse[c]
        assert 'MCZ' in record(c)[1]['occurrenceRemarks']
        return (loc(17298,f'R-{n}'),'ms18'+str(n) if n!=11865 else 'mcz11865')
    details={
        166:'Harvard gives 27 August, matching CM without supplying a year.',
        152:'The ledger gives Smith and May. Harvard notes that the metal tag was hard to read and a duplicate was attached in 2022.',
        83:'Harvard uses an intermediate annulata × pulchriceps determination. Check the head pattern and labials.',
        105:'Harvard records the original name with the spelling pocilogyrus. Preserve the spelling difference.',
        11:'Steinbach and the station agree. Griffin places the animal in March 1912. The Harvard ledger leaves the collecting date blank.',
        90:'Harvard retains the historical combination. Compare pulcher before transferring the name to Xenodon.',
        50:'The ledger confirms January 1913. Harvard tentatively identifies mattogrossensis and CM 9.3 stops at genus. The later boliviana type list excludes 50.',
        193:'CM and Harvard preserve an intermediate determination involving ashmeadi and rhombifera. The sequence of the names differs.',
        140:'The published female has 184 ventrals against an upper value of 183 in the modern species diagnosis. Check the count before applying the species split.',
        142:'The ledger originally lists Boa cooki and adds a later hortulanus annotation. Check the 43 dorsal rows against ruschenbergerii.',
        148:'Harvard now includes the nominate subspecies. The receipt does not establish that rank for the whole series.',
        323:'The ledger explicitly dates the Steinbach animal to January 1909. That date does not extend to the two Smith entries below it.',
        210:'Griffin gives June and CM June 1901. Harvard indexes January 1909, but the handwritten date belongs to the preceding Steinbach entry. The Smith row is blank.'}
    exceptions={
        1093:('Identification conflict','CM records Burger and Gutberlet determinations and uses neuwiedii. Retain both determinations pending review.'),
        137:('Transfer to check','CM records an April 1927 exchange to the Museum of Zoology and zero remaining. UMMZ 63920 shares the locality and historic cookii identification under ruschenbergerii. No donor number or collector establishes a match.'),
        12:('Transfer to check','CM records a January 1966 exchange to Rossman with zero remaining. Verify the receiving number.'),
        312:('Transfer to check','CM reports transfer to Rossman in January 1966 and zero remaining. Trace the receiving register.'),
        374:('Disposition to check','CM reports loss during a loan and zero remaining. The published tail was incomplete. Check the outgoing loan record.'),
        364:('Identification conflict','The original reports Haseman without a date. CM records a May 1908 interval and a 1955 determination. Verify the identification against the original label.'),
        317:('Locality conflict','Haseman and 14 June 1909 agree. The paper gives Asumpcion, CM an Ascencion locality. CM 9.3 leaves the species undetermined.'),
        1860:('Provenance to check','Griffin tentatively attributed this record to Smith. CM has no confirmed collector or country. Keep the genus-level determination.'),
        338:('Published comparison','Griffin explicitly reports absent loreals. Verify that condition separately from the neighbouring numbers.'),
        357:('Published comparison','Griffin reports the left loreal absent. Check the right nasal contact independently.'),
        1094:('Published comparison','Griffin reports a centipede among the stomach contents. This is evidence associated with a single snake.'),
        85:('Published comparison','Griffin notes that both loreals enter the orbit. Recheck the head scales.'),
        1:('Date conflict','Griffin gives September 1911. Both Carnegie releases give September 1901. Check the field tag before accepting a year.')}
    seen=set()
    for root,(historical,pp,series) in TABLES.items():
        for n,V,L,T in series:
            c='R'+str(n)
            assert c not in seen
            seen.add(c)
            typ,v,p=record(c)
            m=measurements(v)
            assert m=={192:(178,None,None),194:(173,None,None),1844:(180,None,None),2024:(175,None,None),205:(177,438,103)}.get(n,(V,L,T)),(c,m)
            key='griff '+('pp. ' if '–' in pp else 'p. ')+pp+', '+historical+', no. '+str(n)
            more=['ipt',key]
            if n==101:
                assert typ=='paratype'
                revise(c,'Griffin’s prose includes 101 in the range 91–102. His fourteen rows on p. 188 skip from 100 to 102. On p. 213 he lists 101 as a male Philodryas olfersi with 192 ventrals, 96 paired subcaudals, 407 mm total and 99 mm tail, all matching CM. A range error is strongly supported. Preserve the recorded elaeoides flag as disputed and check the original labels.',
                       'gr18','orig72 Articles 72.4.1 and 72.4.1.1','w18Philodryasolfersii',kind='Type conflict')
                continue
            kind='Published comparison'
            text=f'Griffin lists {n} under {historical}. '
            if n in (192,194,1844,2024):
                text+=f'CM agrees on {V} ventrals. Griffin gives {L} mm overall and {T} mm for the incomplete tail. '
                text+=('CM gives 438 mm snout to vent, a different measurement. Verify the broken tail.' if n==194 else 'The museum remarks also record tail damage and omit the total.')
            elif n==205:
                kind='Measurement conflict'
                text+='The printed 177 ventrals and 103 mm tail agree with CM. The table gives 404 mm total against 438 mm in CM. Verify the original measurement.'
            elif n==1851:
                text+='The publication marks it as mutilated and omits lengths and ventrals. The museum record also reports damage. Do not reconstruct measurements.'
            else:
                vtxt=f'{V} ventrals, ' if V else ''
                text+=f'The published measurements match CM at {vtxt}{L} mm total and {T} mm tail.'
                if n in {9,76,79,81,62,1858}:text+=' The reported length reflects damage.'
                if n==80:text+=' Griffin reports a head injury.'
                if n in {211,212,1857,1858}:text+=' Griffin describes this animal among the pale forms with a dark collar.'
            if n in details:
                assert v['individualCount']=='0' and not typ
                more.extend(ledger(c))
                kind='Transfer documented'
                text+=f' Harvard’s 1916 Carnegie ledger records original number {n} as MCZ R-{inverse[c]}. '+details[n]
                if n==50:more.extend(['repBothropsmattogrossensis','cm p. 257, bolivianus series'])
            if n in exceptions:
                kind,suffix=exceptions[n];text+=' '+suffix
            if n==137:more.append('um18')
            if n in (34,35,38,40):text+=' The published September falls within Carnegie’s August–September 1913 interval.'
            if n in (55,58,60,61,67,68,69):text+=' Griffin gives October within the CM January–October 1911 interval.'
            if n in (119,120,122,123):text+=' Griffin assigns the broad province without a collection date. This does not resolve the exact station.'
            if n in (1869,1870):text+=' Griffin attributes this animal to Smith. CM lacks a confirmed collector. Check the label.'
            if n in (139,204):text+=' The scale count warrants comparison with ruschenbergerii.'
            if n in (72,77):text+=' CM records Duellman’s 1958 determination under pulchriceps.'
            if n in (191,192,194,205,2023) and ' X ' in v['occurrenceRemarks']:text+=' Preserve the intermediate determination in the remarks.'
            if typ:
                assert typ=='paratype' and root=='50' and c in out
                revise(c,text,*more,append=True,kind=kind if n==1 else None)
            else:
                assert not p['typeStatus'],c
                item(c,kind,text,refs(*more))
    assert len(seen)==149
    assert set(MC.values())-seen=={'R93','R198'}
    for n,V,L,T in GREEN:
        c='R'+str(n)
        typ,v,p=record(c)
        assert measurements(v)==(V,514 if n==92 else L,T) and typ==('holotype' if n==32 else 'paratype'),c
        text=f'Griffin’s p. 188 table matches {V} ventrals, {L} mm total and {T} mm tail.'
        if n==92:
            text='Griffin gives 541 mm total on p. 188 against 514 mm in CM. Both give 162 ventrals and a 95 mm tail. Check for digit transposition during the recipient search.'
        if n==32:
            revise(c,'Griffin designates 32, February 1913. '+text+' The fourteen measured snakes include thirteen paratypes. The inclusive prose range yields one more number. His separate p. 213 table places that number, 101, in Philodryas.','gr18','orig72 Article 72.4.1.1')
            out[c]['related']='R101'
        elif n==93:
            revise(c,text+' Harvard’s 1916 ledger records Carnegie number 93 as a paratype at MCZ R-11860. Steinbach and the station agree. Harvard cites Griffin under elaeoides despite the earlier spelling elapoides. CM records exchange on 5 May and zero remaining. The 1966 CM list omits it.','gr18 p. 188, no. 93',*ledger(c),kind='Transfer documented')
        else:
            if n==44:text+=' Griffin reports no date on the label. CM supplies a December 1912 interval.'
            if n==59:text+=' The October label reported by Griffin falls within the January–October interval.'
            revise(c,text,'gr18 p. 188, no. '+str(n),append=True)
    revise('R198','Griffin designates 197 as type and lists 198 as a female paratype. The 508 mm total, 55 mm tail and 206 ventrals match. Harvard’s 1916 ledger explicitly marks no. 198, MCZ R-11865, as a paratype. The collecting date is blank. January 1909 in the database is written two rows above for R-11863. Griffin gives June. CM reports exchange on 5 May 1916 with zero remaining. The baseline holotype flag conflicts with both primary sources.',*ledger('R198'),'gr18 pp. 216–217, original allocation')
    revise('R197','Harvard’s entry R-11865 expressly labels former number 198 as a paratype, supporting the separate name-bearing role of 197.',*ledger('R198'),append=True)

    # Reciprocal entries resolve the exchange number but not the measurement.
    crossed=('led17662','led17664','gr18 pp. 222–223, 226, nos. 313 and 373')
    revise('R313','Harvard’s R-17624 dispatch entry names Carnegie 313, Henn and 11 January 1924 and points to R-17699. The incoming row retains 373 but crosses out Vance and her locality in favour of Steinbach and Bolivia. Griffin gives 535 mm total and 74 mm tail for 313, matching CM. Harvard reports 509 and 73 mm. The exchange strongly supports 313. Check the length discrepancy and the 25 January CM date.',*crossed)
    revise('R2682','Harvard records original number 1919 at MCZ R-17624. The 11 January 1924 dispatch names Henn, Carnegie 313 and Harvard R-17699. This directly supports the CM exchange. Harvard’s incoming row retains 373 despite corrections to the collector and locality. Keep the 1921 versus 1922 citation question separate.',*crossed,kind='Transfer documented')
    revise('R373','Griffin prints this Vance specimen twice, under lanceolatus and peruvianus. Both tables give 369 mm total, 47 mm tail and 184 ventrals. CM still counts one and records tissue sampling in 2000. Harvard’s incoming 373 has Vance crossed out. The matching dispatch explicitly gives 313. Exclude this animal from that exchange.',*crossed)
    revise('23932','Harvard’s original register places field 571 at R-46121 and marks the Carnegie exchange. Its date repeats 4 August 1940 from field 569 through 570 and 571. This supports CM’s 4 August against the online 14 August and McCoy and Richmond’s 4 October. Check Pakenham’s label before changing the date.','led19552')
    revise('R1363','The register identifies 1363 and records receipt on 8 May. This reconciles the 4 May CM entry with the later receipt.','led19674',append=True)
    revise('S4891','Netting and 16 September 1927 agree with the series. The Harvard ledger explicitly pairs CM 4891 with MCZ R-48774 and records receipt on 8 May 1945, the date reported by Wallach. Carnegie’s 4 May exchange entry can refer to dispatch. CM gives zero remaining.','led19674',kind='Transfer documented')
    revise('S8808','The R-46681 ledger line shows M.8808 and records receipt on 12 December 1942 after the CM exchange on 10 December. The Taylor date, station, donor and digits support the paratype exchange despite the prefix discrepancy. Preserve the museum prefix variation and EHT 199.','led19559',kind='Transfer documented')
    revise('18117','The handwritten register gives former number 18117 and the original sevosa name. Its receipt appears to read 27 September 1941, a year earlier than the Carnegie exchange note. Verify the shipping year.','led15219',append=True)
    # Goin explicitly designates by recipient number. Match of former number
    # is supported independently by event, donor and Harvard’s ledger.
    typ,v,p=record('20451')
    assert not typ and not p['typeStatus'] and 'MCZ' in v['occurrenceRemarks'] and v['individualCount']=='0'
    assert 'CAMPBELL' in v['recordedBy'] and v['eventDate']=='1941-06'
    support=refs('goin18','led15219','ms18A-24585','sixrogers','ipt')
    item('20451','Unflagged paratype','Harvard’s ledger and MCZ A-24585 record number 20451, Campbell, June 1941 and a Carnegie exchange. CM says Shreve retained it and gives zero remaining. Goin lists MCZ 24585 alongside CM 20452 and 20453 as three distinct paratypes. Neither Carnegie export flags 20451. Count the Harvard record and its former number once.',
         support,'Eleutherodactylus ricordi rogersi Goin, 1955','20452',
         specific=dict(status='Proposed change',why='Goin’s original list and Harvard’s previous number identify this paratype. Frost recognizes rogersi as a species in the same genus.',
                       limit='Apply only to this former Carnegie number. Compare the Harvard animal’s hind-leg bands, throat pigment and finger discs with the original diagnosis.',
                       refs=support.copy(),author='Goin, 1955',name='Eleutherodactylus rogersi',change={'Species':'rogersi'},
                       history='Eleutherodactylus planirostris rogersi in Schwartz’s treatment',alternative='Harvard retains the subspecies combination under planirostris.',confidence='High'))
    for c in ('20452','20453'):
        revise(c,'Goin names this number directly on p. 2 among 48 paratypes. Campbell’s June 1941 entry agrees with the CM catalogue. Goin separately lists Harvard 24585, former CM 20451. These are distinct specimens.','goin18','led15219','ms18A-24585')
        out[c]['related']='20451'
    for c in ('3308','3309','3311','3319'):
        a='includes' if c=='3309' else 'omits'
        revise(c,f'The 1966 list {a} this number and assigns June 1913 to the series. Harvard’s ledger and four beyeri paratype records support CM’s April 1912. Harvard found the paper tags 3308, 3309, 3311 and 3319 detached in the jar of A-10469–72. The set is documented. Do not pair the four Taylor tags with CM numbers by order.','led14725',*['ms18A-'+str(n) for n in range(10469,10473)])
    for c in ('3396','3397'):
        revise(c,'The original ledger has two 1912 stejnegeri entries without former numbers. The paratype markings on adjacent frog series cannot supply a designation for this pair.','led14725',append=True)
    for c in ('3272','3279','3282'):
        revise(c,'The original register brackets these three CM numbers and explicitly questions their order. Treat A-10482–84 as an unordered set, regardless of the row alignment.','led14726',append=True)
    for c in ('P1896','P1899'):
        typ,v,p=record(c)
        assert not typ and not p['typeStatus'] and v['eventDate']=='1915-12-20' and 'MCZ' in v['occurrenceRemarks']
        item(c,'Unflagged paratype lead','CM reports a February 1925 Harvard exchange with zero remaining. MCZ R-20142 and R-20143, marked paratypes in the exchange ledger, have Taylor numbers R415 and R406. Harvard infers status from the event and dates both to 21 December 1915. CM gives the 20th. Neither tag establishes an individual match.',
             refs('ms18R-20142','ms18R-20143','led36686','p17 p. 373','repInsulasaurusarborens','ipt'),related='P1899' if c=='P1896' else 'P1896')
    for c in ('P1983','P1987','P1988'):
        revise(c,'The ledger records R701, R707 and R702 in that order beside R-20128–30, with a skeleton annotation on R-20129. Verify the original preparation against the present parts before pairing loose tags.','led36686',append=True)
    for c in ('P2253','P2254'):
        revise(c,'The original entries show curtirostris and a later decipiens determination. They preserve the two Taylor numbers without Carnegie numbers.','led36686',append=True)
    for c in ('P1760','P1775'):
        revise(c,'The ledger enters these skinks under divergens in May and November. The original-number and type remarks columns are blank on both lines.','led36686',append=True)
    for c in ('P1951','P1953'):
        revise(c,'The original ledger confirms R636 and R642 in the February 1925 exchange with no individual Carnegie mapping.','led17728',append=True)
    for c in ('P2484','P2504','P2506','P2508'):
        revise(c,'The handwritten register marks the four as paratypes and dates receipt to 24 February 1925. The numbers in the original-number column are Taylor tags.','led17728',append=True)
    for c in ('R2673','R2676','R2615'):
        revise(c,'The original exchange register supports receipt in February 1925. The tag belongs to Taylor’s numbering series.','led36685',append=True)
    revise('R2321','Leviton lists MCZ 20089. The original exchange page gives the December 1915 event but leaves the old number blank. Harvard’s item record independently identifies paper 2321 and metal R152. CM gives a 17 February 1925 exchange and zero remaining. Keep one animal across both records.','led36685')

