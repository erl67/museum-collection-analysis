"""H016. Numbered type-series comparisons and controls for transferred or misprinted material."""
import json
from seventh import accounts
from fourteenth import R,record
from supplement import index,BASE

# Snapshot identification, group size, historical series, account key, 1966 page,
# 1982 page, and literal CM strings. Series indices do not identify specimens.
SERIES={
    18:('ELAPHE ERYTHRURA PSEPHENOURA', 7, 'Elaphe erythrura psephenoura', 'w16s18', 0, 329, ['R2658', 'R2659', 'R2660', 'R2661', 'R2662', 'R2663', 'R2664']),
    28:('ELEUTHERODACTYLUS HEMINOTA', 5, 'Eleutherodactylus bakeri heminota', 'w16s28', 246, 0, ['37781', '37782', '37783', '37784', '37785']),
    29:('GEKKO MINDORENSIS', 9, 'Gekko mindorensis', 'repGekkomindorensis', 253, 0, ['P2100', 'P2101', 'P2102', 'P2103', 'P2104']),
    42:('GASTROTHECA GRISWOLDI', 6, 'Gastrotheca boliviana griswoldi', 'w16s42', 0, 0, ['18527', '18528', '18529', '18530']),
    50:('AFROEDURA TRANSVAALICA LOVERIDGEI', 3, 'Afroedura transvaalica loveridgei', 'w16s50', 0, 323, ['47582', '61593', '61594']),
    51:('AGAMA PLANICEPS MWANZAE', 3, 'Agama lionotus mwanzae', 'w16s51', 250, 0, ['S4363', 'S4364', 'S4365']),
    55:('BUFO WOODHOUSII VELATUS', 10, 'Bufo woodhousii velatus', 'w16s55', 245, 0, ['32685', '32686', '32687']),
    56:('CANDOIA SUPERCILIOSA CROMBIEI', 3, 'Candoia superciliosa crombiei', 'w16s56', 0, 0, ['29084', '29085', '29086']),
    57:('DEIROCHELYS RETICULARIA MIARIA', 5, 'Deirochelys reticularia miaria', 'w16s57', 249, 0, ['S5443', 'S5444', 'S5445']),
    58:('EMOIA RUFICAUDA', 3, 'Emoia ruficauda', 'w16s58', 252, 0, ['P1803', 'P1804', 'P1805']),
    59:('EURYCEA MULTIPLICATA GRISEOGASTER', 12, 'Eurycea griseogaster', 'eury', 239, 0, ['20080', '20081', '20082']),
    61:('LEPTOPHIS AHAETULLA COERULEODORSUS', 4, 'Leptophis coeruleodorsus', 'w16s61', 261, 0, ['S6491', 'S6540', 'S7433']),
    62:('LEPTOTYPHLOPS CONJUNCTUS INCOGNITUS', 3, 'Leptotyphlops conjunctus incognitus', 'w16s62', 0, 329, ['61611', '61612', '90370']),
    63:('OPHEODRYS VERNALIS BOREALIS', 16, 'Opheodrys vernalis borealis', 'w16s63', 0, 0, ['26042', '29548', 'R1467']),
    64:('PACHYDACTYLUS MCLACHLANI', 3, 'Pachydactylus mclachlani', 'w16s64', 0, 0, ['119309', '119310', '119311']),
    66:('PSEUDEMYS CONCINNA FLORIDANA', 32, 'Pseudemys floridana peninsularis', 'w16s66', 249, 0, ['S9875', 'S9876', 'S9877']),
    71:('STAUROIS NATATOR', 54, 'Megalophrys stejnegeri', 'w16s71', 247, 0, ['3301', '3302', '3303']),
    74:('ACANTHODACTYLUS BUSACKI', 2, 'Acanthodactylus busacki', 'w16s74', 0, 322, ['55212', '55213']),
    75:('AGAMA AGAMA DODOMAE', 2, 'Agama lionotus dodomae', 'w16s75', 250, 0, ['S4361', 'S4362']),
    84:('ATELOPUS CARBONERENSIS', 2, 'Atelopus carbonerensis', 'w16s84', 0, 0, ['89352', '89353']),
    85:('ATRACTUS SANCTAEMARTAE', 2, 'Atractus sanctaemartae', 'w16s85', 257, 0, ['R201', 'R215']),
    86:('BOLITOGLOSSA ENGELHARDTI', 2, 'Oedipus engelhardti', 'w16s86', 240, 0, ['9305', '9306']),
    87:('BOTHROPS SANCTAECRUCIS', 2, 'Bothrops sanctaecrucis', 'w16s87', 0, 329, ['R2885', 'R2890']),
    88:('BUFO EXSUL', 4, 'Bufo exsul', 'w16s88', 245, 0, ['13038', '13039']),
    89:('CHIROPTEROTRITON CHONDROSTEGA TERRESTRIS', 2, 'Bolitoglossa terrestris', 'w16s89', 237, 0, ['39985', '39986']),
    90:('CHIROPTEROTRITON MULTIDENTATUS', 2, 'Oedipus multidentata', 'w16s90', 240, 0, ['39995', '39996']),
    91:('COLOSTETHUS INGUINALIS', 3, 'Hyloxalus panamansis', 'w16s91', 247, 0, ['7142', '7143']),
    92:('DENDROTRITON XOLOCALCAE', 2, 'Bolitoglossa xolocalcae', 'w16s92', 237, 0, ['39987', '39988']),
    93:('DIPSADOBOA UNDERWOODI', 2, 'Dipsadoboa underwoodi', 'w16s93', 0, 0, ['15206', '15218']),
    94:('ELEUTHERODACTYLUS GRIPHUS', 2, 'Eleutherodactylus griphus', 'w16s94', 0, 0, ['112377', '112378']),
    95:('EURYCEA AQUATICA', 11, 'Eurycea aquatica', 'w16s95', 238, 0, ['38647', '38648']),
    96:('GAMBELIA WISLIZENII PUNCTATUS', 6, 'Crotaphytus wislizenii punctatus', 'w16s96', 252, 0, ['20765', '20766']),
    99:('LEPIDODACTYLUS AUREOLINEATUS', 2, 'Lepidodactylus aureolineatus', 'w16s99', 253, 0, ['P2048', 'P2049']),
    100:('LEPIDODACTYLUS PLANICAUDUS', 3, 'Lepidodactylus naujanensis', 'repLepidodactylusplanicaudus', 254, 0, ['P2051', 'P2645']),
    101:('LEPTOPHIS AHAETULLA BOLIVIANUS', 2, 'Leptophis ahaetulla bolivianus', 'w16s101', 260, 0, ['R23', 'R2702']),
    102:('LIOLAEMUS DICKTRACYI', 2, 'Liolaemus dicktracyi', 'w16s102', 0, 0, ['147716', '147717']),
    103:('LIOLAEMUS HUACAHUASICUS', 2, 'Liolaemus huacahuasicus', 'w16s103', 0, 0, ['76256', '76257']),
    104:('LIOLAEMUS UMBRIFER', 2, 'Liolaemus umbrifer', 'w16s104', 0, 0, ['147714', '147715']),
    105:('LIOPHIS ZWEIFELI', 2, 'Leimadophis zweifeli', 'w16s105', 260, 0, ['22780', 'S7355']),
    106:('LIPINIA AURICULATA AURICULATA', 3, 'Siaphos auriculatus', 'repLipiniaauriculata', 255, 0, ['P1738', 'P1739']),
    107:('LIPINIA AURICULATA KEMPI', 3, 'Siaphos kempi', 'repLipiniaauriculata', 255, 0, ['P1735', 'P1736']),
    108:('MICRURUS ANNELLATUS BOLIVIANUS', 2, 'Micrurus annellatus bolivianus', 'w16s108', 0, 329, ['R2758', 'R2759']),
    109:('MONOPELTIS CAPENSIS RHODESIANUS', 2, 'Monopeltis capensis rhodesianus', 'w16s109', 0, 322, ['61601', '61602']),
    110:('NERODIA HARTERI PAUCIMACULATA', 4, 'Natrix harteri paucimaculata', 'w16s110', 262, 0, ['37533', '37534']),
    111:('NUCRAS CAESICAUDATA', 2, 'Nucras caesicaudata', 'w16s111', 0, 0, ['60583', '60584']),
    112:('PLATYSAURUS IMPERATOR', 2, 'Platysaurus imperator', 'w16s112', 0, 327, ['58369', '58370']),
    113:('PLATYSAURUS MACULATUS MACULATUS', 2, 'Platysaurus maculatus', 'w16s113', 0, 327, ['58351', '58352']),
    114:('PLATYSAURUS PUNGWEENSIS BLAKEI', 2, 'Platysaurus pungweensis blakei', 'w16s114', 0, 327, ['58361', '58362']),
    115:('PSAMMOPHIS SUBTAENIATUS ORIENTALIS', 3, 'Psammophis subtaeniatus orientalis', 'w16s115', 0, 329, ['S4140', 'S4141']),
    116:('PSEUDEMYS NELSONI', 42, 'Pseudemys nelsoni', 'w16s116', 250, 0, ['12995', '12996']),
    117:('RANA CAPITO', 14, 'Rana capito stertens', 'w16s117', 248, 0, ['34060', '34061']),
    119:('SCELOPORUS PALACIOSI', 2, 'Sceloporus palaciosi', 'w16s119', 0, 0, ['105996', '105997']),
    120:('SCOLECOMORPHUS ULUGURENSIS', 2, 'Scolecomorphus uluguruensis', 'w16s120', 236, 0, ['8694', '8695']),
    123:('TROPIDONOPHIS NEGROSENSIS', 4, 'Natrix dendrophiops negrosensis', 'repTropidonophisnegrosensis', 262, 0, ['R2262', 'R2263']),
    127:('AMBYSTOMA GRANULOSUM', 1, 'Ambystoma granulosum', 'w16s127', 236, 0, ['39980']),
    128:('AMBYSTOMA ORDINARIUM', 10, 'Ambystoma ordinaria', 'w16s128', 236, 0, ['39982']),
    129:('AMBYSTOMA TAYLORI', 1, 'Ambystoma subsalsum', 'w16s129', 236, 0, ['39981']),
    131:('ANEIDES FLAVIPUNCTATUS NIGER', 4, 'Aneides flavipunctatus niger', 'w16s131', 236, 0, ['40000']),
    135:('BOLITOGLOSSA ORESTES', 1, 'Bolitoglossa orestes', 'w16s135', 237, 0, ['10086']),
    136:('BOTHRIECHIS GUIFARROI', 1, 'Bothriechis guifarroi', 'w16s136', 0, 0, ['156870']),
    137:('BOTHROPS INSULARIS', 1, 'Lachesis insularis', 'w16s137', 260, 0, ['R2682']),
    138:('BRACHYMELES ELERAE', 1, 'Brachymeles elerae', 'w16s138', 251, 0, ['P1717']),
    139:('CHIONACTIS PALAROSTRIS ORGANICA', 2, 'Chionactis palarostris organica', 'w16s139', 0, 329, ['42312']),
    140:('CHIROPTEROTRITON DIMIDIATUS', 1, 'Bolitoglossa dimidiata', 'w16s140', 236, 0, ['39984']),
    141:('CHIROPTEROTRITON LAVAE', 1, 'Bolitoglossa lavae', 'w16s141', 237, 0, ['39983']),
    142:('CNEMIDOPHORUS COSTATUS COSTATUS', 2, 'Cnemidophorus mexicanus balsas', 'w16s142', 252, 0, ['S8114']),
    143:('CNEMIDOPHORUS COSTATUS OCCIDENTALIS', 1, 'Cnemidophorus communis occidentalis', 'w16s142', 251, 0, ['S8116']),
    144:('CNEMIDOPHORUS GULARIS GULARIS', 107, 'Cnemidophorus gularis meeki', 'w16s144', 252, 0, ['S8113']),
    145:('CNEMIDOPHORUS RODECKI', 1, 'Cnemidophorus cozumelus rodecki', 'w16s145', 251, 0, ['40003']),
    146:('CNEMIDOPHORUS SACKI SACKI', 8, 'Cnemidophorus communis australis', 'w16s146', 251, 0, ['S8115']),
    147:('CNEMIDOPHORUS SEXLINEATUS SEXLINEATUS', 147, 'Cnemidophorus sexlineatus oligoporus', 'w16s147', 252, 0, ['S5604']),
    148:('COLUBER CONSTRICTOR PALUDICOLA', 10, 'Coluber constrictor paludicola', 'w16s148', 258, 0, ['29736']),
    151:('CROTALUS VIRIDIS ABYSSUS', 1, 'Crotalus confluentus abyssus', 'w16s151', 258, 0, ['20294']),
    152:('CRYPTOTRITON NASALIS', 1, 'Oedipus nasalis', 'w16s152', 240, 0, ['9307']),
    153:('DENDROBATES QUINQUEVITTATUS', 1, 'Dendrobates minutus ventrimaculatus', 'w16s153', 246, 0, ['10607']),
    154:('DENDROPHIDION APHAROCYTE', 1, 'Dendrophidion apharocybe', 'w16s154', 0, 0, ['53948']),
    155:('ELEUTHERODACTYLUS PARAMERUS', 1, 'Eleutherodactylus paramerus', 'w16s155', 0, 0, ['92899']),
    156:('ELEUTHERODACTYLUS YUCATANENSIS', 1, 'Eleutherodactylus yucatanensis', 'w16s156', 246, 0, ['36444']),
    157:('EMOIA SANFORDI', 1, 'Emoia sanfordi', 'w16s157', 252, 0, ['S8143']),
    159:('EREMIAS ARGUS', 13, 'Eremias barbouri', 'w16s159', 253, 0, ['S8160']),
    160:('EUMECES SEPTENTRIONALIS OBTUSIROSTRIS', 11, 'Eumeces septentrionalis pallidus', 'w16s160', 253, 0, ['S8464']),
    161:('EURYCEA NEOTENES', 3, 'Eurycea neotenes', 'w16s161', 239, 0, ['22076']),
    162:('GEKKO ROMBLON', 1, 'Gekko romblon', 'w16s162', 0, 325, ['60493']),
    163:('HYLA EXIMIA', 22, 'Hyla microeximia', 'w16s163', 246, 0, ['40001']),
    164:('HYPEROLIUS ARGUS AHLI', 1, 'Hyperolius ahli', 'w16s164', 247, 0, ['18539']),
    166:('LEPIDODACTYLUS MAGNUS', 1, 'Lepidodactylus magnus', 'w16s166', 0, 326, ['59037']),
    167:('LEPTOTYPHLOPS NIGRICANS PEMBAE', 1, 'Leptotyphlops emini pembae', 'w16s167', 261, 0, ['23932']),
    171:('LIPINIA PULCHELLA TAYLORI', 2, 'Leiolopisma pulchellum grande', 'repLipiniapulchella', 253, 0, ['P2203']),
    172:('MICRURUS LEMNISCATUS DIUTIUS', 2, 'Micrurus lemniscatus diutius', 'w16s172', 0, 329, ['S7925']),
    173:('MORUNASAURUS GROI', 1, 'Morunasaurus groi', 'w16s173', 254, 0, ['S6637']),
    174:('NAJA PHILIPPINENSIS', 5, 'Naja naja philippinensis', 'w16s174', 261, 0, ['R2570']),
    175:('NECTURUS LEWISI', 6, 'Necturus maculosus lewisi', 'w16s175', 240, 0, ['10594']),
    176:('NECTURUS MACULOSUS', 3, 'Necturus maculosus stictus', 'w16s176', 240, 0, ['22074']),
    177:('NERODIA ERYTHROGASTER FLAVIGASTER', 31, 'Natrix erythrogaster flavigaster', 'w16s177', 262, 0, ['27834']),
    178:('NINIA SEBAE MORLEYI', 32, 'Ninia sebae morleyi', 'w16s178', 262, 0, ['23933']),
    179:('OLIGODON MACULATUS', 2, 'Holarchus maculatus', 'repOligodonmaculatus', 260, 0, ['R2572']),
    181:('PEDIOPLANIS HUSABENSIS', 1, 'Pedioplanis husabensis', 'w16s181', 0, 0, ['118695']),
    182:('PHOLIDOBOLUS MACBRYDEI', 1, 'Pholidobolus macbrydei', 'w16s182', 0, 327, ['83708']),
    183:('PHOLIDOBOLUS PREFRONTALIS', 1, 'Pholidobolus prefrontalis', 'w16s183', 0, 327, ['83709']),
    184:('PHYLLORHYNCHUS DECURTATUS PERKINSI', 28, 'Phyllorhynchus decurtatus perkinsi', 'w16s184', 262, 0, ['18524']),
    185:('PHYSALAEMUS PUSTULOSUS RUTHVENI', 58, 'Eupemphix ruthveni', 'w16s185', 246, 0, ['5455']),
    186:('PLATYMANTIS INGERI', 1, 'Cornufer ingeri', 'w16s186', 245, 0, ['38912']),
    187:('PLETHODON ANGUSTICLAVIUS', 14, 'Plethodon cinereus angusticlavius', 'w16s187', 241, 0, ['21960']),
    188:('PLETHODON OUACHITAE', 4, 'Plethodon ouachitae', 'w16s188', 241, 0, ['7141']),
    189:('PLETHODON SERRATUS', 8, 'Plethodon cinereus serratus', 'w16s189', 241, 0, ['21961']),
    190:('PLETHODON STORMI', 1, 'Plethodon stormi', 'w16s190', 242, 0, ['39919']),
    191:('PSEUDIS PARADOXA CARIBENSIS', 1, 'Pseudis paradoxus caribensis', 'w16s191', 248, 0, ['33787']),
    192:('PSEUDOGONATODES MANESSI', 1, 'Pseudogonatodes manessi', 'w16s192', 0, 0, ['30118']),
    193:('RHINOTYPHLOPS SCORTECCI', 1, 'Typhlops scorteccii', 'w16s193', 0, 330, ['38719']),
    194:('SCELOPORUS ANAHUACUS', 1, 'Sceloporus anahuacus', 'w16s194', 0, 0, ['105995']),
    195:('SCELOPORUS UNDULATUS ERYTHROCHEILUS', 44, 'Sceloporus undulatus erythrocheilus', 'w16s195', 255, 0, ['40002']),
    200:('SPHENOMORPHUS COXI', 1, 'Sphenomorphus coxi', 'w16s200', 256, 0, ['P1740']),
    201:('SPHENOMORPHUS JAGORI GRANDIS', 2, 'Sphenomorphus jagorii grandis', 'repPinoyscincusjagori', 256, 0, ['P1723']),
    202:('SPHENOMORPHUS JAGORI JAGORI', 35, 'Sphenomorphus palustris', 'repPinoyscincusjagori', 0, 328, ['P1995']),
    203:('SPHENOMORPHUS MINDANENSIS', 1, 'Sphenomorphus mindanensis', 'w16s203', 256, 0, ['P1733']),
    204:('STENOCERCUS APURIMACUS', 1, 'Stenocercus apurimacus', 'w16s204', 0, 328, ['83706']),
    205:('STENOCERCUS EMPETRUS', 1, 'Stenocercus empetrus', 'w16s205', 0, 328, ['83707']),
    206:('TANTILLA OOLITICA', 1, 'Tantilla oolitica', 'w16s206', 0, 330, ['20077']),
    208:('TARICHA GRANULOSA GRANULOSA', 18, 'Triturus granulosus twittyi', 'w16s208', 244, 0, ['22075']),
    209:('THAMNOPHIS SIRTALIS SIMILIS', 4, 'Thamnophis sirtalis similis', 'w16s209', 0, 330, ['41520']),
    210:('THORIUS NARISOVALIS', 1, 'Thorius narisovalis', 'w16s210', 244, 0, ['39997']),
    211:('THORIUS PULMONARIS', 2, 'Thorius pulmonaris', 'w16s211', 244, 0, ['39998']),
    213:('TYPHLOSAURUS LINEATUS JAPPI', 1, 'Typhlosaurus lineatus jappi', 'w16s213', 0, 328, ['58343']),
    215:('XENOSAURUS NEWMANORUM', 1, 'Xenosaurus newmanorum', 'w16s215', 0, 328, ['41519']),
}
DATABASE={
    'w16s18':'https://reptile-database.reptarium.cz/Coelognathus/erythrurus',
    'w16s28':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-heminota',
    'w16s42':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hemiphractidae/Gastrotheca/Gastrotheca-griswoldi',
    'w16s50':'https://reptile-database.reptarium.cz/Afroedura/loveridgei',
    'w16s51':'https://reptile-database.reptarium.cz/Agama/mwanzae',
    'w16s55':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Anaxyrus/Anaxyrus-woodhousii',
    'w16s56':'https://reptile-database.reptarium.cz/Candoia/superciliosa',
    'w16s57':'https://reptile-database.reptarium.cz/Deirochelys/reticularia',
    'w16s58':'https://reptile-database.reptarium.cz/Emoia/ruficauda',
    'w16s61':'https://reptile-database.reptarium.cz/Leptophis/coeruleodorsus',
    'w16s62':'https://reptile-database.reptarium.cz/Leptotyphlops/incognitus',
    'w16s63':'https://reptile-database.reptarium.cz/Opheodrys/vernalis',
    'w16s64':'https://reptile-database.reptarium.cz/Pachydactylus/mclachlani',
    'w16s66':'https://reptile-database.reptarium.cz/Pseudemys/peninsularis',
    'w16s71':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Staurois/Staurois-natator',
    'w16s74':'https://reptile-database.reptarium.cz/Acanthodactylus/busacki',
    'w16s75':'https://reptile-database.reptarium.cz/Agama/dodomae',
    'w16s84':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Atelopus/Atelopus-carbonerensis',
    'w16s85':'https://reptile-database.reptarium.cz/Atractus/sanctaemartae',
    'w16s86':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Bolitoglossa/Bolitoglossa-engelhardti',
    'w16s87':'https://reptile-database.reptarium.cz/Bothrops/sanctaecrucis',
    'w16s88':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Anaxyrus/Anaxyrus-exsul',
    'w16s89':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Chiropterotriton/Chiropterotriton-terrestris',
    'w16s90':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Chiropterotriton/Chiropterotriton-multidentatus',
    'w16s91':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Dendrobatoidea/Dendrobatidae/Colostethinae/Colostethus/Colostethus-panamansis',
    'w16s92':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Dendrotriton/Dendrotriton-xolocalcae',
    'w16s93':'https://reptile-database.reptarium.cz/Dipsadoboa/underwoodi',
    'w16s94':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-griphus',
    'w16s95':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-aquatica',
    'w16s96':'https://reptile-database.reptarium.cz/Gambelia/wislizenii',
    'w16s99':'https://reptile-database.reptarium.cz/Lepidodactylus/aureolineatus',
    'w16s101':'https://reptile-database.reptarium.cz/Leptophis/bolivianus',
    'w16s102':'https://reptile-database.reptarium.cz/Liolaemus/dicktracyi',
    'w16s103':'https://reptile-database.reptarium.cz/Liolaemus/huacahuasicus',
    'w16s104':'https://reptile-database.reptarium.cz/Liolaemus/umbrifer',
    'w16s105':'https://reptile-database.reptarium.cz/Erythrolamprus/zweifeli',
    'w16s108':'https://reptile-database.reptarium.cz/Micrurus/bolivianus',
    'w16s109':'https://reptile-database.reptarium.cz/Monopeltis/rhodesiana',
    'w16s110':'https://reptile-database.reptarium.cz/Nerodia/paucimaculata',
    'w16s111':'https://reptile-database.reptarium.cz/Nucras/caesicaudata',
    'w16s112':'https://reptile-database.reptarium.cz/Platysaurus/imperator',
    'w16s113':'https://reptile-database.reptarium.cz/Platysaurus/maculatus',
    'w16s114':'https://reptile-database.reptarium.cz/Platysaurus/pungweensis',
    'w16s115':'https://reptile-database.reptarium.cz/Psammophis/orientalis',
    'w16s116':'https://reptile-database.reptarium.cz/Pseudemys/nelsoni',
    'w16s117':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-capito',
    'w16s119':'https://reptile-database.reptarium.cz/Sceloporus/palaciosi',
    'w16s120':'https://amphibiansoftheworld.amnh.org/Amphibia/Gymnophiona/Scolecomorphidae/Scolecomorphus/Scolecomorphus-uluguruensis',
    'w16s127':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Ambystomatidae/Ambystoma/Ambystoma-lermaense',
    'w16s128':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Ambystomatidae/Ambystoma/Ambystoma-ordinarium',
    'w16s129':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Ambystomatidae/Ambystoma/Ambystoma-velasci',
    'w16s131':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Aneides/Aneides-niger',
    'w16s135':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Bolitoglossa/Bolitoglossa-orestes',
    'w16s136':'https://reptile-database.reptarium.cz/Bothriechis/guifarroi',
    'w16s137':'https://reptile-database.reptarium.cz/Bothrops/insularis',
    'w16s138':'https://reptile-database.reptarium.cz/Brachymeles/elerae',
    'w16s139':'https://reptile-database.reptarium.cz/Sonora/palarostris',
    'w16s140':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Chiropterotriton/Chiropterotriton-dimidiatus',
    'w16s141':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Chiropterotriton/Chiropterotriton-lavae',
    'w16s142':'https://reptile-database.reptarium.cz/Aspidoscelis/costatus',
    'w16s144':'https://reptile-database.reptarium.cz/Aspidoscelis/gularis',
    'w16s145':'https://reptile-database.reptarium.cz/Aspidoscelis/rodecki',
    'w16s146':'https://reptile-database.reptarium.cz/Aspidoscelis/sackii',
    'w16s147':'https://reptile-database.reptarium.cz/Aspidoscelis/sexlineatus',
    'w16s148':'https://reptile-database.reptarium.cz/Coluber/constrictor',
    'w16s151':'https://reptile-database.reptarium.cz/Crotalus/oreganus',
    'w16s152':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Cryptotriton/Cryptotriton-nasalis',
    'w16s153':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Dendrobatoidea/Dendrobatidae/Dendrobatinae/Ranitomeya/Ranitomeya-ventrimaculata',
    'w16s154':'https://reptile-database.reptarium.cz/Dendrophidion/apharocybe',
    'w16s155':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Craugastoridae/Pristimantinae/Pristimantis/Pristimantis-paramerus',
    'w16s156':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Craugastoridae/Craugastorinae/Craugastor/Craugastor-yucatanensis',
    'w16s157':'https://reptile-database.reptarium.cz/Emoia/sanfordi',
    'w16s159':'https://reptile-database.reptarium.cz/Eremias/argus',
    'w16s160':'https://reptile-database.reptarium.cz/Plestiodon/septentrionalis',
    'w16s161':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-neotenes',
    'w16s162':'https://reptile-database.reptarium.cz/Gekko/romblon',
    'w16s163':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Dryophytes/Dryophytes-eximius',
    'w16s164':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Hyperolius/Hyperolius-argus',
    'w16s166':'https://reptile-database.reptarium.cz/Lepidodactylus/magnus',
    'w16s167':'https://reptile-database.reptarium.cz/Leptotyphlops/pembae',
    'w16s172':'https://reptile-database.reptarium.cz/Micrurus/diutius',
    'w16s173':'https://reptile-database.reptarium.cz/Enyalioides/groi',
    'w16s174':'https://reptile-database.reptarium.cz/Naja/philippinensis',
    'w16s175':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Proteidae/Necturus/Necturus-lewisi',
    'w16s176':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Proteidae/Necturus/Necturus-maculosus',
    'w16s177':'https://reptile-database.reptarium.cz/Nerodia/erythrogaster',
    'w16s178':'https://reptile-database.reptarium.cz/Ninia/sebae',
    'w16s181':'https://reptile-database.reptarium.cz/Pedioplanis/husabensis',
    'w16s182':'https://reptile-database.reptarium.cz/Pholidobolus/macbrydei',
    'w16s183':'https://reptile-database.reptarium.cz/Pholidobolus/prefrontalis',
    'w16s184':'https://reptile-database.reptarium.cz/Phyllorhynchus/decurtatus',
    'w16s185':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Engystomops/Engystomops-pustulosus',
    'w16s186':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ceratobatrachidae/Ceratobatrachinae/Platymantis/Platymantis-guentheri',
    'w16s187':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-angusticlavius',
    'w16s188':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-ouachitae',
    'w16s189':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-serratus',
    'w16s190':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-stormi',
    'w16s191':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Pseudis/Pseudis-paradoxa',
    'w16s192':'https://reptile-database.reptarium.cz/Pseudogonatodes/manessi',
    'w16s193':'https://reptile-database.reptarium.cz/Rhinotyphlops/scorteccii',
    'w16s194':'https://reptile-database.reptarium.cz/Sceloporus/anahuacus',
    'w16s195':'https://reptile-database.reptarium.cz/Sceloporus/tristichus',
    'w16s200':'https://reptile-database.reptarium.cz/Pinoyscincus/coxi',
    'w16s203':'https://reptile-database.reptarium.cz/Pinoyscincus/mindanensis',
    'w16s204':'https://reptile-database.reptarium.cz/Stenocercus/apurimacus',
    'w16s205':'https://reptile-database.reptarium.cz/Stenocercus/empetrus',
    'w16s206':'https://reptile-database.reptarium.cz/Tantilla/oolitica',
    'w16s208':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Pleurodelinae/Taricha/Taricha-granulosa',
    'w16s209':'https://reptile-database.reptarium.cz/Thamnophis/sirtalis',
    'w16s210':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Thorius/Thorius-narisovalis',
    'w16s211':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Thorius/Thorius-pulmonaris',
    'w16s213':'https://reptile-database.reptarium.cz/Acontias/jappi',
    'w16s215':'https://reptile-database.reptarium.cz/Xenosaurus/newmanorum',
}

