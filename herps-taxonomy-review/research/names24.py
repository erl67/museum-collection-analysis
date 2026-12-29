"""H024. Each input row selects a single frozen name and group size.
Keep name-only comparisons separate from observations about individual vouchers.
"""
from pathlib import Path
import twentieth

BASE=Path(__file__).resolve().parents[1]/'private'
AMP="""ELEUTHERODACTYLUS SP|152|Eleutherodactylus Craugastor Pristimantis||?|Older Eleutherodactylus included mainland groups now placed in other genera. The later release distributes this series across three genera and a family-only determination.|Preserve the original precision. Check the mainland lots independently from the Caribbean records.
BUFO SP|135|Bufo Anaxyrus Sclerophrys||?|Frost limits Bufo geographically. CM later recognizes Anaxyrus in part of this series and stops at family rank in many others.|Separate the African, American and Asian origins before changing genera. Country alone cannot identify an unknown toad.
RANA SP|103|Rana Lithobatescapito 9||?|The traditional genus spans several current genera across these continents. Two later Florida determinations go down to species.|Review the determinations for those frogs first. A retained Rana sp. entry may still use the historical broad genus.
ZZ FROG|84|Mantidactylus||?|The filed placeholder conveys no scientific genus. Most later records remain unknown. One Madagascar entry has since been taken to Mantidactylus.|Recover the original labels and the basis of the later identification. Leave all unassigned species blank.
RANA TEMPORALIS|69|Hylaranatemporalis Hylaranaflavescens Hylaranamontana||?|Frost restricts temporalis to Sri Lanka. The Indian names in the later export include flavescens and montana under Indosylvirana, which Frost places in Hylarana.|Separate the two Western Ghats determinations. Check the Sri Lankan records against the restricted concept.
PTYCHADENA MASCARENIENSIS VENUSTA|67|Ptychadenamascareniensis Ptychadenanilotica||?|Frost puts the historical venusta combination under nilotica. Its stated range does not account for the Cameroon material. The African mascareniensis assemblage remains incompletely allocated.|Do not move a Cameroon series to nilotica from synonymy alone. Check original field numbers and comparisons with West African taxa.
MICROHYLA ORNATA|66|Microhylaornata||?|The current range is much narrower than the original Asian application. The Japanese and Thai records still bear ornata in the second release.|Separate the type-region comparison from the remaining Asian series. Compare advertisement calls or specimen diagnoses where available.
HYLA SP|64|Hyla Dryophytes||?|Current Hyla excludes many of these American frogs. The second release often backs off to Hylidae and includes three Scinax entries.|Preserve unresolved frogs and the explicitly alternative identification. Check the basis for each generic assignment.
BOLITOGLOSSA SUBPALMATA|62|Bolitoglossasubpalmata|(Boulenger, 1896)||Both CM releases use subpalmata in Costa Rica, where the name remains valid in the specialist treatment.|Retain the nominal comparison only. Check precise mountain provenance before distinguishing local segregates.
BOLITOGLOSSA RUFESCENS|58|Bolitoglossarufescens|(Cope, 1869)||Frost retains rufescens, including a provisional eastern extension. Both releases keep this binomial for Mexican and Guatemalan material.|The geographic limits east of the isthmus warrant voucher checks. Do not equate these populations genetically.
AMPHIUMA MEANS|57|Amphiumameans 11||?|SSAR retains means. The Virginia and Florida material fits the coastal distribution, but the northern Mississippi series needs comparison with other amphiumas.|Count toes and check provenance for the inland series before making a blanket determination.
LEPTODACTYLUS FUSCUS|57|Leptodactylusfuscus|(Schneider, 1799)||The specialist account retains the widespread name for this South American complex. Both releases use fuscus for the same records.|Preserve species rank without assigning the regional populations to genetic lineages.
LIMNONECTES CANCRIVORUS MOODIEI|57|Fejervaryamoodiei||?|Frost accepts moodiei in Fejervarya. CM later applies that name across the series, including Philippine islands beyond the ones specified in this account.|Check coastal provenance and the island labels before extending the species assignment beyond documented populations.
ASCAPHUS TRUEI|56|Ascaphustruei Ascaphusmontanus 3||?|The two tailed frog species occupy different western mountain systems. Fifteen later determinations use montanus.|Check the Cascade divide, the Blue Mountains and unlocalized records separately. Keep larval lots together.
RANA PRETIOSA|56|Ranapretiosa Ranaluteiventris 9||?|CM later divides these spotted frogs between pretiosa and luteiventris. The two modern ranges meet in the Pacific Northwest.|Check drainage and original determinations in Washington and Oregon before using the split there.
PSEUDACRIS FOUQUETTEI|56|Pseudacrisfouquettei 8|Lemmon, Lemmon, Collins & Cannatella, 2008||SSAR and Frost recognize this chorus frog. CM retains the name in the south-central series.|Preserve the recorded determination and review range-edge animals with call or genetic data separately.
PLETHODON PUNCTATUS|55|Plethodonpunctatus 19|Highton, 1972||The county series fits the restricted Shenandoah Mountain account, including one record spanning the state boundary. Both releases agree.|Do not convert the two-county entry to a single county. Elevation and individual identification remain separate questions.
HYPEROLIUS STEINDACHNERI|55|Hyperoliussteindachneri Hyperoliuspardalis||?|Both releases retain steindachneri in Cameroon. Frost applies that name to a more southerly species and lists pardalis in southern Cameroon.|Review historical usage and the actual locality and diagnostic characters. Geographic overlap with a candidate does not establish pardalis.
BUFO GRANULOSUS|55|Rhinellagranulosa Rhinellamajor Rhinelladorbignyi Rhinellabeebei||?|Frost restricts granulosa to eastern Brazil. CM later separates several forms, including major, dorbignyi and beebei.|Check the Chaco and northern South American determinations separately. Retain genus-only and ambiguous entries.
BUFO ALVARIUS|53|Inciliusalvarius 5|(Girard in Baird, 1859)|Incilius alvarius;G=Incilius|SSAR and Frost place this toad in Incilius. The later CM combination agrees across the group.|Retain the epithet. No provenance or population assignment is implied for records lacking a state.
BUFO PARACNEMIS|53|Rhinelladiptycha|(Cope, 1862)|Rhinella diptycha;G=Rhinella,S=diptycha|Frost places paracnemis and the later CM name schneideri in the synonymy of diptycha. The South American series fits that geographic treatment.|Keep both historical names searchable. Compare the original determinations before any population-level reassignment.
BUFO SUPERCILIARIS|53|Sclerophryssuperciliaris Sclerophryschanningi|(Boulenger, 1888)|Sclerophrys superciliaris;G=Sclerophrys|Frost retains superciliaris in western Central Africa and separates eastern channingi. The Cameroon series has the matching later combination.|Change the genus only. This evidence does not apply to eastern populations.
Dendropsophus microcephalus miserus|53|Dendropsophusmicrocephalus|(Cope, 1886)|Dendropsophus microcephalus;I=-|Frost lists misera combinations in the history of microcephalus. Use species rank in the comparison for the Guianas, Trinidad and Venezuela.|Both releases keep the lower name. Preserve it for future study of regional differences.
ELEUTHERODACTYLUS ORCUTTI|53|Eleutherodactylusorcutti|Dunn, 1928||The Jamaican series retains the same determination under Frost’s restricted genus. The species remains recognized.|Check stream and parish before resolving any range discrepancy. Retain the original species-level precision.
TOMOPTERNA BREVICEPS|53|Sphaerothecabreviceps Sphaerothecarolandae||?|The later determinations separate breviceps from rolandae in Sphaerotheca. Frost considers the limits of breviceps provisional.|Check the Sri Lankan material individually. A change of genus alone would conceal the species question.
DIASPORUS DIASTEMA|52|Diasporusdiastema||?|Frost restricts the Central American distribution to western Panama at its southern end. Both releases use diastema in Panama.|Check the drainage and any associated call, particularly for populations outside the western part of the country.
ACRIS CREPITANS|51|Acriscrepitans Acrisblanchardi 1||?|Frost and SSAR distinguish blanchardi. Four entries have that later determination and southern Louisiana includes populations requiring special care.|Do not extend the result for the nominate trinomial to this species-only group. Check calls and original vouchers.
ARTHROLEPTIS SP|51|Arthroleptis|Smith, 1849||Frost recognizes Arthroleptis in tropical Africa. Both catalogues use this genus in Nigeria, Cameroon and Gabon without specifying a species.|Retain the genus-only identification. Locality does not select a species.
HYLA ARENICOLOR|51|Dryophytesarenicolor 4|(Cope, 1866)|Dryophytes arenicolor;G=Dryophytes|SSAR and Frost place the canyon treefrog in Dryophytes. The two museum releases retain the older combination.|Limit this to the genus. Preserve regional variation and the original combination.
BUFO AMERICANUS COPEI|49|Anaxyrusamericanus 1–2|(Holbrook, 1836)|Anaxyrus americanus;G=Anaxyrus,I=-|Frost includes copei in the history of americanus. The SSAR treatment does not recognize copei as a subspecies. Both CM releases preserve that lower epithet.|Use the species alone in this comparison. Leave the recognition of any other subspecies open.
BUFO STOMATICUS|49|Firouzophrynusstomaticus||?|Frost now uses Firouzophrynus for stomaticus. The second CM release uses Duttaphrynus. Check the southern Indian series against the revised limits.|Start with the northern series. Check southern provenance and diagnostic characters before treating these records together.
BUFO SPECIOSUS|48|Anaxyrusspeciosus 3|(Girard, 1854)|Anaxyrus speciosus;G=Anaxyrus|SSAR and Frost recognize the Texas toad in Anaxyrus. CM subsequently uses that combination throughout the group.|Retain the species epithet. No inference about hybridization follows from this generic update.""".splitlines()
REP="""TYPHLOPS SP|128|Typhlopslumbricalis Pseudoindotyphlopsporrectus Ramphotyphlopscumingii||?|The modern account of Typhlops lumbricalis and the two Asian combinations show why a single genus is unsuitable for this historical series. CM now stops at family rank in 124 entries.|Check the four more precise identifications against tags. Do not infer a species for the remaining blind snakes.
ELAPHE OBSOLETA|87|Pantherophisobsoletus Pantherophisalleghaniensis Pantherophisquadrivittatus 48–49||?|SSAR recognizes three species and changes the application of alleghaniensis. The later catalogue includes both alternatives and genus-only identifications.|Retain the uncertainty. A record that says spiloides or gives a choice requires interpretation under the treatment used at the time.
PSEUDEMYS FLORIDANA|76|Pseudemysfloridana Pseudemyspeninsularis Pseudemysconcinna 61||?|SSAR recognizes both floridana and peninsularis and discusses the alternative rank of floridana under concinna. The later release divides these Florida records 21 to 55.|Check drawings or shell characters and original localities before applying either treatment.
HEMIDACTYLUS BROOKII|71|Hemidactylusbrookii||?|The specialist account questions the limits of brookii. Nine later identifications use mabouia in this multi-continent series.|Check the revised records first. Neither repeated spelling nor a country name establishes the restricted species.
BOA CONSTRICTOR IMPERATOR|69|Boaimperator Boaconstrictor||?|The Reptile Database separates imperator from constrictor. CM later uses both binomials and has fourteen genus-only records.|Keep trade specimens and unlocalized animals apart from the Central American field material.
ECHIS CARINATUS|67|Echiscarinatus||?|The modern carinatus treatment covers South Asia. The later African records include an alternative species and determinations at genus level.|Do not extrapolate the Asian interpretation to the African series. Check the historical saw-scaled viper determinations.
SITANA PONTICERIANA|65|Sitanaponticeriana Sitanadevakai||?|CM subsequently uses devakai in Sri Lanka and for many Indian entries, including forty in Tamil Nadu. The specialist account gives Sri Lanka for devakai.|Verify the later name and provenance together. Do not apply the Sri Lankan assignment across the strait.
HYPSIGLENA TORQUATA|64|Hypsiglenatorquata||?|The specialist account restricts torquata to part of Mexico. The CM releases retain the older application even for Arizona and Texas.|Review the Mexican states against the split and check the US material against the newer species.
ELAPHE GUTTATA|63|Pantherophisguttatus 48|(Linnaeus, 1766)|Pantherophis guttatus;G=Pantherophis,S=guttatus|SSAR and the specialist account place the corn snake in Pantherophis with the masculine ending. CM now uses that combination except for two distinct identifications.|Keep the New Mexico emoryi and Oklahoma obsoletus records outside this change. No assignment of geographic ancestry is implied.
MICRURUS DIASTEMA ALIENUS|59|Micrurusdiastema Micrurusapiatus||?|The diastema account moves alienus to the apiatus complex. Its historical distribution on the Yucatán Peninsula merits separate comparison with the Guatemalan entry.|Resolve the lower rank and original localities before adopting a new combination. CM retains the old name.
BOTHROPS ATROX|58|Bothropsatrox Bothropsasper||?|The historical series includes Mexico and South America. The specialist ranges separate asper from atrox, and CM later uses both names and genus-only records.|Compare each station and original determination. Do not identify Mexican records from geography alone.
CROTALUS VIRIDIS VIRIDIS|58|Crotalusviridis 40–41||?|SSAR recognizes viridis without a nominate race. The broad historical complex also included other western species.|Separate Rocky Mountain and unlocalized material before dropping the lower rank across the series.
LAMPROPELTIS CALLIGASTER RHOMBOMACULATA|58|Lampropeltisrhombomaculata Lampropeltisoccipitolineata 44–45||?|SSAR recognizes rhombomaculata as a species and separates the Florida species occipitolineata. CM retains the historical trinomial.|Separate eastern records from Florida, western and unlocalized material before applying a species-level treatment.
LEPTOPHIS MEXICANUS YUCATANENSIS|58|Leptophismexicanus||?|The Reptile Database retains yucatanensis and specifically lists Quintana Roo for the subspecies. The series also includes Yucatán and Campeche.|Compare the mainland and island records with the original subspecific diagnosis before extending the treatment.
AGAMA AGAMA|57|Agamaagama||?|The historical series reaches beyond the specialist range and has later lebretoni and mossambica identifications.|Compare the regional segregates and isolate the unlocalized material before selecting species.
CERBERUS RYNCHOPS|57|Cerberusrynchops Cerberusschneiderii||?|The modern account assigns the Philippine population to schneiderii in Homalopsidae. The Thai record retains rynchops in the later export.|Check the Thai locality separately. The family and species fields both need attention.
ELAPHE OBSOLETA QUADRIVITTATA|57|Pantherophisquadrivittatus Pantherophisalleghaniensis 48–49||?|The use of quadrivittatus in SSAR follows revised application of the eastern ratsnake names. CM later includes an alternative pair and several entries at genus level.|Resolve provenance and the taxonomic sense of alleghaniensis before changing the former race. Retain the northern exceptions.
THAMNOPHIS RADIX HAYDENII|57|Thamnophisradix 53|(Baird & Girard, 1853)|Thamnophis radix;I=-|The specialist synonymy traces haydenii under radix. SSAR and the later museum records use the binomial.|Retire the lower rank in the comparison. Retain original locality and race information for future work.
CNEMIDOPHORUS SEPTEMVITTATUS PALLIDUS|56|Aspidoscelisgularis 25|(Duellman & Zweifel, 1962)|Aspidoscelis gularis pallidus;G=Aspidoscelis,S=gularis|The specialist account explicitly places the original pallidus combination under gularis. All later Coahuila determinations agree.|Follow that account for Mexican material. Retain pallidus and do not generalize to other spotted whiptail populations.
FARANCIA ABACURA ABACURA|56|Faranciaabacura 42|(Holbrook, 1836)||The nominate mud snake is listed in SSAR and the specialist account. CM retains the same trinomial.|Preserve the recorded lower rank. Check any intergrade or unlocalized material separately.
SCELOPORUS VIRGATUS|56|Sceloporusvirgatus 36|Smith, 1938||SSAR and the specialist account retain virgatus. The localized series is from southeastern Arizona and southwestern New Mexico.|Keep the existing name. Do not infer an origin for the entry lacking a state.
CNEMIDOPHORUS VELOX|55|Aspidoscelisvelox 26|(Springer, 1928)|Aspidoscelis velox;G=Aspidoscelis|The later museum determination and SSAR use Aspidoscelis for velox. The epithet is retained.|This generic change makes no claim about clonal origin or cytotype.
DIPSOSAURUS DORSALIS DORSALIS|55|Dipsosaurusdorsalis 27||?|SSAR lists the nominate form as a legacy usage. The specialist account also names sonoriensis, and nine CM entries are from Sonora.|Check the mainland Mexican material before extending one subspecies across the series.
NERODIA FASCIATA FASCIATA|55|Nerodiafasciata 47||?|SSAR retains the nominate banded watersnake and also recognizes confluens and pictiventris. The series includes Atlantic and lower Mississippi populations.|Check boundaries and recorded pattern for western and Florida specimens before accepting the lower rank across this group.
NERODIA FASCIATA PICTIVENTRIS|55|Nerodiafasciata 47|(Cope, 1895)||Both CM releases retain pictiventris in the Florida series. SSAR recognizes this subspecies.|Retain the recorded name. Review contact-zone material individually.
OPHISAURUS VENTRALIS|55|Ophisaurusventralis 30|(Linnaeus, 1766)||SSAR and the specialist account retain the eastern glass lizard in Ophisaurus. Both museum releases agree.|This retains the binomial only. Do not assign origins to records with missing state data.
APALONE SPINIFERA HARTWEGI|54|Apalonespinifera tt 55|(LeSueur, 1827)|Apalone spinifera spinifera;I=spinifera|The turtle checklist places the hartwegi combinations in the history of the nominate form. SSAR lists spinifera. The second CM release adopts that treatment.|Treat this as a change in synonymy. Verify subspecific characters independently in areas of overlap.
CORYTOPHANES PERCARINATUS|54|Corytophanespercarinatus|Duméril, 1856||The specialist retains this species in Guatemala. The recorded genus and species agree with the later CM determination.|No reassignment to another casquehead species is inferred from elevation.
LEIOCEPHALUS PUNCTATUS|54|Leiocephaluspunctatus|Cochran, 1931|Leiocephalus punctatus;F=Leiocephalidae|The specialist account places this species in Leiocephalidae. All records come from Acklins or Crooked Island, and CM retains punctatus.|Change the family only. Preserve both island series and the binomial.
SIBON SANNIOLA|54|Geophissanniolus|(Cope, 1866)|Geophis sanniolus;G=Geophis,S=sanniolus|The specialist account lists Sibon sanniola under Geophis sanniolus. The Yucatán and Quintana Roo series fits that treatment. CM later changes the ending but retains Sibon.|Use the full specialist combination as a proposal. Preserve both Sibon usages and avoid assigning a race.
THAMNOPHIS MARCIANUS MARCIANUS|54|Thamnophismarcianus 53|(Baird & Girard, 1853)||SSAR and the specialist account retain the nominate checkered gartersnake. The later catalogue agrees.|Keep the recorded rank. Check Mexican locality and any mixed population before reassignment.
CARPHOPHIS AMOENUS HELENAE|53|Carphophisamoenus 38|(Kennicott, 1859)||SSAR and the specialist account recognize helenae. The later CM species-only entries lose precision without specifying a competing subspecies.|Keep the recorded determination pending a diagnostic review of the entries reduced to species rank.
KINOSTERNON FLAVESCENS FLAVESCENS|53|Kinosternonflavescens 59|(Agassiz, 1857)|Kinosternon flavescens;I=-|SSAR and the specialist account treat the yellow mud turtle at species rank. The original and later CM names repeat the same epithet.|Remove only the lower rank in the name comparison. No reassignment of southwestern populations is implied.
SENTICOLIS TRIASPIS TRIASPIS|53|Senticolistriaspis 51|(Cope, 1866)||The specialist retains the nominate form in the Mexican and Central American complex. Both releases use the same trinomial.|Check any contact populations separately. Use the specialist account for the extralimital form.
AGKISTRODON CONTORTRIX PHAEOGASTER|52|Agkistrodoncontortrix Agkistrodonlaticinctus 38||?|Current treatments separate laticinctus and contortrix. Kansas has both species and the later catalogue drops phaeogaster.|Separate eastern Kansas from potential contact areas before applying the species-only comparison.
COLUBER CONSTRICTOR|52|Coluberconstrictor 39|Linnaeus, 1758||The specialist account and SSAR retain this species of racer. Both CM releases agree at species level.|Do not infer subspecies. Check the Central American records separately if the original determination is reopened.
APALONE FEROX|51|Apaloneferox 55|(Schneider, 1783)||The Florida softshell remains in Apalone under both specialist treatments. The two releases agree.|Retain the name without inferring provenance for records missing a state.
TEIUS TEYOU|51|Teiusteyou|(Daudin, 1802)||The specialist account recognizes teyou across Argentina and Paraguay. CM continues to use that binomial.|Keep the existing identification. Review diagnostic evidence before attributing a specimen to any similar grassland species.
ANOLIS EXTREMUS|50|Anolisextremus que21|Garman, 1887|Anolis extremus;F=Anolidae|The specialist account retains extremus for Barbados. Use Anolidae under the family-name priority treatment of de Queiroz.|Only the family changes. Preserve the original island determinations.
ANOLIS LEMURINUS BOURGEAEI|50|Anolislemurinus que21|Cope, 1861|Anolis lemurinus;F=Anolidae,I=-|The specialist account discusses species-level use of bourgeaei but treats lemurinus without this subspecies. The later CM binomial agrees. Apply Anolidae by priority.|Preserve the alternative rank in the history. Recheck population limits before accepting any split.
CROTALUS MOLOSSUS MOLOSSUS|50|Crotalusmolossus 40||?|The nominate form remains recognized, but most later entries stop at species. The range comparison requires attention to ornatus in the east.|Check the Texas and New Mexico material against the split before restoring a subspecies throughout.
EUMECES ANTHRACINUS|50|Plestiodonanthracinus 32|(Baird, 1849)|Plestiodon anthracinus;G=Plestiodon|SSAR places the coal skink in Plestiodon and CM now uses that combination throughout the group.|Make only the generic change. Preserve species-level determinations across northern and southern populations.
MASTICOPHIS FLAGELLUM PICEUS|50|Masticophispiceus Masticophisflagellum 46|(Cope, 1892)|Masticophis piceus;S=piceus,I=+|SSAR and the specialist database recognize the western coachwhip at species rank. Both CM releases preserve piceus as a subspecies of flagellum.|Raise piceus to species without assuming a new subspecies. Check the Mexican record against the distribution of cingulum.
NESSIA BURTONII|50|Nessiaburtonii|Gray, 1839||The species remains recognized in Sri Lanka. The CM releases retain both the genus and spelling.|Keep the existing determination. Check diagnostic material for any specific locality question.
PSEUDEMYS TEXANA|50|Pseudemystexana 61|Baur, 1893||SSAR and the specialist account recognize the Texas cooter at species rank. The two CM releases agree.|Keep the binomial. Check original river series before making any population-level assertion.
CLEMMYS MUHLENBERGII|49|Glyptemysmuhlenbergii 57|(Schoepff, 1801)|Glyptemys muhlenbergii;G=Glyptemys|The bog turtle is placed in Glyptemys by SSAR and the specialist account. All later CM determinations agree.|Retain the species. This generic proposal does not depend on disclosing any site.
SCELOPORUS POINSETTII POINSETTII|49|Sceloporuspoinsettii 35||?|SSAR lists the nominate form but CM later omits the race on twelve entries. The Mexican series requires comparison with the other recognized forms.|Check lower-rank evidence before standardizing all entries to one form.
SCELOPORUS UNDULATUS ELONGATUS|49|Sceloporustristichus Sceloporusundulatus 35–36||?|The specialist account traces elongatus under tristichus. The Wyoming entries sit outside its stated range, while both releases use undulatus.|Separate Wyoming and the mixed Colorado Plateau populations. Recheck historical identifications before applying the split.
BOA CONSTRICTOR|48|Boaconstrictor Boaimperator||?|The modern boa species limits matter for Belize and the great majority of this group lacks usable geographic information.|Check captive origins, associated skins and dealer histories. Do not use the location of a captive animal as native provenance.
SCELOPORUS OCCIDENTALIS BISERIATUS|48|Sceloporusoccidentalis 35||?|SSAR lists biseriatus and the specialist account describes its western distribution. The Oregon material requires comparison with more northerly populations.|Keep separate lower-rank checks for California, Idaho and Oregon before applying one result.""".splitlines()


