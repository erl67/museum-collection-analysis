"""H026. Name-level decisions and bounded geographic comparisons."""
from names24 import update
from names25 import BASE
from pathlib import Path

# Key is the accepted taxon compared. Author is left empty where the assessment
# concerns competing identifications. Only provide an authority at the rank reviewed.
REPTILES={
    "Geophis/sartorii": "Cope, 1863", "Anolis/chlorocyanus": "Duméril & Bibron, 1837",
    "Anolis/callainus": "Köhler & Hedges, 2020",
    "Agkistrodon/contortrix": "(Linnaeus, 1766)",
    "Agkistrodon/laticinctus": "Gloyd & Conant, 1934",
    "Ameiva/ameiva": "(Linnaeus, 1758)",
    "Ameiva/praesignis": "(Baird & Girard, 1852)",
    "Ameivula/abalosi": "(Cabrera, 2012)",
    "Ameivula/ocellifera": "(Spix, 1825)",
    "Anguis/fragilis": "Linnaeus, 1758",
    "Anolis/auratus": "Daudin, 1802",
    "Anolis/cybotes": "Cope, 1863",
    "Anolis/distichus": "Cope, 1861",
    "Anolis/planiceps": "Troschel, 1848",
    "Anolis/sagrei": "Duméril & Bibron, 1837",
    "Anolis/scriptus": "Garman, 1887",
    "Apalone/mutica": "(Lesueur, 1827)",
    "Aspidoscelis/neomexicanus": "(Lowe & Zweifel, 1952)",
    "Aspidoscelis/tigris": "(Baird & Girard, 1852)",
    "Bitis/caudalis": "(Smith, 1839)",
    "Boa/constrictor": "Linnaeus, 1758",
    "Bothriechis/nigroadspersus": "(Steindachner, 1870)",
    "Bothriechis/schlegelii": "(Berthold, 1846)",
    "Bronchocela/cristatella": "(Kuhl, 1820)",
    "Carphophis/amoenus": "(Say, 1825)",
    "Causus/maculatus": "(Hallowell, 1842)",
    "Chalcides/striatus": "(Cuvier, 1829)",
    "Chondrodactylus/angulifer": "Peters, 1870",
    "Chondrodactylus/bibronii": "(Smith, 1846)",
    "Chondrodactylus/turneri": "(Gray, 1864)",
    "Chrysopelea/ornata": "(Shaw, 1802)",
    "Chrysopelea/paradisi": "Boie, 1827",
    "Cnemidophorus/murinus": "(Laurenti, 1768)",
    "Cnemidophorus/ruatanus": "Barbour, 1928",
    "Coleonyx/brevis": "Stejneger, 1893",
    "Coleonyx/variegatus": "(Baird, 1858)",
    "Coluber/constrictor": "Linnaeus, 1758",
    "Coniophanes/fissidens": "(Günther, 1858)",
    "Corytophanes/hernandesii": "(Deppe, 1830)",
    "Crotalus/cerastes": "Hallowell, 1854",
    "Crotalus/cerberus": "(Coues, 1875)",
    "Crotalus/durissus": "Linnaeus, 1758",
    "Crotaphytus/collaris": "(Say, 1822)",
    "Ctenosaura/similis": "(Gray, 1831)",
    "Deirochelys/reticularia": "(Latreille, 1801)",
    "Dendrelaphis/caudolineatus": "(Gray, 1834)",
    "Dendrelaphis/levitoni": "Van Rooijen & Vogel, 2012",
    "Dendrelaphis/philippinensis": "(Günther, 1879)",
    "Dermatemys/mawii": "Gray, 1847",
    "Diadophis/punctatus": "(Linnaeus, 1766)",
    "Dravidogecko/anamallensis": "(Günther, 1875)",
    "Drymarchon/couperi": "(Holbrook, 1842)",
    "Elgaria/multicarinata": "(Blainville, 1835)",
    "Gonatodes/humeralis": "(Guichenot, 1855)",
    "Gyalopion/canum": "(Cope, 1860)",
    "Hemidactylus/coalescens": "Wagner, Leaché & Fujita, 2014",
    "Hemidactylus/eniangii": "Wagner, Leaché & Fujita, 2014",
    "Hemidactylus/turcicus": "(Linnaeus, 1758)",
    "Hemorrhois/hippocrepis": "(Linnaeus, 1758)",
    "Homonota/horrida": "(Burmeister, 1861)",
    "Homonota/underwoodi": "Kluge, 1964",
    "Iguana/iguana": "(Linnaeus, 1758)",
    "Imantodes/cenchoa": "(Linnaeus, 1758)",
    "Kinosternon/durangoense": "Iverson, 1979",
    "Kinosternon/flavescens": "(Agassiz, 1857)",
    "Kinosternon/scorpioides": "(Linnaeus, 1766)",
    "Lampropeltis/triangulum": "(Lacépède, 1789)",
    "Leiocephalus/cubensis": "(Gray, 1840)",
    "Mesalina/olivieri": "(Audouin, 1829)",
    "Micrurus/fulvius": "(Linnaeus, 1766)",
    "Mochlus/sundevallii": "(Smith, 1849)",
    "Nerodia/floridana": "(Goff, 1936)",
    "Oxybelis/aeneus": "(Wagler, 1824)",
    "Oxyrhopus/rhombifer": "Duméril, Bibron & Duméril, 1854",
    "Phrynosoma/platyrhinos": "Girard, 1852",
    "Phrynosoma/solare": "Gray, 1845",
    "Phyllodactylus/martini": "Lidth De Jeude, 1887",
    "Plestiodon/gilberti": "(Van Denburgh, 1896)",
    "Plestiodon/skiltonianus": "Baird & Girard, 1852",
    "Podarcis/muralis": "(Laurenti, 1768)",
    "Polychrus/auduboni": "(Hallowell, 1845)",
    "Polychrus/marmoratus": "(Linnaeus, 1758)",
    "Python/bivittatus": "Kuhl, 1820",
    "Python/molurus": "(Linnaeus, 1758)",
    "Quedenfeldtia/trachyblepharus": "(Boettger, 1874)",
    "Rena/dulcis": "Baird & Girard, 1853",
    "Rena/humilis": "Baird & Girard, 1853",
    "Rhadinaea/flavilata": "(Cope, 1871)",
    "Saara/hardwickii": "(Gray, 1827)",
    "Salvadora/hexalepis": "(Cope, 1867)",
    "Sceloporus/grammicus": "Wiegmann, 1828",
    "Sceloporus/oberon": "Smith & Brown, 1941",
    "Sceloporus/undulatus": "(Bosc & Daudin, 1801)",
    "Sceloporus/woodi": "Stejneger, 1918",
    "Sistrurus/miliarius": "(Linnaeus, 1766)",
    "Sphaerodactylus/notatus": "(Baird, 1859)",
    "Spilotes/pullatus": "(Linnaeus, 1758)",
    "Staurotypus/triporcatus": "(Wiegmann, 1828)",
    "Tantilla/hobartsmithi": "Taylor, 1937",
    "Thamnophis/proximus": "(Say, 1823)",
    "Thamnophis/rufipunctatus": "(Cope, 1875)",
    "Toxicodryas/blandingii": "(Hallowell, 1844)",
    "Trachylepis/affinis": "(Gray, 1839)",
    "Trioceros/ellioti": "(Günther, 1895)",
    "Trioceros/hoehnelii": "(Steindachner, 1891)",
    "Trioceros/jacksonii": "(Boulenger, 1896)",
    "Tropidurus/catalanensis": "Gudynas & Skuk, 1983",
    "Tropidurus/torquatus": "(Wied-Neuwied, 1820)",
    "Tupinambis/teguixin": "(Linnaeus, 1758)",
    "Uma/notata": "Baird, 1858",
    "Varanus/niloticus": "(Linnaeus, 1766)",
    "Xantusia/riversiana": "Cope, 1883",
    "Aspidoscelis/scalaris": "(Cope, 1892)",
    "Stenorrhina/freminvillei": "(Duméril, Bibron & Duméril, 1854)",
    "Sceloporus/magister": "Hallowell, 1854",
    "Cnemidophorus/lemniscatus": "(Linnaeus, 1758)",
    "Urosaurus/nigricauda": "(Cope, 1864)",
    "Cnemidophorus/ruthveni": "Burt, 1935",
    "Nessia/monodactyla": "(Gray, 1839)",
    "Sceloporus/bimaculosus": "Phelan & Brattstrom, 1955",
    "Mastigodryas/dorsalis": "(Bocourt, 1890)",
    "Dendrelaphis/luzonensis": "",
    "Hemidactylus/fasciatus": "",
    "Trachylepis/gonwouoi": "",
    "Actinemys/marmorata": "(Baird & Girard, 1852)"
}
NAMES="""UMA NOTATA|29|Umanotata 36||SSAR and the specialist list retain notata for the Colorado Desert fringe-toed lizard. The later CM determination agrees.|Retain the binomial without assigning a dune system to records lacking origins.
HYLA ANDERSONII|31|Dryophytesandersonii 3|Dryophytes andersonii;G=Dryophytes|Frost and SSAR place the Pine Barrens treefrog in Dryophytes. The New Jersey series falls within its northern population.|Retain the epithet despite continued use of Hyla at CM. Leave the record without provenance geographically unassigned.
Hyla versicolor|31|Dryophytesversicolor Dryophyteschrysoscelis 4|?|The Virginia series now carries alternatives for both gray treefrogs. The working lists place both in Dryophytes.|Preserve the alternatives. Calls, ploidy or associated genetic evidence would distinguish them more reliably than color.
HYLA CHRYSOSCELIS|29|Dryophyteschrysoscelis Dryophytesversicolor 4|?|The later record combines Cope’s and common gray treefrogs as alternatives. SSAR separates both within Dryophytes.|Keep both possible species until a call, cytological record or genetic association is recovered.
AMBYSTOMA ANNULATUM|30|Ambystomaannulatum 10||The Arkansas and Missouri series lies within the Ozark range of the ringed salamander. CM and both lists agree.|Retain the species. Check the pale bands on doubtful juveniles.
Ambystoma maculatum|30|Ambystomamaculatum 10||Virginia is inside the range of the spotted salamander retained by SSAR, Frost and both CM exports.|Keep this mixed-case determination distinct from other catalogue groups.
Ambystoma opacum|24|Ambystomaopacum 11||Both CM releases use the accepted marbled salamander name for the Virginia series.|The comparison is at species level. No population assignment follows.
AMBYSTOMA MABEEI|22|Ambystomamabeei 10||The Virginia and Carolina coastal plain material agrees with the species recognized by Frost and SSAR.|Keep the name and check larval characters independently for early stages.
ANEIDES LUGUBRIS LUGUBRIS|30|Aneideslugubris 11|Aneides lugubris;I=-|SSAR and Frost list the arboreal salamander as a species. The California records include Monterey, Marin and Mendocino.|Use the binomial for this comparison. Preserve CM’s repeated ending in both original releases.
ANEIDES LUGUBRIS|25|Aneideslugubris 11||The original binomial already agrees with the current treatment of the California arboreal salamander.|The later CM addition of the nominate ending does not require changing the original rank.
BATRACHOSEPS ATTENUATUS ATTENUATUS|31|Batrachosepsattenuatus 11|?|Frost limits the coastal range to northern and central California and Oregon, with introductions near Seattle. Much of this series is south of the indicated coastal limit.|Compare the Monterey and Santa Barbara vouchers with the local slender salamanders. Retain the locality warning on CM 10968.
BATRACHOSEPS MAJOR|27|Batrachosepsmajor 12||Frost and SSAR accept major for the southern California slender salamander. CM keeps the binomial.|Do not infer either of SSAR’s subspecies from the state.
PLETHODON DORSALIS|26|Plethodondorsalis 18||The Indiana, Illinois, Kentucky and Tennessee series retains the northern zigzag salamander name in both releases. Frost and SSAR recognize it.|Preserve species rank. Recheck the range boundary with other zigzag salamanders before assigning a population.
PLETHODON GROBMANI|24|Plethodongrobmani 18||SSAR retains grobmani while discussing the conflicting slimy salamander treatments in Alabama. Frost accepts it in the southeastern coastal plain.|Keep the existing name under that treatment. Check contact with related populations before treating Butler County as genetically uniform.
TYPHLOTRITON SPELAEUS|29|Euryceaspelaea Euryceanerea Euryceabraggi|?|The catalogue now uses Eurycea spelaea throughout, but Frost separates three grotto salamanders within this Ozark region.|Check caves and drainage boundaries in Arkansas, Missouri and Oklahoma before choosing an epithet.
BUFO BOREAS HALOPHILUS|28|Anaxyrusboreas 1–2|Anaxyrus boreas;G=Anaxyrus,I=-|Frost places boreas in Anaxyrus. SSAR discusses conflicting genetic evidence for the traditional California form and uses a species treatment.|Use the broader name for comparison and retain the original halophilus determination in history. Do not infer genetic membership.
ELEUTHERODACTYLUS CYSTIGNATHOIDES CAMPI|27|Eleutherodactyluscampi Eleutherodactyluscystignathoides 4|Eleutherodactylus campi;S=campi,I=+|Frost and SSAR treat campi as a species. The Texas vouchers fit campi and lie outside the Mexican range given for cystignathoides.|Raise the named form only. Do not treat introduced Texas populations as native.
ELEUTHERODACTYLUS BUFONIFORMIS|30|Strabomantisbufoniformis|Strabomantis bufoniformis;F=Craugastoridae,G=Strabomantis|Frost places this Panamanian frog in Strabomantis within Craugastoridae. CM also transferred the genus.|Retain bufoniformis. The family follows the adopted classification.
ELEUTHERODACTYLUS RIDENS|29|Pristimantisridens|Pristimantis ridens;F=Craugastoridae,G=Pristimantis|The Panamanian rainfrog appears in Pristimantis in the later catalogue. Frost places that genus in Craugastoridae.|Update genus and family together. Do not extrapolate to other former Eleutherodactylus.
ELEUTHERODACTYLUS LUTEOLUS|25|Eleutherodactylusluteolus||Frost retains the forest frog of western Jamaica in Eleutherodactylus. Both CM determinations agree.|Retain the species without inferring a precise forest or elevation.
HYLA LABIALIS|28|Dendropsophusmolitor|?|The Cundinamarca material fits the region of Frost’s molitor account. CM uses Dendropsophus labialis. The account discusses the renewed dispute over the identity of molitor in 2025.|Compare the competing name applications against the types before changing the epithet. The generic transfer alone does not resolve priority.
HYLA AVIVOCA|25|Dryophytesavivoca 4|Dryophytes avivoca;G=Dryophytes|SSAR and Frost place the bird-voiced treefrog in Dryophytes. Alabama and Louisiana are within the southeastern range.|Keep the original species rank without choosing between named forms.
RANA VAILLANTI|30|Lithobatesvaillanti|Lithobates vaillanti;G=Lithobates|The working list places vaillanti in Lithobates. Belize and Honduras are within the documented Central American range.|Transfer the genus only. Separate the Ecuador records because Frost flags Ecuadorian occurrence as controversial.
PSEUDACRIS ORNATA|26|Pseudacrisornata 8||Both lists retain ornata for the southeastern coastal plain chorus frog. The Florida and South Carolina series agrees.|No change of genus or additional rank is indicated.
PSEUDOPALUDICOLA MYSTACALIS|31|Pseudopaludicolamystacalis|?|Frost gives an eastern Paraguayan distribution. The CM series includes Presidente Hayes and Ñeembucú as well as Brazilian vouchers.|Verify the Paraguayan stations and toe morphology before applying the Brazilian species concept throughout.
PSEUDOPALUDICOLA TERNETZI|26|Pseudopaludicolaternetzi||Both Amambay and Concepción are explicitly included by Frost for ternetzi. Both catalogue releases use the same binomial.|Retain ternetzi as distinct. Do not extend this treatment to the older mystacalis material.
LEPTODACTYLUS LATINASUS|26|Leptodactyluslatinasus||The Paraguay and Uruguay series fits the Chaco and southern distribution in Frost. The later binomial agrees.|Retain latinasus at species rank. Calls or vouchers would be needed to distinguish similar small frogs.
LEPTODACTYLUS BOLIVIANUS|28|Leptodactylusbolivianus Leptodactylusinsularum|?|The older use includes lowland Panama, which Frost assigns to the range of insularum, alongside Amazonian records compatible with bolivianus.|Check the Panamanian and Venezuelan determinations against the revision. Retain the Amazonian material separately.
LEPTODACTYLUS PENTADACTYLUS|28|Leptodactyluspentadactylus Leptodactylussavagei|?|The older label combines Central and South American animals. The range of savagei includes Costa Rica whereas pentadactylus is Amazonian.|Compare skin pattern and adult proportions before allocating the former broad species.
LIMNONECTES VITTIGER|26|Fejervaryavittigera|Fejervarya vittigera;G=Fejervarya,S=vittigera|The Philippine endemic is accepted as Fejervarya vittigera. Both the new combination and its ending agree with CM for Luzon and Marinduque.|Change the genus and spelling together. Keep the species distinct from the historical limnocharis series.
Dendropsophus leali|26|Dendropsophusleali||The Peruvian series already uses the combination recognized by Frost for the Amazonian treefrog. CM retains leali.|Do not merge this original spelling group into older Hyla material.
SPHAENORHYNCHUS LACTEUS|27|Sphaenorhynchuslacteus||The Suriname and Colombian series uses the current binomial for this northern South American treefrog.|Retain the species and check any future reidentifications by basin.
HOPLOBATRACHUS OCCIPITALIS|26|Hoplobatrachusoccipitalis||Frost retains the African tiger frog in Hoplobatrachus. Senegal and Nigeria fall in its West African range.|Retain the specific identification. No Asian names are inferred from generic placement.
PTYCHADENA OXYRHYNCHUS|27|Ptychadenaoxyrhynchus||Both CM releases retain the name accepted by Frost for the African savanna frog, including Angola.|Do not assign narrower populations from a widespread nominal species.
OSTEOPILUS BRUNNEUS|24|Osteopilusocellatus|Osteopilus ocellatus;S=ocellatus|Frost explicitly traces the earlier Jamaican use of brunneus to the name now treated as ocellatus after Lavilla and colleagues. CM agrees.|Update the epithet as a nomenclatural decision for this Jamaican series.
PSEUDIS PARADOXA|24|Pseudisparadoxa Pseudisplatensis|?|CM separates the Paraguayan frogs as platensis. Frost recognizes both species and places platensis in Paraguay.|Keep the northern records separate from this proposed split. Check drainage and characters for the Paraguayan material.
TOMOPTERNA CRYPTOTIS|24|Tomopternacryptotis|?|The current cryptotis range includes northern Namibia. The older series extends into Karas well to the south.|Compare calls, feet and tympanum with other sand frogs before assigning the southern series.
HYALINOBATRACHIUM FLEISCHMANNI|26|Hyalinobatrachiumfleischmanni|?|Frost narrows the range to northern Central America through central Costa Rica. Several CM determinations are from Panama.|Revisit the southern glassfrogs using voucher pigmentation and call records.
DENDROBATES AURATUS|23|Dendrobatesauratus||Frost keeps auratus within Dendrobates and includes Panama and Costa Rica. Both CM releases agree.|Keep the species name without inferring a color population.
DENDROBATES PUMILIO|23|Oophagapumilio|Oophaga pumilio;G=Oophaga|Frost and the later catalogue place the Costa Rican strawberry poison frog in Oophaga.|Transfer genus only. No color morph is assigned.
RANA TEMPORARIA|23|Ranatemporaria|?|Frost excludes northwestern Iberia from the range. CM still applies temporaria to the Galician entries as well as northern European material.|Check the Spanish localities and competing Iberian species before applying the binomial throughout.
TRITURUS PYGMAEUS|23|Trituruspygmaeus||The Spanish pygmy marbled newts are already filed at the accepted species rank in Triturus.|Retain that rank and check hybrid-zone records independently.
ADENOMERA HYLAEDACTYLA|22|Adenomerahylaedactyla||Frost retains this nominal Amazonian species in Adenomera. The later museum record agrees.|The name is compared broadly. Calls and voucher associations are needed to identify individual lineages.
AGALYCHNIS CALLIDRYAS|22|Agalychniscallidryas|?|The distribution now starts in Honduras under Frost’s treatment. The older series includes Belize as well as Panama and Colombia.|Check the Cayo population separately against the northern split before changing any epithet.
AGALYCHNIS MORELETII|22|Agalychnismoreletii|Agalychnis moreletii;F=Phyllomedusidae|Frost recognizes moreletii in Phyllomedusidae for the Guatemalan and Mexican series. The CM binomial agrees.|Use the working family without altering either part of the species name.
BOLITOGLOSSA YUCATANA|22|Bolitoglossayucatana||Frost retains this Mexican peninsula salamander in Bolitoglossa. The later export agrees.|Keep yucatana without inferring any subdivision.
ALYTES OBSTETRICANS BOSCAI|24|Alytesobstetricans|?|Frost documents use of boscai within obstetricans and a changing delimitation of the Iberian populations. CM retains the trinomial.|Trace each Spanish station against the lineage treatment before accepting or suppressing the named form.
PYTHON MOLURUS|32|Pythonmolurus Pythonbivittatus||The checklist distinguishes the Indian and Burmese pythons. The later catalogue keeps molurus for all but one record.|Keep the filed name at species level where both records agree. Unknown origins cannot establish a wild population.
TROPIDURUS TORQUATUS|32|Tropidurustorquatus Tropiduruscatalanensis|?|The later names are divided and Bolivia accounts for most of this older torquatus series. The restricted range account calls the Bolivian application into question.|Check individual locality, dorsal scales and color pattern before adopting a narrower species.
ANOLIS AURATUS|31|Anolisauratus anold|Anolis auratus;F=Anolidae|The specialist account places the grass anole in Anolidae. Panama and northern South America agree with that species.|Update family only where CM retains the species. Keep the four Bolivian genus-only determinations separate.
ANOLIS SAGREI|31|Anolissagrei anold|Anolis sagrei;F=Anolidae|The working classification uses Anolidae for the brown anole. Both catalogue releases agree at species rank.|Retain sagrei across native and introduced material. No subspecies is assigned.
CARPHOPHIS AMOENUS|31|Carphophisamoenus 38||The eastern wormsnake is retained by SSAR and the specialist account. Virginia and West Virginia fit that species.|Do not choose a geographic race where the label stops at species.
CNEMIDOPHORUS OCELLIFER|31|Ameivulaabalosi Ameivulaocellifera|?|The later series divides between abalosi in Paraguay and ocellifera in Brazil. Both species are now in Ameivula.|Check diagnostic scales before substituting abalosi for the historical name. Treat the Brazilian series separately.
COLEONYX VARIEGATUS VARIEGATUS|31|Coleonyxvariegatus 27||SSAR and the specialist account retain the desert subspecies within the western banded gecko. Some later records drop the repeated ending.|Retain the original rank. Species-only later entries do not independently confirm the race.
CROTALUS CERASTES|31|Crotaluscerastes 40||Both sources accept the sidewinder at species rank. The later catalogue agrees.|Keep cerastes without allocating a race to material without locality.
CROTALUS DURISSUS TERRIFICUS|31|Crotalusdurissus|?|The specialist treatment distinguishes terrificus from other South American forms. The old label includes Venezuela as well as Bolivia and CM drops the ending for part of the group.|Check each locality against the northern and southern forms before retaining the subspecies.
CROTAPHYTUS COLLARIS FUSCUS|31|Crotaphytuscollaris 27|?|The specialist account lists fuscus while SSAR uses the species alone. The Mexican and New Mexican determinations differ in retained rank.|Check race boundaries and the original color notes before choosing a uniform rank.
Cnemidophorus ruatanus|31|Cnemidophorusruatanus||The specialist account retains ruatanus for Honduran island whiptails. The two catalogue names agree.|Retain the original species spelling without assigning a population from the name.
CAUSUS MACULATUS|30|Caususmaculatus||Ghana and Cameroon fit the African range of the spotted night adder. The checklist and both museum releases agree.|Keep the filed species. Check head markings if a second identification appears.
CHAMAELEO HOHNELII|30|Trioceroshoehnelii|Trioceros hoehnelii;G=Trioceros,S=hoehnelii|The accepted East African chameleon is Trioceros hoehnelii. CM now agrees in genus and in the spelling of the patronym.|Change both name components. Kenyan records support the comparison without supplying provenance for the others.
CHAMAELEO JACKSONII|29|Triocerosjacksonii|Trioceros jacksonii;G=Trioceros|The specialist list and CM now place Jackson’s chameleon in Trioceros. The original epithet is retained.|No geographic form is proposed for the largely unlocalized series.
HOMONOTA UNDERWOODI|30|Homonotaunderwoodi||The Argentine series retains the gecko name underwoodi in both exports. The specialist account recognizes it in Homonota.|Maintain the nominal species independently of horrida.
MICRURUS FULVIUS FULVIUS|30|Micrurusfulvius 47|Micrurus fulvius;I=-|The Florida, Georgia and South Carolina series agrees with the eastern coralsnake. SSAR and CM now list it without a nominate ending.|Use the species name. Do not assign a locality or infer a western taxon for the entries lacking origins.
OXYBELIS AENEUS AENEUS|30|Oxybelisaeneus|?|The specialist treatment limits aeneus to the Amazon basin. Removing the final epithet as CM did leaves the identity of non-Amazonian vine snakes open.|Review the drainage and head scalation before translating the older race.
PHRYNOSOMA PLATYRHINOS CALIDIARUM|30|Phrynosomaplatyrhinos 31|Phrynosoma platyrhinos;I=-|SSAR treats the desert horned lizard at species rank. The specialist account gives no separate calidiarum entry among accepted subspecies.|Preserve the historic form in the original data and compare at species level. CM still uses the trinomial.
PHRYNOSOMA SOLARE|30|Phrynosomasolare 31||The regal horned lizard is recognized in both treatments. Arizona is within its range.|Retain the existing species and leave unknown origins blank.
ACTINEMYS MARMORATA|29|t201–202||The turtle checklist retains Actinemys marmorata for the northwestern pond turtle. Oregon fits this treatment and CM retains the binomial.|Keep the filed species. Missing provenance cannot exclude a southern origin.
ANOLIS CHRYSOLEPIS PLANICEPS|29|Anolisplaniceps anold|?|CM raises planiceps to species. The specialist range emphasizes eastern Venezuela and Guyana while several records come from the north-central Venezuelan coast.|Verify coastal populations before applying the split throughout. The working family is Anolidae.
CNEMIDOPHORUS TIGRIS SEPTENTRIONALIS|29|Aspidoscelistigris 26|Aspidoscelis tigris septentrionalis;G=Aspidoscelis|The Colorado and Utah plateau form is retained under Aspidoscelis by both lists and the later catalogue.|Update genus only. Retain the subspecies as a traditional identification.
DENDRELAPHIS CAUDOLINEATUS|29|Dendrelaphiscaudolineatus Dendrelaphislevitoni Dendrelaphisphilippinensis Dendrelaphisluzonensis|?|CM separates the old Philippine series into three species. The Balabac, Mindanao and Luzon records follow different island treatments.|Check voucher pattern and counts before treating an island name alone as diagnostic.
DERMATEMYS MAWII|29|Dermatemysmawii Staurotypustriporcatus t128–129||The turtle checklist retains mawii for the Central American river turtle. Most later determinations agree with the Mexican series.|Keep the species apart from the Sibun River record now assigned to a different family.
SCELOPORUS OBERON|29|Sceloporusoberon||The specialist account accepts oberon in Nuevo León and Coahuila. CM retains the binomial.|The Chihuahua voucher needs independent review. Do not extend the range from its label.
SCELOPORUS UNDULATUS|29|Sceloporusundulatus 35–36|?|The old fence lizard name covers western material including Oklahoma. SSAR separates several species in this complex.|Recover provenance and check western specimens against the current split before retaining undulatus throughout.
SPILOTES PULLATUS MEXICANUS|29|Spilotespullatus|Spilotes pullatus;I=-|The specialist account uses pullatus without an accepted mexicanus subspecies. The later CM identification agrees throughout this Mesoamerican series.|Compare at species level and keep the named form in the original record.
THAMNOPHIS RUFIPUNCTATUS|29|Thamnophisrufipunctatus 53||The Arizona and New Mexico narrow-headed gartersnakes agree with the restricted species recognized by both lists.|Retain the species without extending the treatment into Mexican populations.
THAMNOPHIS SP|29|53–54||Both releases identify gartersnakes only to Thamnophis. SSAR retains the genus.|Leave the species undetermined. Origin alone is insufficient to supply an epithet.
ACRIS SP|28|Acris||Both CM releases identify these cricket frogs only to Acris. Frost retains that genus.|Keep the identification at genus. Alabama and Florida do not identify individual species.
AGKISTRODON CONTORTRIX|28|Agkistrodoncontortrix Agkistrodonlaticinctus 38||The Virginia records agree with the eastern copperhead. The working lists distinguish laticinctus farther west.|Retain the original binomial where CM agrees. No origin is inferred for unlocalized material.
ANOLIS DISTICHUS DOMINICENSIS|28|Anolisdistichus anold w15Anolisaurifer|Anolis distichus dominicensis;F=Anolidae|The specialist account retains dominicensis within distichus. CM now uses a binomial for the Haitian series.|Apply Anolidae only and preserve the original subspecies under the working treatment. Record CM’s species-level alternative.
DRYMARCHON CORAIS COUPERI|28|Drymarchoncouperi 41–42|?|The eastern indigo snake is treated as a species. CM now retains the genus alone for more than half the records.|Consider species rank only for material with a documented eastern identification.
ELGARIA MULTICARINATA|28|Elgariamulticarinata 28||The southern alligator lizard remains in Elgaria. California records and the later catalogue support the filed binomial.|Do not allocate a subspecies without locality and scale data.
MESALINA OLIVIERI OLIVIERI|28|Mesalinaolivieri||The specialist account lists the nominate form for the North African lizard, and CM retains it in Tunisia and Morocco.|Keep the original race. Verify local variation before subdividing it.
PACHYDACTYLUS BIBRONII|28|Chondrodactylusbibronii Chondrodactylusturneri|?|The revised Chondrodactylus treatment distinguishes turneri from bibronii and CM records both among these geckos.|Check Namibian origins and tubercle characters before settling the species.
PHYLLODACTYLUS MARTINI|28|Phyllodactylusmartini|Phyllodactylus martini;F=Phyllodactylidae|The specialist treatment places this gecko of Curaçao and Bonaire in Phyllodactylidae. Both releases retain martini.|Replace the broader Gekkonidae placement only.
POLYCHRUS MARMORATUS|28|Polychrusmarmoratus Polychrusauduboni|?|Suriname fits the more restricted marmoratus treatment. CM separates some northern coastal and island material as auduboni.|Check each source population and original determination before adopting a split.
SCELOPORUS GRAMMICUS DISPARILIS|28|Sceloporusgrammicus||The specialist account lists disparilis within grammicus and CM retains that form on both sides of the Mexico–Texas border.|Keep the named subspecies without attempting a chromosomal assignment.
SPHAERODACTYLUS NOTATUS AMAURUS|28|Sphaerodactylusnotatus||The specialist list retains amaurus within notatus in the Bahamian complex. CM preserves the same rank.|Retain the supplied race and check precise islands before any reassignment.
UROSAURUS NIGRICAUDUS|28|Urosaurusnigricauda|Urosaurus nigricauda;S=nigricauda|The October checklist uses nigricauda for the Baja California tree lizard. Both Carnegie releases use the ending in -us.|Use the checklist spelling for comparison. This is not a new determination.
CNEMIDOPHORUS NEOMEXICANUS|27|Aspidoscelisneomexicanus 25|Aspidoscelis neomexicanus;G=Aspidoscelis|SSAR, the specialist list and CM place the New Mexico whiptail in Aspidoscelis.|Keep the existing epithet and do not infer parentage for any specimen.
CNEMIDOPHORUS TIGRIS MULTISCUTATUS|27|Aspidoscelistigris 26|Aspidoscelis tigris multiscutatus;G=Aspidoscelis|The specialist list and CM retain multiscutatus in Aspidoscelis. SSAR treats the California forms differently and lists stejnegeri.|Change genus only under the working treatment. Do not equate multiscutatus with another California race without a locality and scalation check.
CONIOPHANES FISSIDENS PUNCTIGULARIS|27|Coniophanesfissidens||The specialist treatment retains punctigularis within fissidens and CM uses that form in Mexico.|Keep the trinomial pending any review of throat pattern.
CORYTOPHANES HERNANDEZI|27|Corytophaneshernandesii|Corytophanes hernandesii;S=hernandesii|The account records hernandezi as a historical usage and accepts hernandesii. Mexico and Guatemala agree with the range and the later CM spelling.|Update the epithet only.
LEIOCEPHALUS CUBENSIS GIGAS|27|Leiocephaluscubensis|Leiocephalus cubensis gigas;F=Leiocephalidae|The specialist treatment retains the Cuban form gigas and places the genus in Leiocephalidae. CM agrees on the trinomial.|Replace Tropiduridae only and retain the original race.
LEPTOTYPHLOPS DULCIS|27|Renadulcis 50|Rena dulcis;G=Rena|SSAR and the specialist account accept Rena dulcis. The Texas and Zacatecas origins fit the working range and the later name agrees.|Transfer genus without assigning a subspecies.
LEPTOTYPHLOPS HUMILIS|27|Renahumilis 50|Rena humilis;G=Rena|The western threadsnake is now placed in Rena by both lists and CM.|Apply the generic change only. Distinguish the Texas margin from the main Arizona series if the specimens are reexamined.
NESSIA MONODACTYLA|27|Nessiamonodactyla||The October checklist retains this Sri Lankan skink in Nessia and both CM exports agree.|Retain the species. Field series also used for other reptiles cannot establish a type role.
QUEDENFELDTIA TRACHYBLEPHARUS|27|Quedenfeldtiatrachyblepharus||The Moroccan series retains the accepted specialist name for this Atlas gecko.|Check mountain locality and scalation before proposing any distinction from other Moroccan forms.
AMEIVA AMEIVA PRAESIGNIS|26|Ameivapraesignis|Ameiva praesignis;S=praesignis,I=+|The specialist treatment recognizes praesignis as a species. Venezuela and Panama are included and CM adopts that rank.|Raise the previously identified form. Do not extend this action to other ameiva records.
APALONE MUTICA CALVATA|26|Apalonemutica t384||The turtle checklist and specialist account retain the Gulf Coast form calvata. The Mississippi and Alabama records retain that name.|Keep the race and verify drainage separately where uncertain.
CNEMIDOPHORUS RUTHVENI|26|Cnemidophorusruthveni||The October checklist retains ruthveni in Cnemidophorus. The Bonaire records use the same name at CM.|Keep this series separate from murinus on Curaçao.
IGUANA IGUANA IGUANA|26|Iguanaiguana||The specialist list retains the nominate form for the green iguana. The later catalogue abbreviates the determination to species.|Preserve the original rank under the working list without inferring origin for unlocalized specimens.
KINOSTERNON FLAVESCENS|26|Kinosternonflavescens Kinosternondurangoense t147–149||The checklist retains flavescens as distinct from durangoense. The Texas series remains flavescens in both CM releases.|Separate the three determinations now recorded as durangoense, including the geographically discordant Sonora record.
LAMPROPELTIS TRIANGULUM|26|Lampropeltistriangulum 44–46|?|The specialist range of the eastern milksnake does not include the Mexican material under this older label.|Check the Mexican localities against the revised complex. Missing origin cannot resolve a species.
NERODIA FLORIDANA|26|Nerodiafloridana 48||SSAR and the specialist list agree on the Florida green watersnake. The Florida and Georgia series retains the same name.|Keep the current species and check any possible contact with cyclopion independently.
SALVADORA HEXALEPIS HEXALEPIS|26|Salvadorahexalepis 50||The Arizona and New Mexico series retains the nominate patch-nosed snake form listed by the specialist account.|Retain the race. SSAR dates the species to 1866 while the specialist account gives 1867.
SCELOPORUS MAGISTER UNIFORMIS|26|Sceloporusmagister 34||Both SSAR and the specialist account retain uniformis as a subspecies of magister. CM has raised it in the later release.|Preserve the original rank under the working standard and keep the competing treatment visible.
UROMASTYX HARDWICKII|26|Saarahardwickii|Saara hardwickii;G=Saara|The specialist list and CM transfer the Indian spiny-tailed lizard to Saara. Pakistan is within its range.|Keep the original epithet. Leave undocumented origins open.
XANTUSIA RIVERSIANA|26|Xantusiariversiana 37||The island night lizard remains a species of Xantusia in both authorities. CM retains the binomial.|Do not infer a Channel Island race where the label gives only the species.
ZZ SALAMANDER|29|10–22||The order field supplies Caudata even though the label is a placeholder and the later record says unknown. SSAR uses Caudata for salamanders.|Keep the original order-level entry. ZZ is a sorting label and supplies no scientific genus.
TROPIDODIPSAS SARTORII SARTORII|26|Geophissartorii|?|The October checklist places sartorii in Geophis while CM retains Tropidodipsas and the nominate race.|Verify the generic treatment and limits of the nominate form against the revision before changing either rank.
ANOLIS COELESTINUS|25|Anolischlorocyanus Anoliscallainus anold|?|The specialist treatment of the historical Hispaniolan green anole names changed after the failed application to set aside the chlorocyanus types.|Check Haitian and Dominican stations separately. A single substitution would conflate different uses of the old names.
ANOLIS SCRIPTUS LEUCOPHAEUS|25|Anolisscriptus anold|Anolis scriptus leucophaeus;F=Anolidae|The Bahamian form leucophaeus remains listed within scriptus. The working classification places the genus in Anolidae.|Update the family only. Retain the supplied subspecies.
BITIS CAUDALIS|25|Bitiscaudalis||Both CM releases retain the horned adder name. The Namibian and South African origins fit the specialist account.|No subspecies or habitat assignment is inferred.
BOTHRIECHIS SCHLEGELII|25|Bothriechisschlegelii Bothriechisnigroadspersus|?|The specialist account restricts schlegelii to Colombia and lists nigroadspersus for Central America. Most of this older series is Costa Rican.|Examine the regional treatment and voucher characters before renaming any eyelash pit vipers. Keep unknown origins separate.
BRONCHOCELA CRISTATELLUS|25|Bronchocelacristatella|Bronchocela cristatella;S=cristatella|The accepted spelling in Bronchocela is cristatella. CM adopts this ending across the Indonesian and Philippine material.|Correct the ending only. Do not recircumscribe the island species from a spelling change.
CHONDRODACTYLUS ANGULIFER|25|Chondrodactylusangulifer||The specialist account retains the binomial across Namibia and South Africa. The original species agrees even where the later catalogue adds namibensis.|Keep the original rank and leave the later geographic form as a separate determination.
CROTALUS CERASTES CERASTES|25|Crotaluscerastes 40||The nominate sidewinder is retained by SSAR and the specialist treatment. Nevada and California are consistent with the filed material.|Preserve the race and distinguish these records from the broader species-only group.
CTENOSAURA SIMILIS|25|Ctenosaurasimilis||The Mexican and Belizean series retains the black spiny-tailed iguana name accepted in the checklist.|Maintain the species without allocating the named island form.
LYGOSOMA AFER|25|Mochlussundevallii|Mochlus sundevallii;G=Mochlus,S=sundevallii|The specialist synonymy includes afer under Mochlus sundevallii. Kenya and Mozambique are included and CM now uses that combination.|Use the synonymy for the name comparison only. Retain the original afer wording.
MABUYA AFFINIS|25|Trachylepisaffinis Trachylepisgonwouoi|?|The former Mabuya series has several later determinations. The spelling gonwonoi in CM differs from the accepted gonwouoi for a separate Cameroonian skink.|Check the underlying determinations and voucher localities before treating any spelling as a correction.
RHADINAEA FLAVILATA|25|Rhadinaeaflavilata 50||Both sources retain the pine woods snake. Florida and South Carolina agree with its southeastern range.|Keep the species where CM agrees. Check S8937 separately.
TUPINAMBIS NIGROPUNCTATUS|25|Tupinambisteguixin|?|The later catalogue applies teguixin to all the older nigropunctatus records. Much of the series lacks provenance in a group with revised species limits.|Verify the original tags and diagnostic scales before applying the modern teguixin concept throughout.
AMEIVA AMEIVA AMEIVA|24|Ameivaameiva Ameivapraesignis|?|The specialist treatment separates praesignis and gives ameiva at species rank. CM retains the older race in a geographically broad group.|Verify the Bolivian and Guianan populations independently before discarding the race.
BOIGA BLANDINGI|24|Toxicodryasblandingii|Toxicodryas blandingii;G=Toxicodryas,S=blandingii|The specialist list places Blanding’s tree snake in Toxicodryas with the double-i ending. The later CM record agrees.|Use the current combination and spelling. Review any Congo basin reassignment against the voucher.
CHAMAELEO SP|24|rd26|?|CM now limits many of these chameleons to family, written Chamaleonidae in the later determination. The October checklist includes several distinct chameleon genera.|Preserve the historical genus and original Chamaeleonidae spelling. Recheck generic characters before adopting any narrower placement.
CHRYSOPELEA ORNATA|24|Chrysopeleaornata Chrysopeleaparadisi|?|The two flying snake species remain distinct. CM changes one determination to paradisi and the series includes several Philippine localities.|Revisit Philippine vouchers, especially scale rows and head pattern, before accepting the older widespread application.
COLUBER CONSTRICTOR MORMON|24|Coluberconstrictor 39||SSAR and the specialist account retain mormon under constrictor. CM keeps that form on some labels and shortens others to species.|Retain the historic western race under the working list. Do not interpret loss of precision as a different species.
COLUBER HIPPOCREPIS HIPPOCREPIS|24|Hemorrhoishippocrepis|Hemorrhois hippocrepis;G=Hemorrhois,I=-|The specialist treatment places the horseshoe whip snake in Hemorrhois with no accepted geographic races. CM agrees on genus but retains the repeated epithet.|Use the binomial for Spain and Algeria and preserve the later trinomial as an alternative.
GONATODES HUMERALIS|24|Gonatodeshumeralis||The specialist account and both exports use humeralis for the northern South American gecko including Guianan material.|Retain species rank. An individual split would need voucher evidence.
HEMIDACTYLUS FASCIATUS|24|Hemidactylusfasciatus Hemidactyluscoalescens Hemidactyluseniangii|?|The western species still includes Liberia in the specialist account. CM divides the Cameroonian material between coalescens and eniangii.|Check the Cameroon localities and diagnostic characters instead of treating the old name as one synonym.
HEMIDACTYLUS TURCICUS TURCICUS|24|Hemidactylusturcicus|Hemidactylus turcicus;I=-|The specialist account and CM use the species alone for the Mediterranean house gecko. The later determination drops the repeated ending.|Compare at species rank across the Mediterranean and introduced American material. Do not infer a source population.
HOMONOTA HORRIDA|24|Homonotahorrida||The checklist accepts horrida for the gecko recorded from Argentina and the Paraguayan Chaco. Both CM names agree.|Retain horrida independently of the underwoodi group.
KINOSTERNON SCORPIOIDES|24|Kinosternonscorpioides t139–141|?|The turtle checklist separates former Central American forms of scorpioides. Belize and unlocalized records remain under the older broad name at CM.|Recover original locality and examine shell characters before reallocating the Central American turtles.
OXYRHOPUS RHOMBIFER INAEQUIFASCIATUS|24|Oxyrhopusrhombifer||The working account retains inaequifasciatus as a named race of rhombifer. The later catalogue agrees for Bolivia and Paraguay.|Maintain the race as identified. No new boundaries are inferred.
SCELOPORUS WOODI|24|Sceloporuswoodi 36||The Florida scrub lizard remains a recognized species in SSAR and the specialist list. All records are from Florida.|Retain the name without extending it to other fence lizard determinations.
SISTRURUS MILIARIUS BARBOURI|24|Sistrurusmiliarius 51||SSAR and the specialist treatment retain barbouri within the pygmy rattlesnake. CM retains the original trinomial.|Keep the race as identified. Verify marginal Mississippi localities before drawing range conclusions.
TANTILLA HOBARTSMITHI|24|Tantillahobartsmithi 52||Both lists and CM recognize the southwestern black-headed snake under hobartsmithi. Arizona and Texas fit the range.|Keep the binomial and its original patronym spelling.
Varanus niloticus|24|Varanusniloticus||The specialist treatment retains the Nile monitor. The catalogue binomial is unchanged, including the Tanzanian entries.|Preserve the name only. Missing origins prevent assigning geographic lineages.
COLEONYX BREVIS|23|Coleonyxbrevis 27||The Texas banded gecko is recognized by both lists on the Texas and Mexican series.|Retain brevis separately from variegatus.
CROTALUS VIRIDIS CERBERUS|23|Crotaluscerberus 40|Crotalus cerberus;S=cerberus,I=+|Both lists and the later CM determination recognize the Arizona black rattlesnake as a species. The known records are Arizonan.|Raise the identified subspecies without applying the change to undifferentiated viridis.
DRAVIDOGECKO ANAMALLENSIS|23|Dravidogeckoanamallensis|?|The checklist retains Dravidogecko and the restricted account emphasizes Valparai. CM instead uses Hemidactylus and the older group includes Kerala material.|Compare the Western Ghats localities and vouchers with the revised genus. Keep both catalogue usages visible.
GYALOPION CANUM|23|Gyalopioncanum 42||The Mexican and southwestern US series is consistent with the accepted Chihuahuan hook-nosed snake. Both releases agree.|Retain canum. No subspecific assignment is proposed.
IMANTODES CENCHOA|23|Imantodescenchoa||The original species-only determination agrees with the specialist account and later CM usage across Central America.|Keep cenchoa at species rank without importing an old race from other groups.
IMANTODES CENCHOA LEUCOMELAS|23|Imantodescenchoa|Imantodes cenchoa;I=-|The specialist account lists no accepted leucomelas race. CM shortens all the Mexican and Guatemalan determinations to cenchoa.|Use the binomial and retain leucomelas in the historical identification.
PODARCIS MURALIS|23|Podarcismuralis||The common wall lizard is recognized by the checklist and both catalogue releases agree at species level.|Keep the binomial. Spanish provenance and unknown origins cannot identify a subspecies.
THAMNOPHIS PROXIMUS DIABOLICUS|23|Thamnophisproximus 53||SSAR and the specialist account list the arid land form within proximus. CM keeps the trinomial.|Retain the identified race. Recheck Oklahoma material at range margins before inferring limits.
ANGUIS FRAGILIS|22|Anguisfragilis||The specialist treatment retains fragilis for the western slow worm. Germany is represented in both the range and the CM series.|Retain the nominal species. No lineage assignment is inferred from undocumented origins.
ANOLIS CYBOTES|22|Anoliscybotes anold|?|The specialist treatment limits cybotes to part of Hispaniola. The material includes many Dominican records still filed in the old sense.|Establish locality and compare related anoles before selecting a species. The working family is Anolidae.
BOA CONSTRICTOR CONSTRICTOR|22|Boaconstrictor||The checklist retains the nominate boa, also used by CM for this group including Venezuelan material.|Retain the named form for comparison. Unknown provenance prevents confirmation of native range.
CHALCIDES CHALCIDES STRIATUS|22|Chalcidesstriatus|Chalcides striatus;S=striatus,I=+|The specialist treatment and CM recognize striatus as a species of three-toed skink. Spain is within its range.|Raise only the explicitly identified form, leaving unspecified chalcides material separate.
CHAMAELEO ELLIOTI|22|Triocerosellioti|Trioceros ellioti;G=Trioceros|The specialist account includes Uganda for Trioceros ellioti. The later catalogue agrees with the transfer.|Change the genus and preserve the single-i ending.
CHRYSOPELEA PARADISI|22|Chrysopeleaparadisi||The checklist recognizes paradisi for the paradise flying snake. Both releases retain this identification on the Philippine series.|No new island form is assigned and the older ornata group remains separate.
CNEMIDOPHORUS MURINUS MURINUS|22|Cnemidophorusmurinus Cnemidophorusruthveni|Cnemidophorus murinus;I=-|The checklist separates ruthveni. CM now uses the binomial for the Curaçao series and the specialist account gives Curaçao as restricted type locality.|Drop the repeated ending on the Curaçao material alone.
DIADOPHIS PUNCTATUS|22|Diadophispunctatus 41||The eastern material retains the ring-necked snake name recognized by SSAR and the specialist account.|Keep species rank. Do not choose a regional race from the state.
DIEROCHELYS RETICULARIA|22|Deirochelysreticularia t160–162||The original scientific name reads Dierochelys but its separate genus field already says Deirochelys, as do CM’s later name and the turtle checklist.|Retain the structured ranks. Correct the transposed vowels in the display name on editorial review. Do not infer a race.
DRYADOPHIS DORSALIS|22|Mastigodryasdorsalis|Mastigodryas dorsalis;G=Mastigodryas|The October list and later CM treatment place this Guatemalan and Honduran racer in Mastigodryas.|Retain dorsalis and update the genus alone.
EUMECES GILBERTI|22|Plestiodongilberti 32–33|Plestiodon gilberti;G=Plestiodon|Both lists and the later catalogue place Gilbert’s skink in Plestiodon. The documented California material fits that treatment.|Keep the species label without assigning a race or resolving relationships with skiltonianus.
EUMECES SKILTONIANUS|22|Plestiodonskiltonianus 33|Plestiodon skiltonianus;G=Plestiodon|SSAR and the specialist account place the western skink in Plestiodon. All later determinations agree.|Preserve skiltonianus at species rank separately from gilberti.
BUFO VIRIDIS|22|Bufotesviridis Bufotespseudoraddei|?|The older green toad label combines several later Bufotes determinations including Afghan and Israeli material. Frost limits the current viridis concept.|Review each country and the changing Central Asian species limits before assigning an epithet.""".splitlines()