DATABASE.update(vit16=R+'Gonatodes/vittatus',bull16='https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-catesbeianus',
                oli16=R+'Bothrops/oligolepis',lan16=R+'Bothrops/lanceolatus',sack16=R+'Aspidoscelis/parvisocius')
# A donor number is a relationship, not necessarily a unique animal. Compare its
# verbatim values with the printed catalogue, including numbers absent from it.
DONOR={
    '9305':(668586673,'20408'),'9306':(668586673,'20408'),
    '39985':(120419953,'26923'),'39986':(120419954,'26924'),
    '39995':(120422866,'26979'),'39996':(120422867,'26980'),
    '39987':(120449471,'27203'),'39988':(120449472,'27204'),
    '39980':(120360766,'22831'),'39981':(120367275,'27325'),'39982':(120363672,'27314'),
    '39984':(120419967,'27068'),'39983':(120420000,'27101'),
    '39997':(120656290,'26850'),'39998':(120656504,'30999'),
    '40000':(1061334350,'UCM:Herp:1558'),'40001':(1061391854,'UCM:Herp:8383'),
    '40002':(1061372801,'UCM:Herp:5047'),'40003':(1061334142,'UCM:Herp:15369'),
    'S8114':(668678093,'1026'),'S8116':(668678614,'2535'),
    'S8113':(668679305,'1334'),'S8115':(668678090,'1022'),
    '9307':(668572375,'4588'),'S8143':(668580772,'13671'),'S8160':(668574853,'7385'),
    '3297':(668588224,'22515'),'3458':(668588225,'22516')}