# The original account is stored once even if several comparison rows use it.
REGIONAL={'Desmognathusfuscus','Desmognathusbairdi','Desmognathuslycos','Euryceabislineata',
          'Euryceacirrigera','Plethodonmontanus','Plethodonjordani','Chelydraserpentina'}
KEYS={}
def sources(cite,existing):
    urls={v[1]:k for k,v in existing.items()}
    used={k for row in AMP+REP for k in row.split('|')[2].split() if k[0].isupper()}|REGIONAL
    for letter in 'hegd':
        for row in (BASE/('h24'+letter+'.urls')).read_text(encoding='utf8').splitlines():
            f,u=row.split('|')
            code=Path(f).stem
            k=code[4:]
            if k not in used or k in KEYS:continue
            title=(BASE/(code+'.txt')).read_text(encoding='utf8').splitlines()[0].split(' | ')[0]
            assert title.replace(' ','').replace('"','').startswith(k) and k in u.replace('-','').replace('/',''),(k,title)
            if code[3]=='a':
                g=u.split('/')[-1].replace('-',' ')
                desc='Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.'
                loc=g+', synonyms, distribution and comment'
            else:
                desc='Uetz, P. et al., eds. The Reptile Database. '+title+'.'
                loc=title+', classification, synonymy and range'
            if u not in urls:
                cite(code,desc,u,loc)
                urls[u]=code
            KEYS[k]=urls[u],loc
    assert not used-KEYS.keys(),used-KEYS.keys()
    cite('md24','Maryland Department of Natural Resources. A Key to the Amphibians and Reptiles of Maryland.',
         'https://dnr.maryland.gov/streams/Publications/HerpKeyForWeb1.pdf','pp. 36–37 and 42–43, stream salamanders')
    for code,slug,which in [('va24d','northern-dusky','Desmognathus fuscus'),('va24e','northern-two-lined','Eurycea bislineata'),
                           ('va24m','northern-gray-cheeked','Plethodon montanus')]:
        cite(code,'Virginia Herpetological Society. '+which+'.',
             'https://www.virginiaherpetologicalsociety.com/amphibians/salamanders/'+slug+'-salamander/index.php',
             'Historical versus current distribution')
    cite('pa24','Pennsylvania Fish and Boat Commission. Pennsylvania native reptile and amphibian species.',
         'https://www.pa.gov/agencies/fishandboat/conservation/species-management/reptiles-and-amphibians/pa-native-species',
         'Central Ratsnake, Pantherophis alleghaniensis')
    cite('bur24','Burbrink, F. T., M. Gehara, A. D. McKelvy & E. A. Myers (2021). Resolving spatial complexities of hybridization in the context of the gray zone of speciation in North American ratsnakes (Pantherophis obsoletus complex). Evolution.',
         'https://doi.org/10.1111/evo.14141','Figure 1, distribution and samples under the earlier names')

