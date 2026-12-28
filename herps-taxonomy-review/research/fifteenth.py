"""Caribbean numbered series. Keep the printed designation apart from the opinion.
The integer cross-references below only address this fixed transcription. Never use
sorting, taxon strings, locality or a field number to assign a specimen.
"""
from seventh import accounts
from fourteenth import R, record
from supplement import index


DATABASE={'w15Pholidoscelischrysolaemus': 'Pholidoscelis/chrysolaemus', 'w15Anolispecuarius': 'Anolis/pecuarius', 'w15Sphaerodactylusclenchi': 'Sphaerodactylus/clenchi', 'w15Panolopuscostatus': 'Panolopus/costatus', 'w15Leiocephalusschreibersii': 'Leiocephalus/schreibersii', 'w15Typhlopssulcatus': 'Typhlops/sulcatus', 'w15Pholidoscelistaeniurus': 'Pholidoscelis/taeniurus', 'w15Anolisaurifer': 'Anolis/aurifer', 'w15Leiocephalusmelanochlorus': 'Leiocephalus/melanochlorus', 'w15Sphaerodactylussemasiops': 'Sphaerodactylus/semasiops', 'w15Anolissheplani': 'Anolis/sheplani', 'w15Sphaerodactylusocoae': 'Sphaerodactylus/ocoae', 'w15Sphaerodactylusrhabdotus': 'Sphaerodactylus/rhabdotus', 'w15Spondylurusmonae': 'Spondylurus/monae', 'w15Spondyluruspowelli': 'Spondylurus/powelli', 'w15Typhlopshectus': 'Typhlops/hectus', 'w15Amphisbaenaxera': 'Amphisbaena/xera', 'w15Anolisoccultus': 'Anolis/occultus', 'w15Wetmorenaagasepsoides': 'Wetmorena/agasepsoides', 'w15Spondylurusanegadae': 'Spondylurus/anegadae', 'w15Tropidophismelanurus': 'Tropidophis/melanurus', 'w15Typhlopssyntherus': 'Typhlops/syntherus', 'w15Amphisbaenaschmidti': 'Amphisbaena/schmidti', 'w15Magliophisexiguus': 'Magliophis/exiguus', 'w15Copeoglossumaurae': 'Copeoglossum/aurae', 'w15Chilabothrusstrigilatus': 'Chilabothrus/strigilatus', 'w15Leiocephalusbarahonensis': 'Leiocephalus/barahonensis', 'w15Erythrolamprusmelanotus': 'Erythrolamprus/melanotus', 'w15Sphaerodactylusaltavelensis': 'Sphaerodactylus/altavelensis', 'w15Tarentolaamericana': 'Tarentola/americana', 'w15Typhlopstetrathyreus': 'Typhlops/tetrathyreus'}
SERIES={
    2:('AMEIVA CHRYSOLAEMA EVULSA', 16, 'Ameiva chrysolaema evulsa', 'w15Pholidoscelischrysolaemus', 323, ['54075', '54076', '54077', '54078', '54079', '54080', '54081', '54082', '54083', '54084', '54085', '54086', '54087', '54088', '54089', '54090']),
    3:('ANOLIS COELESTINUS PECUARIUS', 15, 'Anolis coelestinus pecuarius', 'w15Anolispecuarius', 324, ['45852', '45853', '45854', '45855', '45856', '45857', '45858', '45859', '45860', '45861', '45862', '45863', '45864', '45865', '45866']),
    4:('SPHAERODACTYLUS ASTERULUS', 16, 'Sphaerodactylus asterulus', 'repSphaerodactylusasterulus', 327, ['60522', '60523', '60524', '60525', '60526', '60527', '60528', '60529', '60530', '60531', '60532', '60533', '60534', '60535', '60536']),
    6:('LEIOCEPHALUS PERSONATUS ELATTOPROSOPON', 10, 'Leiocephalus personatus elattoprosopon', 'repLeiocephaluspersonatus', None, ['83051', '83052', '83053', '83054', '83055', '83056', '83057', '83058', '83059', '83060']),
    8:('UROMACER CATESBYI INSULAEVACCARUM', 11, 'Uromacer catesbyi insulaevaccarum', 'repUromacercatesbyi', 330, ['45877', '45878', '45879', '45880', '45881', '45882', '45883', '45884', '45885', '45886']),
    10:('ANOLIS BALEATUS CAERULEOLATUS', 8, 'Anolis baleatus caeruleolatus', 'repAnolisbaleatus', 324, ['54119', '54120', '54121', '54122', '54123', '54124', '54125', '54126']),
    12:('LEIOCEPHALUS PERSONATUS SOCOENSIS', 8, 'Leiocephalus personatus socoensis', 'repLeiocephaluspersonatus', 326, ['60543', '60544', '60545', '60546', '60547', '60548', '60549', '60550']),
    14:('SPHAERODACTYLUS DIFFICILIS DIOLENIUS', 8, 'Sphaerodactylus difficilis diolenius', 'repSphaerodactylusdifficilis', None, ['52271', '52272', '52273', '52274', '52275', '52276', '52277', '52278']),
    15:('SPHAERODACTYLUS DIFFICILIS LYCAUGES', 9, 'Sphaerodactylus difficilis lycauges', 'repSphaerodactylusdifficilis', None, ['52252', '52253', '52254', '52255', '52256', '52257', '52258', '52259']),
    16:('SPHAERODACTYLUS RANDI STRAHMI', 8, 'Sphaerodactylus randi strahmi', 'repSphaerodactylusrandi', 328, ['60502', '60503', '60504', '60505', '60506', '60507', '60508', '60509']),
    17:('ANOLIS DISTICHUS DAPSILIS', 7, 'Anolis distichus dapsilis', 'r9distichus', 324, ['40623', '40624', '40625', '40626', '40627', '40628', '40629']),
    19:('ANOLIS BALEATUS MULTISTRUPPUS', 6, 'Anolis baleatus multistruppus', 'repAnolisbaleatus', 324, ['54107', '54108', '54109', '54110', '54111', '54112']),
    20:('ANOLIS DISTICHUS VINOSUS', 6, 'Anolis distichus vinosus', 'r9distichus', 324, ['40617', '40618', '40619', '40620', '40621', '40622']),
    21:('LEIOCEPHALUS PERSONATUS AGRAULUS', 6, 'Leiocephalus personatus agraulus', 'repLeiocephaluspersonatus', 325, ['40570', '40571', '40572', '40573', '40574', '40575']),
    23:('SPHAERODACTYLUS CLENCHI APOCOPTUS', 6, 'Sphaerodactylus clenchi apocoptus', 'w15Sphaerodactylusclenchi', None, ['45895', '45896', '45897', '45898', '45899', '45900']),
    24:('SPHAERODACTYLUS DIFFICILIS PERATUS', 7, 'Sphaerodactylus difficilis peratus', 'repSphaerodactylusdifficilis', None, ['52265', '52266', '52267', '52268', '52269', '52270']),
    26:('ANOLIS DISTICHUS RAVITERGUM', 5, 'Anolis distichus ravitergum', 'r9distichus', 324, ['40604', '40605', '40606', '40607', '40608']),
    27:('CELESTUS COSTATUS EMYS', 5, 'Diploglossus costatus emys', 'w15Panolopuscostatus', 325, ['52286', '52293', '52294', '52295', '52296']),
    30:('LEIOCEPHALUS PERSONATUS PYRRHOLAEMUS', 6, 'Leiocephalus personatus pyrrholaemus', 'repLeiocephaluspersonatus', 326, ['52288', '52289', '52290', '52291', '52292']),
    31:('LEIOCEPHALUS SCHREIBERSI NESOMORUS', 5, 'Leiocephalus schreibersi nesomorus', 'w15Leiocephalusschreibersii', 326, ['40595', '40596', '40597', '40598', '40599']),
    33:('SPHAERODACTYLUS DIFFICILIS EUOPTER', 6, 'Sphaerodactylus difficilis euopter', 'repSphaerodactylusdifficilis', None, ['54143', '54144', '54145', '54146', '54147']),
    34:('SPHAERODACTYLUS NIGROPUNCTATUS', 8, 'Sphaerodactylus decoratus atessares', 'repSphaerodactylusnigropunctatus', 327, ['40586', '40587', '40588', '40589', '40590']),
    36:('TYPHLOPS SULCATUS', 5, 'Typhlops haitiensis', 'w15Typhlopssulcatus', None, ['38804', '38805', '38806', '38807', '38808']),
    37:('AMEIVA AUBERI PERADUSTA', 4, 'Ameiva auberi peradusta', 'repPholidoscelisauberi', 323, ['40643', '40644', '40645', '40646']),
    38:('AMEIVA TAENIURA REGNATRIX', 4, 'Ameiva taeniura regnatrix', 'w15Pholidoscelistaeniurus', 323, ['40555', '40556', '40557', '40558']),
    39:('ANOLIS DISTICHUS AURIFER', 4, 'Anolis distichus aurifer', 'w15Anolisaurifer', 324, ['40613', '40614', '40615', '40616']),
    40:('ANOLIS DISTICHUS FAVILLARUM', 4, 'Anolis distichus favillarum', 'r9distichus', 324, ['40609', '40610', '40611', '40612']),
    43:('LEIOCEPHALUS MELANOCHLORUS HYPSISTUS', 5, 'Leiocephalus melanochlorus hypsistus', 'w15Leiocephalusmelanochlorus', 325, ['40551', '40552', '40553', '40554']),
    44:('LEIOCEPHALUS PERSONATUS BUDENI', 4, 'Leiocephalus personatus budeni', 'repLeiocephaluspersonatus', 326, ['40566', '40567', '40568', '40569']),
    46:('SPHAERODACTYLUS DIFFICILIS TYPHLOPOUS', 4, 'Sphaerodactylus difficilis typhlopous', 'repSphaerodactylusdifficilis', None, ['52260', '52261', '52262', '52263']),
    47:('SPHAERODACTYLUS SEMASIOPS', 4, 'Sphaerodactylus semasiops', 'w15Sphaerodactylussemasiops', 328, ['56819', '56820', '56821', '56822']),
    48:('TROPIDOPHIS HAETIANUS TIBURONENSIS', 5, 'Tropidophis haetianus tiburonensis', 'repTropidophishaetianus', 330, ['56827', '56828', '56829', '56830']),
    49:('UROMACER FRENATUS CHLORAUGES', 5, 'Uromacer frenatus chlorauges', 'repUromacerfrenatus', 330, ['56832', '56834', '56835', '56836']),
    52:('AMEIVA AUBERI GARRIDOI', 3, 'Ameiva auberi garridoi', 'repPholidoscelisauberi', 323, ['40638', '40639', '40640']),
    53:('AMEIVA TAENIURA AEQUOREA', 3, 'Ameiva taeniura aequorea', 'w15Pholidoscelistaeniurus', 323, ['40559', '40560', '40561']),
    54:('ANOLIS SHEPLANI', 3, 'Anolis sheplani', 'w15Anolissheplani', 325, ['52300', '54140', '54141']),
    67:('SPHAERODACTYLUS OCOAE', 3, 'Sphaerodactylus ocoae', 'w15Sphaerodactylusocoae', 328, ['54148', '54149', '54150']),
    68:('SPHAERODACTYLUS RHABDOTUS', 3, 'Sphaerodactylus rhabdotus', 'w15Sphaerodactylusrhabdotus', 328, ['45890', '45891', '45892']),
    69:('SPONDYLURUS MONAE', 3, 'Spondylurus monae', 'w15Spondylurusmonae', None, ['23774', '23775', '23776']),
    70:('SPONDYLURUS POWELLI', 3, 'Spondylurus powelli', 'w15Spondyluruspowelli', None, ['115480', '115481', '115518']),
    72:('TROPIDOPHIS HAETIANUS HEMERUS', 3, 'Tropidophis haetianus hemerus', 'repTropidophishaetianus', 330, ['56823', '56824', '56825']),
    73:('TYPHLOPS HECTUS', 3, 'Typhlops hectus', 'w15Typhlopshectus', 330, ['37921', '37922', '37953']),
    76:('AMEIVA AUBERI ATROTHORAX', 2, 'Ameiva auberi atrothorax', 'repPholidoscelisauberi', 323, ['40641', '40642']),
    77:('AMEIVA AUBERI MARCIDA', 2, 'Ameiva auberi marcida', 'repPholidoscelisauberi', 323, ['40647', '40648']),
    78:('AMEIVA AUBERI THORACICA', 17, 'Ameiva thoracica', 'repPholidoscelisauberi', 323, ['43723', '43724']),
    79:('AMEIVA AUBERI ZUGI', 2, 'Ameiva auberi zugi', 'repPholidoscelisauberi', 323, ['40649', '40650']),
    80:('AMEIVA TAENIURA TOFACEA', 2, 'Ameiva taeniura tofacea', 'w15Pholidoscelistaeniurus', 323, ['40562', '40563']),
    81:('AMPHISBAENA XERA', 2, 'Amphisbaena xera', 'w15Amphisbaenaxera', 322, ['40577', '40578']),
    82:('ANOLIS BALEATUS LITORISILVA', 2, 'Anolis baleatus litorisilva', 'repAnolisbaleatus', 324, ['54113', '54114']),
    83:('ANOLIS OCCULTUS', 2, 'Anolis occultus', 'w15Anolisoccultus', 325, ['40691', '40692']),
    97:('LEIOCEPHALUS PERSONATUS POIKILOMETES', 2, 'Leiocephalus personatus poikilometes', 'repLeiocephaluspersonatus', 326, ['45868', '45869']),
    98:('LEIOCEPHALUS PERSONATUS TARACHODES', 2, 'Leiocephalus personatus tarachodes', 'repLeiocephaluspersonatus', 326, ['40564', '40565']),
    118:('SAURESIA AGASEPSOIDES', 12, 'Diploglossus agasepsoides', 'w15Wetmorenaagasepsoides', 325, ['45893', '45894']),
    121:('SPHAERODACTYLUS DIFFICILIS ANTHRACOMUS', 3, 'Sphaerodactylus difficilis anthracomus', 'repSphaerodactylusdifficilis', None, ['52280', '52281']),
    122:('SPONDYLURUS ANEGADAE', 2, 'Spondylurus anegadae', 'w15Spondylurusanegadae', None, ['17357', '17358']),
    124:('TROPIDOPHIS MELANURUS ERICKSONI', 2, 'Tropidophis melanurus ericksoni', 'w15Tropidophismelanurus', None, ['R1521', 'R283']),
    125:('TYPHLOPS SYNTHERUS', 2, 'Typhlops syntherus', 'w15Typhlopssyntherus', 330, ['39609', '39610']),
    126:('UROMACER CATESBYI CEREOLINEATUS', 2, 'Uromacer catesbyi cereolineatus', 'repUromacercatesbyi', 330, ['45887', '45888']),
    130:('AMPHISBAENA SCHMIDTI', 1, 'Amphisbaena schmidti', 'w15Amphisbaenaschmidti', None, ['36277']),
    132:('ANOLIS DISTICHUS FLORIDANUS', 1, 'Anolis distichus floridanus', 'r9distichus', None, ['28217']),
    133:('ANOLIS DISTICHUS SUPPAR', 1, 'Anolis distichus suppar', 'r9distichus', 324, ['37811']),
    134:('ARRHYTON EXIGUUM SUBSPADIX', 1, 'Dromicus exiguus subspadix', 'w15Magliophisexiguus', 329, ['40600']),
    149:('COPEOGLOSSUM AURAE', 1, 'Copeoglossum aurae', 'w15Copeoglossumaurae', None, ['S6565']),
    158:('EPICRATES STRIATUS FOSTERI', 11, 'Epicrates striatus fosteri', 'w15Chilabothrusstrigilatus', None, ['21962']),
    165:('LEIOCEPHALUS BARAHONENSIS OXYGASTER', 1, 'Leiocephalus barahonensis oxygaster', 'w15Leiocephalusbarahonensis', 325, ['40576']),
    168:('LIOPHIS MELANOTUS LAMARI', 1, 'Liophis melanotus lamari', 'w15Erythrolamprusmelanotus', None, ['R214']),
    169:('LIOPHIS MELANOTUS NESOS', 2, 'Liophis melanotus nesos', 'w15Erythrolamprusmelanotus', None, ['S4843']),
    196:('SPHAERODACTYLUS ALTAVELENSIS BREVIROSTRATUS', 1, 'Sphaerodactylus brevirostratus', 'w15Sphaerodactylusaltavelensis', 327, ['38882']),
    197:('SPHAERODACTYLUS CLENCHI', 1, 'Sphaerodactylus clenchi', 'w15Sphaerodactylusclenchi', 327, ['S8169']),
    198:('SPHAERODACTYLUS NIGROPUNCTATUS PORRASI', 2, 'Sphaerodactylus decoratus porrasi', 'repSphaerodactylusnigropunctatus', 327, ['54052']),
    199:('SPHAERODACTYLUS ZYGAENA', 2, 'Sphaerodactylus zygaena', 'repSphaerodactyluszygaena', 328, ['52283']),
    207:('TARENTOLA AMERICANA WARRENI', 3, 'Tarentola americana warreni', 'w15Tarentolaamericana', 328, ['45851']),
    212:('TYPHLOPS TETRATHYREUS', 1, 'Typhlops tetrathyreus', 'w15Typhlopstetrathyreus', None, ['38886']),
}

