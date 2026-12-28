"""H021. Named treatments and record-level review of the remaining screening flags."""
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]/'private'
REP="""Aspidoscelis tigris
Aspidoscelis exsanguis
Sceloporus clarkii
Sceloporus magister
Sceloporus bimaculosus
Uta stansburiana
Crotaphytus collaris
Thamnophis cyrtopsis
Sceloporus consobrinus
Masticophis bilineatus
Lampropeltis triangulum
Lichanura trivirgata
Lichanura orcutti
Oxybelis aeneus
Caiman latirostris
Sceloporus undulatus
Agkistrodon contortrix
Storeria dekayi
Heterodon platirhinos
Alligator mississippiensis
Anolis carolinensis
Pholidoscelis plei
Hemidactylus frenatus
Opheodrys aestivus
Crotalus atrox
Opheodrys vernalis
Phrynosoma cornutum
Thamnophis elegans
Plestiodon obsoletus
Sceloporus jarrovii""".splitlines()
AMP="""Anura/Bufonidae/Rhinella/Rhinella-arenarum
Anura/Bufonidae/Anaxyrus/Anaxyrus-woodhousii
Anura/Hylidae/Dryophytes/Dryophytes-versicolor
Anura/Hylidae/Dryophytes/Dryophytes-chrysoscelis
Caudata/Plethodontidae/Hemidactyliinae/Aquiloeurycea/Aquiloeurycea-cephalica
Caudata/Plethodontidae/Hemidactyliinae/Pseudoeurycea/Pseudoeurycea-leprosa
Caudata/Plethodontidae/Hemidactyliinae/Batrachoseps/Batrachoseps-attenuatus
Caudata/Plethodontidae/Hemidactyliinae/Batrachoseps/Batrachoseps-major
Caudata/Ambystomatidae/Ambystoma/Ambystoma-texanum
Anura/Bufonidae/Rhinella/Rhinella-marina
Anura/Hylidae/Pseudacris/Pseudacris-regilla
Anura/Dicroglossidae/Dicroglossinae/Fejervarya/Fejervarya-limnocharis
Anura/Dicroglossidae/Dicroglossinae/Euphlyctis/Euphlyctis-cyanophlyctis
Anura/Hylidae/Dryophytes/Dryophytes-femoralis
Anura/Hylidae/Dryophytes/Dryophytes-squirellus
Caudata/Plethodontidae/Hemidactyliinae/Hemidactylium/Hemidactylium-scutatum
Caudata/Plethodontidae/Hemidactyliinae/Bolitoglossa/Bolitoglossa-morio
Anura/Bufonidae/Duttaphrynus/Duttaphrynus-melanostictus
Anura/Scaphiopodidae/Scaphiopus/Scaphiopus-holbrookii
Anura/Ranidae/Lithobates/Lithobates-berlandieri
Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-guttolineata
Anura/Bufonidae/Anaxyrus/Anaxyrus-cognatus
Anura/Microhylidae/Gastrophryninae/Gastrophryne/Gastrophryne-olivacea
Anura/Scaphiopodidae/Spea/Spea-multiplicata
Anura/Bufonidae/Epidalea/Epidalea-calamita""".splitlines()


def sources(cite):
    for name in REP:
        key='r21'+name.replace(' ','')
        assert (BASE/(key+'.txt')).read_text(encoding='utf8').startswith(name+' |')
        cite(key,'Uetz, P. et al., eds. The Reptile Database. '+name+'.',
             'https://reptile-database.reptarium.cz/'+name.replace(' ','/'),name+', classification, synonymy and comments')
    for path in AMP:
        name=path.split('/')[-1].replace('-',' ')
        key='a21'+name.replace(' ','')
        assert (BASE/(key+'.txt')).read_text(encoding='utf8').startswith(name+' ')
        cite(key,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',
             'https://amphibiansoftheworld.amnh.org/Amphibia/'+path,name+', original name, distribution and comment')
    cite('que21','de Queiroz, K. (2022). The correct name for the taxon ranked as a family containing the genus Anolis under rank-based nomenclature and the author of the name Anolis loysiana. Herpetological Review 53, 418–420.',
         'https://repository.si.edu/items/5af0b305-5695-45ce-8088-c9c06661a5e7','pp. 418–419, priority and post-1899 usage')
    cite('base21','Carnegie Museum of Natural History. CM Herps Collection. Frozen Darwin Core archive, December 2026.',
         'https://doi.org/10.15468/lxe6h4','CM occurrence, preparation and remarks in the baseline snapshot')