def links(refs,keys):
    def one(k):
        if k[0].isupper():return ' '.join(KEYS[k])
        if k[0].isdigit():return ('ss pp. ' if '–' in k else 'ss p. ')+k
        if k=='tt':return 'tt pp. 385–386, spinifera and hartwegi'
        return k
    return refs('ipt',*(one(k) for k in keys.split()))

def update(spec):
    if not spec or spec=='?':return '',{}
    name,parts=spec.split(';')
    ranks={'F':'Family','G':'Genus','S':'Species','I':'Subspecies'}
    changes={}
    for part in parts.split(','):
        k,v=part.split('=')
        changes[ranks[k]]={'-':'Species only','+':'Raised to species'}.get(v,v)
    return name,changes

def names(add,refs,NO,PRO,HOLD):
    for row in AMP+REP:
        label,n,keys,author,spec,reason,limit=row.split('|')
        target,changes=update(spec)
        status=PRO if changes else HOLD if spec else NO
        add(label,int(n),status,reason,limit,links(refs,keys),author,target,changes)

US='United States'
NORTHERN_VA={'Frederick','Clarke','Loudoun','Warren','Page','Shenandoah','Fairfax','Fauquier','Prince William',
             'Arlington','Rappahannock','Madison','Greene','Rockingham','Highland','Augusta','Bath'}