PART="""GASTROPHRYNE OLIVACEA|Gastrophryneolivacea Gastrophrynemazatlanensis 5||Both releases retain olivacea in the central plains. The southwestern species mazatlanensis has a different range.|Limit this comparison to Kansas, Oklahoma and Texas. Keep Arizona and other origins separate.
PLETHODON HOFFMANI|Plethodonhoffmani Plethodonnettingi 19||Frost and SSAR retain hoffmani in Pennsylvania and northwestern Maryland. The competing nettingi determination concerns West Virginia.|Limit the name comparison to matching Pennsylvania and Maryland entries and exclude all West Virginia vouchers.
PSEUDACRIS REGILLA|Pseudacrisregilla 7–8||Frost and SSAR retain Pseudacris for this Pacific Northwest treefrog. CM later uses Hyliola for the same epithet.|Retain the original genus for Washington and Oregon entries explicitly called regilla. Do not include either southern alternative.
BUFO REGULARIS REGULARIS|Sclerophryspusilla Sclerophrysregularis|Sclerophrys pusilla;G=Sclerophrys,S=pusilla,I=-|Frost includes Angola in the range of pusilla. These are the Angolan determinations explicitly revised to Sclerophrys pusilla by CM.|Treat as a proposal based on the later identification and distribution together. Confirm parotoid form and markings before adoption. Exclude all other countries.
SCELOPORUS MAGISTER BIMACULOSUS|Sceloporusbimaculosus Sceloporusmagister 33–34|Sceloporus bimaculosus;S=bimaculosus,I=+|SSAR recognizes the Chihuahuan lineage at species rank. The later catalogue raises the named race to that species for this subset.|Limit to matching New Mexico, Texas, Chihuahua and Coahuila entries. Leave Arizona under review.
CNEMIDOPHORUS SEPTEMVITTATUS SCALARIS|Aspidoscelisscalaris|Aspidoscelis scalaris;G=Aspidoscelis,S=scalaris,I=+|The specialist treatment recognizes scalaris at species rank in Aspidoscelis. The later combination agrees in the selected northern Mexican material.|Restrict to the Chihuahua and Coahuila entries called scalaris by CM. Do not include any later gularis.
DRYMARCHON CORAIS COUPERI|Drymarchoncouperi 41–42|Drymarchon couperi;S=couperi,I=+|The eastern indigo snake is recognized as a species and the later CM record agrees for this Florida material.|Exclude all genus-only and unlocalized determinations.
DENDRELAPHIS CAUDOLINEATUS|Dendrelaphislevitoni Dendrelaphiscaudolineatus|Dendrelaphis levitoni;S=levitoni|The later levitoni determination agrees with the specialist delimitation on Balabac. The current caudolineatus range does not include this island.|Only explicit Balabac entries with the later levitoni name qualify. Verify color pattern and scale counts before adopting the proposal.
PSEUDIS PARADOXA|Pseudisplatensis Pseudisparadoxa|Pseudis platensis;S=platensis|The later CM determination explicitly selects platensis for these Paraguayan records. Frost treats it separately from paradoxa and includes Paraguay.|Apply to the Paraguayan entries with the matching later determination only. Confirm the vouchers before adoption.
CNEMIDOPHORUS OCELLIFER|Ameivulaocellifera Ameivulaabalosi|Ameivula ocellifera;G=Ameivula,S=ocellifera|The Brazilian subset carries the current combination and feminine ending in the later export. The specialist list includes Bahia and Ceará.|Change the combination only for that subset. Do not include the Paraguayan abalosi determinations.
BATRACHOSEPS ATTENUATUS ATTENUATUS|Batrachosepsattenuatus 11|Batrachoseps attenuatus;I=-|Frost and SSAR use the species alone. CM now uses the binomial at these northern coastal California stations.|Limit to San Francisco and Mendocino. Do not apply this determination to Monterey, Santa Barbara or the uncertain Seattle entry.
LEPTODACTYLUS BOLIVIANUS|Leptodactylusbolivianus Leptodactylusinsularum||The original identification agrees with CM within the Bolivian Amazon. The Panama material lies in the range of insularum.|Limit to Beni. Confirm the drainage before applying any additional species decisions.
POLYCHRUS MARMORATUS|Polychrusmarmoratus Polychrusauduboni||Suriname lies in the restricted range of marmoratus. Both determinations agree there.|Keep the later auduboni assignments outside this name comparison.""".splitlines()

