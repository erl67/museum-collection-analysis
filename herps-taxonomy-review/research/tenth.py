"""Amphibian type accounts in McCoy & Censky, checked by exact number.
The supplement is an enumeration, not evidence of the collecting circumstances.
Events attributed to the museum come from the original record. A designation
from a primary work is identified separately from evidence in a later catalogue.
"""
from seventh import accounts
from supplement import index, observed
ACCOUNTS={
    'as10glaucoreius':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-glaucoreius',
    'as10eunaster':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-eunaster',
    'as10fowleri':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-fowleri',
    'as10gossei':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-gossei',
    'as10pantoni':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-pantoni',
    'as10pentasyringos':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-pentasyringos',
    'as10pictissimus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-pictissimus',
    'as10pinchoni':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-pinchoni',
    'as10sciagraphus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-sciagraphus',
    'as10paralius':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-paralius',
    'as10wetmorei':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-wetmorei',
    'as10savagei':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Craugastoridae/Pristimantinae/Pristimantis/Pristimantis-savagei',
    'as10supernatis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Craugastoridae/Pristimantinae/Pristimantis/Pristimantis-supernatis',
    'as10euphronides':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Craugastoridae/Pristimantinae/Pristimantis/Pristimantis-euphronides',
    'as10guentheri':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Peltophryne/Peltophryne-guentheri',
    'as10octavioi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Brachycephalidae/Ischnocnema/Ischnocnema-octavioi',
    'as10shenandoah':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-shenandoah',
    'as10eschscholtzii':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Ensatina/Ensatina-eschscholtzii',
    'as10aureomaculata':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hemiphractidae/Gastrotheca/Gastrotheca-aureomaculata',
    'as10blairi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Scinax/Scinax-blairi',
    'as10boesemani':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Scinax/Scinax-boesemani',
    'as10salseri':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Microhylidae/Otophryninae/Synapturanus/Synapturanus-salseri',
    'as10mathiassoni':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Dendropsophus/Dendropsophus-mathiassoni',
    'as10aguirrei':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-aguirrei',
    'as10cicada':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-cicada',
    'as10jordanensis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-jordanensis',
    'as10centralis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-centralis',
    'as10obtectus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-obtectus',
    'as10buckleyi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Osteocephalus/Osteocephalus-buckleyi',
    'as10anotis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Phrynobatrachidae/Phrynobatrachus/Phrynobatrachus-anotis',
    'as10cryptotis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Phrynobatrachidae/Phrynobatrachus/Phrynobatrachus-cryptotis',
    'as10magnaocularis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-magnaocularis',
    'as10palustris':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-palustris',
    'as10pictus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Callixalus/Callixalus-pictus',
    'as10major':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Hyperolius/Hyperolius-major',
    'as10marmoratus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Hyperolius/Hyperolius-marmoratus',
    'as10kibarae':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Hyperolius/Hyperolius-kibarae',
    'as10atlas':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Trachycephalus/Trachycephalus-atlas',
    'as10upembae':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-upembae',
    'as10obscura':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-obscura',
    'as10mossambica':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-mossambica',
    'as10ruwenzorica':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Pyxicephalidae/Cacosterninae/Amietia/Amietia-ruwenzorica',
    'as10desaegeri':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Pyxicephalidae/Cacosterninae/Amietia/Amietia-desaegeri',
    'as10cupreonitens':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Chrysobatrachus/Chrysobatrachus-cupreonitens',
    'as10orophilus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Afrixalus/Afrixalus-orophilus',
    'as10pellucens':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Boana/Boana-pellucens',
    'as10ornatus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylodidae/Hylodes/Hylodes-ornatus',
    'as10bromelicola':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Sphaenorhynchus/Sphaenorhynchus-bromelicola',
    'as10fuliginata':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Sclerophrys/Sclerophrys-fuliginata',
    'as10cabrerai':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Osteocephalus/Osteocephalus-cabrerai',
    'as10senegalensis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Kassininae/Kassina/Kassina-senegalensis',
    'as10melanopleura':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Bufonidae/Mertensophryne/Mertensophryne-melanopleura',
    'as10gansi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-gansi',
    'as10parallelus':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hyperoliidae/Hyperoliinae/Hyperolius/Hyperolius-parallelus',
}

def sources(cite):
    accounts(cite,ACCOUNTS)
    cite('cg10','Cochran, D. M. & C. J. Goin (1970). Frogs of Colombia. US National Museum Bulletin 288.',
         'https://archive.org/details/bulletinunitedst2881970unit','')
    cite('bo10','Goin, C. J. (1966). Description of a new frog of the genus Hyla from Suriname. Zoologische Mededelingen 41.',
         'https://repository.naturalis.nl/pub/318703/ZM1966041015.pdf','pp. 229–230, type series and collecting trip')
    cite('swf10','Schwartz, A. & D. C. Fowler (1973). The Anura of Jamaica. A progress report. Studies on the Fauna of Curaçao and other Caribbean Islands 43.',
         'https://repository.naturalis.nl/pub/506136/SFAC1973043001004.pdf','')
    cite('frm10','Landestoy T., M. A., D. B. Turner, A. B. Marion & S. B. Hedges (2018). A new species of Caribbean toad (Bufonidae, Peltophryne) from southern Hispaniola. Zootaxa 4403.',
         'https://doi.org/10.11646/zootaxa.4403.3.6','pp. 523–525, synonymy and comparison of samples 1–14')
    cite('ron10','Ron, S. R., E. Toral, D. Ortiz & A. Almendáriz (2011). Osteocephalus cabrerai in Ecuador. Check List 7.',
         'https://multimedia20stg.blob.core.windows.net/publicaciones/Ron_et_al_2011_Osteocephalus.pdf','pp. 323–325, holotype comparison, diagnostic webbing and jaw tubercles')
    cite('mczg10','Museum of Comparative Zoology. MCZbase, Herpetology A-36155.',
         'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AA-36155','Gans 10177, 2 August 1961, type identification and citation of Laurent, p. 18')

DROP='No separate subspecies'