MCZ={'8694':'A-12292','8695':'A-12293','23932':'R-46121','23933':'R-26825','10594':'A-17728','R2682':'R-17624'}
def sources(cite):
    accounts(cite,DATABASE)
    for num in [*MCZ.values(),'A-31734','A-24102','A-19734','R-17699','A-19890','A-19209']:
        cite('har'+num,'Museum of Comparative Zoology. MCZbase, Herpetology '+num+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+num,'Identification, event, remarks and identifiers')
    for key,num in sorted(set(DONOR.values())):
        data=json.loads((BASE/f'rec16{key}.json').read_bytes())
        row={k.split('/')[-1]:v for k,v in data.items()}
        assert row['catalogNumber']==num,(key,num)
        inst='University of Colorado Museum' if num.startswith('UCM:') else ('Field Museum, FMNH' if str(key).startswith('668') else 'University of Illinois Museum of Natural History, UIMNH')
        cite('cat'+str(key),inst+' '+num+'. Supplier record via GBIF.','https://www.gbif.org/occurrence/'+str(key)+'/verbatim',
             'Original supplier fields, number, identification and available event data')
    cite('mar16','Marx, H. (1958). Catalogue of type specimens of reptiles and amphibians in Chicago Natural History Museum. Fieldiana, Zoology 36, 407–496.',
         'https://archive.org/details/catalogueoftypes364marx','Type entries, former names and numbered lots')
    cite('pac16','Bauer, A. M., T. Lamb & W. R. Branch (2006). A revision of the Pachydactylus serval and P. weberi groups of southern Africa. Proceedings of the California Academy of Sciences 57.',
         'https://the-eis.com/elibrary/sites/default/files/downloads/literature/A%20Revision%20of%20the%20Pachydactylus%20serval%20and%20P_weberi%20Groups%20of%20Southern%20Africa.pdf','Pachydactylus mclachlani, p. 638, figs. 95, 97–98 and measurement table')
    cite('du16','Espinoza, R. E. & F. Lobo (2003). Two new species of Liolaemus lizards from northwestern Argentina. Herpetologica 59, 89–105.',
         'https://www.csun.edu/~ree77914/web.pdfs/dicktracyi.umbrifer.pdf','Original series and appendix')
    cite('lio16','American Museum of Natural History. Liolaemidae. Taxonomic catalogue, 20 January 2016.',
         'https://www.amnh.org/content/download/50889/771947/file/LIOLAEMIDAE_20Jan16.pdf','Liolaemus type accounts')
    cite('pit16','Townsend, J. H. et al. (2013). A relict lineage and new species of green palm-pitviper. ZooKeys 298, 77–105.',
         'https://doi.org/10.3897/zookeys.298.4834','Bothriechis guifarroi, paratypes, pair of males collected 28 July')
    cite('cad16','Cadle, J. E. (2012). Cryptic species within the Dendrophidion vinitor complex in Middle America. Bulletin of the Museum of Comparative Zoology 160.',
         'https://doi.org/10.3099/0027-4100-160.4.183','pp. 198–199, D. apharocybe, paratopotypes')
    cite('mont16','Montes-Correa et al. (2021). Pseudogonatodes. Zootaxa 4915 (1).',
         'https://teddylab.yoluka.org.co/wp-content/uploads/2022/01/32.-Montes-Correa-et-al-2021a.pdf','p. 58, appendix of material examined, P. manessi')
    cite('gan16','Gans, C. & R. F. Laurent (1965). Notes on a herpetological collection from the Somali Republic. IV. Snakes.',
         'https://carlgans.org/wp-content/uploads/2019/08/notes_herp_somali_republic_part2.pdf','pp. 56–57, Typhlops scorteccii, original paratypes')