def sources(cite):
    accounts(cite,{k:R+v for k,v in DATABASE.items()})
    cite('mac15','MacGuigan, D. J., A. J. Geneva & R. E. Glor (2017). A genomic assessment of species boundaries and hybridization in a group of highly polymorphic anoles. Ecology and Evolution.',
         'https://doi.org/10.1002/ece3.2751','Discussion, geographic lineages, delimitation and limits to formal taxonomic revision')
    for k,title,n,where in [
        ('dif15','Schwartz, A. (1983). The difficilis complex of Sphaerodactylus of Hispaniola. Part 1. Bulletin of Carnegie Museum of Natural History 22.',228601,'pp. 11–28, part 1, original series'),
        ('ds15','Schwartz, A. (1968). Geographic variation in Anolis distichus in the Bahama Islands and Hispaniola. Bulletin of the Museum of Comparative Zoology 137.',11927,'pp. 270–297, original series'),
        ('lt15','Schwartz, A. (1967). The Leiocephalus of Hispaniola II. The Leiocephalus personatus complex. Tulane Studies in Zoology 14.',29851,'pp. 11–36, original series'),
        ('tn15','Schwartz, A. (1967). The Ameiva of Hispaniola III. Ameiva taeniura Cope. Bulletin of the Museum of Comparative Zoology 135.',36927,'pp. 351–362, original series'),
        ('dec15','Thomas, R. & A. Schwartz (1966). The Sphaerodactylus decoratus complex in the West Indies. Brigham Young University Science Bulletin 7.',7314,'p. 8, indexed original paratype list for atessares'),
        ('hec15','Thomas, R. (1974). A new species of Typhlops from Hispaniola. Proceedings of the Biological Society of Washington 87, 11–18.',46665,'pp. 12–13, two Whiteman events'),
        ('ta15','Schwartz, A. (1968). Geographic variation in the New World gekkonid lizard Tarentola americana. Proceedings of the Biological Society of Washington 81, 123–142.',45804,'pp. 134–135, printed paratypes versus associated specimens, checked page image'),
        ('ric15','Richmond, N. D. (1964). The blind snakes of Haiti with descriptions of three new species. Breviora 202.',31347,'p. 5 and following type series of haitiensis'),
        ('sh15','Schwartz, A. (1974). A new species of primitive Anolis from the Sierra de Baoruco, Hispaniola. Breviora 423.',32628,'pp. 4–5, holotype and paratype stations')]:
        cite(k,title,'https://www.biodiversitylibrary.org/part/'+str(n),where)
    cite('hed15','Hedges, S. B. & C. E. Conn (2012). A new skink fauna from Caribbean islands. Zootaxa 3288, 1–244.',
         'https://www.hedgeslab.org/pubs/235.pdf','pp. 75, 139, 179 and 190, paratype material')
    cite('cop15','Cope, E. D. (1862). Ameiva thoracica. Proceedings of the Academy of Natural Sciences of Philadelphia 14.',
         'https://archive.org/details/proceedingsofaca14acad/page/64/mode/1up','pp. 64–65, both sexes, provenance and repositories')
    cite('anc15','Köhler, G. & S. B. Hedges (2016). Hispaniolan green anoles. Novitates Caribaea 9.',
         'https://www.hedgeslab.org/pubs/268-hi.pdf','Anolis pecuarius account starting on p. 28 and figs. 15–16 of MCZ 81141')
    cite('leg15','American Museum of Natural History. Leiocephalidae, taxonomic catalogue, 19 January 2010.',
         'https://www.amnh.org/content/download/37823/558376/file/Leiocephalidae_19_Jan_2010.pdf','pp. 16–18, hypsistus and personatus group, type entries')
    cite('ran15','Schwartz, A. (1977). Sphaerodactylus randi strahmi. Proceedings of the Biological Society of Washington 90.',
         'https://archive.org/details/proceedingsofbi901977biol/page/251/mode/1up','p. 251, holotype and paratypes')
    cite('bm15','Schwartz, A. (1974). Anolis baleatus. Bulletin of the Museum of Comparative Zoology 146.',
         'https://archive.org/details/bulletinofmuseum146harv','pp. 121–134, original lists for three forms')
    cite('mcp15','Museum of Comparative Zoology. MCZbase, Herpetology R-81141.',
         'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-81141','Anolis pecuarius holotype, event and identification history')

