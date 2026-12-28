"""Follow leads from the archive independently of the later status column."""
ACCOUNTS={
    'rogers':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-rogersi',
    'bep':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Brachycephalidae/Brachycephalus/Brachycephalus-ephippium',
    'oste':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Osteopilus/Osteopilus-septentrionalis',
    'shre':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leptodactylinae/Leptodactylus/Leptodactylus-elenae',
    'lar':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-larselli',
    'coba':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Pseudacris/Pseudacris-crucifer',
    'val':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-perlapsus',
    'leo':'https://reptile-database.reptarium.cz/Leiocephalus/carinatus',
    'notat':'https://reptile-database.reptarium.cz/Sphaerodactylus/notatus',
    'ord':'https://reptile-database.reptarium.cz/Anolis/sagrei',
    'brasi':'https://reptile-database.reptarium.cz/Anolis/brasiliensis',
    'pyrr':'https://reptile-database.reptarium.cz/Micrurus/pyrrhocryptus',
    'gevi':'https://reptile-database.reptarium.cz/Gekko/vittatus',
    'lisi':'https://reptile-database.reptarium.cz/Liodytes/rigida',
    'sau':'https://reptile-database.reptarium.cz/Sauromalus/ater',
    'nsi':'https://reptile-database.reptarium.cz/Nerodia/sipedon',
    'x6aen':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-aeneus',
    'x6monto':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-monticola',
    'x6conan':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-conanti',
    'x6ochro':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-ochrophaeus',
    'x6interm':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-intermedius',
    'x6wagn':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leptodactylinae/Leptodactylus/Leptodactylus-wagneri',
    'x6colu':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Dendropsophus/Dendropsophus-columbianus',
    'x6pipi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-pipiens',
    'x6seni':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Dendropsophus/Dendropsophus-seniculus',
    'x6pelob':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Pelobatidae/Pelobates/Pelobates-cultripes',
    'x6schmi':'https://reptile-database.reptarium.cz/Liolaemus/schmidti',
    'x6rivic':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-bislineata',
    'x6auri':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-auriculatus',
}

def sources(cite):
    for key,url in ACCOUNTS.items():
        if 'amnh.org' in url:
            title='Frost, Amphibian Species of the World 6.2. '+url.split('/')[-1].replace('-',' ')
        else:
            title='Uetz et al., eds. The Reptile Database. '+' '.join(url.split('/')[-2:])
        cite('six'+key,title+'.',url,'Name history, distribution and type account')
    for n in [10482,10483,10484]:
        cite(f'harv{n}',f'Museum of Comparative Zoology, Harvard. MCZbase, Herpetology A-{n}.',
             f'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AA-{n}','Previous number, remarks on the exchange, collection event and type citation')
    cite('hey78','Heyer (1978). Systematics of the fuscus group of the frog genus Leptodactylus. Science Bulletin 29, Natural History Museum of Los Angeles County.',
         'https://chalk.richmond.edu/Leptodactylus/pdf/Heyer1978fuscus_1.PDF#page=47','pp. 45–46, Leptodactylus elenae, holotype and distribution list')
    cite('burns62','Burns (1962). The taxonomic status of the salamander Plethodon vandykei larselli. Copeia.',
         'https://multimedia20stg.blob.core.windows.net/publicaciones/BrameWake1962.pdf#page=9','p. 177, diagnosis, holotype and Archer Falls sample')
    cite('pyron6','Pyron and colleagues. Understanding “Alexandrian” extinctions using genomic DNA from fluid-preserved museum specimens of Desmognathus salamanders.',
         'https://par.nsf.gov/servlets/purl/10293916#page=5','Account of Neill’s series, ERA-WTN 14188 and UF material')
    cite('publication8','ICZN. International Code of Zoological Nomenclature, 4th ed.',
         'https://code.iczn.org/criteria-of-publication/article-8-what-constitutes-published-work/','Article 8, criteria for published work')