VIRGINIA_MOUNTAINS=NORTHERN_VA|{'Alleghany','Botetourt','Nelson','Giles','Montgomery','Amherst','Roanoke','Craig'}
DUSKIES=('DESMOGNATHUS FUSCUS','DESMOGNATHUS FUSCUS FUSCUS')
RATS=('ELAPHE OBSOLETA OBSOLETA','ELAPHE OBSOLETA')
def area(label,v,later):
    state,country,county=v['stateProvince'],v['country'],v['county']
    if label=='CHELYDRA SERPENTINA':
        return country=='Canada' and state=='Ontario' and later=='Chelydra serpentina'
    if label=='CERBERUS RYNCHOPS':
        return country=='Philippines' and later=='Cerberus schneiderii'
    if label=='BOA CONSTRICTOR IMPERATOR':
        return country in ('Honduras','Belize','Costa Rica') and later=='Boa imperator'
    if label=='ECHIS CARINATUS':
        return country in ('Pakistan','India') and later=='Echis carinatus'
    if country!=US:return False
    if label in DUSKIES:
        return later=='Desmognathus fuscus' and (state in ('West Virginia','Maryland') or
                                              state=='Virginia' and county in VIRGINIA_MOUNTAINS)
    if label=='EURYCEA BISLINEATA':
        return later=='Eurycea bislineata' and (state=='Maryland' or state=='Virginia' and county in NORTHERN_VA-{'Greene','Augusta','Bath','Highland','Rockingham','Madison'})
    if label in RATS:
        return state in ('Pennsylvania','West Virginia','Ohio') and later=='Pantherophis spiloides'
    if label=='PLETHODON JORDANI':
        return state=='Virginia' and county in ('Grayson','Washington','Smyth','Russell','Tazewell','Wise') and later=='Plethodon montanus'
    if label=='ASCAPHUS TRUEI':
        return state in ('Idaho','Montana') and later=='Ascaphus montanus'
    if label=='RANA PRETIOSA':
        return state in ('Montana','Idaho','Wyoming') and later=='Rana luteiventris'
    if label=='AGKISTRODON CONTORTRIX PHAEOGASTER':
        return state=='Kansas' and county in ('Miami','Douglas','Franklin','Jefferson') and later=='Agkistrodon contortrix'
    if label=='LAMPROPELTIS CALLIGASTER RHOMBOMACULATA':
        return state in ('Virginia','North Carolina','South Carolina','Georgia') and later=='Lampropeltis calligaster rhombomaculata'
    if label=='CROTALUS VIRIDIS VIRIDIS':
        return state in ('South Dakota','Montana','Oklahoma') and later=='Crotalus viridis viridis'
    if label=='AMPHIUMA MEANS':
        return state in ('Virginia','Florida','South Carolina','North Carolina','Georgia') and later=='Amphiuma means'
    if label=='DIPSOSAURUS DORSALIS DORSALIS':
        return state in ('California','Arizona','Nevada') and later=='Dipsosaurus dorsalis dorsalis'
    if label=='NERODIA FASCIATA FASCIATA':
        return state in ('Virginia','North Carolina','South Carolina') and later=='Nerodia fasciata fasciata'
    return False