# Page numbers in the numbered checklists refer to print, not PDF sequence.
PAGES={55:'2–3',59:'16',63:'48',88:'2',110:'48',117:'6',131:'11',147:'25',148:'39',151:'40',161:'16',175:'17',176:'17',177:'47',184:'49',190:'19',195:'36',208:'21',209:'54'}
MORE={28:['harA-31734'],29:['p19 p. 115, original account'],42:['harA-24102'],57:['tt p. 162, miaria'],58:['pj12 p. 98, Emoia ruficauda'],
      64:['pac16'],66:['tt p. 180, peninsularis'],71:['stejnegeri','t20 Taylor, Megalophrys stejnegeri, p. 347 ff.'],
      91:['harA-19209'],137:['harR-17699'],191:['harA-19890'],160:['ss p. 33, obtusirostris'],
      86:['mar16 p. 417, lot 20408'],99:['pj12 p. 97, Lepidodactylus aureolineatus'],100:['p19 p. 113, original account'],
      102:['du16 p. 92 and appendix, p. 105','lio16 p. 17'],103:['lio16 p. 26'],104:['du16 pp. 96–97 and appendix, p. 105','lio16 p. 65'],
      106:['p17 p. 377, original account'],107:['p19 p. 118, original account'],116:['tt p. 179, nelsoni'],123:['p17 p. 356, original account'],136:['pit16'],138:['p17 p. 273, original account'],
      142:['w16s146','mar16 p. 456, balsas'],143:['mar16 p. 455, occidentalis'],
      144:['mar16 p. 456, meeki'],146:['sack16'],152:['mar16 p. 418, nasalis'],153:['harA-19734'],154:['cad16'],
      157:['mar16 p. 458, sanfordi'],159:['mar16 p. 459, barbouri'],171:['p17 p. 374, original account'],174:['snake22 p. 267, table 57, no. 464'],
      179:['p18 p. 364, original account'],192:['mont16'],193:['gan16'],200:['pj12 p. 100, original account'],201:['t22 p. 195, original account'],202:['pj12 p. 102, palustris','t22 p. 194, jagori palustris'],203:['pj12 p. 99, original account']}
for i in (142,143,144,146):
    MORE[i].extend(['code Article 73.2.2, effect on other syntypes','lecto Article 74, lectotype fixation'])

def cites(i,refs,c=None):
    _,_,orig,key,pg,sup,_=SERIES[i]
    keys=[key,'ipt',*MORE.get(i,[])]
    if pg:keys.append(f'cm p. {pg}, {orig}')
    if sup and c!='90370':keys.append(f'ann51 p. {sup}, {orig}')
    if i in PAGES:keys.append('ss pp. '+PAGES[i] if '–' in PAGES[i] else 'ss p. '+PAGES[i])
    if c in DONOR:keys.append('cat'+str(DONOR[c][0]))
    if c in MCZ:keys.append('har'+MCZ[c])
    return refs(*keys)