def within(label,v,later,flags):
    if label not in SCOPES:return False
    if v['typeStatus'] or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    if any(x in flags for x in ('status lead','class differs','unflagged type','mixed lead')):return False
    t=(v['occurrenceRemarks']+' '+v['locality']).upper()
    if any(x in t for x in ('HYBRID','INTERGRAD','MIXED','DOUBTFUL','MISIDENT',' X ','CROSSBRED','PET SHOP','DEALER','QUESTIONABLE','INTERMEDIATE')):return False
    country,state=v['country'],v['stateProvince']
    expected,region,states=SCOPES[label]
    if later!=expected:return False
    if label=='SCELOPORUS MAGISTER BIMACULOSUS' and country=='United States':return state in ('New Mexico','Texas')
    if country!=region:return False
    if label=='BATRACHOSEPS ATTENUATUS ATTENUATUS':return state=='California' and v['county'] in states
    if label=='DENDRELAPHIS CAUDOLINEATUS':return state=='BALABAC IS' or not state and v['locality']=='BALABAC'
    return not states or state in states

SCOPES={
 'GASTROPHRYNE OLIVACEA':('Gastrophryne olivacea','United States',['Kansas','Oklahoma','Texas']),
 'PLETHODON HOFFMANI':('Plethodon hoffmani','United States',['Pennsylvania','Maryland']),
 'PSEUDACRIS REGILLA':('Hyliola regilla','United States',['Washington','Oregon']),
 'BUFO REGULARIS REGULARIS':('Sclerophrys pusilla','Angola',[]),
 'SCELOPORUS MAGISTER BIMACULOSUS':('Sceloporus bimaculosus','Mexico',['Chihuahua','Coahuila']),
 'CNEMIDOPHORUS SEPTEMVITTATUS SCALARIS':('Aspidoscelis scalaris','Mexico',['Chihuahua','Coahuila']),
 'DRYMARCHON CORAIS COUPERI':('Drymarchon couperi','United States',['Florida']),
 'DENDRELAPHIS CAUDOLINEATUS':('Dendrelaphis levitoni','Philippines',[]),
 'PSEUDIS PARADOXA':('Pseudis platensis','Paraguay',[]),
 'CNEMIDOPHORUS OCELLIFER':('Ameivula ocellifera','Brazil',['Bahia','Ceará']),
 'BATRACHOSEPS ATTENUATUS ATTENUATUS':('Batrachoseps attenuatus','United States',['San Francisco','Mendocino']),
 'LEPTODACTYLUS BOLIVIANUS':('Leptodactylus bolivianus','Bolivia',['Beni']),
 'POLYCHRUS MARMORATUS':('Polychrus marmoratus','Suriname',[])
}
EXCEPTIONS=[
 ('S5447','PYTHON MOLURUS','Python bivittatus','The Beck collection entry is a tanned skin without a precise origin. Check head pattern and the original tag before accepting CM’s later Burmese python determination.'),
 ('107471','DERMATEMYS MAWII','Staurotypus triporcatus','The later Sibun River entry switches from Dermatemys to Staurotypus, crossing a family boundary. Check shell keels and the associated tag before applying either name.'),
 ('64817','SCELOPORUS OBERON','Sceloporus oberon','The Sierra del Nido entry from Chihuahua lies outside the Nuevo León and Coahuila range listed for oberon. Compare SFH 615-72 and Hahn’s original locality.'),
 ('S8937','RHADINAEA FLAVILATA','Colubridae sp.','The Clifton entry is now identified only to family. Verify the original provenance and scalation before retaining a species.'),
 ('124211','KINOSTERNON FLAVESCENS','Kinosternon durangoense','The later determination is durangoense but the label gives Sonora, outside the range in the specialist account. Verify the Carbo locality and original tag.')]