def within(label,v,later,flags):
    if not area(label,v,later):return False
    if v['typeStatus'] or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    if any(x in flags for x in ('status lead','class differs','unflagged type','mixed lead')):return False
    t=' '.join(v[k] for k in ('occurrenceRemarks','identificationRemarks','organismRemarks','eventRemarks','locality'))
    if twentieth.RISK.search(t):return False
    return not any(x in t.upper() for x in ('PARENT','HATCH','INTRODUCED','TRANSPORT','AQUARIUM','PET SHOP',
        'COLONY','PURCHASE','SHIPPED','DEALER','SUPPLY','RAISED','BAIT','BREEDER','PROPAGAT','TADPOLE',
        'SUSPECT','X GLUTINOSUS','POSSIBLE CROSS','CIRRIGERA','WILDERAE','CONANTI','BAIRDI','LYCOS','ROSSIGNONII'))


def portions(current,opinion,refs,NO,PRO):
    def extend(label,keys):
        current[label]['refs'].update(links(refs,keys))
    for label in DUSKIES:
        extend(label,'md24 va24d Desmognathusfuscus Desmognathusbairdi Desmognathuslycos')
        current[label]['limit']='Include compatible Maryland, West Virginia and selected inland Virginia records. Exclude the southeastern contact areas. No genetic assignment is implied.'
    extend('EURYCEA BISLINEATA','md24 va24e Euryceabislineata Euryceacirrigera')
    extend('CHELYDRA SERPENTINA','Chelydraserpentina')
    current['CHELYDRA SERPENTINA']['why']='The specialist range includes Ontario and the United States. Both CM releases retain serpentina for this localized subset.'
    current['CHELYDRA SERPENTINA']['limit']='Exclude the southern material called rossignonii and the unlocalized series. Do not infer a lower rank.'
    def part(label,keys,author,spec,reason,limit):
        assert label not in current
        target,changes=update(spec)
        current[label]=opinion(PRO if changes else NO,reason,limit,links(refs,keys),author,target,changes)
    for label in RATS:
        lower=',I=-' if label=='ELAPHE OBSOLETA OBSOLETA' else ''
        part(label,'48–49 bur24 pa24 Pantherophisalleghaniensis','(Holbrook, 1836)',
             'Pantherophis alleghaniensis;G=Pantherophis,S=alleghaniensis'+lower,
             'Use the central ratsnake name in SSAR and the Pennsylvania list. Burbrink and colleagues map this lineage as spiloides, the later CM determination in this subset.',
             'Restricted to Pennsylvania, Ohio and West Virginia records explicitly called spiloides. Do not translate the alternatives or assume an older use of alleghaniensis has the same meaning.')
    part('PLETHODON JORDANI','19 Plethodonmontanus Plethodonjordani va24m','Highton & Peabody, 2000',
         'Plethodon montanus;S=montanus',
         'The later Virginia determinations agree with the northern gray-cheeked species of the Valley and Ridge and Blue Ridge. The restricted jordani account excludes Virginia.',
         'Apply only to the selected southwestern counties. Check original stations and diagnostic characters before adopting a new determination.')
    part('ASCAPHUS TRUEI','3 Ascaphusmontanus Ascaphustruei','Mittleman & Myers, 1949','Ascaphus montanus;S=montanus',
         'Montana and Idaho determinations now called montanus agree with the inland tailed frog treatment.',
         'Keep Pacific drainage material and ambiguous collection sites apart.')
    part('RANA PRETIOSA','9 Ranapretiosa Ranaluteiventris','Thompson, 1913','Rana luteiventris;S=luteiventris',
         'The Rocky Mountain records agree with the later Columbia spotted frog determination. Frost restricts pretiosa to the Pacific region.',
         'Exclude Washington and Oregon. No assignment follows from the historical broad use of pretiosa by itself.')
    part('AMPHIUMA MEANS','11 Amphiumameans','Garden, 1821','',
         'The eastern series lies within the coastal range, with consistent two-toed amphiuma determinations.',
         'Retain the binomial without extending the comparison to Mississippi or Alabama.')
    part('AGKISTRODON CONTORTRIX PHAEOGASTER','38 Agkistrodoncontortrix Agkistrodonlaticinctus','(Linnaeus, 1766)',
         'Agkistrodon contortrix;I=-','The eastern Kansas subset agrees with the later CM binomial. SSAR and the specialist account omit the historical subspecies.',
         'Leave central Kansas and imprecise records out. Do not infer ancestry or exclude admixture from county alone.')
    part('LAMPROPELTIS CALLIGASTER RHOMBOMACULATA','44–45 Lampropeltisrhombomaculata Lampropeltisoccipitolineata','(Holbrook, 1840)',
         'Lampropeltis rhombomaculata;S=rhombomaculata,I=+','The eastern mole kingsnake is treated at species rank in SSAR. CM retains the earlier combination.',
         'Raise the named form only for the consistent eastern series. Leave Florida, Mississippi and unlocalized material open.')
    part('CROTALUS VIRIDIS VIRIDIS','41 Crotalusviridis','(Rafinesque, 1818)','Crotalus viridis;I=-',
         'The selected plains records have consistent determinations within the modern range. SSAR lists the species without geographic races.',
         'Omit the southwestern series. Do not infer species limits elsewhere in the complex.')
    part('DIPSOSAURUS DORSALIS DORSALIS','27 Dipsosaurusdorsalis','(Baird & Girard, 1852)','',
         'Both CM releases and the specialist account retain the nominate form. SSAR flags it as legacy usage.',
         'This is a comparison of the recorded name for southwestern US material. Leave Mexican and unlocalized records apart.')
    part('NERODIA FASCIATA FASCIATA','47 Nerodiafasciata','(Linnaeus, 1766)','',
         'The Atlantic series agrees in both releases with a subspecies recognized by SSAR.',
         'Limit the comparison to Virginia and the Carolinas. Southern and western assignments require separate review.')
    part('CERBERUS RYNCHOPS','Cerberusrynchops Cerberusschneiderii','(Schlegel, 1837)',
         'Cerberus schneiderii;F=Homalopsidae,S=schneiderii',
         'The Philippine series falls within the restricted schneiderii treatment and is now catalogued under that name. The family is Homalopsidae.',
         'Do not apply this species change to Thailand. Check the original material for diagnostic scalation.')
    part('BOA CONSTRICTOR IMPERATOR','Boaimperator Boaconstrictor','Daudin, 1803','Boa imperator;S=imperator,I=+',
         'The restricted Central American comparison agrees with the later use of imperator as a species.',
         'Omit Mexican, unlocalized and genus-only entries. Do not infer a subspecies or a captive pedigree.')
    part('ECHIS CARINATUS','Echiscarinatus','(Schneider, 1801)','',
         'Both releases retain carinatus for these Indian and Pakistani entries within the specialist range.',
         'No lower rank is assigned. Keep the African determinations separate.')
    return current