# References for entries actually read. Later catalogue coverage is checked independently.
CIT={}
def at(key,pp):
    for i,loc in pp.items():CIT[i]=[key+' '+str(loc)]
at('dif15',{14:'p. 19, three CM events',15:'p. 11',23:'p. 28',24:'p. 17, printed date checked from image',33:'p. 13',46:'p. 14',121:'p. 22'})
at('ds15',{17:'pp. 270–271',20:'p. 293',26:'p. 287',39:'p. 291',40:'p. 289',133:'pp. 295–296, 37811 plus ten'})
at('ann41',{37:'Schwartz (1970), p. 83',52:'Schwartz (1970), pp. 77–78',76:'Schwartz (1970), pp. 79–80',77:'Schwartz (1970), p. 105',79:'Schwartz (1970), p. 107'})
at('lt15',{21:'p. 21, page image',44:'pp. 19–20',98:'p. 11',165:'p. 36'})
at('tn15',{38:'p. 351',53:'p. 353',80:'p. 362'})
at('bm15',{10:'p. 126',19:'p. 121',82:'p. 133'})
at('hed15',{69:'p. 179',70:'p. 190',122:'p. 139',149:'p. 75'})
CIT.update({3:['anc15','mcp15'],6:['leg15'],16:['ran15'],34:['dec15'],36:['ric15'],43:['leg15'],54:['sh15'],
    67:['jh77 p. 61, original article record'],73:['hec15'],78:['cop15','orig72 Article 72.4, composition of a type series'],
    97:['jh69 p. 82, original article record'],124:['cm p. 264, ericksoni'],130:['cm p. 250, schmidti'],
    132:['cm p. 250, floridanus'],158:['cm p. 259, fosteri'],199:['jh77 p. 63, original article record'],207:['ta15']})