def names(add,refs,NO,PRO,HOLD):
    def assess(label,n,key,author,why,limit,*also,target='',change=None,alt='',hold=False):
        add(label,n,HOLD if hold else (PRO if change else NO),why,limit,
            refs('as10'+key,'ipt',*also),author,target,change,alternative=alt)
    assess('ENSATINA ESCHSCHOLTZII PICTA',6,'eschscholtzii','Wood, 1940',
        'Wood used eschscholtzi picta. SSAR retains the painted form with the double i in the species name. Frost documents the continuing species boundary debate.',
        'Keep the trinomial under SSAR. Reassess individuals in contact areas against parental characters and linked samples.','ss p. 15, Ensatina')
    assess('PLETHODON SHENANDOAH',52,'shenandoah','Highton & Worthington, 1967',
        'Described under richmondi. The current species rank and original genus agree across SSAR and Frost.',
        'Check unexamined specimens against cinereus and verify the locality history of any ambiguous tags.','ss p. 19, Plethodon')
    assess('RANA PALUSTRIS',1186,'palustris','(LeConte, 1825)',
        'SSAR and Frost use Lithobates. The geographical variation discussed by Schaaf & Smith did not sustain separate subspecies. Keep the historical mansuetii type series identifiable.',
        'Only a genus transfer. Verify older northeastern lots against the diagnosis of L. kauffeldi where determinations are questionable.','ss p. 7, pickerel and leopard frogs',
        target='Lithobates palustris',change={'Genus':'Lithobates'},alt='A more inclusive Rana retains the original combination.')
    assess('RANA MAGNAOCULARIS',1,'magnaocularis','(Frost & Bagnara, 1974)',
        'Frost uses Lithobates and dates the name to the published abstract, American Zoologist 14, p. 1275. The formal account with a designated type appeared in Copeia in 1976.',
        'Transfer the genus only. Inspect the 1974 wording for availability before a separate authorship correction.',
        target='Lithobates magnaocularis',change={'Genus':'Lithobates'},alt='The catalogue dates the paratype to the formal description. A broad Rana is also in use.')
    assess('PELTOPHRYNE GUENTHERI FRACTA',11,'guentheri','(Cochran, 1941)',
        'The geographically assigned fracta samples overlap guentheri genetically. Landestoy and colleagues explicitly synonymize fracta and Frost places the original Bufo güntheri fractus with guentheri.',
        'Remove the subspecies distinction only. Preserve the Schwartz series and compare diagnostic traits before any identification with another Hispaniolan toad.','frm10',
        target='Peltophryne guentheri',change={'Subspecies':DROP})
    assess('BUFO FUNEREUS UPEMBAE',2,'fuliginata','(De Witte, 1932)',
        'Frost lists the Upemba name under fuliginata, following the synonymy documented from Laurent (1961). The current treatment separates fuliginata from funerea in Sclerophrys.',
        'Apply the synonym to the historical determination. Compare both tags with the Upemba series before relying on their field identification.',
        target='Sclerophrys fuliginata',change={'Genus':'Sclerophrys','Species':'fuliginata','Subspecies':DROP},alt='Laurent later included fuliginata in a broader funereus.')
    assess('BUFO MELANOPLEURA',2,'melanopleura','(Schmidt & Inger, 1959)',
        'The Upemba toad originally named in Bufo is retained as a species in Mertensophryne. CM 9.3 agrees on that combination.',
        'Check the two Hahn transfers independently. Their old association with the taitanus complex does not justify a species substitution.',
        target='Mertensophryne melanopleura',change={'Genus':'Mertensophryne'})
    for label,n,key,auth,why,limit in [
        ('AFRIXALUS OROPHILUS',2,'orophilus','(Laurent, 1947)','The original genus was Megalixalus. Laurent restored orophilus from the synonymy of brachycnemis in 1972. Frost accepts the CM combination.','Check de Witte field tags against the Albertine series.'),
        ('CALLIXALUS PICTUS',3,'pictus','Laurent, 1950','Frost retains the original generic placement of this highland reed frog. The Laurent material is consistent with the area documented for pictus.','Verify the individual exchange labels and any evidence of cross-lot mixing.'),
        ('CHRYSOBATRACHUS CUPREONITENS',2,'cupreonitens','Laurent, 1951','Frost and the printed CM list agree on cupreonitens. The divergent spelling in the later type field provides no basis to change the determination.','Check tags and the original spelling on p. 378 of the description.'),
        ('HYPEROLIUS KIBARAE',2,'kibarae','Laurent, 1957','Frost recognizes kibarae in the Upemba highlands. Affinity with the marginatus and castaneus group does not establish synonymy.','Compare both vouchers with the original pattern account.'),
        ('PHRYNOBATRACHUS ANOTIS',2,'anotis','Schmidt & Inger, 1959','The original Upemba species remains distinct in Frost. The two de Witte records are compatible with its restricted range.','Trace the Hahn numbers separately and verify ear characters on each frog.'),
        ('PHRYNOBATRACHUS CRYPTOTIS',2,'cryptotis','Schmidt & Inger, 1959','Frost maintains the Upemba taxon while questioning extralimital assignments. These records are within the original area.','Reconcile the repeated field number before any inference about individual identity.'),
        ('PTYCHADENA OBSCURA',2,'obscura','(Schmidt & Inger, 1959)','The original Rana (Ptychadena) is now expressed as genus Ptychadena. Frost recognizes obscura in this combination.','Check the Upemba labels and original meristic evidence.'),
        ('PTYCHADENA UPEMBAE',2,'upembae','(Schmidt & Inger, 1959)','The subgenus in the original Rana account has generic standing. Frost retains upembae as a species.','Reconcile the two collection events separately before any finer allocation.')]:
        assess(label,n,key,auth,why,limit)
    assess('HYPEROLIUS MARMORATUS EPHEBOIDES',2,'parallelus','Günther, 1858',
        'Channing (2022, p. 327), as indexed by Frost, assigns Laurent’s epheboides to H. parallelus. The CM locality and collecting period agree with the historical Upemba series.',
        'Apply this to the name. Confirm both paratypes against the diagnosis and associated colour phases.','as10marmoratus',
        target='Hyperolius parallelus',change={'Species':'parallelus','Subspecies':DROP},
        alt='CM 9.3 retains the subspecies of marmoratus. The two species have separate accounts in Frost.')
    assess('HYPEROLIUS PLATYCEPS MAJOR',1,'major','Laurent, 1957',
        'Poynton & Broadley suggested separate status. Frost credits Schiøtz with recognizing major as a species and the later CM record agrees.',
        'Preserve the original trinomial on the type record. Check adult pattern characters against platyceps.',
        target='Hyperolius major',change={'Species':'major','Subspecies':DROP})
    assess('KASSINA SENEGALENSIS RWANDAE',2,'senegalensis','',
        'Frost traces ruandae to Kassina argyreivittis ruandae Laurent, 1956. The combination under senegalensis is from 1972. CM 9.3 uses the older combination for its determination and the later one for type status.',
        'Verify the 1956 series against the Burundi tags. Check the rwandae spelling and the complex surrounding senegalensis before recommending a rank or epithet.',
        alt='Frost includes ruandae within K. senegalensis. The later CM record still recognizes a trinomial.',hold=True)
    assess('PTYCHADENA MOSSAMBICA',3,'mossambica','(Peters, 1854)',
        'The original name Rana mossambica and the Somali name gansi have separate accounts in Frost. A wider mossambica once included the Somali form. The African series here is heterogeneous.',
        'Separate the Somali type question from the Mozambique record and the southern African lot. Check the latter animal by animal.','as10gansi',
        alt='The Somali paratype has a specific case below. Both museum versions retain mossambica.',hold=True)
    for e,group in [('desaegeri','April'),('ruwenzorica','January')]:
        assess('RANA '+e.upper(),2,e,'(Laurent, 1972)',
            'Laurent described this Ruwenzori frog in Rana. Frost recognizes Amietia '+e+' in Pyxicephalidae and the later CM name agrees.',
            'Review the '+group+' series against Laurent’s diagnosis. The two sexes share a field number. Verify the labels individually.',
            target='Amietia '+e,change={'Family':'Pyxicephalidae','Genus':'Amietia'})

    # Island type series. An entry under a species in Frost alone does not
    # demonstrate a revision of named populations within that species.
    assess('ELEUTHERODACTYLUS GLAUCOREIUS',82,'glaucoreius','Schwartz & Fowler, 1973',
        'Described as E. cundalli glaucoreius. The later species treatment indexed by Frost agrees with the recorded binomial. The original Jamaican paratype series is directly identifiable.',
        'The other 50 entries lack this particular CM citation. Check historical Goin and collection numbers and compare them with cundalli before extending the voucher evidence.','swf10 p. 73, holotype and paratypes')
    assess('ELEUTHERODACTYLUS GOSSEI OLIGAULAX',24,'gossei','Schwartz & Fowler, 1973',
        'The authors distinguished a small eastern Jamaican population by size and dorsal markings. The set of CM numbers in the original description agrees with all 24 records. Frost documents both subspecies.',
        'Retain the historical rank pending evidence testing the boundary with nominate gossei. No modern identification from locality alone.','swf10 p. 95, types and definition')
    assess('ELEUTHERODACTYLUS PANTONI AMIANTUS',33,'pantoni','Schwartz & Fowler, 1973',
        'The original diagnosis under pantoni explicitly includes every CM number in this group. Frost indexes the name there. The separation of pentasyringos does not transfer amiantus with it.',
        'Check whether the morphological distinction from the nominate form holds across contact areas before changing rank.','swf10 p. 109, designated series')
    assess('ELEUTHERODACTYLUS PENTASYRINGOS',14,'pentasyringos','Schwartz & Fowler, 1973',
        'The type series was published under pantoni. The authors already discussed separate status, and the species placement indexed by Frost agrees with CM.',
        'Check the type labels before drawing comparisons with later acoustic samples.','swf10 pp. 114 and 118, type series and relationships')
    for e,n,year,why,limit in [
        ('eunaster',1,1973,'The Haitian account on p. 250 is distinct from the glaphycompus account in the same issue. Frost retains both.','Confirm the pattern diagnosis on the tagged frog.'),
        ('fowleri',2,1973,'The Dominican material carries Schwartz’s original binomial, accepted in Frost. Separate the paratypes from the USNM holotype.','Check the two field numbers against the original variation section.'),
        ('sciagraphus',2,1973,'Frost lists the Haitian species under the original name and distinguishes its USNM type from the related 1973 accounts.','Compare both vouchers to the diagnosis rather than linking them to another species collected the same day.'),
        ('pinchoni',2,1967,'The Guadeloupe species retains its original name in Frost. The two CM entries represent different collection years.','Verify the individual collection dates and diagnostic characters.'),
        ('paralius',6,1976,'The historical trinomial places paralius under weinlandi. Frost now recognizes paralius at species level in the original genus.','Independently verify both collecting parties and compare with weinlandi.')]:
        assess('ELEUTHERODACTYLUS '+e.upper(),n,e,'Schwartz, '+str(year),why,limit)
    assess('ELEUTHERODACTYLUS PICTISSIMUS APANTHEATUS',6,'pictissimus','Schwartz, 1965',
        'Frost retains the original name in the pictissimus account and notes an unintended combination at species rank. The original race remains identifiable by its type series.',
        'Retain this population designation for now. Compare markings with the other named populations before changing rank.')
    assess('ELEUTHERODACTYLUS WETMOREI CERAEMERUS',7,'wetmorei','Schwartz, 1968',
        'Frost records ceraemerus as originally published. Reports of intergradation and suggestions of specific status compete. The separate species sommeri is a different nominal taxon.',
        'Keep the CM determination and original spelling. Verify any claimed species boundary with diagnostic calls and morphology before elevating these vouchers.',
        alt='The CM 9.3 type field uses caraemerus. Its determination retains ceraemerus.')
    assess('ELEUTHERODACTYLUS OCTAVIOI',1,'octavioi','(Bokermann, 1965)',
        'The Brazilian species described in Eleutherodactylus now falls in Ischnocnema, family Brachycephalidae, in Frost. CM 9.3 agrees.',
        'Verify the exchanged specimen against the original series before relying on the diagnosis.',
        target='Ischnocnema octavioi',change={'Family':'Brachycephalidae','Genus':'Ischnocnema'})
    for e,n,auth,detail in [('savagei',9,'(Pyburn & Lynch, 1981)','Colombian fitzingeri group comparisons'),('supernatis',1,'(Lynch, 1979)','Ecuadorian material compared with the unistrigatus group')]:
        assess('ELEUTHERODACTYLUS '+e.upper(),n,e,auth,
            'The historical Eleutherodactylus placement reflects '+detail+'. Frost transfers the species to Pristimantis in Craugastoridae. The later CM name agrees.',
            'Apply the combination only. Compare the voucher with the type diagnosis before inferring a narrower lineage.',
            target='Pristimantis '+e,change={'Family':'Craugastoridae','Genus':'Pristimantis'})
    assess('ELEUTHERODACTYLUS URICHI EUPHRONIDES',5,'euphronides','(Schwartz, 1967)',
        'The Grenada form was described under urichi. Frost traces the species treatment through Kaiser, Hardy & Green and accepts Pristimantis euphronides in Craugastoridae. CM 9.3 agrees.',
        'Confine this to the named Grenada form. Check tags and original diagnostic traits before wider application.',
        target='Pristimantis euphronides',change={'Family':'Craugastoridae','Genus':'Pristimantis','Species':'euphronides','Subspecies':DROP})
    assess('HYLODES ORNATUS',1,'ornatus','(Bokermann, 1967)',
        'The published Elosia ornata now appears in Hylodes with the masculine ending ornatus. The specimen and Frost account agree on the Brazilian taxon.',
        'Check the WCAB exchange and compare the characters of the original mountain stream frog.')
    assess('GASTROTHECA AUREOMACULATA',3,'aureomaculata','Cochran & Goin, 1970',
        'The original work separates the CJG paratype of aureomaculata from the two of mertensi. Duellman (1983, p. 105), indexed by Frost, placed mertensi in synonymy. The common current determination is consistent.',
        'Preserve each original type association. Verify the two live animals in Goin’s series against their eventual preserved numbers.','cg10 pp. 177 and 181, two separately designated series')
    assess('SCINAX BLAIRI',1,'blairi','(Fouquette & Pyburn, 1972)',
        'Frost uses Scinax for the Colombian species originally described in Hyla. The epithet and family are unchanged.',
        'Check the Bogart slide separately from the preserved voucher before any cytological inference.')
    assess('SCINAX BOESEMANI',30,'boesemani','(Goin, 1966)',
        'The historical name Hyla boesemani is now placed in Scinax. The original list identifies a CM number and separate CJG paratypes. The inconsistent collection year of CM 41595 concerns its event history.',
        'Check the post-description lots independently. The diagnosis relies in part on webbing, coloration and the postocular stripe.','bo10')
    assess('OSTEOCEPHALUS BUCKLEYI',4,'buckleyi','(Boulenger, 1882)',
        'Trueb & Duellman included cabrerai in buckleyi. Duellman & Mendelson restored it in 1995. Ron and colleagues document different hand webbing and jaw tubercles. One CM frog belongs to the original cabrerai series.',
        'Check the three Bolivian records independently against the revised complex. Do not extend the Colombian case to those vouchers.','as10cabrerai','ron10','cg10 p. 215, CJG 2317',
        alt='Both CM determinations retain the 1971 treatment for the Colombian paratype.',hold=True)
    assess('HYLA PELLUCENS',2,'pellucens','(Werner, 1901)',
        'Cochran & Goin named both frogs as paratypes of Hyla guibei. Frost traces the synonymy with pellucens to Duellman and accepts the combination in Boana, also used by CM 9.3.',
        'Transfer the genus of the current determination only. Resolve the directional discrepancy for CM 50403 independently.','cg10 p. 233, Hyla guibei',
        target='Boana pellucens',change={'Genus':'Boana'})
    assess('HYLA MATHIASSONI',3,'mathiassoni','(Cochran & Goin, 1970)',
        'The original CJG series is identifiable. Frost indexes the Dendropsophus combination of Faivovich and colleagues (2005), also used by CM 9.3.',
        'The three distinct Goin numbers share an earlier Medem reference. Keep the records distinct.','cg10 pp. 286–287, Hyla mathiassoni',
        target='Dendropsophus mathiassoni',change={'Genus':'Dendropsophus'})
    for e,n,year,discussion in [
        ('aguirrei',1,1966,'The historical olfersii group assignment concerns relationships within the genus.'),
        ('centralis',3,1962,'The two early WCAB exchanges and the later Goin specimen retain the same species determination.'),
        ('cicada',1,1966,'The historical cuvieri group placement does not make the name a synonym of cuvieri.'),
        ('jordanensis',1,1967,'The named form is retained in the Brazilian highlands.'),
        ('obtectus',2,1966,'The original Brazilian material is distinct from the aguirrei series in the same paper.')]:
        assess('PHYSALAEMUS '+e.upper(),n,e,'Bokermann, '+str(year),
            'Frost places Physalaemus in Leiuperinae within Leptodactylidae. The older family rank for Leiuperidae is superseded in that classification. '+discussion,
            'Family rank only. Check the original series and subsequent determinations independently of the classification.',
            target='Physalaemus '+e,change={'Family':'Leptodactylidae'})
    assess('SPHAENORHYNCHUS BROMELICOLA',1,'bromelicola','Bokermann, 1966',
        'Frost retains this restricted Bahian species. Comparison with orophilus in the original account does not establish synonymy.',
        'Check the exchanged frog against the original numbered series before using it as diagnostic evidence.')
    assess('SYNAPTURANUS SALSERI',1,'salseri','Pyburn, 1975',
        'Frost retains salseri and distinguishes the secure Colombian area from remote reports. The CM Pyburn record falls within that original context.',
        'Check the field number against Pyburn’s material and compare the diagnosis with subsequently described congeners.')
    assess('TRACHYCEPHALUS ATLAS',2,'atlas','Bokermann, 1966',
        'Frost retains the original combination for the Brazilian casque-headed frog. The exchange series has distinct numbers from the original holotype.',
        'Check the former numbers and cranial characters on both specimens.')


