"""H002. Source checks supplement H001 without changing its historical evidence."""
def sources(cite):
    cite('tighe','Tighe, K. A. (2022). Catalog of Type Specimens of Recent Caudata and Gymnophiona in the National Museum of Natural History, Smithsonian Institution. Smithsonian Contributions to Zoology 654.',
         'https://doi.org/10.5479/si.21699749','')
    cite('w05','Wiens, J. J., R. M. Bonett & P. T. Chippindale (2005). Ontogeny discombobulates phylogeny. Systematic Biology 54, 91–110.',
         'https://doi.org/10.1080/10635150590906037','Appendix 1, p. 105, Sirenidae, CM 20130V')
    cite('lecto','ICZN. International Code of Zoological Nomenclature, 4th ed.',
         'https://code.iczn.org/types-in-the-species-group/article-74-name-bearing-types-fixed-subsequently-from-the-type-series-lectotypes-from-syntypes/','Article 74, effects of lectotype designation')
    cite('ng','Netting, M. G. & C. J. Goin (1942). Descriptions of two new salamanders from peninsular Florida. Annals of the Carnegie Museum 29, 175–196.',
         'https://archive.org/details/annalsofcar2919421943carn/page/183/mode/1up','p. 183, type, paratypes and diagnosis of axanthus')
    cite('goin','Goin, C. J. (1942). Description of a new race of Siren intermedia. Annals of the Carnegie Museum 29.',
         'https://archive.org/details/annalsofcar2919421943carn/page/211/mode/1up','pp. 211–212, type and paratypes')
    cite('gc','Goin, C. J. & J. W. Crenshaw, Jr. (1949). Description of a new race of the salamander Pseudobranchus striatus (Le Conte). Annals of the Carnegie Museum 31.',
         'https://archive.org/details/biostor-205473','p. 277, type, paratypes and issue date')
    cite('liu','Liu, F.-G. R., P. E. Moler & M. M. Miyamoto (2006). Phylogeography of the salamander genus Pseudobranchus in the southeastern United States. Molecular Phylogenetics and Evolution 39, 149–159.',
         'https://doi.org/10.1016/j.ympev.2005.09.015','Abstract via PubMed 16289729, support for two species')
    cite('gn','Gabor, C. R. & C. C. Nice (2004). Genetic variation among populations of eastern newts, Notophthalmus viridescens. Herpetologica 60, 373–386.',
         'https://cpb-us-e1.wpmucdn.com/wp.txstate.edu/dist/3/101/files/2013/03/GaborNice04Herp.pdf','p. 373, population structure and allozyme results')
    cite('mecham','Mecham, J. S. (1967). Notophthalmus perstriatus. Catalogue of American Amphibians and Reptiles 38.',
         'https://archive.org/details/catalogue-american-amphibians-and-reptiles-038-001-002','p. 38.1, type, synonymy and diagnosis')
    cite('wh','Wiens, J. J. & J. T. Hoverman (2008). Digit reduction, body size, and paedomorphosis in salamanders. Evolution & Development 10, 449–463.',
         'https://doi.org/10.1111/j.1525-142x.2008.00256.x','Appendix A1, pp. 458–459, examined material')
    paths={'ax':'Sirenidae/Pseudobranchus/Pseudobranchus-axanthus','str':'Sirenidae/Pseudobranchus/Pseudobranchus-striatus'}
    for k,n in [('vir','viridescens'),('per','perstriatus'),('mer','meridionalis')]:
        paths[k]='Salamandridae/Pleurodelinae/Notophthalmus/Notophthalmus-'+n
    for k,n in [('rub','Pseudotriton-ruber'),('mont2','Pseudotriton-montanus'),('bis','Eurycea-bislineata'),('cir','Eurycea-cirrigera'),('wild','Eurycea-wilderae')]:
        paths[k]='Plethodontidae/Hemidactyliinae/'+n.split('-')[0]+'/'+n
    for k,path in paths.items():
        cite(k,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',
             'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/'+path,path.split('/')[-1].replace('-',' ')+', synonymy and comment')