for c in ['S4554','S4555','S4633','S4665']:
    EXCEPTIONS.append((c,'ANOLIS AURATUS','Anolis sp.','The Buena Vista record is now Anolis without an epithet. Bolivia is outside the listed auratus range. Check the tag and dewlap evidence before applying the family-only proposal.'))
for c in ['107478','107479']:
    EXCEPTIONS.append((c,'KINOSTERNON FLAVESCENS','Kinosternon durangoense','CM now uses durangoense for this Tank 117 voucher from Durango. Compare the original August 1981 series and shell characters with the revised identification.'))
for c in ['94578','94633','94634']:
    EXCEPTIONS.append((c,'RANA VAILLANTI','Rana vaillanti','Frost flags the Ecuadorian occurrence as controversial. Check the 1983 material against the western South American species before transferring this identification.'))
EXCEPTIONS.extend([
 ('40220','COLEONYX VARIEGATUS VARIEGATUS','Coleonyx variegatus sonoriensis','CM now assigns CJM 5861 at Cholla Bay to sonoriensis. Compare the head pattern and original field entry before accepting either subspecies.'),
 ('66841','THAMNOPHIS PROXIMUS DIABOLICUS','Thamnophis proximus diabolicus','The Hahn tag DEH 1984 carries a diabolicus × rubrilineatus annotation. Preserve the intergrade wording despite the single subspecies in both name fields.')])