for number in (17,20,26,39,40,132,133):CIT[number].append('mac15')
CIT[31]=['leg15 pp. 24–25, nesomorus']
def cite_for(i,refs):
    label,n,original,key,page,cs=SERIES[i]
    return refs(key, *(['ann51 p. '+str(page)+', '+original] if page else []),*CIT.get(i,[]),'ipt')


AUTHOR={}
for person,years in {
    'Schwartz & Graham':{1980:[4]},'Gali, Schwartz & Suarez':{1988:[6]},'Gali & Schwartz':{1982:[12]},
    'Thomas & Schwartz':{1966:[34]},'Schwartz & Thomas':{1960:[124],1977:[67,199]},
    'Thomas':{1965:[125],1966:[81],1971:[118],1974:[73],1975:[47],1989:[212]},
    'Gans':{1964:[130]},'Richmond':{1964:[36]},'Hedges & Conn':{2012:[69,70,122,149]},
    'Williams & Rivero':{1965:[83]},'Cope':{1862:[78]},'Smith & McCauley':{1948:[132]},
    'Barbour':{1941:[158]},'Dixon & Michaud':{1992:[168,169]},'Shreve':{1968:[196,197]},
    'Schwartz':{1966:[43],1967:[21,38,44,53,80,98,134,165],1968:[17,20,26,31,39,40,133,207],1969:[3,97],
                1970:[8,37,52,68,76,77,79,126],1971:[27,30],1972:[198],1973:[2],1974:[10,19,54,82],1975:[48,72],1976:[49],
                1977:[16],1983:[14,15,23,24,33,46,121]}
}.items():
    for yr,keys in years.items():
        for i in keys:AUTHOR[i]=f'{person}, {yr}'
assert set(AUTHOR)==set(SERIES),set(SERIES)-set(AUTHOR)