def names(add,refs,NO,PRO,HOLD):
    def src(key,page=''):
        return refs('ipt',*(['que21'] if key=='r21Anoliscarolinensis' else []),*([key] if key else []),*(['ss '+page] if page else []))
    def keep(name,n,key,page,author,history,why,limit):
        add(name,n,NO,why,limit,src(key,page),author,history=history)
    def move(name,n,key,page,author,history,why,limit,new,**ranks):
        add(name,n,PRO,why,limit,src(key,page),author,new,ranks,history=history)
    def pause(name,n,sources,why,limit):
        add(name,n,HOLD,why,limit,refs('ipt',*sources))
    keep('SCELOPORUS CLARKII CLARKII',301,'r21Sceloporusclarkii','p. 33','Baird & Girard, 1852','Sceloporus clarkii',
         'The specialist account lists the nominate form. SSAR marks the subspecies as a legacy treatment. The trinomial is usable as a historical population name.',
         'Do not infer lineage or collection site from the subspecies, especially in the lettered jars.')
    keep('UTA STANSBURIANA STEJNEGERI',192,'r21Utastansburiana','p. 37','Schmidt, 1921','',
         'Both lists include the eastern form stejnegeri under stansburiana. The original genus is retained.',
         'Compare dorsal pattern and scales for possible intergrades. Keep jar provenance separate.')
    keep('CROTAPHYTUS COLLARIS BAILEYI',118,'r21Crotaphytuscollaris','p. 27','Stejneger, 1890','',
         'The Reptile Database lists baileyi in Crotaphytus. SSAR uses the species alone. Retain the more precise filed determination under the database treatment.',
         'Do not infer a subspecies in the separate record whose rank fields stop at species.')
    pause('CROTAPHYTUS COLLARIS BAILEYI',1,['r21Crotaphytuscollaris','ss p. 27'],
          'This record carries a trinomial but the rank and epithet fields end at collaris. Both treatments support the species.',
          'Check the original population determination before populating the missing field.')
    move('CNEMIDOPHORUS EXSANGUIS',133,'r21Aspidoscelisexsanguis','p. 24','(Lowe, 1956)','Cnemidophorus sacki exsanguis → Cnemidophorus exsanguis',
         'The unisexual Chihuahuan whiptail is recognized at species rank in Aspidoscelis. The epithet remains exsanguis.',
         'This transfer says nothing about clonal origin or the allocation of loose ink numbers.',
         'Aspidoscelis exsanguis',Genus='Aspidoscelis')
    move('CNEMIDOPHORUS TIGRIS GRACILIS',391,'r21Aspidoscelistigris','p. 26','(Dickerson, 1919)','Cnemidophorus punctilinealis Dickerson, 1919',
         'The specialist synonymy places the historical gracilis usage under the Sonoran whiptail punctilinealis. SSAR uses that subspecies in Aspidoscelis and all later CM names agree.',
         'This maps historical usage only. Recheck the original subspecies, especially in mixed jars and in contact with marmoratus.',
         'Aspidoscelis tigris punctilinealis',Genus='Aspidoscelis',Subspecies='punctilinealis')
    pause('SCELOPORUS MAGISTER BIMACULOSUS',123,['ss pp. 33–34, discussion of Pavón-Vázquez et al.','r21Sceloporusmagister','r21Sceloporusbimaculosus'],
          'The Chihuahuan form is recognized as a species, but the later museum series has 29 bimaculosus and 94 magister. The original name spans both treatments here.',
          'Keep Sceloporus. Check the original characters and any linked diagnostic samples against both species before applying the split.')
    move('SCELOPORUS UNDULATUS CONSOBRINUS',98,'r21Sceloporusconsobrinus','p. 33','Baird & Girard, 1854','Sceloporus consobrinus',
         'Both sources restore species rank for the prairie lizard and the later release agrees. The database dates the original account to 1854, SSAR to 1853.',
         'Use the database year provisionally. Verify the issue date and compare hybrid-zone specimens independently.',
         'Sceloporus consobrinus',Species='consobrinus',Subspecies='Raised to species')
    pause('SCELOPORUS UNDULATUS HYACINTHINUS',686,['r21Sceloporusundulatus','r21Sceloporusconsobrinus','ss pp. 33–36'],
          'The northern fence lizard trinomial is historical. The series crosses the limits of several species recognized after the split of undulatus. A repeated later trinomial does not settle their identity.',
          'Retain Sceloporus. Check original vouchers against restricted undulatus, consobrinus and other members of the complex.')
    move('BUFO WOODHOUSII AUSTRALIS',46,'a21Anaxyruswoodhousii','p. 3','(Shannon & Lowe, 1955)','Bufo woodhousei australis → Bufo woodhousii australis',
         'SSAR retains the southwestern subspecies. Frost records the transfer of this trinomial to Anaxyrus. The later release agrees.',
         'This is a genus change. Check contact-zone and uncertain jar assignments separately.',
         'Anaxyrus woodhousii australis',Genus='Anaxyrus')
    move('BUFO ARENARUM ARENARUM',10,'a21Rhinellaarenarum','','(Hensel, 1867)','Bufo arenarum Hensel, 1867',
         'Frost documents earlier subspecies usage and treats the species as Rhinella arenarum. Both CM releases place the animals in Amphibia. The later determination uses the binomial.',
         'Remove the repeated subspecies epithet under this treatment. Preserve the original class, order and family.',
         'Rhinella arenarum',Genus='Rhinella',Subspecies='Species only')
    for label,n,choice in [('HYLA VERSICOLOR OR CHRYSOSCELIS',550,'versicolor or Dryophytes chrysoscelis'),
                           ('HYLA CHRYSOSCELIS OR VERSICOLOR',202,'chrysoscelis or Dryophytes versicolor')]:
        add(label,n,PRO,'Both alternatives belong in Dryophytes under the working treatment. The second name in the determination records an alternative species despite the subspecies field used for storage.',
            'Keep the alternatives in their original order. A voucher-linked call or ploidy test is needed to choose between them.',
            refs('ss p. 4','a21Dryophyteschrysoscelis','a21Dryophytesversicolor','ipt'),'','Dryophytes '+choice,{'Genus':'Dryophytes'},
            history='Hyla versicolor LeConte, 1825 and Hyla femoralis chrysoscelis Cope, 1880')
    move('PSEUDOEURYCEA CEPHALICA',8,'a21Aquiloeuryceacephalica','','(Cope, 1865)','Spelerpes cephalicus → Pseudoeurycea cephalica',
         'Frost traces placement in Aquiloeurycea to Rovito and colleagues in 2015, p. 185. The later CM release makes the same transfer.',
         'Map the name only. Check the taxon limits against related Mexican populations before a new diagnosis.',
         'Aquiloeurycea cephalica',Genus='Aquiloeurycea')
    keep('PSEUDOEURYCEA LEPROSA',8,'a21Pseudoeurycealeprosa','','(Cope, 1869)','Spelerpes leprosus',
         'Frost retains leprosa within Pseudoeurycea. Its history differs from that of cephalica, even where specimens were collected together.',
         'Compare diagnostic proportions for juveniles and any questionable field associations.')
    keep('AMBYSTOMA TEXANUM',111,'a21Ambystomatexanum','p. 11','(Matthes, 1855)','Salamandra texana',
         'Both accounts retain the small-mouthed salamander as texanum. The generic combination accounts for the neuter ending.',
         'Check for evidence of streamside salamanders and unisexual complexes before assigning atypical animals.')
    pause('BATRACHOSEPS ATTENUATUS',23,['a21Batrachosepsattenuatus','a21Batrachosepsmajor','ss pp. 11–12'],
          'The California slender salamander and B. major are separate species. The later museum series retains 15 as attenuatus and calls eight major.',
          'Check each collecting event and diagnostic evidence. A species transfer cannot be made from a mixed-forest remark.')
    pause('PSEUDACRIS REGILLA',143,['a21Pseudacrisregilla','ss p. 8'],
          'The later Hyliola names divide this historical group among three species. SSAR recognizes regilla, hypochondriaca and sierra in Pseudacris.',
          'Retain the Pseudacris comparison. Verify the species with original determinations, voucher evidence and call or genetic data where available.')
    move('RANA AURORA AURORA',6,'','p. 9, Rana aurora and R. draytonii','Baird & Girard, 1852','Rana aurora',
         'SSAR separates the northern and California red-legged frogs as species. The former nominate northern form maps to Rana aurora, as in the later CM release.',
         'Keep the species and omit the repeated subspecies. Verify tadpoles independently against their lot tags.',
         'Rana aurora',Subspecies='Species only')
    keep('STORERIA OCCIPITOMACULATA',61,'rd20Storeriaoccipitomaculata','p. 52','(Storer, 1839)','Coluber occipito-maculata',
         'The red-bellied snake is recognized as a species under both treatments. A binomial avoids the disputed boundaries of its forms.',
         'Do not supply a subspecies or ancestry from geographic information alone.')
    keep('THAMNOPHIS CYRTOPSIS CYRTOPSIS',40,'r21Thamnophiscyrtopsis','pp. 52–53','(Kennicott, 1860)','Eutaenia cyrtopsis',
         'Both lists recognize the nominate form of the black-necked gartersnake. The species name follows the older Eutaenia usage.',
         'Compare the neck blotches and original determination in areas of intergradation.')
    move('MASTICOPHIS BILINEATUS BILINEATUS',33,'r21Masticophisbilineatus','p. 46','Jan, 1863','Masticophis bilineatus',
         'The specialist account documents the abandonment of subspecies and treats lineolatus separately. SSAR also lists the Sonoran whipsnake at species rank. The database uses 1863 and SSAR 1867.',
         'Use the database date provisionally and check Jan’s publication sequence. Omit the duplicate epithet only for the recorded nominate form.',
         'Masticophis bilineatus',Subspecies='Species only')
    pause('CHARINA TRIVIRGATA ROSEOFUSCA',13,['r21Lichanuratrivirgata','r21Lichanuraorcutti','ss p. 45'],
          'The rosy boas belong in Lichanura. The name roseofusca has been applied under competing treatments of orcutti and trivirgata. CM later uses the latter species.',
          'Review original usage, ventral scales and locality uncertainty before choosing a species. Preserve roseofusca in the history.')
    move('LAMPROPELTIS TRIANGULUM TRIANGULUM',548,'r21Lampropeltistriangulum','p. 45','(Lacépède, 1789)','Coluber triangulum',
         'SSAR includes the former nominate form within the eastern milksnake at species rank. CM later uses the binomial. The database still lists the trinomial alongside the newer treatment.',
         'Use the regional species concept for this comparison. Check individual contact-zone and historic series against the revised limits.',
         'Lampropeltis triangulum',Subspecies='Species only')
    keep('OXYBELIS SP',1,'r21Oxybelisaeneus','','','',
         'The genus remains recognized. The later record also stops at Oxybelis. No particular species is implied by a genus-level determination.',
         'Retain sp. for both animals until their bones and tags can be separated.')
    pause('CAIMAN LATIROSTRIS',2,['r21Caimanlatirostris'],
          'The broad-snouted caiman is recognized, but both later determinations stop at Caiman. The skeletons are explicitly mixed.',
          'Use genus for comparison. Reassociate the parts and check diagnostic skull elements before applying a species name.')
    pause('Staurotypus salvinii',3,['tt pp. 155–156, Staurotypus'],
          'TTWG recognizes S. salvinii separately from triporcatus. The zoo series includes untagged material and a provisional mixed-jar association.',
          'Keep the genus provisional and compare the eggs, incubation record and identifying characters against the zoo register.')
    pause('Elseya novaeguineae',9,['tt pp. 64–66, Elseya'],
          'The restricted treatment separates E. schultzei from novaeguineae. The later release singles out one record as schultzei. A separate entry has an uncertain incubation association.',
          'Check the original label and diagnostic parts on each doubtful entry. Do not infer an island population from captive material.')
    move('MAUREMYS LEPROSA',44,'tt pp. 271–273, Geoemydidae, Mauremys leprosa','','(Schoepff in Schweigger, 1812)','',
         'The specialist checklist retains the Mediterranean pond turtle in Mauremys under Geoemydidae. The filed family Bataguridae reflects a different historical family treatment.',
         'Apply only the family change. Age differences within the lot cannot decide geographic subspecies.',
         'Mauremys leprosa',Family='Geoemydidae')

    # Other large groups in the same regional comparisons.
    keep('HETERODON PLATIRHINOS',323,'r21Heterodonplatirhinos','p. 43','Latreille, 1801','',
         'Both accounts use platirhinos for the eastern hog-nosed snake. The database discusses the older competing simus usage and credits Latreille. SSAR credits Palisot de Beauvois in the same 1801 work.',
         'The spelling is supported. Leave author attribution provisional pending examination of the original account.')
    keep('HEMIDACTYLUS FRENATUS',284,'r21Hemidactylusfrenatus','','Duméril & Bibron, 1836','',
         'The house gecko remains in its original genus. The database lists the earlier javanicus as an unavailable name.',
         'Use the species for the name comparison. Verify introduced animals against other house geckos by scalation and toe pads.')
    keep('OPHEODRYS AESTIVUS',237,'r21Opheodrysaestivus','p. 48','(Linnaeus, 1766)','Coluber aestivus',
         'The rough greensnake is retained as aestivus. The original determination does not distinguish named subspecies.',
         'Use species rank. Check scale keeling on worn specimens before comparison with vernalis.')
    keep('OPHEODRYS VERNALIS',185,'r21Opheodrysvernalis','p. 48','(Harlan, 1827)','Coluber vernalis',
         'Both sources recognize the smooth greensnake at species rank in Opheodrys. Older subspecies usages do not require a new trinomial.',
         'Check scale texture and original tags if confusion with aestivus is possible.')
    keep('CROTALUS ATROX',230,'r21Crotalusatrox','p. 40','Baird & Girard, 1853','',
         'The western diamondback retains the original combination at species rank in both treatments.',
         'Compare tail banding and scale characters independently for doubtful or hybrid material.')
    keep('PHRYNOSOMA CORNUTUM',184,'r21Phrynosomacornutum','p. 30','(Harlan, 1825)','Agama cornuta',
         'The Texas horned lizard retains the neuter form cornutum in Phrynosoma. The species-level label encompasses proposed regional divisions.',
         'Do not infer a subspecies or population from provenance by itself.')
    keep('THAMNOPHIS ELEGANS VAGRANS',170,'r21Thamnophiselegans','p. 53','(Baird & Girard, 1853)','',
         'SSAR and the database both recognize the wandering gartersnake as the subspecies vagrans of elegans.',
         'Review individual striping and scale evidence where named forms meet.')
    keep('SCELOPORUS JARROVII',156,'r21Sceloporusjarrovii','p. 34','Cope in Yarrow, 1875','',
         'Both lists retain the double i of jarrovii. The database documents the older yarrowi usage.',
         'Check regional assignments against formerly included allied species.')
    keep('Nerodia sipedon sipedon',202,'rd20Nerodiasipedon','p. 48','(Linnaeus, 1758)','Coluber sipedon',
         'Both sources retain the nominate watersnake. The trinomial and both epithet fields agree in this determination.',
         'Other records sharing this spelling lack a separate infraspecific field. Keep their histories distinct.')
    for n in (2,21):
        pause('Nerodia sipedon sipedon',n,['rd20Nerodiasipedon','ss p. 48'],
              'The name string matches a recognized trinomial. The source has no separate subspecies epithet in this group.',
              'Preserve the binomial and check the original rank and determination before adding a population field.')
    keep('STORERIA DEKAYI',170,'r21Storeriadekayi','p. 52','(Holbrook, 1839)','Coluber dekayi',
         'The restricted brownsnake species retains dekayi after recognition of victa. A binomial is sufficient.',
         'Check any old Florida material separately against victa.')
    move('STORERIA DEKAYI DEKAYI',463,'r21Storeriadekayi','p. 52','(Holbrook, 1839)','Coluber dekayi',
         'The database traces synonymy of the remaining subspecies to Pyron and colleagues after separation of victa. SSAR and later CM entries use the species alone.',
         'Omit the repeated epithet. A Florida assignment needs its own diagnosis.',
         'Storeria dekayi',Subspecies='Species only')
    move('AGKISTRODON CONTORTRIX MOKASEN',534,'r21Agkistrodoncontortrix','p. 38','(Linnaeus, 1766)','Boa contortrix. Agkistrodon mokasen was later placed within this species.',
         'The database reports that Burbrink and Guiher included mokasen in the eastern copperhead. SSAR and the later CM release recognize contortrix without that subspecies.',
         'Retain the existing species and omit mokasen. Revisit contact with laticinctus from voucher evidence.',
         'Agkistrodon contortrix',Subspecies='Species only')
    move('EUMECES OBSOLETUS',163,'r21Plestiodonobsoletus','p. 32','Baird & Girard, 1852','Plestiodon obsoletum → Eumeces obsoletus',
         'Both accounts return the Great Plains skink to the original genus and use the ending obsoletus.',
         'The proposal affects the genus only. Verify taxonomically doubtful juvenile material separately.',
         'Plestiodon obsoletus',Genus='Plestiodon')
    move('AMEIVA PLEI PLEI',294,'r21Pholidoscelisplei','','(Duméril & Bibron, 1839)','Ameiva plei',
         'The specialist account recognizes the Anguilla Bank ground lizard in Pholidoscelis and retains the nominate form alongside analiferus.',
         'Change genus only. Check the original island and characters before reconsidering the subspecies.',
         'Pholidoscelis plei plei',Genus='Pholidoscelis')
    move('ANOLIS CAROLINENSIS',300,'r21Anoliscarolinensis','p. 23','Voigt, 1832','Anolius carolinensis',
         'De Queiroz showed that Anolidae has priority over Dactyloidae and documented continued use after 1899. The specialist database adopts Anolidae. Keep Anolis carolinensis. SSAR also uses the subgenus Ctenocercus.',
         'Update family alone under this treatment. No separate subgenus or population assignment is proposed.',
         'Anolis carolinensis',Family='Anolidae')
    keep('ALLIGATOR MISSISSIPIENSIS',308,'r21Alligatormississippiensis','p. 22','(Daudin, 1801)','Crocodilus mississipiensis',
         'Keep the structured epithet mississippiensis. The verbatim full name has one fewer p. The database traces the accepted spelling to Holbrook’s emendation and its subsequent validation. Both the later CM name and SSAR use two p’s.',
         'Reconcile the displayed name string with Alligator mississippiensis when reviewing transcription. The species field already has that spelling. SSAR dates the work to 1802, the database to 1801.')
    keep('HEMIDACTYLIUM SCUTATUM',310,'a21Hemidactyliumscutatum','p. 17','(Temminck, 1838)','Salamandra scutata',
         'Frost documents older usages and retains scutatum for the four-toed salamander. SSAR agrees.',
         'Check the hind feet and tail constriction on incomplete individuals.')
    keep('BOLITOGLOSSA MORIO',329,'a21Bolitoglossamorio','','(Cope, 1869)','Oedipus morio',
         'Frost recognizes the Guatemalan salamander in Bolitoglossa. The later release retains this combination throughout the group.',
         'Do not extend this comparison to an individual diagnosis. Compare original adult proportions and any tissue-linked evidence against close relatives.')
    keep('EURYCEA GUTTOLINEATA',198,'a21Euryceaguttolineata','p. 15','(Holbrook, 1838)','Salamandra gutto-lineata',
         'Frost records the original hyphenated spelling. Both sources recognize guttolineata as a species in Eurycea.',
         'Check larval and incomplete material against the long-tailed salamander complex.')
    keep('SPEA MULTIPLICATA',185,'a21Speamultiplicata','p. 9','(Cope, 1863)','Scaphiopus multiplicatus',
         'Both lists retain multiplicata as a species of Spea. The earlier masculine ending belongs to Scaphiopus.',
         'Use the species as filed. Examine possible hybrid material independently.')
    keep('Epidalea calamita',156,'a21Epidaleacalamita','','(Laurenti, 1768)','Bufo calamita',
         'Frost retains the natterjack in Epidalea. The later release agrees in this identification group.',
         'Keep the separate two-record group with its divergent determination out of this comparison.')
    pause('Epidalea calamita',2,['a21Epidaleacalamita'],
          'The later release retains one natterjack determination and assigns the other animal to Bufo spinosus. This is a difference in species as well as genus.',
          'Compare both cards and dorsal and parotoid characters. Do not extrapolate from the larger consistently named group.')
    move('SCAPHIOPUS HOLBROOKII HOLBROOKII',235,'a21Scaphiopusholbrookii','p. 9','(Harlan, 1835)','Rana holbrookii',
         'Frost and SSAR use the eastern spadefoot at species rank. The later CM release also drops the repeated epithet.',
         'Omit the historical subspecies while keeping holbrookii. Revisit doubtful contact-zone records with voucher evidence.',
         'Scaphiopus holbrookii',Subspecies='Species only')
    for label,n,target,author,source,page,note in [
        ('HYLA FEMORALIS',337,'Dryophytes femoralis','(Daudin, 1800)','a21Dryophytesfemoralis','4','The pine woods treefrog retains its specific epithet.'),
        ('HYLA SQUIRELLA',317,'Dryophytes squirellus','(Daudin, 1800)','a21Dryophytessquirellus','4','The squirrel treefrog takes the masculine ending squirellus.'),
        ('RANA BERLANDIERI',210,'Lithobates berlandieri','(Baird, 1859)','a21Lithobatesberlandieri','6','The patronym berlandieri is unchanged in the Rio Grande leopard frog.'),
        ('BUFO COGNATUS',190,'Anaxyrus cognatus','(Say in James, 1822)','a21Anaxyruscognatus','2','The Great Plains toad retains the ending cognatus.')]:
        ranks={'Genus':target.split()[0]}
        if target.split()[1]!=label.split()[1].lower():ranks['Species']=target.split()[1]
        move(label,n,source,'p. '+page,author,'','Frost and SSAR use '+target+'. '+note,
             'Apply the working generic classification. Diagnose any doubtful or hybrid animals separately.',target,**ranks)
    move('BUFO MELANOSTICTUS',245,'a21Duttaphrynusmelanostictus','','(Schneider, 1799)','Bufo melanostictus',
         'Frost uses Duttaphrynus for the Asian common toad and discusses a species complex. The later museum name uses this genus throughout.',
         'Transfer the genus of the recorded name only. Retain the broad historical sense of melanostictus pending comparison of populations and linked evidence.',
         'Duttaphrynus melanostictus',Genus='Duttaphrynus')
    pause('LIMNONECTES LIMNOCHARIS',714,['a21Fejervaryalimnocharis'],
          'The nominal combination is Fejervarya limnocharis. Frost explicitly documents multiple species in the old concept. The series includes many South Asian records where even the generic limit needs verification.',
          'Keep Dicroglossidae. Compare the original identifications with regional revisions and voucher-linked evidence, particularly for India and Sri Lanka.')
    pause('EUPHLYCTIS CYANOPHLYCTIS',412,['a21Euphlyctiscyanophlyctis'],
          'The genus Euphlyctis remains appropriate. Frost records competing identifications of southern Indian and Sri Lankan populations, including lineages once assigned to cyanophlyctis.',
          'Keep the genus. Obtain diagnostic voucher comparisons before allocating any split species.')
    pause('BUFO MARINUS',381,['a21Rhinellamarina'],
          'The nominal combination is Rhinella marina. The restricted concept is centred east of the Andes. This historical series also includes Central American and introduced animals.',
          'Use Rhinella for comparison. Test native and introduced series against the marina and horribilis diagnoses before assigning species.')
    pause('GASTROPHRYNE OLIVACEA',188,['a21Gastrophryneolivacea','ss p. 5'],
          'Gastrophryne olivacea remains valid, but the series includes Arizona material outside the core range of the restricted species. Check the distinction from G. mazatlanensis.',
          'Verify the original determinations and evidence of calls or diagnostic traits before assigning western records. Keep Gastrophryne.')