HOLDS={'107285':('ELAPHE GUTTATA','Pantherophis emoryi'),
       '123209':('ELAPHE GUTTATA','Pantherophis obsoletus')}

def cases(item,opinion,refs,HOLD):
    for c,text in [('107285','CM now identifies LLH 382 from New Mexico as emoryi. Check the 1975 determination and scale characters before choosing a species.'),
                   ('123209','The later record uses obsoletus for the disarticulated Oklahoma skeleton. CM records laboratory maintenance. Check the original label and preparation association.')]:
        src=links(refs,'Pantherophisguttatus Pantherophisobsoletus 48–49')
        item(c,'Identification conflict',text,src,specific=opinion(HOLD,'Keep this animal outside the corn snake change.',
             'The later determination conflicts with applying guttatus to this record.',src))
    for c,tag in [(90808,11201),(90816,12070),(90846,11786)]:
        determination=('Addison Wynn’s 2024 determination supplies a named comparison.' if c!=90846 else
                       'No determiner or identification date is given here. Do not import Wynn’s attribution from other Hahn numbers.')
        item(c,'Voucher comparison',f'CM now lists DEH {tag} as Pseudoindotyphlops porrectus. '+determination+' Check the Hahn tag and diagnosis before replacing the original open identification.',
             links(refs,'Pseudoindotyphlopsporrectus'))
    item('90657','Voucher comparison','The later determination for the 1971 Hahn specimen DEH 7809 is Ramphotyphlops cumingii, attributed to Addison Wynn in 2024. Check the determination slip before replacing the generic identification.',
         links(refs,'Ramphotyphlopscumingii'))
    item('119046','Voucher comparison','The later catalogue identifies PSF 3125 from Madagascar as Mantidactylus sp. That country fits the modern genus. Confirm the field determination before replacing the original placeholder.',
         links(refs,'Mantidactylus'))
    for c,tag,day in [(27140,275,4),(27168,301,7)]:
        item(c,'Voucher comparison',f'CM now uses Rana capito for GLO {tag} collected on {day} June 1947. The two Florida entries are three days apart. Confirm the species on the original record before updating the genus under the Lithobates treatment.',
             links(refs,'Lithobatescapito'))