def cases(item,refs,out,numbers):
    from evidence import opinion,PRO
    book=index()
    v=observed()
    added=set()
    def locator(c):
        i,role,page=book[c]
        return f'ann51 McCoy & Censky (1982), p. {page}, CM {c} ({role})'
    # Reciprocal cross-check of previously studied cases. Preserve any more
    # specific note about quantities, spelling or a second catalogue.
    for c,(i,role,page) in book.items():
        if role=='holotype' or (i<38288 and c in out) or c=='41160':
            rec=out[c]
            rec['refs'].setdefault('ann51',locator(c).split(' ',1)[1])
    out['37433'].update(text='Cochran & Goin designate CM 37433, Allen, Colombia, 1956. Their description and figure 29 identify a 20 mm adult female. The export leaves sex blank. The 1982 account lists this number separately from lot 36085 and CM 50205.',related='36085')
    out['37433']['refs'].update(refs('cg10 pp. 284–285, original designation, dimensions and figure 29'))
    out['11809']['text']+=' McCoy & Censky subsequently list CM 11809 as a paratype in 1982, before the missing report.'
    out['41160']['text']+=' McCoy & Censky explicitly include this number among five in 1982. The later enumeration differs from the original designation.'
    out['41196']['text']+=' The 1982 catalogue adds CM 41160 to the paratypes. Its status remains disputed.'
    out['52282']['text']+=' McCoy & Censky list CM 52283 separately as a paratype.'
    for c,sub in [('40601','apocrinus'),('40602','aphretor'),('40603','mounax')]:
        out[c]['text']+=' The 1982 catalogue lists the same number under Leiocephalus psammodromus '+sub+'.'
    for c,phrase in [('54074','54064–54073'),('54092','54097–54101'),('54138','54139'),('56837','56838–56850')]:
        out[c]['text']=out[c]['text'].replace(' Its five flagged associates require their own list.','')
        out[c]['text']+=' The 1982 catalogue lists CM '+phrase+' separately as paratype material.'
    def group(seq,orig,body,*src,kind='Paratype evidence',related='',mode='supplement',specific=None,date=None):
        for c0 in numbers(seq):
            c=str(c0)
            a=v[c]
            assert a['typeStatus']=='paratype' and (date is None or date==a['eventDate']),c
            assert a['individualCount']==('11' if c=='36085' else '1')
            assert a['preparations']==('cleared and stained' if c in ('56838','56839') else 'whole animal in alcohol'),c
            assert not a['lifeStage'] or a['lifeStage'] in ('adult','juvenile'),c
            assert not a['fieldNumber'] or len(a['fieldNumber'])<17,c
            extra=[]
            if c in book:
                assert book[c][0]<38288 and book[c][1]=='paratype'
                extra.append(locator(c))
                if mode=='supplement':
                    pre='The 1982 CM catalogue lists this number as a paratype. '
                else:
                    pre=''
            else:
                assert c in ('39901','39902','54053','54054')
                pre=''
            note=body(c0) if callable(body) else body
            tag=a['fieldNumber']
            if tag and tag not in note:
                pre+='CM records '+tag+'. '
            item(c,kind,pre+note,refs(*extra,*src,'ipt'),orig,related,specific=specific)
            added.add(c)
    group('17287','Ensatina eschscholtzi picta Wood, 1940',
        'Wood’s California record dates to 10 November 1934. Compare the original list with WFW 34-604 and distinguish the MVZ holotype.','as10eschscholtzii',date='1934-11-10')
    group('40532-40533','Plethodon richmondi shenandoah Highton & Worthington, 1967',
        'The Virginia event of 20 April 1966 credits both authors. Verify the two tags and measurements against Copeia p. 619. The catalogue gives no sex.','as10shenandoah',date='1966-04-20')
    group('63052-63053','Megalixalus orophilus Laurent, 1947',
        'The March 1934 de Witte material passed through Hahn. Both the supplement and later type field use Afrixalus. Frost records the earlier generic combination. Verify the original series on p. 1.','as10orophilus',date='1934-03')
    group('54064-54073','Bufo fluviaticus Schwartz, 1972',
        'The 25 October 1971 collection event agrees with the holotype. The ASFS sequence skips V32126, assigned to CM 54074. The later type field uses fluviatica. Trace the individual tags in Schwartz, p. 226.','fluv',related='54074',date='1971-10-25')
    group('57195 63361','Bufo funereus upembae Schmidt & Inger, 1959',
        'The April 1948 de Witte records have consecutive Hahn numbers in reverse catalogue order. Verify both transfers against the series on p. 17.','as10fuliginata',date='1948-04')
    fract='Bufo güntheri fractus Schwartz, 1972'
    group('54055-54063',fract,
        'The nine ASFS tags V1003–V1011 share a 3 September 1963 event. The 1982 list starts at CM 54055. Check Schwartz’s original field numbers for the separate pair at another site.','as10guentheri',related='54053',date='1963-09-03')
    group('54053-54054',fract,
        'Both museum versions indicate paratype, but the 1982 CM series starts at 54055. This pair was collected on the same date at a different site with earlier ASFS numbers. Check Schwartz (1972), p. 218, for V973 and V974 before accepting or rejecting the flags.',
        'ann51 McCoy & Censky (1982), p. 318, CM 54055–54063','as10guentheri',kind='Paratype to check',related='54055',date='1963-09-03')
    group('57194 63432','Bufo melanopleura Schmidt & Inger, 1959',
        lambda c:'De Witte’s '+('24–26 November 1947 interval overlaps the dated companion. Check the Hahn transfer.' if c==57194 else '26 November 1947 record falls within the interval on CM 57194. Verify the neighboring Hahn numbers against p. 23.'),
        'as10melanopleura')
    group('46062-46064','Callixalus pictus Laurent, 1950',
        'Laurent collected this material in September 1950. Check the late September field register and individual labels against the original list on p. 6. No field number is supplied.','as10pictus',date='1950-09')
    group('46065-46066','Chrysobatrachus cupreonitens Laurent, 1951',
        'The supplement and Frost agree on cupreonitens. The CM 9.3 type statement reads cupreomitens. Check the September 1950 Laurent series and original description before correcting the separate status field.',
        'as10cupreonitens',kind='Spelling conflict',date='1950-09')
    jamaica=[
        ('52801-52821','cundalli glaucoreius',73,'1961-06-15','Klinikowski, Leber and Schwartz','43320'),
        ('52822','cundalli glaucoreius',73,'1961-06-20','Schwartz','43320'),
        ('52823-52832','cundalli glaucoreius',73,'1961-06-27','Klinikowski, Leber and Schwartz','43320'),
        ('52833-52838','gossei oligaulax',95,'1961-06-21','Klinikowski and Schwartz','43321'),
        ('52839-52856','gossei oligaulax',95,'1961-06-27','Klinikowski, Leber and Schwartz','43321'),
        ('52299','pantoni amiantus',109,'1961-07-27','Klinikowski','43360'),
        ('52863-52875','pantoni amiantus',109,'1961-07-22','Klinikowski, Leber and Schwartz','43360'),
        ('52882-52899','pantoni amiantus',109,'1961-07-19','Klinikowski, Leber and Schwartz','43360'),
        ('52900','pantoni amiantus',109,'1961-07-16','Klinikowski','43360'),
        ('52297','pantoni pentasyringos',114,'1961-06-21','Schwartz','43333'),
        ('52298','pantoni pentasyringos',114,'1967-08-11','Thomas','43333'),
        ('52857-52862','pantoni pentasyringos',114,'1961-06-20','Klinikowski, Leber and Schwartz','43333'),
        ('52876-52881','pantoni pentasyringos',114,'1967-08-12','Thomas','43333')]
    for seq,taxon,page,when,party,holo in jamaica:
        group(seq,'Eleutherodactylus '+taxon+' Schwartz & Fowler, 1973',
              'Schwartz & Fowler designate CM '+seq.replace('-','–')+' as paratype material. The Jamaican locality and '+when+' event agree. They credit '+party+'. The holotype is MCZ '+holo+'.',
              f'swf10 p. {page}, paratypes of {taxon}',mode='original',date=when)
    assert sum(len(list(numbers(x[0]))) for x in jamaica)==103
    group('54094','Eleutherodactylus eunaster Schwartz, 1973',
        'Thomas’s 21 June 1971 Haitian record is consistent with the area cited for the species. Compare the ASFS tag against p. 250 and distinguish USNM 189254.','as10eunaster',date='1971-06-21')
    group('54095-54096','Eleutherodactylus fowleri Schwartz, 1973',
        'The 25 August 1971 Fowler series has two consecutive field tags. Check the stated offset against the paratype list on p. 255. The holotype is USNM 189255.','as10fowleri',date='1971-08-25')
    group('54097-54101','Eleutherodactylus glaphycompus Schwartz, 1973',
        'Joseph and Thomas collected these five frogs on 24 June 1971, two days after the holotype event. Check the individual ASFS tags in Schwartz, p. 253.','glaphycompus',related='54092',date='1971-06-24')
    group('39907','Eleutherodactylus octavioi Bokermann, 1965',
        'The October 1964 Brazilian exchange bears a different WCAB number from holotype 14470. Verify the original list on p. 440 and the Bokermann transfer.','as10octavioi',date='1964-10')
    group('38973-38978','Eleutherodactylus pictissimus apantheatus Schwartz, 1965',
        'The six consecutive ASFS numbers share the 1 August 1963 Heinlein event. Check Schwartz’s p. 102 series independently of the MCZ 43195 holotype.','as10pictissimus',date='1963-08-01')
    group('40584-40585','Eleutherodactylus pinchoni Schwartz, 1967',
        lambda c:('Schwartz, 8 February 1963.' if c==40584 else 'Thomas, 9 February 1965.')+' The other Guadeloupe frog represents a different year and locality. Check the pair against Schwartz, p. 45, apart from MCZ 43231.','as10pinchoni')
    group('76154-76162','Eleutherodactylus savagei Pyburn & Lynch, 1981',
        'The nine records credit the Pyburn party in Colombia in March 1971. No field number is supplied. Check p. 404 and the UTA register for sex and former numbers. The holotype is UTA A-3535.','as10savagei',date='1971-03')
    group('54102-54103','Eleutherodactylus sciagraphus Schwartz, 1973',
        'The 24 June 1971 event matches the date of nearby glaphycompus collections. The different ASFS tags and collecting offset matter. Check Schwartz, p. 259, against USNM 189256.','as10sciagraphus',date='1971-06-24')
    group('75042','Eleutherodactylus supernatis Lynch, 1979',
        'Olalla’s Ecuadorian record is dated January 1963. Verify the GOV number against the material on p. 415. The holotype is KU 179351.','as10supernatis',date='1963-01')
    group('40579-40583','Eleutherodactylus urichi euphronides Schwartz, 1967',
        'The five Grenada records share the Leber event of 19 February 1961. No field numbers are supplied. Check the original account on p. 6 for measurements and prior numbers.','as10euphronides',date='1961-02-19')
    group('54139','Eleutherodactylus warreni Schwartz, 1976',
        'The reported 15–27 August 1970 interval and local collecting party for Warren agree with the holotype context. Distinguish its field number V20253 from this one and verify p. 26.','warreni',related='54138',date='1970-08')
    group('54132-54137','Eleutherodactylus weinlandi paralius Schwartz, 1976',
        lambda c:('The Dennis party collected the first four on 12 August 1969.' if c<54136 else 'The Fowler party collected this pair on 16 July 1971.')+' Check this field series separately in Schwartz, p. 16. The holotype is USNM 194004.','as10paralius')
    group('37786 38550-38555','Eleutherodactylus wetmorei ceraemerus Schwartz, 1968',
        lambda c:('The April 1961 Whiteman event is separate from the June 1962 series.' if c==37786 else 'The June 1962 Whiteman series has a different field prefix from CM 37786.')+' The 1982 list reads ceraemerus. The later type field reads caraemerus. Check Breviora 290, p. 5.','as10wetmorei',kind='Spelling conflict')
    group('56838-56850','Eleutherodactylus wetmorei sommeri Schwartz, 1977',
        lambda c:{56838:'CM describes a cleared and stained female, 29.7 mm snout to vent.',56839:'CM describes a cleared and stained male, 32.8 mm snout to vent.'}.get(c,'This frog is in alcohol. Two others in the series are cleared and stained.')+' The 1 July 1974 series postdates the holotype event. Compare the preparation with Schwartz, p. 68.','sommeri',related='56837',date='1974-07-01')
    group('45148','Elosia ornata Bokermann, 1967',
        'The November 1964 Brazilian record carries a WCAB number. Trace the tag to Bokermann, p. 135, under Elosia.','as10ornatus',date='1964-11')

    cg=' Cochran & Goin, 1970'
    group('50397','Gastrotheca aureomaculata'+cg,
        'Cochran & Goin name CJG 2307 as the paratype and credit Marte Latham. The locality agrees. CM records a female taken in March 1962 and prepared in April 1966. Distinguish the two adjacent mertensi numbers.',
        'cg10 p. 177, paratype',mode='original',date='1962-03',related='50396')
    group('50395-50396','Gastrotheca mertensi'+cg,
        lambda c:'Cochran & Goin list CJG 2305–2306 as live paratypes of mertensi. The locality matches. CM records a '+('male' if c==50395 else 'female')+' from March 1962. The April–May 1957 date in the description belongs to the holotype.',
        'cg10 p. 181, paratypes',mode='original',date='1962-03',related='50397')
    group('54356','Hyla blairi Fouquette & Pyburn, 1972',
        'The Pyburn collection of 28 August 1969 has a Fouquette gift note and references Bogart slide 1318. Check the specimen and slide association in the original series separately from AMNH 84585.','as10blairi',date='1969-08-28')
    bo='Hyla boesemani Goin, 1966'
    group('41595',bo,
        'Goin explicitly designates CM 41595 among fourteen adult male paratypes in 1966. The locality agrees. He reports a June 1964 trip. CM gives Jones, 17 June 1968, two years after publication, and leaves sex blank. Verify the event and CJG 2425 on the label. Do not infer a replacement date from the other frogs.',
        'bo10',mode='original',kind='Date conflict',related='50471',date='1968-06-17')
    group('50471-50473 50492',bo,
        lambda c:'Goin lists '+('CJG 2414 with the holotype locality' if c==50492 else 'CJG 2385–2387 from the same area as CM 41595')+' among the adult male paratypes. The field number, locality and June 1964 trip agree. CM gives 16 June and leaves sex blank.',
        'bo10',mode='original',related='41595',date='1964-06-16')
    group('50406','Hyla cabrerai'+cg,
        'The original account gives CJG 2317, Cabrera, 17 October 1951. The locality, tag and collector agree. CM has no collection date and records the 1971 redetermination under buckleyi. USNM 152759 is the holotype.',
        'cg10 p. 215, paratypes','as10cabrerai','ron10',mode='original',kind='Revised identification',date='',
        specific=opinion(PRO,'The original designation and the later CM list connect this particular voucher to cabrerai. Its historical redetermination used a synonymy subsequently reversed. The specimen is a paratype and does not fix the name.',
            'Provisional restoration. Check the outer edge of finger III and jaw tubercles against the revised diagnosis. Ron and colleagues did not establish the identity of this CM frog directly.',
            refs('cg10 p. 215, CJG 2317','as10cabrerai','ron10','ipt'),'(Cochran & Goin, 1970)','Osteocephalus cabrerai',{'Species':'cabrerai'}))
    group('50398','Hyla guibei'+cg,
        'Cochran & Goin cite CJG 2309 as a paratype. The 1962 year, collector Reichel-Dolmatoff and river agree. The original series also includes CJG 2314.',
        'cg10 p. 233, paratypes',mode='original',related='50403',date='1962')
    group('50403','Hyla guibei'+cg,
        'Cochran & Goin cite CJG 2314. The March 1962 date, river and collector agree. Their locality is east of the reference town while CM says north. Check the field book before resolving the direction.',
        'cg10 p. 233, paratypes',mode='original',kind='Locality conflict',related='50398',date='1962-03')
    group('50428-50430','Hyla mathiassoni'+cg,
        'The original series lists CJG 2337–2339 as paratypes at the same Colombian locality. The separate Goin numbers carry the shared earlier Medem 250 reference. No collection date appears in CM.',
        'cg10 pp. 286–287, paratype list',mode='original',date='')
    group('36085','Hyla riveroi'+cg,
        'Cochran & Goin list 12 paratypes under CM 36085. A recorded exchange of one to Illinois in 1965 accounts numerically for the 11 in the 1982 supplement and the current lot. Check the receiving accession. Keep this one catalogue record distinct from the holotype.',
        'cg10 p. 284, paratype count',mode='original',kind='Lot reconciliation',related='37433',date='1956')
    group('50205','Hyla riveroi'+cg,
        'CJG 2335 is individually listed as a paratype in the original description. The Colombian locality agrees and CM records the 1956 Allen event. The supplement lists CM 50205 separately from the eleven under CM 36085.',
        'cg10 p. 284, CJG series',mode='original',related='37433',date='1956')
    group('63072-63073','Hyperolius kibarae Laurent, 1957',
        'The consecutive Hahn tags share a de Witte event on 2 May 1948. Compare Laurent, p. 8, with the two labels and distinguish the Brussels holotype 1.117.','as10kibarae',date='1948-05-02')
    group('63081-63082','Hyperolius marmoratus epheboides Laurent, 1957',
        'The Hahn material comes from a 2–4 January 1949 de Witte event. The marsh locality agrees with the type area. Verify the two tags against Laurent, p. 21. The holotype is IRSNB 1.158.','as10parallelus',date='1949-01')
    group('63089','Hyperolius platyceps major Laurent, 1957',
        'CM records a male from the 25–27 June 1945 de Witte event. Check the Hahn tag against Laurent, p. 6. IRSNB 1.096 is the holotype.','as10major',date='1945-06')
    group('46060-46061','Kassina argyreivittis ruandae Laurent, 1956',
        'CM and the 1982 supplement cite the 1972 combination and publication for this Burundi paratype. The 16–22 February 1950 Laurent series predates the original 1956 name. Verify inclusion there. The 1972 citation alone cannot establish original membership.',
        'as10senegalensis',kind='Citation conflict',date='1950-02')
    si=' Schmidt & Inger, 1959'
    group('62677-62678','Phrynobatrachus anotis'+si,
        'The April 1947 de Witte pair has consecutive Hahn numbers. Check the former park numbers on p. 139 against this exchange and distinguish IRSNB 1.393.','as10anotis',date='1947-04-05')
    group('62680-62681','Phrynobatrachus cryptotis'+si,
        'Both de Witte specimens have DEH 9297 and the same 21 June 1945 event. The 1982 catalogue lists two CM numbers. Trace both labels against p. 143 before treating the repeated number as an individual identifier.','as10cryptotis',kind='Field number to check',date='1945-06-21')
    group('45157','Physalaemus aguirrei Bokermann, 1966',
        'The November 1962 Brazilian record carries a different WCAB number from holotype 19303. Check the Alvarenga event against Physis 26, p. 194.','as10aguirrei',date='1962-11')
    central='Physalaemus centralis Bokermann, 1962'
    group('39901-39902',central,
        'The 1966 CM catalogue explicitly lists both numbers as paratypes. Collectors Bokermann and Alvarenga, date 5 November 1961 and locality agree with the exchange. The Goin specimen is from a different day.',
        'cm p. 248, Physalaemus centralis','as10centralis',mode='earlier',related='50217',date='1961-11-05')
    group('50217',central,
        'This Goin specimen bears a different WCAB number from the November 5 pair in the 1966 catalogue. CM dates this event to 1 November 1961. Check all three against the original p. 216.',
        'cm p. 248, earlier pair','as10centralis',related='39901',date='1961-11-01')
    group('45150','Physalaemus cicada Bokermann, 1966',
        'The November 1965 Oliveira material has a different number from holotype WCAB 32086. The supplement cites p. 251 and Frost cites p. 257. Inspect the original pagination and paratype list.',
        'as10cicada',kind='Citation conflict',date='1965-11')
    group('45160','Physalaemus jordanensis Bokermann, 1967',
        'The 8 January 1966 mountain locality is consistent with the type area. Verify the Magalhães record against p. 135. No field number is supplied. The holotype is WCAB 34353.','as10jordanensis',date='1966-01-08')
    group('45158-45159','Physalaemus obtectus Bokermann, 1966',
        'The two November 1964 records have nonconsecutive WCAB numbers. Check both against p. 197 and distinguish the holotype WCAB 20498.','as10obtectus',date='1964-11')
    group('38696','Ptychadena gansi Laurent, 1965',
        'The 1982 CM list and later type field identify this female as a paratype of gansi. Harvard records a separate Gans paratype, MCZ A-36155, from the same site and date, 2 August 1961. The Harvard collector number 10177 cannot be assigned to this frog. The CM field number is blank.',
        'as10gansi','mczg10',kind='Identification conflict',date='1961-08-02',
        specific=opinion(PRO,'Both museum determinations use mossambica. The exact published CM paratype number, independent collecting history and separate recognition of gansi by Frost support provisional restoration of that name here.',
            'Check the original list in Laurent, p. 18, and this female’s diagnostic characters. A paratype can differ from the name-bearing specimen. The Harvard animal corroborates the event only.',
            refs(locator('38696'),'as10gansi','as10mossambica','mczg10','ipt'),'Laurent, 1965','Ptychadena gansi',{'Species':'gansi'},
            alternative='Lanza suggested synonymy with mossambica. Frost discusses the disagreement and maintains a separate species.'))
    for seq,epithet,when,pg in [('46069-46070','desaegeri','1953-04-14',91),('46067-46068','ruwenzorica','1953-01-27',93)]:
        group(seq,'Rana '+epithet+' Laurent, 1972',
            lambda c:'The de Witte pair shares a field reference and the date '+when+'. CM records this frog as '+v[str(c)]['sex']+'. Trace both tags in Laurent, p. '+str(pg)+'.','as10'+epithet,date=when)
    group('67208','Rana magnaocularis Frost & Bagnara, 1974',
        'The USNM exchange records Frost and 20 October 1974. The locality agrees with the type area. CM and the supplement cite the formal description of 1976. Check the date and status of RM 36 against the 1974 abstract and the subsequent series separately.','as10magnaocularis',kind='Citation conflict',date='1974-10-20')
    group('62699-62700','Rana (Ptychadena) obscura'+si,
        'The two June 1945 de Witte frogs have consecutive Hahn identifiers. Check the series on p. 85, including the transfers to CM.','as10obscura',date='1945-06')
    group('19486','Rana palustris mansuetii Hardy, 1964',
        'Morrison’s North Carolina record gives 8–10 September 1940. The lake differs from the pond of USNM 150535. Verify inclusion and measurements in Hardy, p. 91.','as10palustris',date='1940-09')
    group('62705-62706','Rana (Ptychadena) upembae'+si,
        lambda c:('The de Witte event is 12–13 February 1948.' if c==62705 else 'The de Witte event is 13–30 September 1947.')+' The two Hahn numbers refer to separate field events. Verify each against p. 111.','as10upembae')
    group('46051','Sphaenorhynchus bromelicola Bokermann, 1966',
        'The November 1965 Oliveira record came by Bokermann exchange. Check the unprefixed field tag against the paratype list on p. 18. The holotype bears WCAB 31941.','as10bromelicola',date='1965-11')
    group('58829','Synapturanus salseri Pyburn, 1975',
        'The Pyburn collection of 29 June 1973 agrees with the type area in Colombia. Verify WFP 210 in the series on p. 440, distinct from UTA A-4011.','as10salseri',date='1973-06-29')
    group('46052-46053','Trachycephalus atlas Bokermann, 1966',
        'These consecutive unprefixed field numbers came by Bokermann exchange. The November 1965 Oliveira locality agrees with the Bahian type area. Check both tags against p. 120, distinct from WCAB 33669.','as10atlas',date='1965-11')
    assert len(added)==251
    assert all(c in out and 'ann51' in out[c]['refs'] for c,(i,role,page) in book.items() if i<38288 or role=='holotype')