def names(add,refs,NO,PRO,HOLD):
    pending=set(SERIES)-{29,100,106,107,123,171,179,201}
    def assess(i,reason,limit,target='',auth='',family='',alternative='',hold=False):
        label,n,orig,_,_,_,cs=SERIES[i]
        pending.remove(i)
        d={}
        if family:d['Family']=family
        if target:
            a=label.capitalize().split()
            b=target.split()
            d.update({k:y for k,x,y in zip(('Genus','Species','Subspecies'),a,b) if x!=y})
            if len(b)<len(a):
                d['Subspecies']='Raised to species' if i in (50,51,61,62,75,89,101,108,109,110,115,131,167,172,213) else 'No separate subspecies'
        assert not (hold and d)
        add(label,n,HOLD if hold else PRO if d else NO,reason,limit,cites(i,refs,cs[0] if len(cs)==1 else None),auth,
            (target or label.capitalize()) if d else '',d,alternative=alternative,history=orig)
    # Elevations attach to a described form. A date discrepancy, non-type or
    # secondary identification within a series still needs a voucher check.
    elev={
        50:('Afroedura loveridgei','Broadley, 1963','Broadley’s form is treated as a species, distinguished from transvaalica in the account anchored to former UM 4030.','Verify pore and scale counts in the UM series before extending the comparison to new material.'),
        51:('Agama mwanzae','Loveridge, 1923','The account traces lionotus and planiceps combinations to the same name and expressly includes CM 4363–65.','Separate these Loveridge records from the earlier October series of dodomae.'),
        61:('Leptophis coeruleodorsus','Oliver, 1942','Oliver described this as a species. The account follows the revised limits of the ahaetulla group and includes haileyi here.','Check dorsal coloration in life, head scales and field tags. The catalogue corrects one published number.'),
        62:('Leptotyphlops incognitus','Broadley & Watson, 1976','The current account separates the former conjunctus race under incognitus and identifies UM 6121 as its type.','Verify the original series and scale rows. The supplement lists two of these three CM numbers.'),
        75:('Agama dodomae','Loveridge, 1923','The account includes CM 4361–62 under dodomae, originally described within lionotus and later placed under agama.','Use the species rank here. Recognition of ufipae in the account does not require adding another rank to these records.'),
        89:('Chiropterotriton terrestris','(Taylor, 1941)','Frost distinguishes terrestris from chondrostega and records Rabb’s subspecific combination. Taylor’s name is anchored by EHT-HMS 23354.','The former Illinois records use chondrostega. Check manus, pes and dentition against topotypes and the modern diagnoses.'),
        101:('Leptophis bolivianus','Oliver, 1942','The revised account separates bolivianus from ahaetulla and anchors the comparison to UMMZ 67973.','Check the pre- and post-1915 Steinbach series separately against the scale diagnosis.'),
        108:('Micrurus bolivianus','Roze, 1967','The account treats Roze’s annellatus form as a distinct species and traces the older combinations to the Hamburg female.','Check annulus pattern and scalation. The account lists CM among other material and the supplement specifies the two paratypes.'),
        109:('Monopeltis rhodesiana','Broadley, Gans & Visser, 1976','The species account distinguishes the karyotype from capensis and lists both former UM numbers. It uses rhodesiana for the original form and current species.','Compare annuli and head plates with UM 28699. No chromosome count is inferred for either CM specimen.'),
        110:('Nerodia paucimaculata','(Tinkle & Conant, 1961)','The reptile account cites Densmore et al. for species status. SSAR also separates paucimaculata from harteri.','Compare pattern and provenance with AMNH 85542. Check the two other records independently.'),
        115:('Psammophis orientalis','Broadley, 1977','The current account separates Broadley’s eastern form from subtaeniatus and places the genus in Psammophiidae.','Check dorsal stripes, subcaudals and the two 1917 labels independently.'),
        131:('Aneides niger','Myers & Maslin, 1948','Both Frost and SSAR recognize the former flavipunctatus race as a species. The donor explicitly ties the paratype to the original name.','Verify provenance and diagnostic proportions before extending this treatment to the other three specimens.'),
        167:('Leptotyphlops pembae','Loveridge, 1941','Harvard documents emini pembae and the Carnegie exchange. The current account recognizes pembae apart from nigricans.','Resolve three competing dates against the ledger and original field label.'),
        172:('Micrurus diutius','Burger, 1955','The species account separates Burger’s form and explicitly lists Carnegie 7925.','Check ring groups against the diagnosis and Netting’s 1929 notes.'),
        213:('Acontias jappi','(Broadley, 1968)','The account traces jappi from Typhlosaurus lineatus to a separate species in Acontias. The later museum determination agrees.','Confirm the identity of UM 7902 and compare the limb-free skink’s head shields with the original material.')}
    for i,(name,author,reason,limit) in elev.items():
        assess(i,reason,limit,name,author,'Psammophiidae' if i==115 else '',
               'Wallach et al. retained diutius in the synonymy of lemniscatus.' if i==172 else '')
    # No change is a comparison at the recorded ranks and says nothing about
    # repository, original designation, or the identification of other vouchers.
    same={
      28:('Frost recognizes heminota apart from bakeri. MCZ A-31734 anchors the original trinomial.','Compare toe discs and dorsal markings with the 1959 holotype before attributing the 1961 series to a narrower population.'),
      42:('Frost treats the former boliviana form as a species. Harvard retains the original designation for MCZ A-24102.','Confirm the Griswold shipment and original paratype list independently of the present binomial.'),
      56:('The reptile account retains crombiei in superciliosa with USNM 521718 as the holotype.','Recover the 2001 numbered list and compare scale counts in the three Lewellen specimens.'),
      57:('The turtle checklist and reptile account retain miaria. The latter explicitly includes CM 5443–45.','Check plastral pattern and shell proportions before assigning the other records to this subspecies.'),
      58:('Taylor’s ruficauda remains in Emoia. The reptile account lists CM among the paratype repositories.','Check limb proportions and subdigital lamellae against Taylor’s series.'),
      64:('Bauer, Lamb and Branch figure the three CM paratypes. The species remains recognized under their binomial.','Use separate adult and juvenile comparisons. Juvenile banding alone can resemble another species.'),
      74:('The current busacki account recognizes Salvador’s species, identifies the British Museum holotype and includes CM among repositories.','Compare lateral scalation with the other members of the pardalis group.'),
      84:('Frost accepts carbonerensis and gives BMNH 1968.940 as the holotype. The publication date differs from the museum note.','Check the original type list by JAR numbers and compare adult proportions.'),
      85:('The account retains Dunn’s sanctaemartae and identifies UMMZ 48298 as the name bearer.','Compare ventrals and subcaudals separately. One tail is incomplete.'),
      86:('Frost accepts Schmidt’s Oedipus engelhardti in Bolitoglossa. Marx documents the donor lot.','Only the split-lot record or individual tags can distinguish the two exports.'),
      87:('The account retains sanctaecrucis and names IBSP 24575 as the holotype. It dates the name to 1966.','Check the issue date and the two independent Steinbach labels against Hoge’s list.'),
      90:('Frost places Taylor’s Oedipus taxon in Chiropterotriton with the ending multidentatus. Both Illinois records use this combination.','Use the individual EHT-HMS numbers to compare dentition with the original series.'),
      92:('Frost places Taylor’s Bolitoglossa xolocalcae in Dendrotriton. The Illinois determinations agree.','Check the Smith tags and digits against the USNM type series.'),
      93:('The current account recognizes underwoodi apart from unicolor and includes CMNH among repositories.','Recover Rasmussen’s specimen list and annotation dates before accepting the individual assignments.'),
      94:('Frost retains Crombie’s griphus and identifies the holotype as USNM 250000.','Compare the two field numbers with the deposited paratype list and verify toe characters.'),
      95:('Frost treats aquatica as a species under Rose and Bush’s name. The CM catalogue records the original collecting party.','Verify stream provenance and larval or adult characters separately from the group name.'),
      99:('Taylor’s aureolineatus remains a species of Lepidodactylus under the reptile account.','Check scans of the original description and the preserved digits and color pattern separately.'),
      111:('The current account recognizes Broadley’s caesicaudata and identifies UM 12380 as the holotype.','Compare the separate UM accessions with the 1972 list and verify tail pattern.'),
      112:('The imperator account retains the species and identifies NMSR 4819 as the name bearer.','Confirm the individual exchange numbers and compare adult coloration and head shields.'),
      113:('The account lists the nominate maculatus form and traces the name to UM 8054.','Check the UM tag sequence and scalation before excluding other forms.'),
      114:('Broadley’s blakei is retained within pungweensis in the current subspecies list.','Check locality labels and pattern against the blakei series separately from the nominate form.'),
      116:('The turtle checklist and reptile account recognize nelsoni. The latter includes CM among paratype holdings.','Compare the two early collections separately and verify shell and jaw characters where identifications are in doubt.'),
      119:('The account recognizes palaciosi and reports two numbers for its MZFC holotype.','Match donation and field lists before using either holotype number to interpret these undated records.'),
      128:('Frost records Taylor’s original ordinaria under the neuter ordinarium. The former Illinois record agrees.','Check the historic label and developmental stage before drawing an individual diagnosis from size.'),
      135:('Frost retains orestes under Brame and Wake’s combination with a separate BMNH holotype.','Resolve the collecting attribution and compare the original material.'),
      136:('The original authors explicitly list the CM male under guifarroi. The reptile account retains the name.','Keep the tissue and dissected parts associated with this voucher. Check any sequence independently.'),
      137:('The current account places Amaral’s Lachesis insularis in Bothrops. The Harvard record agrees on name and original identifier.','Verify the exchange against both ledgers. Current physical disposition remains uncertain.'),
      138:('Taylor’s elerae remains in Brachymeles under the current account, which lists CM as a paratype repository.','Check the original tag and digit counts. The surviving catalogue entry gives no detailed provenance.'),
      148:('SSAR and the reptile account both retain paludicola within constrictor.','Verify this subspecific determination independently of the type series for helvigularis.'),
      152:('Frost places Dunn’s Oedipus nasalis in Cryptotriton. The donor retains the original genus.','Check nasal characters and the exchanged number with the Field Museum register.'),
      157:('The account retains sanfordi in Emoia. Marx includes the former number in the Wala series.','Confirm the transfer and compare scales with the 1930 series.'),
      159:('The recorded name agrees at species rank with Marx and the current account, which lists barbouri within argus.','Do not add a subspecies solely from a historical type note. Verify the skipped donor number.'),
      161:('Frost and SSAR retain neotenes, with limits of some drainage populations still under discussion.','Preserve provenance and verify the sampled population before applying any finer split.'),
      162:('The current account retains Brown and Alcala’s Gekko romblon and includes CM among the paratype repositories.','Check the field tag and diagnostic tuberculation in the original series.'),
      166:('The current account recognizes magnus in Lepidodactylus under Brown and Parker’s name.','Trace the gifted number against the Menzies series and check toe scansors.'),
      174:('Taylor described the Philippine form within naja. The current account recognizes philippinensis separately.','Reconcile the hatching record, date and original scale table independently of rank.'),
      175:('Frost and SSAR separate lewisi from maculosus. Harvard also links the former number to lewisi.','Reconcile the conflicting years against the Lewis field record.'),
      176:('The modern accounts treat stictus within maculosus. The specimen is recorded at species level.','Check original provenance before applying any narrower concept to the other animals.'),
      178:('The account retains morleyi in sebae and the Harvard type record supports that spelling.','Verify the transfer date separately from the collecting date.'),
      181:('The reptile account retains husabensis under the original genus with the adult SMWN 4424 as holotype.','Match the CM animal to a numbered specimen of the original series before accepting paratype status.'),
      182:('The reptile account retains Montanucci’s macbrydei in Pholidobolus, distinct from prefrontalis.','Check prefrontal shields and the original May collecting entry.'),
      183:('The reptile account retains Montanucci’s prefrontalis as a separate species of Pholidobolus.','Check head scales and the June collecting entry independently of macbrydei.'),
      187:('Frost recognizes Grobman’s former cinereus form as angusticlavius, anchored by AMNH 40366.','Check dorsal pattern and collecting provenance before extending the type comparison to other lots.'),
      188:('Frost retains ouachitae under Dunn and Heinze’s name. The type catalogue supplies the CM collecting event.','Compare the original series and mountain populations independently.'),
      189:('Frost recognizes serratus apart from cinereus. Grobman’s name is anchored by FMNH 39464.','Check series identity and geography separately from the name comparison.'),
      190:('SSAR and Frost retain stormi under Highton and Brame’s name.','Check the 1964 tag and characters separating the species from asupak.'),
      192:('The current account retains manessi. The comparative appendix lists CM 30118 as a paratype.','Check the original description and specimen label before amending its type history.'),
      194:('The account retains anahuacus. Its MZFC 044 is distinct from the name bearer of palaciosi.','Recover the original donation entry and confirm the number in the type list.'),
      204:('The reptile account accepts apurimacus under Fritts’s name. The CM supplement lists this number.','Verify the 1969 collecting event against Fritts’s material and compare scalation.'),
      205:('The reptile account retains empetrus in Stenocercus. The CM supplement separates its type entry from apurimacus.','Verify the separate 1970 event and original series.'),
      206:('The account retains oolitica in Tantilla with UF 17326 as the name bearer.','Check the early Campbell label and head pattern against the original series.'),
      209:('SSAR and the reptile account both retain Rossman’s similis within sirtalis.','Trace the LSU exchange and pattern documentation before applying the subspecies beyond the type record.'),
      210:('Frost retains narisovalis and traces the holotype to EHT-HMS 17859, distinct from the CM field tag.','Check nostril shape and limb proportions against the series for pulmonaris.'),
      211:('Frost retains pulmonaris as a separate Thorius species. The former Illinois identification agrees.','Verify the separate field tag and diagnostic characters against narisovalis.'),
      215:('The current account retains Taylor’s Xenosaurus newmanorum as a species.','Match the Newman label to the original list and the LSU transfer.')}
    for i,(reason,limit) in same.items():assess(i,reason,limit)

    assess(140,'Frost documents Bolitoglossa dimidiata under Chiropterotriton dimidiatus. The former Illinois identification agrees.','Check proportions against the EHT-HMS 17677 series.')
    assess(141,'Frost documents Taylor’s Bolitoglossa lavae under Chiropterotriton. The Illinois record agrees.','Confirm the field tag separately from EHT-HMS 28937, the holotype.')
    for i,page in [(102,17),(103,26),(104,65)]:
        assess(i,f'The AMNH catalogue on p. {page} and the current reptile account agree on Liolaemidae. Both retain the recorded binomial.',
               'Compare only the family here. The original numbers and field tags require separate checks.',family='Liolaemidae')
    for i,why,lim,alt in [
        (55,'Frost lists velatus under Anaxyrus woodhousii and discusses separate species treatment. The later CM record uses the nominate form.','Test the Sanders series against USNM 131869, original coloration and evidence for admixture.','Recognition as Anaxyrus velatus and retention within woodhousii imply different limits.'),
        (66,'Carr’s peninsularis is a species in the turtle checklist. The reptile account explicitly includes CM 9875–77. The label concinna floridana covers more than this series.','Check plastral and carapacial pattern, head stripes and original Marchand tags. Separate the other turtles before recommending a group name.','Pseudemys peninsularis is supported for the historical series. The broader label also requires comparison with floridana and concinna.'),
        (71,'The Staurois determination conflicts with the published Megalophrys type assignment of three numbers. The two names belong to different frog families.','Inspect digital discs, cranial and eyelid tubercles, original tags and the ledger around both series. Do not extend the type assignment to neighboring frogs.','The museum determination may stand or the type numbers may represent Taylor’s horned frog. An entry or label transposition remains possible.'),
        (91,'Grant restored panamansis from the synonymy of inguinalis. The museum determination and the identification attached to Harvard’s holotype still use inguinalis.','Compare the original series to MCZ A-19209 and check the third CM specimen independently.','Colostethus panamansis is the current comparison for the two historical paratypes.'),
        (127,'Frost applies the Everson et al. synonymy under lermaense but also documents retention of granulosum. Both museum records use granulosum.','Compare the original population with the sampling and diagnosis of lermaense and check the donor label.','Ambystoma lermaense under the broader treatment.'),
        (129,'The historical series is subsalsum. Its holotype is FMNH 100007, distinct from FMNH 212392 for taylori. Frost places both under velasci pending stronger molecular evidence.','Check the 1942 versus 1943 conflict, the original series and evidence for independent population history.','The CM determination taylori and the Illinois determination tigrinum differ from the broader velasci comparison.'),
        (139,'The reptile account moves palarostris into Sonora but flags inconsistent treatment of organica in Cox et al.','Compare head pattern and scales with SDNHM 40673 and assess both CM animals separately.','Sonora palarostris with or without organica.'),
        (142,'Marx and the current sackii account put balsas under sackii. The CM label instead uses costatus and the 1938 determination mentions gularis.','Check scalation, the Meek tag, the original Gadow series and lectotype history. Neither the second record nor this specimen can be assigned by the donor name alone.','Aspidoscelis sackii versus A. costatus or A. gularis.'),
        (146,'The account places australis under Aspidoscelis sackii. FMNH 1022 uses parvisocius while the 1938 annotation invokes gularis.','Trace the actual split from FMNH 1022, compare scalation and test the remaining specimens separately.','Retain the three competing identifications until the historic series can be reconciled.'),
        (153,'Caldwell and Myers removed ventrimaculata from quinquevittata. Frost warns of additional diversity under ventrimaculata. Harvard’s name bearer is MCZ A-19734.','Check the original MCZ exchange, dorsal and ventral markings and revision vouchers. The documented collecting itinerary spans more than a single point.','Ranitomeya ventrimaculata is the comparison for Shreve’s name. The determination on this paratype could differ.'),
        (177,'SSAR now retains two US subspecies in erythrogaster after reviewing the limited support for older forms. The account does not sustain flavigaster as a separate lineage.','Review the individual populations, contact zone and original phenotype. Do not assign the full group on the basis of state alone.','Compare the western transversa treatment with recognition at species rank alone.'),
        (191,'Frost traces Gallardo’s caribensis to MCZ A-19890 under paradoxa and reviews subsequent changes to the complex. CM retains the race.','Verify the Gans tag and compare the island series with the relevant mainland revision before dropping or promoting the epithet.','Pseudis paradoxa at species rank is the broader comparison.'),
        (195,'The reptile account lists Maslin’s erythrocheilus under tristichus. SSAR notes incomplete separation from cowlesi. The Colorado record retains undulatus.','Compare the Maslin series and other populations independently with the revised limits and relevant hybrid zones.','Sceloporus tristichus is a historical-name candidate. The CM group could span more than one lineage.')]:
        assess(i,why,lim,alternative=alt,hold=True)
    for i,target,author,reason,limit in [
        (18,'Coelognathus erythrurus psephenourus','(Leviton, 1979)','The current account retains Leviton’s form in Coelognathus with both endings in -us.','Check body scale characters only where the material survives.'),
        (59,'Eurycea tynerensis','Moore & Hughes, 1939','Frost places griseogaster under tynerensis following Bonett and Chippindale. SSAR also recognizes tynerensis.','Compare metamorphic and larval material separately. Verify the other collecting series before applying the synonymy beyond the name.'),
        (63,'Opheodrys vernalis','(Harlan, 1827)','SSAR recognizes vernalis without a subspecies. The reptile account lists borealis in the historical synonymy.','Check Grobman’s original list against the three CM events. This comparison does not establish their individual type status.'),
        (88,'Anaxyrus exsul','(Myers, 1942)','Frost traces Myers’s Bufo name directly to Anaxyrus and SSAR recognizes the same species.','Check the original series against UMMZ 83357.'),
        (96,'Gambelia wislizenii','(Baird & Girard, 1852)','The reptile account reports that the punctatus pattern occurs sporadically across the range, supporting synonymy within wislizenii.','Keep individual pattern observations and verify the original tags independently.'),
        (105,'Erythrolamprus zweifeli','(Roze, 1959)','The current account places Roze’s Leimadophis species, subsequently catalogued under Liophis, in Erythrolamprus.','Check both the corrected catalogue number and the distinct Holt entry.'),
        (117,'Lithobates capito','(LeConte, 1855)','Frost and SSAR use Lithobates and recognize capito. Frost includes stertens in the name history.','Compare the two historical paratypes with other gopher frogs independently of this generic choice.'),
        (120,'Scolecomorphus uluguruensis','Barbour & Loveridge, 1928','Frost gives uluguruensis in the original combination. Both Harvard entries use uluguruensis.','Compare the physical labels with the printed series. Only the epithet changes.'),
        (143,'Aspidoscelis costatus occidentalis','(Gadow, 1906)','The reptile account retains occidentalis within costatus under Aspidoscelis and explicitly cites CM 8116.','Apply only the genus comparison. The earlier gularis identification and role after lectotype selection require separate checks.'),
        (144,'Aspidoscelis gularis gularis','(Baird & Girard, 1852)','The reptile account retains the nominate form under Aspidoscelis and includes Gadow’s meeki in the same species history.','Apply the genus comparison only. Check the lectotype history and compare other populations separately.'),
        (145,'Aspidoscelis rodecki','(McCoy & Maslin, 1962)','The current account and donor record agree on rodecki as a species in Aspidoscelis.','Check the original unisexual series and distinguish the donor’s voucher annotation from a formal designation.'),
        (147,'Aspidoscelis sexlineatus sexlineatus','(Linnaeus, 1766)','SSAR and the current reptile account retain the nominate form in Aspidoscelis. The latter records pauciporus as a replacement name for oligoporus.','Change the genus only. Do not infer that every six-lined racerunner belongs to the historical type population.'),
        (151,'Crotalus oreganus abyssus','Klauber, 1930','SSAR and the reptile account place abyssus under oreganus. The subspecific name survives this reassignment.','Compare the Klauber tag and check regional intergradation.'),
        (154,'Dendrophidion apharocybe','Cadle, 2012','Cadle’s original species heading and numbered paratopotype list support apharocybe. The later identification uses that ending even though its type note repeats apharocyte.','Correct the recorded epithet only. Retain the original type-note spelling as evidence.'),
        (155,'Pristimantis paramerus','(Rivero, 1984)','Frost traces Rivero’s name to Pristimantis in Craugastoridae and distinguishes actual publication from the volume year.','Verify the UPRM number and the original series independently of family placement.'),
        (156,'Craugastor yucatanensis','(Lynch, 1965)','Frost places Lynch’s species in Craugastor within Craugastoridae. The older generic placement is preserved in the original combination.','Resolve the two June dates against Dolan’s label.'),
        (160,'Plestiodon septentrionalis obtusirostris','(Bocourt, 1879)','The reptile account and SSAR retain the label epithet in Plestiodon. Treatment of the historical pallidus series varies.','Transfer the genus only. Compare the actual type with the pallidus and obtusirostris diagnoses before applying either.'),
        (163,'Dryophytes eximius','(Baird, 1854)','Frost follows the transfer to Dryophytes with agreement in -us and reports Duellman’s synonymy of microeximia.','Check other populations separately. The older Hyla treatment persists in both catalogues.'),
        (164,'Hyperolius argus','Peters, 1854','Frost records the synonymy of ahli and Poynton’s explicit rejection of subspecies status.','Preserve the historical assignment to the MCZ 20682 series and compare sex-specific pattern.'),
        (173,'Enyalioides groi','(Dunn, 1933)','The account follows Torres-Carvajal et al. in nesting Morunasaurus within Enyalioides. The former genus remains a clade name in that treatment.','This is a genus comparison. Compare head and tail spines against MCZ 34875 if identity is questioned.'),
        (184,'Phyllorhynchus decurtatus','(Cope, 1868)','The account cites Gardner and Mendelson on lack of consistent geographic variation supporting subspecies. SSAR lists decurtatus alone.','Retain the pattern and original Klauber number for future population comparisons.'),
        (185,'Engystomops pustulosus','(Cope, 1864)','Frost places the species in Engystomops, Leptodactylidae and records Rivero’s synonymy of ruthveni. The later CM determination still carries that epithet.','Apply this to the historical name. Do not use a single type locality to assign the other frogs to acoustic or genetic lineages.'),
        (186,'Platymantis guentheri','(Boulenger, 1882)','Frost cites Brown et al. for synonymy of ingeri under guentheri. The later determination agrees.','Resolve the event-year conflict and confirm the former SU tag before applying this to the specimen.'),
        (193,'Rhinotyphlops scorteccii','(Gans & Laurent, 1965)','The original description and reptile account both give scorteccii with two final i’s. The type note and current CM spelling each lose a different letter.','Check the date against the Savage series separately from the spelling.'),
        (200,'Pinoyscincus coxi','(Taylor, 1915)','The current account traces Taylor’s coxi to Pinoyscincus. The generic transfer also appears in the later CM determination.','Verify the collecting month and check scales against the original form and divergens.'),
        (202,'Pinoyscincus jagori jagori','(Peters, 1864)','The reptile account includes palustris in the history of jagori and retains the nominate form in Pinoyscincus.','Transfer the genus only. The account warns of confusion with abdictus. Check scalation on the remaining vouchers.'),
        (203,'Pinoyscincus mindanensis','(Taylor, 1915)','The reptile account and later determination agree on Pinoyscincus for Taylor’s mindanensis.','Confirm the original tag and resolve the July versus September dates.'),
        (208,'Taricha granulosa','(Skilton, 1849)','Frost lists twittyi as no longer recognized. SSAR lists granulosa without named subspecies.','Compare the Twitty series separately from other populations and preserve the historical race name.')]:
        assess(i,reason,limit,target,author,{155:'Craugastoridae',156:'Craugastoridae',185:'Leptodactylidae'}.get(i,''))
    assert not pending,pending
    add('GONATODES VITTATUS',51,NO,'The reptile account retains vittatus in Gonatodes and recognizes the family Sphaerodactylidae. The recorded ranks agree.',
        'The account notes chromosome variation. Compare locality series and avoid delimiting populations by the name alone.',refs('vit16','ipt'))
    add('RANA CATESBEIANA',723,PRO,'Frost and SSAR place the bullfrog in Lithobates with the masculine ending catesbeianus.',
        'A combination change only. Distinguish native and introduced populations and check juvenile determinations individually.',
        refs('bull16','ss p. 6, catesbeianus','ipt'),'(Shaw, 1802)','Lithobates catesbeianus',{'Genus':'Lithobates','Species':'catesbeianus'},
        'Rana in the broader generic sense retains the original ending.')
    add('BOTHROPS LANCEOLATUS',3,HOLD,'The modern concept is a Martinique species. The three CM entries have conflicting provenance, incomplete preservation or an exchange under a different name.',
        'Recover original labels and the receiving ledger. The historic determination cannot resolve the group to species.',
        refs('lan16','harR-17699','ipt'),alternative='The Steinbach animal may be the specimen now under sanctaecrucis at Harvard.')
    add('BOTHRIOPSIS OLIGOLEPIS',1,PRO,'The current account places oligolepis in Bothrops. The later CM record agrees on the combination.',
        'Keep the liver sample associated with the original voucher. A similar number in an exchange record concerns a different collector and animal.',
        refs('oli16','harR-17699','ipt'),author='(Werner, 1901)',name='Bothrops oligolepis',change={'Genus':'Bothrops'})