# Confirm actual container membership from prose, including the ten literal
# "(LETTER) O" entries. The independent ranges check omissions and overlaps.
JARS={
    'A':(71634,71647,2),'B':(71648,71659,1),'C':(71660,71667,3),'D':(71668,71692,5),
    'E':(71693,71710,4),'F':(71711,71717,3),'G':(71718,71724,3),'H':(71725,71732,3),
    'I':(71733,71745,3),'J':(71746,71760,5),'K':(71761,71769,7),'L':(71770,71787,2),
    'M':(71788,71800,5),'N':(71801,71805,2),'O':(71806,71816,4),'P':(71817,71822,4),
    'Q':(71823,71834,1),'R':(71835,71843,1),'S':(71844,71849,3),'T':(71850,71859,3),
    'U':(71860,71874,6),'V':(71875,71879,4),'W':(71880,71895,6)}
TOADS={39890:'CG 11',39891:'CG 12',44007:'SMC 138',44008:'SMC 139',44009:'SMC 141',44010:'SMC 142',
       44011:'SMC 163',44012:'SMC 164',44013:'SMC 165',44014:'SMC 167'}
HABITAT=[12570,23310,23311,23319,23324,23325,27022,27023,*range(30267,30290),33891,33892,33893,
         39955,49985,60306,60307,61958,65058,*range(93720,93725)]