def names(add,refs,NO,PRO,HOLD):
    def assess(i,status,why,limit,changes=None,target='',author=None,alt=''):
        label,n,designation,key,_,_=SERIES[i]
        hist=designation+' '+AUTHOR[i]
        if status==PRO and not target:target=label.capitalize()
        assert status!=PRO or target
        add(label,n,status,why,limit,cite_for(i,refs),AUTHOR[i] if author is None else author,
            target,changes,alternative=alt,history=hist)
    fam={'Family':'Anolidae'}
    for i in (10,19,82):
        race=SERIES[i][0].lower().split()[-1]
        assess(i,PRO,f'Schwartz’s original account distinguishes {race} within baleatus. The reptile account retains the rank and epithet and places Anolis in Anolidae.',
               'This is a family comparison. Check head scalation and pattern against the appropriate series if an individual assignment is questioned.',fam)
    assess(3,PRO,'Köhler and Hedges redescribe the island form as a species and figure MCZ 81141. The original island, the type series listed by CM and the subsequent CM determination support that usage. The comparison uses Anolidae.',
        'Check the live dewlap notes, loreals and head scales against the revision. The revision is not a numbered inventory of all CM paratypes.',
        dict(fam,Species='pecuarius',Subspecies='Raised to species'),'Anolis pecuarius')
    for i in (17,20,26,39,40,132,133):
        epi=SERIES[i][0].split()[-1].lower()
        split=i in (20,26,39,40)
        note=('The account treats aurifer separately but questions the basis of that elevation.' if i==39 else
              'The checklist retains the subspecies. CM 9.3 elevates it.' if split else
              'The Florida name has also been treated without subspecies. The current account retains it.' if i==132 else
              'The current account retains this subspecies under distichus.')
        assess(i,PRO,f'The proposed family for Anolis is Anolidae. {note} The genomic study found several lineages and uncertain boundaries. It did not establish a replacement name for these specimens.',
            'Limit the proposal to family. Check dewlap records, provenance and voucher sampling across contact zones before applying a split.',fam,
            alt='Anolis '+epi+' versus A. distichus '+epi+'. Rank remains open.' if split else '')
    for i in (54,83):
        typ='USNM 194015' if i==54 else 'MCZ 80303'
        assess(i,PRO,f'The current account identifies {typ} and retains the recorded binomial in Anolidae. The CM supplement identifies the local paratypes.',
               'Apply the family comparison only. Verify original field labels independently of the accepted name.',fam)
    for i in (6,12,21,31,43,44,97,98,165):
        label=SERIES[i][0].capitalize()
        rep=label.replace('schreibersi ','schreibersii ')
        changes={'Family':'Leiocephalidae'}
        if i==31:changes['Species']='schreibersii'
        detail={31:'The species spelling in the historical combination has one final i. The checklist and AMNH catalogue use two.',
                43:'AMNH and the reptile account give 1966 and melanochlorus. The supplement uses 1965 and drops the second l in the species name.',
                6:'The AMNH entry records USNM 197370 as type.'}.get(i,'')
        assess(i,PRO,(f'The current account recognizes {rep} at subspecies rank and separates Leiocephalidae from the broader Tropiduridae. '+detail).strip(),
               'Compare the original scalation and color pattern before identifying other animals from neighboring populations.',changes,rep)
    for i in (2,37,38,52,53,76,77,78,79,80):
        a=SERIES[i][0].lower().split()
        b=['Pholidoscelis',{'chrysolaema':'chrysolaemus','taeniura':'taeniurus'}.get(a[1],a[1]),{53:'aequoreus',78:'thoracicus'}.get(i,a[2])]
        target=' '.join(b)
        change={key:t for key,t,s in zip(('Genus','Species','Subspecies'),b,a) if s!=t}
        note=('The account lists both changed endings. CM 9.3 retains the older subspecific ending.' if i in [53,78] else
              'The current list transfers the genus and uses the masculine species ending.' if i in (2,38,80) else
              'The Cuban account retains the subspecies. Other island lists omit subdivisions.')
        assess(i,PRO,f'The reptile account places the historical Ameiva form under {target}. '+note,
               'Use the cited combination for name comparison. Verify the island series and original type labels independently. Preserve the original spelling in type history.',
               change,target,'('+AUTHOR[i]+')')
    assess(27,HOLD,'The reptile account lists USNM 167300 for emys under Panolopus costatus in Diploglossidae. The later CM record stops at Celestus costatus. A placement based on the older broad name alone could conceal a restricted taxon.',
           'Check the island series, digits and head scales against the revised diagnosis and the intervening synonymy.',author='',alt='Celestus costatus and Panolopus costatus, with emys in the designation history.')
    assess(118,PRO,'The new treatment places this four-digit form in Wetmorena, family Diploglossidae. The type account cites USNM 166964 and the revision’s material. CM 9.3 uses Celestus.',
           'Check digit counts and the original series, especially records outside the type event. A later comparative sample need not include every paratype.',
           {'Family':'Diploglossidae','Genus':'Wetmorena'},'Wetmorena agasepsoides','(Thomas, 1971)')
    assess(34,HOLD,'The account includes atessares in nigropunctatus. The original description uses decoratus. Five CM numbers are in the printed atessares series. Three other records share the broad binomial.',
           'Preserve the binomial until the islands, pattern and individual tags can be compared. Do not extend atessares from the type series to its neighbors.',author='',alt='Sphaerodactylus nigropunctatus atessares for the documented series.')
    assess(36,NO,'The historical name haitiensis is listed under Cope’s earlier sulcatus. Richmond’s material carries a type association with the junior name.',
           'Check the snout and nasal sutures against both nominal forms. The two holotypes have different museum numbers.',author='Cope, 1868')
    for i in (14,16,23,46,47,67,68,69,70,72,73,81,122,124,125,126,130,149,196,197,212):
        label=SERIES[i][0].capitalize()
        extra={
            14:'Schwartz distinguishes three CM collecting events.',16:'Schwartz separates the strahmi series from the nominate population.',23:'The original series agrees with the account’s placement under clenchi.',
            46:'Schwartz assigns USNM 166966 as holotype and these four separate specimens as paratypes.',
            47:'The specialist list repeats one number at two events. Resolve the tag apart from the species name.',
            67:'The byline and synonymy support joint authorship despite a shorter heading in the account.',
            68:'The account identifies USNM 166960 as type.',
            72:'The account lists USNM 195838 and distinguishes tiburonensis.',
            73:'Thomas distinguishes two events under this name.',81:'The repository summary omits CM but the numbered CM catalogue includes it.',
            124:'The account records AMNH 82897 and CM paratypes.',125:'MCZ 77215 anchors the name.',
            126:'The checklist retains the subspecies separately from insulaevaccarum.',
            130:'The account names MCZ 73115 and includes CM as a depository.',
            196:'Shreve used brevirostratus at species rank. The combination at subspecies rank is already recorded.',
            197:'The species account distinguishes the nominate form and apocoptus. No race can be added from a type flag alone.',
            212:'The species is retained but the repository summary lacks CM.'}.get(i,'Hedges and Conn list the Carnegie material by number. The reptile account uses Scincidae where the authors used Mabuyidae.')
        limit=('Compare scale counts and morphometrics with the original named series. Resolve the label separately.' if i not in (69,70,122,149)
               else 'Check the head shields and midbody rows against the original tables. Do not infer tissue sampling from inclusion in a list.')
        assess(i,NO,f'The working account retains {label}. '+extra,limit)
    for i,target in [(134,'Magliophis exiguus subspadix'),(158,'Chilabothrus strigilatus fosteri'),
                     (168,'Erythrolamprus melanotus lamari'),(169,'Erythrolamprus melanotus nesos')]:
        a=SERIES[i][0].lower().split()
        changes={k:y for k,x,y in zip(('Genus','Species','Subspecies'),a,target.split()) if x!=y}
        note={134:'The account records both Dromicus exiguus and Arrhyton exiguum. The original masculine ending is restored.',158:'The Bimini form is listed under strigilatus after separation from the broader striatus.'}.get(i,'The original Liophis subspecies is retained at its rank in the revised genus.')
        assess(i,PRO,note+' The specialist account and CM 9.3 agree on the combination.',
               'Check the original type series, ventrals and locality against the narrower concept before extending an individual identification.',
               changes,target,'('+AUTHOR[i]+')')
    assess(207,PRO,'The account retains warreni under americana and places Tarentola in Phyllodactylidae. The family comparison also applies to the two separately cited associated specimens.',
           'Reconcile Schwartz’s printed paratype number with the Carnegie supplement before treating that designation as secure.',{'Family':'Phyllodactylidae'})