# Each entry has been compared to the cited type entry, not just a string
# match. Uncorroborated numbers explicitly retain the museum-only status.
NOTES={
18:'Leviton’s series in the supplement runs from R2658 through R2664. CM dates Taylor’s first two entries to January 1916. The other five are dated only to 1915.',
28:'McCoy and Richmond list 37781–85, Whiteman, 17 March 1961. Harvard’s holotype is a separate 1959 record.',
29:'Taylor’s December 1916 collection agrees with the five consecutive numbers listed for mindorensis in the CM catalogue.',
42:'CM describes a Griswold gift from Harvard, 28 April–5 May 1939. Frost cites p. 83 and MCZ A-24102 as holotype. The CM note cites p. 82. No numbered link from this gift to the published paratypes was established.',
50:'The supplement lists 47582 and 61593–94 under loveridgei. Broadley’s collecting dates differ. Compare the Umtali exchange ledger to the original series under UM numbers.',
51:'Both the CM catalogue and the reptile account list 4363–65. Loveridge’s 20 October 1922 event distinguishes them from the dodomae pair.',
55:'The Sanders event of 8 March 1951 matches the three CM numbers in the catalogue. Original Sanders 1891 is the holotype, a different animal.',
56:'The Lewellen field tag and 1944 collecting event predate the 1996 holotype USNM 521718. The account supports the name. The exact paratype entry on the cited p. 291 still needs checking.',
57:'Bevan’s April 1931 series matches the CM catalogue. The turtle account explicitly lists 5443–45 among paratypes of miaria.',
58:'McCoy and Richmond list 1803–05, Taylor, June 1912. The reptile account identifies CM as a repository but gives no individual CM tags.',
59:'The type catalogue lists 20080–81 separately from the six specimens at 20082. The three records share the 11 April 1941 event.',
61:'The catalogue lists this number under Oliver’s coeruleodorsus. CM records Oliver’s determination in 1941.',
62:'The supplement lists 61611–12 under incognitus. Compare the earlier Umtali number with the original series.',
63:'CM attributes this record to Grobman’s 1992 borealis series. The modern account traces the name but does not establish this paratype number. Check the original list and locality wording.',
64:'The original description lists this member of the 28 March 1990 Freed series. CM notes a 1992 determination and a 2006 reconsideration.',
66:'McCoy and Richmond place 9875–77 with Carr’s peninsularis and report Marchand, 20 February 1938. The reptile account independently gives the range. Both facts concern the type series.',
71:'McCoy and Richmond explicitly include 3301–03 under Megalophrys stejnegeri with the data of holotype 3394, 10 August 1912. CM instead records Staurois natator and a July–September interval. Taylor’s description alone does not tie this number to a particular animal. Compare the label with the 3395 and 3398–99 series.',
74:'The supplement lists 55212–13. CM records Busack on 11 July 1971 and the reptile account lists CM among repositories. Reconcile the individual labels with Salvador’s material.',
75:'The reptile account and the CM catalogue both include 4361–62. The Harvard exchange concerns Loveridge’s 11 October 1922 event.',
84:'The Rivero event of 17 November 1968 is recorded with a JAR tag. Frost dates the description to 1974, CM to 1972. Check the issue and the original numbered list before confirming the paratype.',
85:'McCoy and Richmond distinguish the two H. H. Smith events in 1901.',
86:'Marx lists FMNH 20408 as an 80-animal lot. The Field record and CM catalogue give 9 March 1934. The CM export leaves the date blank. CM 9305 and 9306 share a donor number, not an individual identity.',
87:'The supplement lists the two nonconsecutive Steinbach numbers together under Hoge’s name. Only R2885 specifies December 1922.',
88:'CM 13038–39 match the Ferris party and event of 1 May 1937 in the type catalogue. Myers’s holotype is UMMZ 83357.',
89:'The CM catalogue gives the Taylor party, 1–2 July 1940. The Illinois entry gives 1 July and chondrostega rather than the current species treatment.',
90:'The former Illinois entry and printed CM catalogue agree on Taylor’s 2 August 1938 event and the numbered exchange series.',
91:'The CM catalogue lists 7142–43 with Dunn, 5–12 August 1932. Harvard preserves the original panamansis designation of MCZ A-19209 alongside an inguinalis identification. Check the original series against Grant’s rediagnosis.',
92:'The catalogue gives the Smith collection of 16 April 1940. Illinois gives the same species and year without the exact day.',
93:'CM places a Schmidt determination in 1935 before the Good collecting event in 1938, followed by a unicolor annotation in 1942. Rasmussen’s account includes CMNH as a repository. Verify the number and the annotation chronology.',
94:'The Crombie event of 12 July 1975 has a distinct USNM field number. Frost locates the holotype at USNM 250000. The CM paratype still needs a match in the original list.',
95:'The catalogue names CM 38647–48 and the Rose, Bush and Jackson collection on 6 October 1962.',
96:'The type catalogue distinguishes Kay’s 14 June 1941 record from Wallace’s 13–15 June interval. Separate pattern classes do not determine type membership.',
99:'The two Taylor numbers are printed together in the type catalogue for aureolineatus with the June 1913 event.',
100:'The catalogue lists both P2051 and P2645 under naujanensis with the data of P2050, collected 25 April 1916. CM gives the month.',
101:'McCoy and Richmond record two separate Steinbach collections for Oliver’s bolivianus.',
102:'Espinoza and Lobo list 147716–17, collected with the holotype on 16–17 February 1998. The published and museum field numbers need separate comparison.',
103:'The two December 1974 Halloy tags are subdivisions of FML 00683. The species accounts identify FML 00535/2 as holotype. Neither proves inclusion of this subdivision. Check Laurent’s list and transfer.',
104:'Espinoza and Lobo name CM 147714–15 with ACUNSa 58–59 on 18 January 2001, separately from the FML series. CM records tissue sampling. Keep each sample attached to its own voucher.',
105:'The CM catalogue lists this number under Roze’s Leimadophis zweifeli.',
106:'McCoy and Richmond list 1738–39 under Siaphos auriculatus with the holotype data. CM records Taylor on 23 December 1916.',
107:'The catalogue assigns 1735–36 to Siaphos kempi. CM records Taylor on 23 April 1916. Keep this series separate from auriculatus.',
108:'The CM supplement lists both June 1921 Steinbach numbers as paratypes. The reptile account identifies the separate Hamburg holotype and mentions CM among other specimens. Verify Roze’s explicit designation.',
109:'Both former Umtali numbers fall within the published account’s UM 28677–90 paratypes. The supplement lists the two Mudimu specimens separately from the holotype, UM 28699.',
110:'The catalogue names 37533–34. Tinkle and McGregor’s 8 October 1960 collection matches the event reported for AMNH 85542.',
111:'CM supplies a former UM number for each of two successive days in December 1966. The account identifies UM 12380 as holotype. Check the full UM list before extending paratype status.',
112:'The supplement pairs 58369–70. The 1974 exchange follows two different December 1960 collecting dates. The former NMSR numbers are distinct from 4819.',
113:'The supplement lists 58351–52. The UM tags are nonconsecutive despite the shared 27 November 1964 event. CM records a 1974 exchange.',
114:'The supplement lists 58361–62 as blakei. The Broadley exchange in 1974 followed collection on 24 November 1962.',
115:'The supplement names S4140–41 under orientalis. CM gives Loveridge and the year 1917. Check the actual labels before refining the date.',
116:'The type catalogue distinguishes the Clanton specimen of 14 December 1932 from the Bellamy specimen of April 1935 despite a shared station.',
117:'The two September 1955 Harrison party records are listed together under stertens, with distinct CM field tags.',
119:'The record names Lara-Góngora and has no collecting date. The species account discusses the MZFC holotype. Check the original exchange list for this CM number and keep it separate from 105995.',
120:'Harvard’s 15–19 October 1926 interval includes the day given in the type catalogue. The two exchanged specimens have different original numbers. MCZ 12193 is the holotype.',
123:'The catalogue specifically lists 2262–63 with the holotype data under Natrix dendrophiops negrosensis. CM dates the Taylor material to December 1915.',
127:'The Illinois number and 1940 collection agree with the CM catalogue for Taylor’s granulosum. The holotype now at FMNH 100106 has a separate field number.',
128:'Illinois gives 2 September 1938 within the published 2–3 September interval. Frost cites the original ordinaria on p. 422. The later CM note instead cites volume 30, p. 57, the granulosum entry.',
129:'UIMNH 27325 gives 14 August 1942 under tigrinum. CM and McCoy and Richmond give 14–15 August 1943. The printed paratype attribution is to subsalsum, not taylori. Check Taylor’s tag before changing either field.',
131:'The Colorado entry identifies the paratype and cites the published description. Its missing-material note does not by itself imply loss at CM. The number and 10 March 1940 event match the transfer in the CM catalogue.',
135:'The CM catalogue attributes the specimen to Rosenberg and gives no date. The export does not identify the collector. Check the original register for the evidence behind that attribution.',
136:'Townsend and coauthors list CM 156870 and MVZ 269305 as males collected 28 July 2010. CM records one male, with the genital preparation in an attached vial and tissue retained by Townsend. Count one voucher.',
137:'The catalogue identifies Amaral’s December 1920 specimen. CM and Harvard give original no. 1919. Harvard R-17699 names R-17624 as its exchange counterpart. Carnegie’s reciprocal entry is R313, while Harvard transcribes 373. The 1921 publication year also differs from the 1922 treatment.',
138:'The CM type catalogue identifies 1717 but supplies no further collecting details beyond country. The EHT tag is the best route to an original event.',
139:'The supplement lists CM 42312 under organica. CM records 16 June 1946, total length 361 mm and tail 65 mm. Compare those measurements to the original paratypes.',
140:'Taylor’s 1938 record agrees on former Illinois number and year. The field number differs from the holotype EHT-HMS 17677. The original genus is Bolitoglossa.',
141:'The former Illinois number and 16 August 1941 match the CM catalogue. Taylor’s holotype has a separate field number, EHT-HMS 28937.',
142:'McCoy and Richmond cite CNHM 1026 and Meek in June 1901. The Field Museum determination is sackii. Marx lists other balsas paratypes and a London lectotype. The original status of this particular animal requires Gadow’s series and transfer record.',
143:'The CM catalogue links Barber’s undated specimen to CNHM 2535. The reptile account explicitly names CM 8116 but reports a London lectotype. Marx lists different retained numbers. Verify original syntype membership and whether paralectotype applies.',
144:'Marx reports a lectotype, 1294, and four animals at CNHM 1334. The donor record labels 1334 a paratype. CM documents one Meek specimen from 1903. Check division of that lot and the lectotype act before using paralectotype.',
145:'The CM catalogue gives Maslin and colleagues on 22 June 1961. Colorado lists a publication voucher and a paratype remark. An exchange label in CM’s collector field is not a collector name.',
146:'The number and Meek event in June 1901 match the CM catalogue. FMNH identifies the donor record as parvisocius. The reptile account gives a London lectotype for australis. Verify syntype membership and the later determination separately.',
147:'The catalogue places Netting’s 19 August 1931 specimen under Hoffman’s oligoporus. Trace the replacement name pauciporus to the same original type material before counting another type.',
148:'McCoy and Richmond list CM 29736 with Auffenberg on 15 March 1950. CM 21462 belongs to a different racer description.',
151:'The catalogue matches the Klauber number and Jones event on 9 October 1929. Keep the original confluentus combination distinct from the current species comparison.',
152:'CM and McCoy and Richmond give May 1923. FMNH 4588 supplies 5 May and paratype status. Marx lists 4581–84 and resumes at 4589. Check the transfer ledger for the gap.',
153:'The CM catalogue reports Spencer in 1932 under Shreve’s ventrimaculatus. Harvard’s holotype dates to 1933. The CM exchange note has no Harvard number, and the two identifications diverge.',
154:'Cadle explicitly includes CM 53948 among the paratopotypes of apharocybe, separate from other paratypes. The type-locality subset is not a second designation. Check Pitler’s October 1970 label.',
155:'CM records Rivero in July 1968. The original type account as cited by Frost identifies UPRM 2926 as holotype. Check the full paratype list for this different UPRM tag.',
156:'The catalogue gives Dolan, 20 June 1958. CM gives 17 June of that year. Check the field entry before choosing a day.',
157:'Marx’s 13667–73 range includes the CM donor number. The donor gives 29 March 1929 within the month that CM and the type catalogue report.',
159:'The current donor record labels 7385 a paratype. Marx lists 7384 then 7386–93. The CM catalogue explicitly links 7385 to Pope in May 1922. Check the exchange ledger before treating the gap as an exclusion.',
160:'The type catalogue gives Kirn, 19 March 1933, under pallidus. That type assignment is independent of the label obtusirostris.',
161:'The catalogue matches the Bishop and Wright event of 1 April 1936. Do not extend that paratype assignment to other Eurycea.',
162:'The supplement lists CM 60493. The Alcala collection on 12 May 1972 precedes the 1978 description. Trace the original X number.',
163:'Colorado identifies the Maslin series as type material and gives 20 June 1956. The CM catalogue specifies microeximia. Its holotype is USNM 139246.',
164:'The catalogue places Loveridge’s 31 May 1934 specimen under ahli. MCZ 20682 is a separate name-bearing animal.',
166:'The supplement names 59037. The CM entry attributes collection on 24 November 1968 to Menzies and the subsequent gift to Brown.',
167:'Harvard records the Carnegie exchange and dates R-46121 to 14 August 1940. CM gives 4 August and McCoy and Richmond give 4 October. Check Pakenham’s field label and the exchange register.',
171:'The type catalogue includes P2203 with the original grande material. CM gives Taylor, 21 December 1915. The type entry predates the replacement epithet.',
172:'The supplement and the reptile account both specify Carnegie 7925. CM gives Netting, 9 December 1929, total length 1255 mm and tail 106 mm.',
173:'The CM catalogue specifies Dunn, 5–12 August 1932. The export gives the first day. Harvard’s MCZ 34875 is the separate name bearer.',
174:'Taylor’s table 57 lists no. 464 with total length 345 mm and tail 50 mm. The catalogue gives Guerrero, 10 August 1918. CM records 8 October and laboratory hatching. Check day and month order and whether collection and hatching differ.',
175:'MCZ A-17728 records transfer to Carnegie with a date of 22 March 1921. CM and the printed catalogue give Lewis, 16 May 1917. Compare the ledger with the field record before using either year.',
176:'The catalogue lists Pawlack, 1 April 1941 under stictus. The original type claim is narrower than the present determination.',
177:'The catalogue specifies Meade on 20 June 1947 under flavigaster. The name comparison involves several proposed boundaries for this population.',
178:'Harvard’s systematic card reports 26825 to Carnegie. Thompson is named in the catalogue but the date is unknown. Keep the broad donor interval and the later CM spelling moreleyi separate from the original morleyi.',
179:'The type catalogue lists R2572 with the holotype data under Holarchus maculatus. CM gives August 1912. Check Taylor’s numbered series for an earlier identifier.',
181:'The Berger-Dell’Mour event of 11 January 1985 predates publication. The cited account lists Windhoek material. A cross-reference from that series to 118695 is still needed.',
182:'The supplement lists 83708 with macbrydei. Montanucci collected this animal on 17 May 1971. The following number represents a separate species and date.',
183:'The supplement lists 83709 with prefrontalis. Montanucci collected this animal on 3 June 1971, separately from the May series.',
184:'The CM catalogue supplies the same Klauber number and Benson date, 10 June 1935. Preserve the original perkinsi designation.',
185:'The catalogue identifies Ruthven’s 28 July 1913 record under Netting’s ruthveni. UMMZ 45582 is the separate holotype.',
186:'CM gives 1 May 1961 while McCoy and Richmond give April–May 1962 for SU 21714. The holotype is CAS-SU 21214. Check the two similar numbers against the actual Stanford register.',
187:'The catalogue matches Marshall on 24 December 1936. Frost gives the original spelling angusticlavius. The later CM type note has angustuclavius.',
188:'The catalogue identifies the Hubricht collection on 1 May 1933. Check the original labels independently of Dunn and Heinze’s later description.',
189:'The catalogue gives Marshall on 6 March 1936 under serratus. CM 21960 belongs to another Grobman series collected later that year.',
190:'The catalogue reports Storm, 22 March 1964. The 1965 description and this distinct 1964 event should remain separate.',
191:'The catalogue identifies the Gans collection of 22 September 1953 under caribensis. Harvard records MCZ A-19890, a separate 1934 holotype.',
192:'Montes-Correa and coauthors explicitly list CM 30118 as a paratype in their comparative material. The CM record gives Mondolfi on 23 July 1939. This is independent later evidence pending the original list.',
193:'Gans and Laurent pair CM 38719 with BM 1963.420 under Savage in May 1962. The CM entry gives 1961. The supplement confirms the number but gives no field date.',
194:'CM records the Lara-Góngora party without a date. Check the paratype list for 105995 independently of the separate palaciosi entries 105996–97.',
195:'The catalogue links the Maslin and Fehlman specimen to UCM 5047. The Colorado entry agrees on 17 September 1949 and retains the trinomial. Its fields do not independently confirm paratype status.',
200:'McCoy and Richmond give Taylor, June 1912. CM gives July. Compare the original notebook and jar label before resolving the month.',
201:'McCoy and Richmond list P1723 with the grandis type series. CM gives 24 December 1915. Keep the distinct holotype P1722 separate.',
202:'The supplement lists P1995 under Taylor’s palustris. CM gives 5 September 1912. The account flags partial historical usage of jagori palustris.',
203:'CM gives July 1912 while the catalogue gives September for this Taylor specimen. Check field notes rather than copying the month from the adjacent series.',
204:'The supplement identifies CM 83706. CM gives Fritts on 22 November 1969. Compare this first entry with the separately dated empetrus.',
205:'The supplement lists CM 83707 under empetrus. CM gives Fritts, 16 April 1970, distinct from the 1969 apurimacus event.',
206:'The supplement lists 20077 for oolitica. The Campbell event is dated 26 March 1941. Verify the label against Telford’s later material.',
208:'The CM catalogue identifies the Twitty, Wright and Bishop collection on 20 May 1936 under twittyi. This is an original-series link only.',
209:'The supplement identifies CM 41520 under similis. Check Rossman’s 4 August 1961 event against the original LSU number before merging records.',
210:'The CM catalogue reports the 18–22 August 1938 interval. Illinois gives the year. The field tag is one number above that of the holotype. The type-note spelling narisocalis is discrepant.',
211:'The CM catalogue gives a different collecting offset from CM 39997 within the same 18–22 August 1938 period. Illinois specifies 20 August.',
213:'The supplement lists CM 58343 under lineatus jappi. Japp’s January 1965 collection predates the 1974 exchange with Broadley.',
215:'The supplement lists 41519. CM gives Newman on 27 April 1947 and a later LSU exchange. Check for an earlier museum number.'}