def names(add,refs,NO,PRO,HOLD):
    add('PSEUDACRIS CRUCIFER BARTRAMIANA',10,PRO,'Frost traces bartramiana to Harper’s Hyla crucifera and records the rejection of the proposed distinction by Moriarty and Cannatella. SSAR lists one species without this subspecies.',
        'Check individual tags and any mixed lots before applying the collapse.',refs('sixcoba','ss p. 8','ipt'),'(Wied-Neuwied, 1838)','Pseudacris crucifer',{'Subspecies':'No separate subspecies'})
    add('REGINA RIGIDA SINICOLA',6,PRO,'SSAR and the specialist account place this crayfish snake in Liodytes, retaining the Gulf subspecies. Huheey described sinicola under Natrix.',
        'Distinguish the two documented paratypes from the explicitly excluded record.',refs('ss p. 46','sixlisi','cm p. 262','ipt'),'(Huheey, 1959)','Liodytes rigida sinicola',{'Genus':'Liodytes'})
    add('LEIOCEPHALUS CARINATUS ARMOURI',107,PRO,'The current specialist account retains armouri and treats the curly-tailed lizards in Leiocephalidae.',
        'Check the islands and comparative characters independently of the family assignment.',refs('sixleo','ipt'),'Barbour & Shreve, 1935','Leiocephalus carinatus armouri',{'Family':'Leiocephalidae'})
    add('ANOLIS SAGREI ORDINATUS',353,HOLD,'The specialist account reports synonymy of ordinatus with sagrei following Poe and colleagues. It still distinguishes the historical Bahamian type series. Anolidae has priority under de Queiroz.',
        'Review island sampling, introductions and the subspecies treatment before combining the rank and family decisions.',refs('sixord','anold','ipt'),alternative='CM retains ordinatus within Dactyloidae. The current subspecies list omits ordinatus.')
    add('ANOLIS CHRYSOLEPIS BRASILIENSIS',1,HOLD,'The specialist account recognizes brasiliensis as a species in Anolidae. CM 9.3 also raises its rank. The sole record is in poor condition and carries a determination predating publication.',
        'Verify the annotation, diagnostic scales and surviving material before applying the split.',refs('sixbrasi','anold','ipt'),alternative='Anolis brasiliensis Vanzolini & Williams, 1970, versus the historical brasiliensis within chrysolepis.')
    add('GEKKO VITTATUS',7,HOLD,'The current species account covers Belau. The CM notes on two Angaur records refer to a proposed name that was not located in its synonymy.',
        'Check Crombie’s intended diagnosis, later descriptions and individual characters. Island occurrence alone cannot establish the assignment.',refs('sixgevi','publication8','ipt'),alternative='CM retains Gekko vittatus Houttuyn, 1782. Two labels suggest a different unpublished treatment.')
    add('LEPTODACTYLUS WAGNERI',100,HOLD,'The later CM export divides this group among wagneri, petersii and validus. Frost records the rejection of an earlier neotype and a new designation in 2022.',
        'Check the voucher behind each change against the revised species limits, especially the redetermined specimen separated from a treefrog lot.',refs('sixx6wagn','ipt'),alternative='The original 100 records now have 54 wagneri, nine petersii and 37 validus in the later snapshot.')
    add('HYLA COLOMBIANA',6,PRO,'Frost gives the original spelling Hyla columbiana and the transfer to Dendropsophus. Both the vowel and the gender ending change relative to the CM name. CM 9.3 has the resulting combination.',
        'Retain the original lot numbers and separate the individual removed from CM 50364.',refs('sixx6colu','ipt'),'(Boettger, 1892)','Dendropsophus columbianus',{'Genus':'Dendropsophus','Species':'columbianus'})
    add('HYLA SENICULA',3,HOLD,'Frost traces senicula to Dendropsophus seniculus. The stated southeastern Brazilian range does not readily explain the inland record with Shreve’s explicit reservations.',
        'Compare webbing and pattern with the regional forms of the marmoratus group. Establish provenance before accepting a new combination for all three.',refs('sixx6seni','ipt'),alternative='The later export assigns all three to Dendropsophus seniculus (Cope, 1868).')
    add('RANA PIPIENS',598,HOLD,'SSAR and Frost use Lithobates pipiens but SSAR also cautions that historical usage included different species.',
        'Separate the historical leopard frog populations and laboratory material before proposing one combination across the series.',refs('ss p. 7','sixx6pipi','ipt'),alternative='The museum retains Rana pipiens. The working checklist uses Lithobates pipiens (Schreber, 1782).')
    add('RANA AREOLATA CIRCULOSA',20,PRO,'SSAR accepts the northern subspecies under Lithobates. Both adjectival endings change with the transfer.',
        'Check the regional series individually. SSAR calls for further geographic study of subspecies limits.',refs('ss p. 6','ipt'),'(Rice & Davies in Jordan, 1878)','Lithobates areolatus circulosus',{'Genus':'Lithobates','Species':'areolatus','Subspecies':'circulosus'},alternative='CM retains the corresponding Rana combination.')
    add('LIOLAEMUS SCHMIDTI',2,PRO,'The specialist account follows recognition of schmidti as distinct from andinus and assigns the genus to Liolaemidae.',
        'Recover Vanzolini’s comparison notes and review the limits of the Chilean series, including islugensis.',refs('sixx6schmi','ipt'),'(Marx, 1960)','Liolaemus schmidti',{'Family':'Liolaemidae'},alternative='The account records prior synonymy with andinus and its rejection by Lobo and colleagues.')
    for label,n,authority,why,limit,keys in [
        ('OSTEOPILUS SEPTENTRIONALIS',164,'(Duméril & Bibron, 1841)','Frost recognizes the current combination. The later export retains the species.','Check historical island and introduced populations before extending a voucher conclusion.',('sixoste',)),
        ('ELEUTHERODACTYLUS ROGERSI',18,'Goin, 1955','Frost recognizes rogersi at species rank and documents its original placement in ricordi.','Compare the Abaco lots separately from the San Salvador paratypes.',('sixrogers','cm p. 246')),
        ('SPHAERODACTYLUS NOTATUS',33,'(Baird, 1859)','The specialist account recognizes notatus at the recorded species rank.','Avoid inferring a subspecies from an island or a field series alone.',('sixnotat',)),
        ('PLETHODON LARSELLI',2,'Burns, 1954','Burns’s later study separated larselli from vandykei using limb and trunk characters. Both Frost and SSAR recognize it.','Match the original collecting numbers to the 1954 account independently of the later sample.',('sixlar','burns62','ss p. 19')),
        ('LEPTODACTYLUS ELENAE',22,'Heyer, 1978','Frost recognizes the species as originally described. Heyer explicitly includes six CM numbers in the distribution list.','Examine the original series documentation before adjudicating the non-holotype type roles.',('sixshre','hey78')),
        ('BRACHYCEPHALUS EPHIPPIUM',8,'(Spix, 1824)','Frost retains the species and traces it to Bufo ephippium.','Check morphology and modern regional limits. A shared locality with another frog does not identify a voucher.',('sixbep',)),
        ('MICRURUS PYRRHOCRYPTUS',8,'(Cope, 1862)','The current account retains pyrrhocryptus, originally in Elaps. The archive explicitly describes a competing name as unpublished.','Compare the Steinbach specimens with the published diagnoses and Roze’s annotations.',('sixpyrr','publication8')),
        ('NERODIA SIPEDON',59,'(Linnaeus, 1758)','SSAR and the specialist account recognize sipedon. Neither current list establishes lathami as an accepted subspecies.','Retain the species rank and verify publication history separately from the intended series.',('sixnsi','ss p. 48','publication8')),
        ('SAUROMALUS ATER',64,'Duméril, 1856','SSAR retains ater for the United States and notes uncertainty over part of the peninsular Mexican material.','Check the geographic and diagnostic scope of Mexican records before reassigning individuals.',('sixsau','ss p. 33')),
        ('PELOBATES CULTRIPES',210,'(Cuvier, 1829)','Frost recognizes the combination, tracing the epithet to Rana cultripes.','Check larval lots and any portions removed to other repositories independently.',('sixx6pelob',))]:
        add(label,n,NO,why,limit,refs(*keys,'ipt'),authority)