# Printed ranges and cross-checks. Every comment below addresses the named CM
# series. Singletons and divergent events override the common wording.
READ={
    10:'Schwartz groups CM 54119–26 with USNM 193976. The 28 November 1971 event and local collectors agree. V34486 belongs to the male holotype.',
    14:'Schwartz splits the eight CM numbers across three events.',
    15:'The printed 52252–59 share the female holotype’s 7–8 April 1966 event. The collecting interval for Thomas agrees. V10128 belongs to 52251.',
    16:'The published CM 60502–09 share the 17 August 1975 event with USNM 197316. Schwartz and Strahm collected the series. V42429 belongs to the type.',
    17:'Schwartz specifically includes 40623–29 among the locally collected material of 26 October 1961. The event agrees. The adjacent 25 and 30 October lists are separate.',
    19:'The printed CM 54107–12 are from the Fowler, Schwartz and Sheplan event of 9 November 1971. The holotype carries V33680. The separately listed Dennis material is from another visit.',
    20:'Schwartz expressly includes CM 40617–22 with the locally collected holotype on 22 July 1962. X2711 belongs to the type. The 1960 MCZ series is a different visit.',
    21:'The printed page confirms 40570–75, collected locally on 2 July 1963. The type is MCZ 81090 from 4 July. This is a separate event at the same station.',
    23:'The printed list groups CM 45895–900 with the Rodgers and Strong material of 13 June 1969. The site and date agree. V17540 belongs to the holotype.',
    24:'The page image expressly lists CM 52265–70 with Schwartz on 18 July 1968. CM gives the same station, month and day but 1969. The October 1963 holotype is a third event. Check the ASFS ledger and the parallel USNM 167277–81 series.',
    26:'The original list distinguishes CM 40604–08 by the two-leg route and Klinikowski on 24 June 1963. The event and route agree. Keep the field number distinct from the adjacent ASFS series.',
    33:'The printed range 54143–47 shares the holotype event of 15–17 August 1970. CM gives an interval ending on 27 August. The two intervals overlap. Check the Warren register before narrowing the date.',
    34:'Thomas and Schwartz include CM 40586–90 from the Thomas event of 9 October 1965. Site and date agree. The 3 and 7 October samples are distinct.',
    36:'Richmond gives CM 38804–8 among fourteen paratypes, George Whiteman and 1963. The station agrees and CM adds the month. MCZ 62635 is the holotype.',
    37:'The original entry includes CM 40643–46 with IB 85 on 15 May 1966. It says collected for Garrido. The named recipient need not have personally collected the series.',
    38:'Schwartz lists 40555–58 from local collectors on 28 July 1962 at the holotype station. CM agrees. Its later citation transposes letters in Ameiva.',
    39:'The list assigns CM 40613–16 to the Paulson, Leber and local collector event of MCZ 81135 on 6 August 1962. The station and date agree. X3717 belongs to the type.',
    40:'Schwartz explicitly puts 40609–12 at the same measured offset as CM, with Leber and Thomas on 27 July 1963.',
    44:'The original 40566–69 are from local collectors at the type station on 30 November 1964. CM agrees. MCZ 81089 is the holotype.',
    46:'The account puts CM 52260–63 with Thomas on 15 October 1963. The field number differs from the female holotype V1660 and the hatchling is listed separately under USNM 167274.',
    52:'The account separates the March de la Cruz specimen from the May series.',
    53:'The original CM 40559–61 share the 4 August 1962 event of MCZ 81086. The collector team, date and island agree. X3416 belongs to the type.',
    54:'Schwartz names CM 52300 and 54140–41 on 30 August 1971 at two different offsets, one day after USNM 194015.',
    69:'Hedges and Conn list CM 23774–76 with Beatty in August 1944. Collector, month and station agree. The nearby September material in their list is separate.',
    70:'Hedges and Conn expressly name three Censky specimens from 1987.',
    73:'Thomas distinguishes two Whiteman events in August 1961.',
    76:'The original description explicitly places 40641–42 with Garrido on 6 March 1966. Station and date agree.',
    77:'Schwartz lists CM 40647–48 with Garrido on 17 April 1965. The island and date agree. The following ASFS and NMC numbers are separate.',
    78:'Cope describes both sexes and names Wood and the island without enumerating numbers or selecting a single specimen in this account. The current list calls ANSP 9158 holotype. The CM supplement calls 43723–24 paratypes. Establish the basis for fixation and check for a later lectotype before assigning roles.',
    79:'Schwartz explicitly lists CM 40649–50 with Garrido on 20 May 1965 before his separate associated specimens section. The island event agrees.',
    80:'Schwartz names 40562–63 in the 28 June 1963 Leber event. The river station agrees. Use the original spelling taeniura in the citation despite the later export’s transposition.',
    82:'The list gives 54113–14 at the recorded offset on 27 November 1971, collected by Fowler. MCZ 125616–17 are listed separately for that event.',
    98:'The published CM 40564–65 are from the 26 October 1963 Schwartz and Thomas series. The event agrees. The original type carries V1804.',
    121:'The account lists 52280–81 together with Adams and Klinikowski on 1 August 1963. The offset agrees. Keep the two low V numbers separate from the adjacent published ASFS entries.',
    122:'The description identifies 17357–58 as Beatty specimens without further collecting details. The CM date is blank. The two tags remain distinct.',
    133:'Schwartz prints CM 37811 plus ten untagged specimens, Whiteman, 10–11 December 1961. CM gives eleven individuals and eleven field entries in one lot. The totals agree. The original list cannot assign each number to an animal.',
    149:'The description explicitly names CM 6565, Netting, 22 September 1927. The station agrees with S6565. CM gives 213 mm total and 122 mm tail. Check the preserved tail before comparing body lengths.',
    165:'Schwartz lists CM 40576 at the recorded offset, Thomas, 30 July 1963. Do not substitute the earlier date of the holotype.',
    207:'The printed page reads CM 45821, Warren, 23–30 January 1965. CM 45821 is a different snake from 1967. The site, collector and interval fit 45851, the number in the supplement. Check V8593 and the exchange list before correcting the printed digit.'
}
OTHER={
    2:'The account retains evulsa under chrysolaemus. Check the original 1973 list on p. 101 against the sixteen V tags. All sixteen have the same July event.',
    3:'Köhler and Hedges figure MCZ 81141. Harvard gives 6 August 1962. The CM group was collected on 4 August on the same island. Verify the 1969 list and the two days separately. The account and the supplement give p. 34. The later export reads 343.',
    4:'This is one of the 15 locally collected entries from 12 July 1978. The separately numbered CM holotype is outside this run. Compare the tag to the original 1980 list.',
    6:'Both CM versions indicate a paratype. The station fits the AMNH type locality. USNM 197370 is the holotype. Neither secondary account enumerates the ten Carnegie numbers. Obtain Gali and colleagues’ pp. 1–3 and match the AS series.',
    8:'The X series is from a single August event on the named island. Separate the individually numbered type from the ten paratypes and verify the 1970 list.',
    12:'Fowler and the July event recur across the eight CM numbers. The V tags have gaps. Check the particular tag against the original 1982 account on p. 177.',
    27:'The specialist account includes CM and names USNM 167300 as the female type. Trace the separate 1968 and 1970 collections against Schwartz’s p. 163.',
    30:'The five entries are the Dennis series. Confirm each against the 1971 list and keep the CM holotype separate.',
    31:'The five X entries span 2297–2301. The AMNH catalogue records the single-i spelling in the 1968 citation and uses schreibersii in the heading. Inspect p. 47 for the original list.',
    43:'Two July events are represented. The supplement uses melanochorus and 1965. AMNH and the current account use melanochlorus and 1966, with MCZ 81063 as type. Verify issue dating and the original series.',
    47:'The specialist paratype list assigns 56821 to two events. Resolve that repetition from the original list before propagating any station.',
    48:'The four X tags follow a single collecting event. CM 56826 is the female holotype. Check Schwartz’s 1975 p. 306 for the assignment.',
    49:'CM 56833 is an intervening frog. CM 56831 is the snake holotype. The supplement splits the associated numbers. Preserve the 1971 and 1974 events separately.',
    67:'The current type entry identifies USNM 194018. The V740–742 series is distinct. Confirm the three tags on p. 61. The article byline and account synonymy support joint authorship.',
    68:'USNM 166960 is the holotype. Three Rodgers entries share one day but their field numbers are not a continuous range. Verify the actual numbers on p. 64.',
    72:'CM records a two-day interval in July 1971. USNM 195838 is the female type. Check the V tags against the 1975 diagnosis and list on p. 304.',
    81:'The specialist depository summary does not include CM. Check Thomas’s 1966 original, the field series and any intervening exchange with the listed depositories.',
    83:'MCZ 80303 is the holotype. Verify the two AFS tags as written against the 1965 list. The field prefix differs from the common ASFS spelling.',
    97:'The two specimens have different years, collectors and offsets. Check the 1969 material list separately for each. USNM 165935 is the type.',
    118:'The revision sample summarized by the account includes KU 93387 from the same day. It cannot supply an identity for either V tag. Check the original list against USNM 166964.',
    124:'McCoy and Richmond enumerate both Link numbers from different years. The current type entry gives AMNH 82897 and CM paratypes. Confirm individual label continuity.',
    125:'The paired X tags differ by one. MCZ 77215 anchors the name. Check Thomas’s p. 436 and retain both numbers exactly as written.',
    126:'The March 1966 V pair represents a different island series from insulaevaccarum. Verify the original enumeration on p. 138.',
    130:'McCoy and Richmond identify 36277, Baez, May 1951. The specialist account includes CM and names MCZ 73115. The CM remark refers to Gans correspondence for locality. Check that letter before narrowing the station.',
    132:'McCoy and Richmond list 28217, McCauley and 6 November 1946. The type account includes CM and the same event. Check Smith and McCauley’s p. 160 for the exact tag.',
    134:'The supplement and reptile account give Dromicus exiguus subspadix with MCZ 81121 as the type. The later CM citation has exiguum. Check the printed p. 9 against X4295.',
    158:'The catalogue names CM 21962, Foster and Huntington in June 1941. CM gives Foster and the year only. MCZ 46054 is the holotype. Keep the added details with the source.',
    168:'CM reports a female, 158 ventrals, total length 434 mm and tail 85 mm. Both releases indicate lamari. The account’s female holotype is from another event. Check Dixon and Michaud’s p. 255 and the former number.',
    169:'Both releases indicate nesos. The type entry names USNM 166717 from 1967. Check the separate 1927 Maingot event against the original p. 256.',
    196:'The current account lists other paratype repositories. The supplement identifies this Whiteman specimen. Compare the original Shreve list for an earlier number.',
    197:'The supplementary list gives the S number. The current account identifies MCZ 43706 as type. Trace FM 5963 through Kaempfer’s original lot and Shreve’s p. 21.',
    198:'The V entry is distinct from CM 54051, the holotype. Check the 1972 list and keep the historical decoratus combination.',
    199:'The March 1966 Thomas specimen has its own number. Check the original list on p. 63 and the field tag independently of the holotype.',
    212:'Both CM releases indicate a paratype. The specialist account gives KU 208793 and omits CM from its depository list. The 1997 Thomas determination is later than publication. Check Whiteman’s original tag and intervening holdings.'
}