SPECIFIC={
 'R2658':'The remarks say head only despite a whole-animal preparation. Check the jar before reporting any body characters.',
 'R2659':'The whole-animal entry has no head-only restriction like R2658.',
 '20082':'This is one CM record for six larvae. Retain a single type-series link and verify whether all six are still together.',
 'S6491':'McCoy and Richmond correct printed 6490 to 6491. Netting’s 9 September 1927 tag MGN 1233 differs from the unrelated gecko S6490, tagged MGN 1232 a day earlier.',
 'S6540':'Netting’s second collection at the same station dates to 17 September 1927.',
 'S7433':'The distinct Holt event is dated 15 August 1929.',
 '61611':'CM gives former UM 16424 and December 1967 without a named collector.',
 '61612':'CM gives former UM 23974, Miller and 28 August 1970.',
 '26042':'Brown, 27 August 1941. Compare the field tag with the island series.',
 '29548':'Swanson, 15 July 1951. The later type text transposes letters in Opheodrys.',
 'R1467':'Atkinson, May 1901. The R prefix distinguishes this early reptile record.',
 '119309':'An adult female in figs. 95 and 97 and the measurement table. CM leaves sex blank.',
 '119310':'The center juvenile in fig. 98. CM also records juvenile stage.',
 '119311':'The juvenile pictured with the adult female in fig. 97 and on the right in fig. 98.',
 'R201':'July. CM records total length 270 mm and 152 ventrals. The tail tip was missing.',
 'R215':'May. The earlier Snake 13 label gives 442 mm total length and 146 ventrals.',
 '9306':'The later type citation also corrupts the spelling of both genus and species.',
 'P2051':'The individual entry has a count of one.',
 'P2645':'CM describes nine juveniles hatched from eggs and reports the historical term cotypes. Do not infer nine name-bearing specimens.',
 'R23':'The CM female was taken during November–December 1913.',
 'R2702':'The printed collecting interval runs from 1917 to 1919. CM gives its first year.',
 '147716':'PT 3291 agrees with the first tag in the published pair.',
 '147717':'The second printed tag is REE 201, whereas CM gives REE 210. Compare the toe clip and regenerating tail with the original field sheet.',
 '22780':'The authors correct 2278 to 22780. The 23 July 1939 animal differs from CM 2278, a frog collected in 1907.',
 'S7355':'The distinct Holt entry dates to 19 January 1929.',
 '61601':'Former UM 28678.',
 '61602':'Former UM 28686.',
 '8695':'The later type text also renders the genus as Scolecomorphys.',
 '156870':'CM lists KC847280 and KC847260. These accessions do not represent two more animals.'}