def cases(item,refs,out,numbers):
    for c,h in [(3272,10482),(3279,10483),(3282,10484)]:
        row=out[str(c)]
        row['refs'].update(refs(f'harv{h}'))
        row['text']=f'Harvard cites MCZ A-{h} as a paratype and lists CM {c} as the previous number. The ledger mentions Carnegie and the May 1915 Baguio event agrees. Harvard expressly marks the former number questionable. CM notes a 1925 exchange and a cotype annotation. The 1966 list omits this number. Verify the physical tag before treating the two entries as one frog.'
    def note(c,kind,why,*src,orig='',related=''):
        item(c,kind,why,refs('ipt',*src),orig,related)
    for n in (3889,4345,4352,4432,36118,36162):
        detail={36118:'The 1954 Gans record CG 971 explicitly raises possible paratype status. The museum’s abbreviated site is consistent with the fuller locality in print.',
                36162:'The 1954 Gans entry and Brazilian locality distinguish it from the five Bolivian records.'}.get(n,
                'CM records a 1922 collection and a determination by Heyer in 1976. The printed number and Bolivian locality agree.')
        note(n,'Unflagged type-series lead',detail+' Heyer names LACM 92096 as holotype and explicitly lists this CM number under distribution. No separate paratype designation was located there. Check inclusion and exclusions under Article 72.4 before assigning a role.',
            'hey78','sixshre','orig72 Articles 72.4.1, 72.4.1.1, 72.4.5 and 72.4.6',orig='Leptodactylus elenae Heyer, 1978',related=36118 if n!=36118 else 36162)
    for c in [32806,32807]:
        note(c,'Type-series conflict','The CM remark associates this 28 November 1953 Burns record with the original series but expressly denies paratype status. The 1962 redescription discusses ten Archer Falls animals without identifying this CM number. Reconcile the 1954 inclusion language with the original tags and Article 72.4.',
             'sixlar','burns62','orig72',orig='Plethodon vandykei larselli Burns, 1954',related=65613-c)
    note(17792,'Comparison only','Grobman’s August 1942 remark compares this 1939 record to a CM paratype. The catalogue instead lists CM 21017 for dunni. These are separate collecting events.','cm p. 239','ss p. 16',related=21017)
    note(19931,'Topotype conflict','The remark describes a different, earlier Goin collection as paratypes. This 1940 Florida lot has 18 individuals. Harper’s published type locality for bartramiana is in Georgia. Identify the name intended by the pond annotation.','sixcoba','ss p. 8')
    for c,role in [(27448,'type'),(27449,'allotype'),(27450,'paratypes'),(27451,'cotypes')]:
        tail=('The damaged Georgia lot began with 21 individuals. Six went to Douglas in 1966 and CM reports 15.' if c==27451 else
              'The Florida event is 14 March 1944. The later identification is piaropicola.'+(' The record covers eleven individuals.' if c==27450 else ''))
        note(c,'Manuscript name',f'The remark gives the intended role of {role} for an unpublished Triturus aterrimus manuscript. An intended designation does not establish an available name. '+tail,
            'publication8','ss p. 18, Notophthalmus',related=27448 if c!=27448 else 27449)
    for n,field in [(29088,55),(29089,63)]:
        note(n,'Manuscript name',f'Crombie’s 1977 annotation treats WL {field} as an intended paratype of G. ecphymatus. The December 1944 Angaur record fits the broad region given for vittatus. No published designation for this manuscript name was established.','sixgevi','publication8',related=58177-n)
    for c in ['R2760','R2761','R2762']:
        note(c,'Manuscript name','The archive describes the intended '+('holotype' if c=='R2761' else 'paratype')+' role under Micrurus frontalis bolivianus and explicitly says that name was never published. Preserve this history separately from the determination as pyrrhocryptus. Check the manuscript and tags if publication evidence emerges.','sixpyrr','publication8',related='R2761' if c!='R2761' else 'R2760')
    for c,f in enumerate([180,182,183,184,185,186,187,188,189,191],83629):
        note(c,'Manuscript name',f'FCS {f} is one of ten 1981 records with an intended paratype annotation for Schlauch’s lathami. The remark says publication was pending. The two current accounts provide no accepted lathami. Seek the work and its explicit specimen list before assigning type status.','ss p. 48','sixnsi','publication8')
    for c in ['S9894','24012']:
        text=('Moore and 15 May 1937 resolve the bare 9894 to S9894 in Alabama. Literal CM 9894 is a 1927 frog.' if c=='S9894' else
             'McCauley’s Benton event on 20 July 1944 agrees. The later 1945 Arkansas voucher CM 24579 is separate.')
        note(c,'Paratype evidence','The 1966 catalogue explicitly lists this number under sinicola. '+text,'cm p. 262','sixlisi',orig='Natrix rigida sinicola Huheey, 1959',related=24579)
    note(24579,'Explicit exclusion','The CM annotation denies paratype status. The 1966 account includes a different Arkansas McCauley specimen, CM 24012, and the Alabama specimen S9894. Compare the original 1959 text if the annotation is challenged.','cm p. 262','sixlisi',related=24012)
    note('P949','Explicit exclusion','McCoy expressly excludes this 1908 Haseman specimen from the paratypes. Its condition is poor. The specialist account gives MZUSP 10319 as the name bearer. A 1967 redetermination cannot establish inclusion in the 1970 type series.','sixbrasi','orig72')
    note('R2291','Explicit exclusion','Leviton’s 1965 annotation disputes the collecting locality and expressly excludes this number. His later printed paratype ranges do not include it. Keep the locality dispute apart from the family assignment.','lev',related='R2321')
    for c in [20452,20453]:
        note(c,'Paratype evidence','McCoy and Richmond explicitly cite this number in Campbell’s June 1941 San Salvador series. Frost names AMNH 57564 as holotype. The 1942 Abaco material belongs to a different event.','cm p. 246','sixrogers',orig='Eleutherodactylus ricordi rogersi Goin, 1955',related=21049)
    for c,field,key in [(21047,'337','oste'),(21049,'339','rogers'),(21050,'340','leo'),(21051,'340','leo'),(21052,'341','notat'),(21053,'341','notat'),(21054,'342–345','ord'),(21055,'346','leo')]:
        tail={21049:' This is a lot of 14. The rogersi paratypes are CM 20452 and 20453.',21054:' Retain the count of 71 and trace the two cleared specimens within the lot.'}.get(c,
              ' CM reports loss on loan in 1961 and zero remaining.' if c in [21052,21053] else '')
        note(c,'Locality reference',f'The holotype reference supports the place for Twomey’s 6 February 1942 event. Netting and Goin designate the boa CM 21048, ACT 338. This record has ACT {field} and a different identification.'+tail,'epic p. 71, type','six'+key,related=21048)
    for c in range(45994,45999):
        tag=('WCBA' if c==45997 else 'WCAB')+' '+str(c-7830)
        note(c,'Locality reference',f'The reference to the type locality of Allobates carioca concerns a different species. Retain this Bokermann exchange as a separate Brachycephalus record, {tag}.'+(' Check the transposed prefix against its neighbours without altering it.' if c==45997 else ''),'sixbep')
    for c in range(133493,133513):
        note(c,'Comparison only','The 27 April 1951 Valentine record is called topotypic for perlapsus and was compared with paratypes. Neill described perlapsus in 1950. The gorge agrees at a broad level. SSAR recognizes perlapsus separately, so check characters and original labels before revising ochrophaeus.','sixval','ss p. 14','sixx6ochro')
    note(6096,'Descriptive usage','The 1946 annotation describes terrestrial skin and tail features on an aquatic adult. This is evidence about condition and life stage. It supplies no type designation.','ss p. 18')
    for n in range(14576,14583):
        note(n,'Descriptive usage','The phrase about brachycephala describes an August 1938 Vermont preparation. Frost traces Cope’s 1889 name to USNM 3363. This later animal is outside that original series. Verify morphology before interpreting the historical annotation.','sixx6pipi','ss p. 7')
    for c in [27569,27570]:
        note(c,'Habitat description','The remark refers to similar farm ponds where other frogs were heard. It supplies habitat evidence for a March 1947 Tennessee collection and no nomenclatural designation.','ss p. 6')
    note(29215,'Habitat description','The type wording describes habitat. Records of nearby adults and calling fowleri leave the specimen identification worth checking independently of the name transfer.','ss pp. 1–2, Anaxyrus')
    note(36121,'Locality comparison','Shreve compares webbing and discusses possible differences from the population at the type locality. The 1954 inland Brazilian event and CG 544 do not identify original material of the 1868 name. Verify the frog itself.','sixx6seni')
    note(53049,'Lot reconciliation','The text describes mouthparts at Gosner stage 34. CMFS 18598 indicates 171 tadpoles, CM lists 169 and the remark reports two retained by Busack under USNM 198532. Confirm the receiving accession before counting holdings across repositories.','sixx6pelob')
    for c in [56885,56886,56887]:
        note(c,'Locality conflict','The remark claims the type locality of rivicola for this 1968 Ohio collection. Frost places Mittleman’s holotype in Indiana. The CM catalogue lists two Kentucky paratypes. Check what locality was intended before using the annotation.','sixx6rivic','cm pp. 237–238',related=39992)
    for c in (65045,65046):
        note(c,'Comparison only','Vanzolini compared this 1969 Chilean lizard with types. The name schmidti dates from 1960 and its holotype is FMNH 5759. Preserve the comparison as determination history.','sixx6schmi')
    note(135857,'Locality reference','The remark refers to the type locality of Phaeognathus. The 22 animals here are catalogued under Desmognathus. Shared collecting geography does not confer a type role.','ss pp. 13 and 18')
    # The 70 later topotype statements are tested separately from the eleven
    # leads to membership in a type series. A local relationship is not a designation.
    for a,b,detail in [(130798,130802,'Rossman, 25 October 1958'),(130803,130822,'Valentine, 15 September 1952'),(130823,130824,'Crenshaw, 17 February 1951')]:
        for c in range(a,b+1):
            note(c,'Topotype evidence',f'The CM remark and later entry refer to Neill’s carri. The spring agrees with the published locality. This event ({detail}) differs from that of the 1950 name bearer. Pyron and colleagues trace the original series separately. No type designation for this CM number was established.','sixx6auri','pyron6','ss p. 13')
    for c in numbers('132152-132163 132293-132303'):
        event=('Valentine, no date supplied' if c<=132160 else 'Houde, 3 April 1959' if c<=132163 else '21 June 1955, no named collector')
        note(c,'Topotype to check',f'The CM topotype entry ({event}) places this record near Smithland. The recorded offset differs from Rossman’s 2.1 miles. Compare field routes before equating the sites. AMNH 62223 is the name bearer.','sixx6conan','ss p. 13')
    for c in range(133080,133089):
        note(c,'Topotype to check','Valentine’s 19 June 1952 series is near the town cited by Dunn. Verify that its road offset actually corresponds to the named lake. USNM 38313 anchors monticola. A shared town does not resolve the identification.','sixx6monto','ss p. 13')
    for c in range(133322,133328):
        note(c,'Locality conflict','This July 1950 Alabama series carries an unspecified topotype annotation. The type locality of ochrophaeus is in Pennsylvania. The creek instead appears in the history of chermocki, now under aeneus. Check the intended name and voucher independently.','sixx6ochro','sixx6aen','ss pp. 13–14')
    for c,role in [(130643,'mother'),(130644,'father')]:
        note(c,'Topotype to check',f'CM calls this 1951 specimen the {role} of the young in CM 130645. The Alabama creek fits the historical chermocki locality better than the North Carolina locality of aeneus. Verify the intended nominal form and exact site.','sixx6aen','ss p. 13',related=130645)
    note(130645,'Parent provenance','Both putative parents, CM 130643 and 130644, point to this lot of nine young. The remark records hatching on 6 June 1951. Preserve the blank collecting year. The parent annotations do not establish type status for offspring.','sixx6aen',related=130643)
    note(10614,'Topotype to check','The exchange record gives a 1933 Waynesville headwater site. Frost reports Pope’s original locality and Bishop’s subsequent clarification. Compare the watershed and source label with the revised locality before treating them as identical. AMNH 25557 is the holotype.','sixx6interm','ss p. 14')
    note(64757,'Topotype to check','The Hahn record DEH 5286 from Arizona in June 1970 lacks a nominal form for the topotype claim. The specialist account lists several historical names with separate types. Trace the label before assigning this annotation to a particular name.','sixsau','ss p. 33')
    note(112087,'Locality conflict','The topotype wording accompanies a frog removed from CM 50364. Both entries share CJG 2280 and 10 July 1961. The Colombian event is inconsistent with the Ecuadorian neotype evidence for wagneri. The annotation may concern the original treefrog lot. Check the redetermination and voucher.','sixx6wagn','sixx6colu',related=50364)
    note(50364,'Lot reconciliation','The original eight reconcile to six here, one lost and one redetermined as CM 112087. Both entries share CJG 2280. Frost gives Cali as the type locality of the synonym Hyla variabilis, while the type locality of Hyla columbiana is Popayán. Establish which name the annotation concerns.','sixx6colu','sixx6wagn',related=112087)