SPECIAL={
    '40590':'CM 9.3 misspells the original genus as Sphaerofactylus. Retain the association by number and event.',
    '40638':'This is the 2 May 1966 event of IB 96. The collector spelling differs, Saavedra in print and Saavedro in CM.',
    '40639':'The list joins this number to IB 96 on 2 May 1966. Verify the Saavedra and Saavedro spellings.',
    '40640':'The paper gives de la Cruz and 21 March 1966. This agrees with CM.',
    '52278':'Thomas, the third station and 17 July 1963 agree.',
    '52300':'Fowler and the holotype station agree. V30318 repeats after normalizing the tag of 54140. Keep the numbers separate.',
    '54140':'The second station agrees. V-30318 repeats the digits of 52300, which the paper separately assigns to the first station.',
    '54141':'The second station agrees. Preserve the short entry V-3023 and verify it against the field sheet without adding a digit.',
    '56819':'Thomas, 21 July 1967 and offset agree.',
    '56820':'Thomas and 24 July 1967 agree. This event is also reported against 56821 in the specialist list.',
    '56821':'CM agrees with the September station and 7 September 1967. The alternative 24 July entry repeats the event of 56820.',
    '56822':'Fowler, 25 August 1970 and the offset agree.',
    '115480':'The description pairs this animal with 115518 at the same station. CM gives different days.',
    '115481':'The description lacks a specific station for this number. CM gives a separate place. Retain the difference.',
    '115518':'The printed station agrees with 115480. The CM collection date is three days later.',
    '43723':'The former number recorded by CM is ANSP 9178.',
    '43724':'The former number recorded by CM is ANSP 9179.',
    '37921':'The first station and 14 August agree.',
    '37922':'The published pair is dated 14 August. The Whiteman number differs from that of 37921.',
    '37953':'The second station and 16 August agree.',
    '45868':'CM gives Schwartz in 1968.',
    '45869':'CM gives Thomas in 1963.'}