SELECTED={*HABITAT,*TOADS,*range(71634,71896),*range(70495,70501),*range(64998,65001),
          *range(106965,106970),145220,145669,145670,157393,157394,55501}
ADDITIONAL={157272,157391,157392}


def cases(item,refs):
    # Select by the reviewed numbers. Bind those numbers to the immutable
    # occurrence triples and independently reconcile against H020's queue.
    assert len(SELECTED)==337
    con=sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)
    h,b,l=[json.loads(con.execute('select v from meta where k=?',(x,)).fetchone()[0]) for x in ('verbatim','interpreted','later')]
    jars={k:[] for k in JARS}
    seen=set()
    check=Counter()
    ids=sorted(SELECTED|ADDITIONAL)
    sql="""select records.cat,verbatim,interpreted,raw from records join later on exact_sid=sid where records.cat in ("""+','.join('?' for _ in ids)+')'
    for cat,verbatim,interpreted,raw in con.execute(sql,list(map(str,ids))):
        c=int(cat)
        v=dict(zip(h,verbatim.split('\t')))
        g=dict(zip(b,interpreted.split('\t')))
        p=dict(zip(l,raw.split('\t')))
        assert v['catalogNumber']==p['catalogNumber']==cat and v['occurrenceID']==p['occurrenceID']
        seen.add(c)
        remark=v['occurrenceRemarks'].upper()
        cnt=int(v['individualCount'])
        tag=v['fieldNumber']
        def put(kind,proof,other=''):
            item(c,kind,proof,refs('base21 CM '+cat+', verbatim determination, event, count, preparation and remarks','ipt'),related=other)
            check[kind]+=1
        if 71634<=c<=71895:
            j=re.search(r'MIXED JAR (?:\(LETTER\) )?([A-W])\b',remark)[1]
            start,end,taxa=JARS[j]
            assert cnt==1 and start<=c<=end and 'UNCERTAIN' in remark
            jars[j].append((c,v['scientificName'],p['scientificName']))
            grouping=f'{taxa} original determinations' if taxa!=1 else 'one original determination'
            proof=f'Jar {j} accounts for CM {start}–{end}, {end-start+1} separately numbered animals with {grouping}. '
            if j=='Q':
                assert v['scientificName']=='CNEMIDOPHORUS EXSANGUIS'
                proof+='The note on CM 71823 covers all twelve and reports illegible and double ink marks. Do not assign numbers by sequence. '
            if 'CENSKY' in remark:
                proof+='The catalogue credits E. J. Censky in 1984. '
            if 'PROBABLY CORRECT' in remark:
                proof+='The site is provisional. Date, elevation and collector are uncertain.'
            else:proof+='The precise site, elevation, date and collector remain uncertain.'
            put('Jar reconciliation',proof,start if c!=start else end)
        elif c in TOADS:
            assert tag==TOADS[c] and cnt==1 and 'BOKERMAN, 1968' in remark
            assert v['class']==p['class']=='Amphibia' and not g['class'] and p['scientificName']=='Rhinella arenarum'
            put('Class retained',f'Both Carnegie releases give Amphibia for {tag}. GBIF has a blank class here. The earlier record credits the 1968 determination. No class correction is warranted.')
        elif c in HABITAT:
            assert re.search(r'MIXED (?:STAND|FOREST|COVER|HARDWOOD|PINE|DECIDUOUS|WOODS|EVERGREEN|HEMLOCK|HARD |FARM|CLIMAX)',remark)
            if c==39955:
                assert cnt==12 and '39955 G' in remark
                put('Derivative to trace','The mixed wording concerns forest cover. This is a twelve-animal lot. CM records gonad sections from component G in 2011 and reports slides at Marshall University. Verify the slide number before assigning a separate derivative.')
            else:
                proof='The word mixed describes vegetation at collection. '
                if cnt==1:proof+='CM counts one animal. There is no mixed-lot statement here.'
                else:proof+=f'This is a lot of {cnt} animals. The note does not say that species were combined.'
                put('Habitat wording',proof)
        elif c==55501:
            assert cnt==9 and tag=='CMFS 22622-630'
            put('Age series','CMFS 22622–630 spans nine numbers, matching the reported count. The entry describes mixed ages under one turtle name. Retain one catalogue record.')
        elif c in range(106965,106970):
            assert cnt==1 and tag=='CMFS '+str(c-55403) and '224' in remark and '2 CLUTCHES' in remark
            put('Clutch uncertainty','Nest 224 links five individual records, CMFS 51562–66. The notes suggest two clutches and mention 19 additional releases. Do not count the released animals as holdings or assume one parent pair.',106965 if c!=106965 else 106966)
        elif c in (145669,145670):
            other=291339-c
            assert str(other) in remark and cnt==1 and p['scientificName']=='Caiman sp.'
            put('Mixed preparation',f'The paired Gans records CG 403A and 403B name one another and describe half-articulated skeletons. Keep {tag} separate as a record. Individual bone assignments remain uncertain.',other)
        elif c==145220:
            assert cnt==2 and '2 SPECIMENS MIXED' in remark
            put('Mixed preparation','CG 1104 is one entry for two partly articulated skeletons. The record explicitly documents mixing. Do not create two separately identified vouchers from the count.')
        elif c in (157393,157394):
            assert cnt==1 and 'MIXED SPECIES' in remark and 'PROBABLE IDENTITY' in remark
            proof='Both zoo entries name the other turtle species in a shared jar. '
            if c==157393:proof+='CZ 1-5 is a single record for conjoined triplet embryos. Keep the identity provisional and check the 25 degrees Celsius incubation log.'
            else:proof+='The embryo recorded as Neb N 5-1 has a 24 degrees Celsius incubation note. Check that association in the original register before accepting a species.'
            put('Jar identity to check',proof,314787-c)
        elif c in (157391,157392):
            assert 'NOT TAGGED' in remark
            put('Untagged egg','This separate zoo record describes an untagged egg with a developing embryo. Check the original incubation record. Do not infer membership of the mixed jar from the catalogue sequence.',157393)
        elif c==157272:
            assert tag=='CG 5035' and p['scientificName']=='Elseya schultzei'
            put('Identification conflict','The later release identifies CG 5035 as Elseya schultzei. This Gans record is separate from the provisional zoo association. Check the original determination and morphology against the two nominal species.')
        elif c in (64998,64999,65000):
            assert 'MIXED COMMUNITY' in remark and v['lifeStage']=='TADPOLE' and cnt=={64998:1,64999:6,65000:7}[c]
            put('Larval association','The community included both frog groups. CM records '+('a single tadpole.' if cnt==1 else f'a separate lot of {cnt} tadpoles.')+' Check the larval identification. Co-occurrence does not imply a combined jar.',64998 if c!=64998 else 64999)
        elif 70495<=c<=70500:
            assert 'MIXED CHORUS' in remark and ('CALL OF' in remark)==(c==70495)
            if c==70495:put('Call to trace','Only this member of CM 70495–70500 has an explicit recording note. Locate the original call and recording temperature for a comparison of pulse rate. Both species were calling.',70496)
            else:put('Chorus association','Both species were calling. The recording note belongs to CM 70495. Do not identify this individual from another animal’s call.',70495)
        else:raise AssertionError(c)
    con.close()
    assert seen==set(ids)
    for j,rows in jars.items():
        start,end,n=JARS[j]
        assert sorted(c for c,_,_ in rows)==list(range(start,end+1))
        assert len({name for _,name,_ in rows})==len({later for _,_,later in rows})==n,j
    assert check['Jar reconciliation']==262 and check['Class retained']==10 and check['Habitat wording']==44