KIND={42:'Paratype to check',56:'Paratype to check',63:'Paratype to check',66:'Identification conflict',71:'Type conflict',
      84:'Paratype to check',86:'Lot reconciliation',91:'Identification conflict',93:'Date conflict',94:'Paratype to check',
      103:'Paratype to check',111:'Paratype to check',119:'Paratype to check',128:'Citation conflict',129:'Date conflict',
      137:'Transfer conflict',142:'Type conflict',143:'Type conflict',144:'Type conflict',146:'Type conflict',
      153:'Identification conflict',155:'Paratype to check',156:'Date conflict',167:'Date conflict',174:'Date conflict',
      175:'Date conflict',181:'Paratype to check',186:'Date conflict',193:'Date conflict',194:'Paratype to check',
      200:'Date conflict',203:'Date conflict'}
EXCEPT={'R2658':'Preparation conflict','20082':'Lot reconciliation','S6491':'Catalogue conflict','90370':'Paratype to check',
        'P2645':'Lot reconciliation','147717':'Field number conflict','22780':'Catalogue conflict'}
def cases(item,refs,numbers,out):
    assert set(SERIES)==set(NOTES)
    sup=index()
    seen=set()
    for i,(label,n,orig,key,pg,page,cs) in SERIES.items():
        for c in cs:
            typ,v,p=record(c)
            assert c not in seen and typ=='paratype' and v['scientificName']==label and p['typeStatus'],c
            seen.add(c)
            if page and c!='90370':assert sup[c][1:]==('paratype',page),c
            if c=='90370':
                assert c not in sup
                parts=['The supplement names 61611–12 only. CM assigns Jackson’s 26 August 1970 specimen to the same series and records the Hahn collection. Find the DEH tag in the original list or a later accession ledger.']
            else:parts=[NOTES[i]]
            if c in SPECIFIC:parts.append(SPECIFIC[c])
            if i in (18,50,86,93,96,111,112,116,120) and v['eventDate']:parts.append('CM gives '+v['eventDate']+'.')
            if i in (89,90,92,127,128,140,141,210,211):
                old=DONOR[c][1]
                assert 'UIMNH '+old in v['occurrenceRemarks']
                parts.append('Former UIMNH '+old+'.')
            if c in MCZ and MCZ[c] not in ' '.join(parts):parts.append('Former MCZ '+MCZ[c]+'.')
            if v['fieldNumber'] and v['fieldNumber'] not in ' '.join(parts):
                parts.append('CM field entry '+v['fieldNumber']+'.')
            if c in ('S4365','15206','76256','76257','42312','18539','S7925'):parts.append('CM records a '+v['sex']+'.')
            if c=='22076':parts.append('CM records a larva. Check the gills and proportions in the original account.')
            assert v['individualCount']=={'20082':'6','P2645':'9'}.get(c,'1'),c
            assert c=='156870' or v['preparations']=='whole animal in alcohol',c
            item(c,EXCEPT.get(c,KIND.get(i,'Paratype evidence')),' '.join(parts),cites(i,refs,c),orig)
    assert len(seen)==204 and set(SPECIFIC)<=seen
    item('S6490','Catalogue comparison','Netting’s MGN 1232 is a gecko recorded on 8 September 1927 with a body length of 16 mm. The published correction to the Leptophis series identifies S6491, MGN 1233. Keep S6490 outside it.',
         refs('cm p. 261, correction of Oliver’s number','vit16','w16s61','ipt'),related='S6491')
    item('2278','Catalogue comparison','The Atkinson frog dates to 21 May 1907. McCoy and Richmond explicitly correct the printed snake number to CM 22780, a 1939 specimen. The shorter number has no claim on that type series.',
         refs('cm p. 260, correction to Roze','bull16','w16s105','ipt'),related='22780')
    for c in ('3295','3296','3297','3299','3300','3458'):
        t,v,p=record(c)
        assert not t and not p['typeStatus'] and v['scientificName']=='STAUROIS NATATOR' and v['eventDate']=='1912'
        if c in DONOR:
            key,num=DONOR[c]
            fields={k.split('/')[-1]:x for k,x in json.loads((BASE/f'rec16{key}.json').read_bytes()).items()}
            assert fields['fieldNumber']==c and fields['year']=='1912' and fields['month']=='7' and fields['scientificName']=='Staurois natator'
            assert 'EXCHANGED TO FMNH, 1935' in v['occurrenceRemarks'] and v['individualCount']=='0'
            item(c,'Transfer documented',f'FMNH {num} retains {c} in its field number, Taylor and July 1912 within the CM interval. Both records identify Staurois natator. Carnegie records transfer in 1935 and zero remaining. This supports the exchange only.',
                 refs('cat'+str(key),'w16s71','ipt'))
        else:
            assert 'JUL-SEP 1912' in v['occurrenceRemarks'] and v['individualCount']=='1'
            item(c,'Voucher comparison','A single Taylor specimen in alcohol with the same broad July–September 1912 interval as the disputed frogs. Both CM records use Staurois. McCoy and Richmond’s stejnegeri list begins at 3301. Proximity supplies no type claim.',
                 refs('cm p. 247, boundaries of stejnegeri series','w16s71','ipt'),related='3301')
    item('R313','Transfer conflict','Carnegie records an exchange on 25 January 1924 for R2682, formerly MCZ R-17624. Harvard R-17699 names that same exchange counterpart but gives the incoming number as 373. It records 509 mm total and 73 mm tail against 535 and 74 mm at CM. A likely match, pending the original ledger. CM now gives Bothrops sp.',
         refs('harR-17699','harR-17624','lan16','w16s87','ipt'),related='R2682')
    item('R373','Catalogue comparison','Harvard transcribes former number 373 for the exchange. This Vance specimen has a total length of 369 mm, tail 47 mm and later tissue sampling in 2000. The Steinbach animal at R313 is a better candidate. Do not join on digits alone.',
         refs('harR-17699','oli16','ipt'),related='R313')
    item('R256','Voucher comparison','CM reports poor condition, erroneous geographic data and presumed disposal. Zero recorded animals and uncertain provenance leave neither condition nor species open to direct verification here.',
         refs('lan16','ipt'))
    item('S6390','Voucher comparison','CM reports a brittle specimen in several pieces in 1963. Retain the one catalogue entry. Compare the Beck labels and surviving diagnostic scales before applying the restricted island concept.',
         refs('lan16','ipt'))