for c in range(37899,37919):
    EXCEPTIONS.append((str(c),'ANOLIS DISTICHUS DOMINICENSIS','Anolis dominicensis','Schwartz’s 1966 determination states dominicensis × aurifer. Retain the historical intergrade wording. A family update must not convert this into an unqualified species assignment.'))
HOLDS={c:(label,later) for c,label,later,_ in EXCEPTIONS}

KEYS={}
AUTH={}
def sources(cite,existing):
    urls={v[1]:k for k,v in existing.items()}
    used={k for row in NAMES+PART for k in row.split('|')[2 if row in NAMES else 1].split() if k[0].isupper()}
    def register(k,ref,url,title,loc,author):
        if url not in urls:
            cite(ref,title,url,loc)
            urls[url]=ref
        KEYS[k]=urls[url]+' '+loc
        AUTH[k]=author
    for batch in 'edba':
        for row in (BASE/('h26'+batch+'.urls')).read_text(encoding='utf8').splitlines():
            f,url=row.split('|')
            code=Path(f).stem
            k=code[4:]
            p=BASE/(code+'.txt')
            if code[3]!='a' or k not in used or k in KEYS or not p.exists():continue
            title=p.read_text(encoding='utf8').splitlines()[0].split(' | ')[0]
            name=url.rsplit('/',1)[1].replace('-',' ')
            if not title.startswith(name+' '):continue
            register(k,code,url,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',name+', synonymy, distribution and comment',title[len(name):].strip())
    for path,auth in REPTILES.items():
        k=path.replace('/','')
        if k not in used:continue
        name=path.replace('/',' ')
        register(k,'h26r'+k,'https://reptile-database.reptarium.cz/'+path,'Uetz, P. et al., eds. The Reptile Database. '+name+'.',name+', current combination, classification and geographic treatment',auth)
    assert not used-KEYS.keys(),used-KEYS.keys()
    cite('rd26','Uetz, P. et al., eds. The Reptile Database. Reptile species checklist, 1 October 2026.',
         'https://reptile-database.org/data/reptile_checklist_2026_10.xlsx','Reptile checklist, October 2026, accepted species and family')

def links(refs,keys):
    def key(k):
        if k in KEYS:return KEYS[k]
        if k=='anold':return 'anold pp. 211–212, priority of Anolidae'
        if k.startswith('t') or k[0].isdigit():
            return ('tt ' if k.startswith('t') else 'ss ')+('pp. ' if '–' in k else 'p. ')+k.lstrip('t')
        return k
    return refs('ipt',*(key(k) for k in keys.split()))

def assessment(keys,spec,why,limit,refs,NO,PRO,HOLD):
    name,changes=update(spec)
    auth=AUTH.get(keys.split()[0],'') if not spec=='?' else ''
    return (PRO if changes else HOLD if spec else NO,why,limit,links(refs,keys),auth,name,changes)

def names(add,refs,NO,PRO,HOLD):
    for row in NAMES:
        label,n,*rest=row.split('|')
        add(label,int(n),*assessment(*rest,refs,NO,PRO,HOLD))

def portions(current,opinion,refs,NO,PRO):
    assert {r.split('|')[0] for r in PART}==set(SCOPES)
    for row in PART:
        label,*rest=row.split('|')
        assert label not in current and rest[1]!='?'
        current[label]=opinion(*assessment(*rest,refs,NO,PRO,None))
    return current

def cases(item,opinion,refs,HOLD):
    keys={row.split('|')[0]:row.split('|')[2] for row in NAMES}
    for label,cats,text in [
        ('DIADOPHIS PUNCTATUS',[88823,88824,88825],'Sever material labelled punctatus × edwardsii. Retain the binomial and the intergrade note together.'),
        ('DIADOPHIS PUNCTATUS',[40487],'The field entry MES R-165 describes arnyi influence on stictogenys. The binomial preserves the species without choosing a pure race.'),
        ('SCELOPORUS UNDULATUS',[58981],'Field entry AHP 483 records consobrinus × cowlesi. Review the notes before inferring modern parent species.'),
        ('SCELOPORUS UNDULATUS',[70026],'CMFS 31643 gives undulatus × hyacinthinus. Retain both components while checking the original notes.'),
        ('SCELOPORUS UNDULATUS',[75376,60447,75383,84437],'The recorded cross is garmani × hyacinthinus. Keep the historical wording until both component names are checked.'),
        ('LAMPROPELTIS TRIANGULUM',['S9742','S9803'],'The label gives triangulum × syspila. Treat this as a historical intergrade claim alongside the binomial.'),
        ('UROMASTYX HARDWICKII',['S4438','S4439'],'Moody questioned the Arabian Desert label on the Beck material. A transfer to Saara does not supply a replacement locality.'),
        ('TROPIDURUS TORQUATUS',['P943'],'The Haseman diary note questions the locality or date. Resolve the diary entry before treating the later determination as geographically supported.'),
        ('BATRACHOSEPS ATTENUATUS ATTENUATUS',[10968],'CM questions the Seattle origin. Frost reports introduced animals at Kirkland. That nearby population does not verify this particular record.')]:
        for c in cats:item(c,'Voucher comparison',text,links(refs,keys[label]))
    for c,label,_,reason in EXCEPTIONS:
        src=links(refs,keys[label])
        item(c,'Identification conflict',reason,src,specific=opinion(HOLD,
             'The group decision does not apply to this voucher.',
             'Keep the two determinations and the original provenance available for comparison.',src))