def names(add,refs,ss,NO,PRO,HOLD,OPEN):
    add('PSEUDOBRANCHUS STRIATUS AXANTHUS',31,PRO,
        'Netting and Goin described axanthus under striatus. Frost traces its elevation to Moler and Kezer. Liu and colleagues independently recover the two species. SSAR retains two subspecies under axanthus.',
        'Carry the epithet to species level. Leave the finer assignment open where the two southern forms meet. Check body proportions, stripe pattern, head shape and costal grooves.',ss('pp. 19–20','ax','ng','liu','ipt'),
        'Netting & Goin, 1942','Pseudobranchus axanthus',{'Species':'axanthus','Subspecies':'Raised to species'},history='Pseudobranchus striatus axanthus Netting & Goin, 1942')
    add('PSEUDOBRANCHUS STRIATUS',22,HOLD,
        'This broad historical identification spans two species in the later CM release. Seven original paratypes of axanthus occur under the unsplit name.',
        'Keep the other records separate pending review of their determination histories, stripe patterns and material.',ss('pp. 19–20','ng','ax','str','liu','ipt'),'(LeConte, 1824)',alternative='P. axanthus is independently supported for the explicitly listed vouchers.')
    add('PSEUDOBRANCHUS STRIATUS SPHENISCUS',5,NO,
        'All five catalogue numbers occur in the original type series. SSAR retains spheniscus within the northern species. The original page gives the issue date as 21 November 1949.',
        'Retain this name for the series under SSAR. Molecular support for two species does not resolve every named population.',ss('p. 20','gc','str','liu'),'Goin & Crenshaw, 1949',alternative='Frost flags uncertainty about the subspecies boundaries.')
    add('NOTOPHTHALMUS PERSTRIATUS',31,NO,'Mecham traces the transfer from Triturus and the former placement under viridescens. SSAR and Frost distinguish the striped newt as a species.',
        'Keep separate from the more widespread eastern newt. Verify adult stripes and stage against the original labels, particularly on old material.',ss('p. 18','per','mecham'),'(Bishop, 1941)',history='Triturus perstriatus Bishop, 1941')
    add('NOTOPHTHALMUS MERIDIONALIS',5,NO,'Frost and SSAR retain the black-spotted newt as a species distinct from viridescens. The original combination was under miniatus.',
        'Retain the binomial. Evaluate subspecies with provenance and adult pattern before assigning a trinomial.',ss('p. 18','mer'),'(Cope, 1880)',history='Diemyctylus miniatus meridionalis Cope, 1880')
    add('NOTOPHTHALMUS VIRIDESCENS',216,NO,'SSAR and Frost agree at species level. Some later records supply a subspecies, but population structure does not consistently support the traditional boundaries.',
        'Retain species rank. Check identification on immature and aquatic adults before narrowing the determination.',ss('p. 18','vir','gn','ipt'),'(Rafinesque, 1820)',history='Triturus (Diemictylus) viridescens Rafinesque, 1820')
    for sub,n,author,old in [('DORSALIS',16,'Harlan, 1829','Salamandra dorsalis'),('LOUISIANENSIS',111,'Wolterstorff, 1914','Diemyctylus viridescens louisianensis'),
          ('PIAROPICOLA',30,'Schwartz & Duellman, 1952','Diemictylus viridescens piaropicola'),('VIRIDESCENS',3497,'Rafinesque, 1820','Triturus (Diemictylus) viridescens'),('viridescens',86,'Rafinesque, 1820','Triturus (Diemictylus) viridescens')]:
        add(('NOTOPHTHALMUS VIRIDESCENS ' if sub.isupper() else 'Notophthalmus viridescens ')+sub,n,HOLD,
            'SSAR retains '+sub.lower()+'. Gabor and Nice found that allozyme variation did not track the four morphological subspecies.'+(' The later CM records divide between treatments.' if n in [111,30,3497] else ''),
            'Keep the eastern newt at species level for comparisons. Review the filed population label with adult pattern, life stage, collecting context and geographic overlap.',ss('p. 18','vir','gn','ipt'),'('+author+')',
            alternative='Frost discusses discordance with the named subspecies. The genetic study alone cannot redetermine a voucher.',history=old)
    for genus,n,ref in [('NOTOPHTHALMUS',4,'ss p. 18'),('PSEUDOTRITON',15,'ss p. 20'),('STERNOTHERUS',5,'ss pp. 61–62'),('Sternotherus',1,'tt pp. 151–154')]:
        add(genus+(' SP' if genus.isupper() else ' sp.'),n,OPEN,'The filed genus is recognized and includes more than one species. The determination supplies no species assignment.',
            'Retain genus level. Check the labels, developmental stage and diagnostic '+('shell and head characters.' if genus.lower()=='sternotherus' else 'pattern and proportions.'),refs(ref),confidence='Low')
    for label,n,author in [('MONTANUS',3,'Baird, 1850'),('MONTANUS MONTANUS',76,'Baird, 1850'),('MONTANUS DIASTICTUS',71,'Bishop, 1941'),('MONTANUS FLORIDANUS',9,'Netting & Goin, 1942'),('MONTANUS FLAVISSIMUS',9,'Hallowell, 1856')]:
        alt='SSAR considers the proposed elevations insufficiently supported.'
        if 'DIASTICTUS' in label:alt='Collins and later authors treated diastictus as a species. SSAR retains it provisionally as a subspecies.'
        if label.endswith(('FLORIDANUS','FLAVISSIMUS')):alt='Raffaëlli places floridanus under a distinct P. flavissimus. SSAR retains both forms within montanus.'
        add('PSEUDOTRITON '+label,n,NO,'Frost treats the mud salamanders together under montanus. SSAR keeps the recorded rank and discusses the evidence still needed for separating lineages.',
            'Keep this name under the regional standard. Recheck adult pigmentation and larval characters in the original series. Do not infer subspecies from a drainage alone.',ss('p. 20','mont2'),author,alternative=alt)
    for label,n,author in [('RUBER',49,'(Sonnini de Manoncourt & Latreille, 1801)'),('ruber',1,'(Sonnini de Manoncourt & Latreille, 1801)'),('RUBER RUBER',984,'(Sonnini de Manoncourt & Latreille, 1801)'),('RUBER SCHENCKI',72,'(Brimley, 1912)'),('RUBER NITIDUS',7,'Dunn, 1920'),('RUBER VIOSCAI',52,'Bishop, 1928')]:
        add(('PSEUDOTRITON ' if label.isupper() else 'Pseudotriton ')+label,n,NO,
            'Frost documents the original Salamandra rubra combination and subsequent masculine ending. SSAR recognizes the red salamander and retains the four named forms.',
            'Retain the recorded rank for nomenclature. Compare chin color and spotting in adults and revisit larvae and anomalous provenance independently.',ss('p. 20','rub'),author,
            history='Spelerpes ruber schencki' if label.endswith('SCHENCKI') else 'Salamandra rubra' if label.lower() in ('ruber','ruber ruber') else '')
    for label,n in [('EURYCEA BISLINEATA',2390),('Eurycea bislineata',4)]:
        add(label,n,HOLD,'Frost documents the former broad two-lined salamander concept. Jacobs separated cirrigera and wilderae. SSAR also recognizes arenicola. Historical names can predate these distinctions.',
            'Screen old southern and contact-zone material separately. Check original determinations, adult characters, life stage and linked diagnostic studies.',ss('pp. 15–16','bis','cir','wild'),'(Green, 1818)',alternative='A current northern two-lined identification is plausible for part of this series. The whole series cannot be reassigned by range.',history='Salamandra bislineata Green, 1818')
    add('EURYCEA CIRRIGERA',472,HOLD,'SSAR retains the southern two-lined salamander. Frost reports evidence that the name spans several lineages.',
        'Retain cirrigera provisionally. Recheck identified vouchers against sampled populations and diagnostic morphology, especially near wilderae.',ss('p. 15','cir'),'(Green, 1831)',history='Salamandra cirrigera Green, 1831')
    add('EURYCEA WILDERAE',71,NO,'SSAR and Frost recognize wilderae at species rank. Frost records the earlier combination under bislineata and Jacobs’s subsequent treatment.',
        'Retain the species mapping. Compare limb proportions and original labels for disputed populations. Check individual letters within lots.',ss('p. 16','wild'),'Dunn, 1920',history='Eurycea bislineata wilderae Dunn, 1920')
    for label,n,author in [('PORPHYRITICUS',48,'(Green, 1827)'),('PORPHYRITICUS PORPHYRITICUS',948,'(Green, 1827)'),('PORPHYRITICUS DANIELSI',57,'(Blatchley, 1901)'),('PORPHYRITICUS DUNNI',30,'Mittleman & Jopson, 1941'),('PORPHYRITICUS DURYI',32,'(Weller, 1930)'),('PALLEUCUS',11,'McCrady, 1954')]:
        add('GYRINOPHILUS '+label,n,NO,
            'SSAR lists '+('the Tennessee cave salamander separately from the spring salamander.' if label=='PALLEUCUS' else 'the spring salamander with four subspecies. The recorded rank and combination are retained.'),
            'Use the recorded rank. Verify larval or cave-adapted material against original labels and diagnostic morphology. Reconcile earlier names independently.',ss('pp. 16–17'),author)
    for label,n in [('PLETHODON HOFFMANI',120),('Plethodon hoffmani',6)]:
        add(label,n,HOLD if n==120 else NO,'SSAR distinguishes hoffmani from nettingi.'+(' Some CM determinations now fall under nettingi. The published West Virginia series requires a separate check.' if n==120 else ' This group records the recognized binomial.'),
            'Check original field numbers and determination slips, including associations between egg lots and adults. Verify color pattern, proportions and population assignments.',ss('p. 19','ipt'),'Highton, 1972',alternative='The later release cites 1971 in type wording. Confirm the publication date from issue evidence.' if n==120 else '')
    add('CHELYDRA SERPENTINA',544,HOLD,'The specialist checklist separates rossignonii. CM 9.3 carries that name for 58 records in this group. A substantial part of that subset consists of laboratory hatchlings.',
        'Retain the broad identification pending review of parent vouchers, shell characters, collecting history and disposition of the parts.',refs('tt pp. 124–126','ss p. 56','ipt'),'(Linnaeus, 1758)',alternative='C. rossignonii is a candidate for specific records. A state or country does not decide the identification.',history='Testudo serpentina Linnaeus, 1758')
    for sub,n in [('OSCEOLA',250),('SERPENTINA',1036)]:
        add('CHELYDRA SERPENTINA '+sub,n,PRO,'The turtle checklist places osceola in the synonymy of serpentina after a range-wide mitochondrial comparison. SSAR lists the North American species without subspecies. Conservation of the name osceola under the Code does not mandate recognition of a Florida subspecies.',
            'Collapse the subspecies rank only. Preserve the original form for population studies. Verify any non-native or mixed-origin material separately.',refs('tt pp. 125–126, annotation 08:5','ss p. 56','ipt'),'(Linnaeus, 1758)','Chelydra serpentina',{'Subspecies':'No separate subspecies'},history='Chelydra osceola Stejneger, 1918' if sub=='OSCEOLA' else 'Testudo serpentina Linnaeus, 1758')
    add('MACROCLEMYS TEMMINCKII',493,HOLD,'The scientific name uses Macroclemys, while the filed genus already reads Macrochelys. The specialist checklist documents both forms. SSAR recognizes a separate Suwannee species.',
        'Reconcile the internally inconsistent fields. Check provenance and diagnostic evidence before applying the narrower species concept. No change is proposed to the already matching genus field.',refs('tt pp. 126–127, annotation 17:2','ss p. 60','ipt'),alternative='The turtle checklist attributes the name to Troost in Harlan, while SSAR cites Harlan alone.',history='Chelonura temminckii → Macroclemys temminckii → Macrochelys temminckii')
    add('Macrochelys apalachicolae',1,HOLD,'The specialist checklist includes apalachicolae in the synonymy of temminckii. The original three-species treatment recognized a separate Apalachicola lineage.',
        'The record concerns an embryo. Verify parent records and the competing drainage assignments before adopting a narrower identification.',refs('tt p. 127, annotation 17:2','ss p. 60','ipt'),alternative='CM 9.3 uses Macrochelys temminckii. The named regional population remains relevant even under that interpretation.')
    add('STERNOTHERUS CARINATUS',216,NO,'Both checklists retain carinatus. SSAR explains why the earlier printed year 1855 is superseded by the actual publication in February 1856.',
        'Retain the species. Recheck small juveniles against other musk turtles before applying character-based diagnoses.',refs('tt p. 151','ss p. 61'),'(Gray, 1856)',history='Aromochelys carinata Gray, 1856')
    add('STERNOTHERUS DEPRESSUS',5,HOLD,'Both lists recognize depressus. SSAR reports introgression with peltifer, which complicates diagnosis.',
        'Compare shell profile and head pattern with contemporary comparative material and any independently matched multilocus evidence.',refs('tt p. 152','ss p. 61'),'Tinkle & Webb, 1955')
    for suffix,n in [('',26),(' MINOR',62),(' PELTIFER',42)]:
        add('STERNOTHERUS MINOR'+suffix,n,HOLD,'Both lists recognize minor, peltifer and intermedius separately. The specialist annotation discusses uncertainty over the species limits and the former intergrade hypothesis.',
            'Review voucher morphology against the published samples and original catchments. A former subspecies label cannot by itself allocate animals near contact.',refs('tt pp. 152–154, annotation 21:49','ss pp. 61–62','ipt'),
            'Smith & Glass, 1947' if 'PELTIFER' in suffix else '(Agassiz, 1857)',alternative='CM 9.3 retains the earlier use of minor. The two-species and three-species interpretations differ especially in the putative intergrade region.')
    for label,n in [('STERNOTHERUS ODORATUS',1796),('Sternotherus odoratus',1),('STERNOTHERUS ODORATUS ODORATUS',1)]:
        sub=n==1 and label.isupper()
        add(label,n,PRO if sub else NO,'SSAR and the turtle checklist agree on the species without subspecies. Transfer of Testudo odorata to the masculine genus changed the ending.',
            'Keep the species. The authority year needs a separate publication-date check.',refs('tt pp. 153–154','ss p. 62','ipt'),'(Latreille in Sonnini & Latreille, 1801) following the turtle checklist',
            'Sternotherus odoratus' if sub else '',{'Subspecies':'No separate subspecies'} if sub else {},alternative='SSAR gives 1802. The turtle checklist gives 1801. No authorship field correction is proposed.',history='Testudo odorata')
    add('STERNOTHERUS ODORATUS HARTWEGI',1,HOLD,'Neither working checklist lists hartwegi under odoratus. The turtle checklist uses this epithet in other genera. An epithet alone cannot identify the specimen.',
        'Trace the original tag and Ewert notes. Check the association of the shell and fluid parts before deciding whether this was a filing error.',refs('tt pp. 153–154 and index, hartwegi','ss p. 62','ipt'),alternative='The later record drops the subspecies. Its historical meaning is still unclear.')