def cases(item,refs,numbers,out):
    sup=index()
    seen=set()
    assert not READ.keys()&OTHER.keys() and READ.keys()|OTHER.keys()==SERIES.keys()
    for i,(label,n,original,key,page,cs) in SERIES.items():
        for c in cs:
            assert c not in seen
            seen.add(c)
            typ,v,p=record(c)
            assert typ=='paratype' and p['typeStatus'].startswith('Paratype of ') and v['scientificName']==label,c
            assert v['preparations']=='whole animal in alcohol' and not v['lifeStage'],c
            assert v['sex']==('female' if c=='R214' else '') and v['individualCount']==('11' if c=='37811' else '1')
            assert (sup[c][1:]==('paratype',page)) if page else c not in sup,c
            title=original+' '+AUTHOR[i]
            if i==43:title+=' (CM cites 1965)'
            parts=[]
            if page:parts.append(f'The 1982 supplement lists CM {c} as a paratype.')
            else:parts.append(f'CM {c} has a paratype designation in both exports.')
            parts.append(READ.get(i) or OTHER[i])
            if i==14 and c!='52278':
                parts.append('Leber and 14 June 1963 agree with the first set.' if int(c)<52274 else 'Leber and Thomas, the second station and 22 August 1963 agree.')
            if c in SPECIAL:parts.append(SPECIAL[c])
            field=v['fieldNumber']
            if c=='37811':assert len(field.split(','))==11
            elif field:parts.append('The CM field entry is '+field+'.')
            elif len(cs)>1:parts.append('CM supplies no field number for this record.')
            if i in OTHER and v['eventDate'] and v['eventDate'] not in parts[-1] and i not in (3,4,6,124,130,132,158):
                parts.append('CM dates the event to '+v['eventDate']+'.')
            kind='Paratype evidence'
            if i in (24,33):kind='Date conflict'
            if i in (6,168,169):kind='Paratype to check'
            if i in (81,196,212):kind='Repository conflict'
            if i in (78,207):kind='Type conflict'
            if i==54:kind='Field number conflict'
            if i==133:kind='Lot reconciliation'
            if c=='56821':kind='Catalogue conflict'
            item(c,kind,' '.join(parts),cite_for(i,refs),title)
    assert len(seen)==292 and set(SPECIAL)<=seen
    assert record('45821')[1]['scientificName']=='BOTHROPS ASPER'
    for c in ('41135','41136'):
        t,v,p=record(c)
        assert not t and not p['typeStatus'] and v['eventDate']=='1965-07-23'
        item(c,'Associated material',f'Schwartz lists CM {c} among associated specimens from the same cay as this Richmond record. The pair appears after the explicit warreni paratypes. Keep both outside that list.',
             refs('ta15','w15Tarentolaamericana','orig72 Article 72.4.6, separately listed material','ipt'))
    for c,loc in [('52251',11),('52264',17),('54142',13),('52279',22)]:
        out[c]['refs'].update(refs(f'dif15 pp. 9 and {loc}, figure and original type account'))
        out[c]['text']={
            '52251':'Schwartz names 52251 as the adult female holotype. ASFS V10128, station and 7–8 April 1966 agree with the CM collecting note. Eight CM paratypes have separate tags.',
            '52264':'Schwartz names the adult female CM 52264. ASFS V1923, the offset, Schwartz and Thomas and 30 October 1963 agree. The 1968 versus 1969 discrepancy concerns six paratypes.',
            '52279':'Schwartz identifies 52279 as the adult female holotype. ASFS V16941, the Rodgers party, station and 22 May 1969 agree. The two CM paratypes are from 1963.',
            '54142':'The original identifies 54142, an adult female of 29 mm snout to vent, ASFS V20223. The published 15–17 August 1970 interval falls within CM’s 15–27 August. Verify the end date in the Warren field record.'
        }[c]