def cases(item,refs,opinion,PRO,out,numbers):
    ax='Pseudobranchus striatus axanthus Netting & Goin, 1942'
    for c in numbers('6171-6172 9399 10998-10999 12175-12176 20130-20132 20339'):
        text={9399:'The original description gives 17. The 1966 catalogue and export give 18. The difference is opposite to that in CM 20130. A lot transfer is unproved. Check the jar ledger.',
              20130:'Netting and Goin give 45 paratypes. The 1966 catalogue gives 44. Both CM exports give 39. The record notes exchanges of four animals, separate soft parts and two cleared preparations. CM 20339 was taken from the series. The timing of the counts remains open. Check the original inventory and receiving numbers.',
              20131:'The original and 1966 lists agree on 21 animals. The latter gives Goin and 29 February 1940, matching the export. Compare tag CJG 454 with the original ledger.',
              20132:'Both publications include the number. Goin and the 22 September 1939 date agree with the 1966 catalogue.',
              20339:'The authors designated an adult female collected by Goin on 9 February 1940. The event agrees. The export omits sex and records separation from CM 20130. Check the individual tag before reconciling lot totals.'}.get(c)
        if not text:text='Both published lists include this number. The 1966 entry agrees on '+('Van Hyning and 11 November 1932.' if c<9000 else 'October 1932 and unknown collector.' if c<12000 else 'Goin and 1 February 1937. Preparation followed on 6 February.')
        item(c,'Holotype evidence' if c==20339 else 'Count conflict' if c in (9399,20130) else 'Paratype evidence',text,
             refs('ng','cm pp. 242–243','ipt'),ax,{9399:20130,20130:20339,20339:20130}.get(c,20339))
    for c in range(9511,9518):
        item(c,'Catalogue conflict','Netting and Goin explicitly list CM 9511–17. The 1966 catalogue omits the range. All seven export records are separate paratypes, share WC 58 and carry the 27 January 1935 Clanton event. CM 9.3 names the original form.',refs('ng','cm pp. 242–243','ipt'),ax,20339,
             opinion(PRO,'The original list names this exact number under axanthus. Independent species recognition and the later determination agree.',
                     'Check the individual jar tag against the Clanton lot before updating the record. The shared field code alone cannot allocate another specimen.',refs('ng','ax','liu','ss p. 19','ipt'),'Netting & Goin, 1942','Pseudobranchus axanthus',{'Species':'axanthus'},confidence='High'))
    for c in (20160,21440,21441,21466,29015):
        text={29015:'The original designates CM 29,015, an adult female. Rabb and Mosimann and 4 July 1948 agree with CM. The export lacks the published sex.',
              20160:'CM 20,160 represents two paratypes in the original series and in 1966. The export likewise counts two. The Hobbs event matches.',
              21466:'CM 21,466 appears in the original description. The 1966 account matches Goin and 9 April 1942.'}.get(c,'The original range CM 21,440–41 includes this number. Hobbs and 2 September 1941 agree with the 1966 listing.')
        item(c,'Holotype evidence' if c==29015 else 'Paratype evidence',text,refs('gc','cm p. 243','str'),'Pseudobranchus striatus spheniscus Goin & Crenshaw, 1949','' if c==29015 else 29015)
    for c in numbers('21735-21739 39877-39881'):
        missing=c==39879
        text='The 1966 catalogue skips this number. The export gives zero animals and reports a 1965 exchange to Illinois. Check the receiving record and the UF 43 division.' if missing else 'The 1966 catalogue lists this number under the original combination and cites UF 43. Wallace, Carr and 14 February 1933 agree. Trace the division of the Florida lot against Bishop’s original account.'
        item(c,'Transfer to check' if missing else 'Paratype evidence',text,refs('cm p. 244','per','mecham','ipt'),'Triturus perstriatus Bishop, 1941')
    for c in (39989,39990):
        item(c,'Paratype evidence','The earlier UIMNH number '+str(c-9496)+' and the Peterson event of 1 May 1952 agree with the 1966 catalogue. The original type claim concerns evergladensis. Frost records publication of piaropicola in September and evergladensis in November 1952.',refs('cm p. 238','vir','ipt'),'Diemictylus viridescens evergladensis Peterson, 1952')
    for c in numbers('16850-16853 20129'):
        text={16850:'The original identifies an adult male. The day on the scan is marked over. The 1966 list gives 19 April 1936 and both digital records give 12 April. Check Carr’s field book and the unmarked printing.',
              16851:'The authors describe an 88 mm female on p. 181. The sex field is blank. The 1966 catalogue applies 19 April to the series, while the exports give 12 April. Check the label.',
              16852:'The authors describe CM 16852–53 as recently transformed with gill remnants. The later type text spells the species montanys. The original reads montanus. The digital and 1966 dates differ by seven days.',
              16853:'The original description places this recently transformed specimen with CM 16852. The 1966 catalogue gives 19 April and the exports give 12 April. Verify the date and stage on the tag.',
              20129:'The authors list this number and discuss its dark dorsal coloration. Laessle and 31 January 1941 agree with the 1966 catalogue. This event is separate from Carr’s series.'}[c]
        item(c,'Date conflict' if c!=20129 else 'Paratype evidence',text,refs('ng pp. 175–176, 180–181, type series, pigmentation and transformation','cm p. 243','mont2','ipt'),'Pseudotriton montanus floridanus Netting & Goin, 1942','' if c==16850 else 16850)
    for c in numbers('7459 10615 13000 15399 15400 17482 17577 18082 19238 19401 19407 19448 16967 17575'):
        text='McCoy and Richmond explicitly list the number. Collector and '+('unknown date agree. Preserve the missing date.' if c==13000 else 'collection date agree at the recorded precision.')
        if c==19448:text+=' The animal is a larva. Adult pattern requires a separate comparison.'
        item(c,'Paratype evidence',text+' Check the original Bishop series and subsequent disposition.',refs('cm p. 243','mont2','ipt'),'Pseudotriton montanus diastictus Bishop, 1941')
    item(16835,'Paratype evidence','The 1966 entry matches the Viosca record of 10 April 1926. Check the original 1928 description for this Louisiana voucher.',refs('cm pp. 243–244','rub','ipt'),'Pseudotriton ruber vioscai Bishop, 1928')
    for c in (39992,39993):
        item(c,'Paratype evidence','McCoy and Richmond associate this paratype with '+('UIMNH 34562 and no known date or collector.' if c==39992 else 'UIMNH 34563 and Mittleman’s 13 May 1939 event.')+' Frost records rejection of rivicola as a distinct form. The Kentucky voucher still needs a modern comparison with cirrigera.',refs('cm p. 238','bis','cir','ipt'),'Eurycea bislineata rivicola Mittleman, 1949')
    item(20524,'Paratype evidence','The earlier MCZ 5857, Dunn and July 1919 agree with the 1966 entry. The separate holotype is MCZ 5848.',refs('cm p. 238','wild','ipt'),'Eurycea bislineata wilderae Dunn, 1920')
    item(10937,'Collector conflict','Weller and colleagues are credited in 1966. The date agrees but the export says the collector is unknown. Verify the transfer and field label.',refs('cm p. 243','ipt'),'Pseudotriton duryi Weller, 1930')
    item(21017,'Paratype evidence','The 1966 catalogue lists the number and Cartwright event of 19 November 1926. It records an intermediate combination under danielsi. The CM record notes an exchange from H. T. Gier.',refs('cm p. 239','ipt'),'Gyrinophilus dunni Mittleman & Jopson, 1941')
    item(39994,'Paratype evidence','The former UIMNH 36175 and Eggleston’s April 1936 event agree with the 1966 entry. SSAR does not retain inagnoscus.',refs('cm p. 240','ipt','ss pp. 16–17'),'Gyrinophilus porphyriticus inagnoscus Mittleman, 1942')
    item(34992,'Year conflict','The later type field cites 1971. SSAR dates hoffmani to 1972. Check the actual issue date, the 1944 Hoffman tag RLH 22 and the printed type series. No date correction follows from the discrepancy alone.',refs('ss p. 19','ipt'),'Plethodon hoffmani Highton')
    for c in numbers('7580-7581 19078-19081 20142-20155'):
        note=out[str(c)]
        note['refs'].update(refs('goin'))
        note['text']+=(' Goin explicitly names CM 7580 as the adult female type. The export omits sex.' if c==7580 else ' Goin includes this number in the original paratype list.' if c!=20143 else ' Goin’s original CM 20142–55 range includes 20143. Its omission in 1966 does not cancel the original designation.')
    for taxon,series in {
        "Eurycea bislineata": "19124 20275 23358 27517 27924 29886 29957 32528 34711",
        "Eurycea cirrigera": "113527 113988 113997 134532 134575 134582 134592 134594 134613 134618",
        "Eurycea wilderae": "6542 6345 6559 17696 134525 134527",
        "Eurycea tynerensis": "42420 122339 122340 122341 134998",
        "Notophthalmus meridionalis": "25839 62295 62296",
        "Notophthalmus perstriatus": "11006 11008",
        "Notophthalmus viridescens": "14220 17559 23291 126331 126952 126953 126956 126958 126959 126960",
        "Pseudotriton montanus": "38809 54455 54458 135530 135531 135532 139402 139403 139404 143149",
        "Pseudotriton ruber": "113363 113364 116319 118772 118775 122493 143595 143717 144195 144613",
        "Plethodon nettingi": "18730 28505 34437 86023 86382 86385 86399 86402 143133 143134"
}.items():
        page='458' if taxon.startswith('Eurycea') else '459'
        for c in series.split():
            kind='Voucher comparison'
            text='Wiens and Hoverman list this CM number as '+taxon+' in their morphological sample. The citation supports species-level usage only. It does not test the current diagnosis or subspecies.'
            related=''
            letters={'6559':'b, j, k','17696':'b, d','6345':'base number and b','14220':'b','42420':'a, e, g, h, j, m'}
            if c in letters:
                kind='Lot comparison'
                text='Wiens and Hoverman list '+taxon+' under this number ('+letters[c]+'). Compare individual labels with the published measurement series. The lot is counted once and animal-level correspondence remains conditional.'
            if c in ('135531','135532'):
                kind='Voucher conflict'
                text='Wiens and Hoverman used Pseudotriton montanus in 2008. The CM record documents a 2010 reidentification by Ralph Pfingsten and now reads Gyrinophilus porphyriticus duryi. The chronology can explain the mismatch. Check the determination slip and original measurements before calling the number erroneous.'
                related='135532' if c=='135531' else '135531'
            if c=='11006':
                kind='Voucher conflict'
                text='The authors list 11006 and 11008 under Notophthalmus perstriatus. Both CM exports instead place 11006 under N. viridescens louisianensis. The collecting dates differ between these two numbers. Compare the original measurements and tags.'
                related='11008'
            if c=='86402':
                kind='Voucher conflict'
                text='Wiens and Hoverman list this number under Plethodon nettingi. CM 9.3 also uses that name. The baseline reads hoffmani. Check field tag N-119 and the determination history. Neither the publication nor membership in the series alone settles the identification.'
            if c=='86399':
                text+=' The separate egg record CM 86404 reports this parent and repeats N-116.'
                related='86404'
            item(c,kind,text,refs('wh Appendix A1, p. '+page+', '+taxon,'ipt'),related=related)
    item(86404,'Parent conflict','The egg record names CM 86399 and has the same field code N-116. Its baseline species differs from that of the indicated parent. CM 9.3 aligns them under nettingi. Verify the egg and parent labels. The publication cites the parent only.',refs('wh Appendix A1, p. 459, Plethodon nettingi','ipt'),related='86399')
    for c in numbers('105865 105900 117431-117482 117698-117700 117809'):
        text={105865:'The record describes a shell alone. Compare the preserved shell and McCoy field number with the specimen register.',
              105900:'Shell and fluid material are reported. Locate the cited photograph and check head and shell characters against the original tag.',
              117698:'The record refers to tank 1. Trace the parent or acquisition record before using locality.',
              117699:'The record refers to tank 1. Trace the parent or acquisition record before using locality.',
              117700:'CM records a skeleton and preserved skin from tank 1. Check their association against RCV 87-09.',
              117809:'The skeleton is disarticulated and lacks a collection date. Reconcile tag, parts and acquisition history.'}.get(c,
              'CM records a laboratory hatchling. The collection place cannot establish wild origin for this animal. Trace the parent voucher, incubation record and field tag.')
        item(c,'Later determination',text+' CM 9.3 uses Chelydra rossignonii. A redetermination remains open.',refs('tt pp. 124–126, Chelydra','ipt'))
    item(157433,'Parent provenance','The export describes a failed embryo from the Ewert collection and refers to the origin of the parents. Confirm the parents’ identities. The locality need not be a wild collection of this embryo.',refs('tt p. 127 and annotation 17:2','ipt'))
    item(88256,'Parts association','The Ewert record MAE SO-236 reports head, ovaries and legs as parts A–B, with the shell as part C. Confirm the tags and locate the original use of hartwegi.',refs('tt pp. 153–154, Sternotherus odoratus','ipt'))
    # Independently checked Smithsonian catalogue. Record a credited former number
    # only where Tighe's narrative actually connects the institutions.
    for series,where in [
        ('6171-6172 9399 9511-9517 10998-10999 12175-12176 20130-20132 20339','p. 68, axanthus'),
        ('20160 21440-21441 21466 29015','p. 69, spheniscus'),
        ('7580-7581 19078-19081 20142-20155','p. 69, nettingi'),
        ('16850-16853 20129','p. 56, floridanus'),
        ('39992-39993','p. 32, rivicola, Illinois exchanges'),
        ('39989-39990','p. 66, evergladensis, Illinois exchanges'),
        ('18525','p. 34, tynerensis, syntype accounting'),
        ('34992','p. 46, hoffmani, issue year and paratype'),
        ('21017','p. 34, dunni, Mittleman numbers'),
        ('39994','p. 35, inagnoscus, exchange from Illinois'),
        ('10937','p. 55, duryi, lectotype and conflicting museum inventories')]:
        for num in numbers(series):
            out[str(num)]['refs'].update(refs('tighe '+where))
    for num in range(9511,9518):
        out[str(num)]['text']+=' Tighe includes the full range in 2022.'
    out['20130']['refs'].update(refs('w05'))
    out['20130']['text']+=' Tighe repeats 45. Wiens and colleagues cite CM 20130V under striatus for osteology. The export separately lists a female V and a female FF. The citation is evidence for V only.'
    out['18525']['text']+=' Tighe traces the CM number through museum records. The description gave a total of 30 without individual museum numbers. The history still requires a reconciled inventory.'
    out['21017']['text']+=' Tighe tentatively links M. B. Mittleman 384. The field number reads MEM 384. Check the initials before equating the two.'
    out['34992']['text']='Tighe explicitly includes CM 34992 and cites 1972 with 1971 in brackets. This supports the SSAR year and explains the competing date in CM 9.3. Compare the original issue and Hoffman tag RLH 22 before changing a citation.'
    out['10937']['kind']='Type conflict'
    out['10937']['text']='The 1966 catalogue calls CM 10937 a paratype and names Weller and colleagues. The export lacks a collector. Tighe reports Walker and Weller’s 1932 lectotype selection of USNM 84300 and a discrepancy between Cincinnati numbers 449 and 499. Membership of CM 10937 in the original series remains uncertain. Check the 1930 and 1932 papers and the Cincinnati exchange ledger before treating it as a paralectotype.'
    out['10937']['refs'].update(refs('lecto'))
