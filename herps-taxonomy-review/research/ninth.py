"""Reptile locality annotations, type series, exchanges and publication discrepancies."""
from seventh import accounts
ACCOUNTS={
    'r9arubensis':'https://reptile-database.reptarium.cz/Cnemidophorus/arubensis',
    'r9distichus':'https://reptile-database.reptarium.cz/Anolis/distichus',
    'r9johnstoni':'https://reptile-database.reptarium.cz/Trioceros/johnstoni',
    'r9hyperythrus':'https://reptile-database.reptarium.cz/Aspidoscelis/hyperythrus',
    'r9regius':'https://reptile-database.reptarium.cz/Smaug/regius',
    'r9algirus':'https://reptile-database.reptarium.cz/Psammodromus/algirus',
    'r9intermedius':'https://reptile-database.reptarium.cz/Platysaurus/intermedius',
    'r9darlingtoni':'https://reptile-database.reptarium.cz/Caribicus/darlingtoni',
    'r9liocephalus':'https://reptile-database.reptarium.cz/Gerrhonotus/liocephalus',
    'r9beattyi':'https://reptile-database.reptarium.cz/Sphaerodactylus/beattyi',
    'r9burti':'https://reptile-database.reptarium.cz/Aspidoscelis/burti',
    'r9klugei':'https://reptile-database.reptarium.cz/Lygodactylus/klugei',
    'r9willardi':'https://reptile-database.reptarium.cz/Crotalus/willardi',
    'r9imperialis':'https://reptile-database.reptarium.cz/Coniophanes/imperialis',
    'r9mertensi':'https://reptile-database.reptarium.cz/Erythrolamprus/mertensi',
    'r9rubriventris':'https://reptile-database.reptarium.cz/Pseudemys/rubriventris',
    'r9irregularis':'https://reptile-database.reptarium.cz/Philothamnus/irregularis',
    'r9schmidti':'https://reptile-database.reptarium.cz/Coniophanes/schmidti',
    'r9nigra':'https://reptile-database.reptarium.cz/Zygaspis/nigra',
    'r9ocellatus':'https://reptile-database.reptarium.cz/Platysaurus/ocellatus',
    'r9munoai':'https://reptile-database.reptarium.cz/Epictia/munoai',
    'r9vulpinus':'https://reptile-database.reptarium.cz/Pantherophis/vulpinus',
    'r9aenea':'https://reptile-database.reptarium.cz/Proscelotes/aenea',
    'r9concinna':'https://reptile-database.reptarium.cz/Pseudemys/concinna',
    'r9draconoides':'https://reptile-database.reptarium.cz/Callisaurus/draconoides',
    'r9mossambicus':'https://reptile-database.reptarium.cz/Smaug/mossambicus',
    'r9versicolor':'https://reptile-database.reptarium.cz/Calotes/versicolor',
    'r9nigriceps':'https://reptile-database.reptarium.cz/Tantilla/nigriceps',
    'r9torquatus':'https://reptile-database.reptarium.cz/Sceloporus/torquatus',
    'r9boulengeri':'https://reptile-database.reptarium.cz/Nucras/boulengeri',
    'r9mitchelli':'https://reptile-database.reptarium.cz/Platysaurus/mitchelli',
    'r9lionotus':'https://reptile-database.reptarium.cz/Agama/lionotus',
    'r9magister':'https://reptile-database.reptarium.cz/Sceloporus/magister',
    'r9validus':'https://reptile-database.reptarium.cz/Thamnophis/validus',
    'r9tigris':'https://reptile-database.reptarium.cz/Aspidoscelis/tigris',
    'r9corax':'https://reptile-database.reptarium.cz/Pholidoscelis/corax',
    'r9sonorae':'https://reptile-database.reptarium.cz/Aspidoscelis/sonorae',
    'r9occidentalis':'https://reptile-database.reptarium.cz/Psammodromus/occidentalis',
}

def sources(cite):
    accounts(cite,ACCOUNTS)
    cite('cens92','Censky & Paulson (1992). Revision of the Ameiva of the Anguilla Bank, West Indies. Annals of Carnegie Museum 61, 177–195.',
         'https://pdfs.semanticscholar.org/f505/b85d60876e2d9a5069dd867d05fde04fe9ec.pdf#page=11','p. 187, Ameiva corax, holotype, paratypes and diagnosis')
    cite('bus06','Busack, Salvador & Lawson (2006). Two new species in the genus Psammodromus from the Iberian Peninsula. Annals of Carnegie Museum 75.',
         'https://www.podarcis.de/AF/Bibliografie/BIB_377.pdf','pp. 4–6, original series, and p. 10, specimen appendix')
    cite('mad13','García-Díez & González-Fernández (2013). The reptile type specimens preserved in the Museo Nacional de Ciencias Naturales (CSIC) of Madrid, Spain. Zootaxa 3619, 46–58.',
         'https://doi.org/10.11646/zootaxa.3619.1.2','p. 57, jeanneae and manuelae')
    for n,detail in [(18355,'Holotype of Scelotes aeneus'),(18600,'Nucras emini kilosae'),(77137,'Holotype of Ameiva corax'),(81140,'Holotype of Anolis distichus ocior')]:
        cite('m9'+str(n),'Museum of Comparative Zoology, Harvard University. MCZbase, Herpetology R-'+str(n)+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-'+str(n),detail+', catalogue and collection event')
SUP='ann51 McCoy & Censky (1982), p. 325, supplementary type list'
def names(add,refs,NO,PRO,HOLD):
    def assess(label,n,account,author,why,limit,*src,target='',family='',alt='',history='',hold=False):
        ranks={}
        if target:
            for j,rank in enumerate(['Genus','Species','Subspecies'][:len(label.split())]):
                old=label.split()[j]
                new=target.split()[j] if j<len(target.split()) else 'No separate subspecies'
                if old!=new.upper():ranks[rank]=new
            if family:ranks['Family']=family
        add(label,n,HOLD if hold else PRO if target else NO,why,limit,refs('r9'+account,'ipt',*src),
            author,target,ranks,alternative=alt,history=history)
    assess('AMEIVA CORAX',57,'corax','(Censky & Paulson, 1992)','The original description and type series establish the insular species. The specialist checklist transfers corax to Pholidoscelis. CM 9.3 agrees.',
           'Retain the species. Compare morphology with plei and verify the island labels where these differ.','cens92','m977137',target='Pholidoscelis corax',history='Ameiva corax Censky & Paulson, 1992')
    assess('CNEMIDOPHORUS TIGRIS PUNCTATUS',75,'tigris','(Walker & Maslin, 1965)','The current specialist account retains the Mexican subspecies in Aspidoscelis. CM 9.3 agrees. The geographically narrower SSAR list supports the genus.',
           'Check the original Walker and Maslin list and transfers separately. Do not confuse punctatus with punctilinealis.',SUP,'ss pp. 25–26',target='Aspidoscelis tigris punctatus',history='Cnemidophorus tigris punctatus Walker & Maslin, 1965')
    assess('CNEMIDOPHORUS ARUBENSIS',4,'arubensis','Lidth de Jeude, 1887','The specialist treatment retains arubensis as a species in Cnemidophorus despite earlier placement under murinus.',
           'Confirm island provenance and identification independently of mainland whiptail transfers.')
    assess('CNEMIDOPHORUS BURTI BURTI',3,'burti','(Taylor, 1938)','The specialist account and CM 9.3 support Aspidoscelis burti. SSAR includes differentiated northern populations under burti. The Sonoran nominal form is outside its geographic scope.',
           'Resolve subspecies rank against the Mexican revision. Preserve the original nominate epithet provisionally.','ss pp. 24–25',target='Aspidoscelis burti burti',alt='The Reptile Database and CM 9.3 omit a separate subspecies. SSAR retains subspecies in this complex.')
    assess('CNEMIDOPHORUS HYPERYTHRUS HYPERYTHRUS',28,'hyperythrus','(Cope, 1863)','The current account and later CM accept the combination in Aspidoscelis with nominate rank retained.',
           'Review individual island labels before extending the subspecies treatment beyond the original comparison.',target='Aspidoscelis hyperythrus hyperythrus')
    assess('CNEMIDOPHORUS FLAGELLICAUDUS',60,'sonorae','(Lowe & Wright, 1964)','SSAR and the specialist account follow conspecific treatment with sonorae after the 2018 analysis of morphology and genetic evidence.',
           'Check lineage and clonal evidence before applying the synonymy to individual records.','ss pp. 25–26',target='Aspidoscelis sonorae',alt='CM 9.3 retains Aspidoscelis flagellicaudus.',history='Cnemidophorus flagellicaudus Lowe & Wright, 1964')
    assess('AGAMA AGAMA ELGONIS',2,'lionotus','Lönnberg, 1922','The Mount Elgon taxon is retained as a subspecies of lionotus in both the current account and CM 9.3.',
           'Check original determinations and elevation on the exchanged tags.',target='Agama lionotus elgonis',history='Agama elgonis Lönnberg, 1922')
    assess('CALOTES VERSICOLOR',181,'versicolor','(Daudin, 1802)','Historical versicolor includes populations subsequently separated, including vultuosus. The specialist account records objections to the 2016 neotype.',
           'Compare scalation and the revised geographic evidence voucher by voucher. A locality annotation does not establish identity with the contested neotype.',hold=True,alt='CM 9.3 retains the species throughout. The more restricted limits still need evaluation.')
    assess('SCELOPORUS TORQUATUS TORQUATUS',27,'torquatus','Wiegmann, 1828','The specialist checklist retains torquatus at species rank after reassignment of former subspecies. Its type history records mixed material and selection of ZMB 629.',
           'Trace the historical determination and compare the original components with the lectotype concept.',target='Sceloporus torquatus',alt='CM 9.3 retains the nominate subspecies.')
    assess('SCELOPORUS MAGISTER MAGISTER',29,'magister','Hallowell, 1854','SSAR and the specialist account recognize the nominate form alongside uniformis.','Check lineage boundaries and provenance in contact areas.','ss pp. 33–34')
    assess('CALLISAURUS DRACONOIDES RHODOSTICTUS',174,'draconoides','Cope, 1896','SSAR and the specialist account retain rhodostictus. Recent phylogeographic concerns limit its predictive value.',
           'Verify the original comparisons, diagnostic characters and geographic boundaries before a split.','ss pp. 26–27')
    for ep,n,au in [('DISTICHUS',30,'Cope, 1861'),('OCIOR',1,'Schwartz, 1968')]:
        label='ANOLIS DISTICHUS '+ep
        assess(label,n,'distichus',au,'The specialist account retains this Bahamian subspecies in Anolis. Anolidae follows the family authorship review by de Queiroz.',
               'Verify the island tags and variation within the distichus complex.','anold','ss p. 23',target=label.lower().capitalize(),family='Anolidae')
    assess('CELESTUS DARLINGTONI',2,'darlingtoni','(Cochran, 1939)','The checklist records Schools and Hedges’s placement in Caribicus within Diploglossidae.',
           'Compare the historical determination against the revised generic characters.',target='Caribicus darlingtoni',family='Diploglossidae',alt='The later museum determination retains Celestus.',history='Celestus darlingtoni Cochran, 1939')
    assess('CHAMAELEO JOHNSTONI JOHNSTONI',23,'johnstoni','(Boulenger, 1901)','The current account follows Trioceros at genus rank and lists no separate nominate subspecies. CM 9.3 uses the binomial.',
           'Compare the horn and crest characters independently of locality.',target='Trioceros johnstoni',history='Chamaeleon johnstoni Boulenger, 1901')
    for ep,auth in [('mossambicus','FitzSimons, 1958'),('regius','Broadley, 1962')]:
        assess('CORDYLUS WARRENI '+ep.upper(),1,ep,'('+auth+')','The specialist account traces elevation from warreni and transfer of the species to Smaug. The later museum determination agrees.',
               'Verify the exchanged label and scale characters against the original population.',target='Smaug '+ep,history='Cordylus warreni '+ep+' '+auth)
    assess('GERRHONOTUS LOWERYI',3,'liocephalus','Tihen, 1948','The original paratype citation uses loweryi under liocephalus. The specialist account and later CM retain that treatment.',
           'Check the LSU tags and diagnostic variation against adjacent forms.',SUP,target='Gerrhonotus liocephalus loweryi',history='Gerrhonotus liocephalus loweryi Tihen, 1948')
    assess('PROSCELOTES AENEUS',1,'aenea','(Barbour & Loveridge, 1928)','The original Scelotes spelling was aeneus. The specialist treatment, Harvard type record and CM 9.3 use aenea in Proscelotes.',
           'Check the original etymology before treating the ending as a mandatory gender correction.','m918355',target='Proscelotes aenea',history='Scelotes aeneus Barbour & Loveridge, 1928')


    for label,n,account,author,why in [
        ('LYGODACTYLUS KLUGEI',1,'klugei','(Smith, Martin & Swain, 1977)','The specialist treatment traces Vanzoia klugei to Lygodactylus with no change to the recorded epithet.'),
        ('NUCRAS BOULENGERI',4,'boulengeri','Neumann, 1900','The specialist account includes both emini and kilosae in boulengeri. The historical names on transferred material refer to a narrower locality.'),
        ('PLATYSAURUS INTERMEDIUS NYASAE',2,'intermedius','Loveridge, 1953','The current account retains nyasae as a subspecies of intermedius. The older Malawi type citation agrees with that use.'),
        ('PLATYSAURUS MITCHELLI',2,'mitchelli','Loveridge, 1953','The specialist list retains mitchelli at species rank with the original generic placement.'),
        ('PLATYSAURUS OCELLATUS',2,'ocellatus','Broadley, 1962','The current specialist treatment retains ocellatus at species rank with a type in the same mountain region.'),
        ('SPHAERODACTYLUS BEATTYI',1,'beattyi','Grant, 1937','Both the specialist list and the later museum determination support the species. The type locality itself is contested.'),
        ('CONIOPHANES SCHMIDTI',16,'schmidti','Bailey, 1937','The checklist retains the original binomial for this Yucatán taxon.'),
        ('CROTALUS WILLARDI AMABILIS',1,'willardi','Anderson, 1962','The Sierra del Nido form retains subspecific rank under willardi in the specialist account.')]:
        assess(label,n,account,author,why,'Check original tags, diagnosis and the scope of any claim of topotypy before changing an identification.')
    assess('PSAMMODROMUS JEANNEAE',93,'algirus','(Linnaeus, 1758)','The specialist synonymy and the Madrid type catalogue include jeanneae under algirus. CM 9.3 agrees throughout.',
           'Retain the original designation for the three CM paratypes independently of the species change.','bus06','mad13',target='Psammodromus algirus',history='Psammodromus jeanneae Busack, Salvador & Lawson, 2006')
    assess('PSAMMODROMUS MANUELAE',82,'algirus','','The nominal manuelae is in the synonymy of algirus. The later museum data also include seven records under the distinct occidentalis.',
           'Reconcile original characters and the two later determinations individually before extending the synonymy to every record.','bus06','mad13','r9occidentalis',hold=True,alt='The two published CM paratypes have individual evidence for algirus.',history='Psammodromus manuelae Busack, Salvador & Lawson, 2006')
    assess('ZYGASPIS NIGER',2,'nigra','Broadley & Gans, 1969','The original spelling niger is recorded in the synonymy. The specialist account and CM 9.3 use nigra in the same genus.',
           'Verify the original spelling and adjectival treatment against Gans before catalogue action.',target='Zygaspis nigra',history='Zygaspis niger Broadley & Gans, 1969')
    assess('ELAPHE VULPINA GLOYDI',13,'vulpinus','(Baird & Girard, 1853)','SSAR and the specialist account use Pantherophis vulpinus for the eastern foxsnake, including historical gloydi. CM 9.3 agrees.',
           'Compare individual provenance with the western lineage. Preserve the captive hatch history.','ss p. 49',target='Pantherophis vulpinus',history='Elaphe vulpina gloydi Conant, 1940')
    assess('LEPTOTYPHLOPS MUNOAI',32,'munoai','(Orejas-Miranda, 1961)','The specialist treatment transfers munoai to Epictia. CM 9.3 agrees and the account traces a CM member of the historical type lot.',
           'Check the transfer history separately from the generic assignment.',target='Epictia munoai',history='Leptotyphlops munoai Orejas-Miranda, 1961')
    assess('CONIOPHANES IMPERIALIS',7,'imperialis','(Baird & Girard, 1859)','The species heading in the specialist account and SSAR support imperialis. The historical restrictions on the type locality need separate evaluation.',
           'Check the priority and authorship of the nominate form before adding any infraspecific identification.','ss p. 39')
    # The watersnake account was cited in an earlier edition.
    add('NERODIA SIPEDON INSULARUM',2,NO,'SSAR and the specialist account retain the Lake Erie island form under sipedon.',
        'Verify province and island provenance separately, especially for the 1936 gift.',refs('sixnsi','ss p. 48','ipt'),'(Conant & Clay, 1937)')
    assess('NERODIA VALIDA THAMNOPHISOIDES',3,'validus','(Conant, 1961)','The current account traces the Natrix name through Nerodia to Thamnophis. The species ending changes and the subspecies is retained.',
           'Compare the original watercourse labels with the type locality and geographic variation.',target='Thamnophis validus thamnophisoides',history='Natrix valida thamnophisoides Conant, 1961')
    assess('PHILOTHAMNUS IRREGULARIS IRREGULARIS',2,'irregularis','(Leach, 1819)','No nominate subspecies is distinguished in the working checklist or CM 9.3. The account reports suppression of the senior synonym caesius under Opinion 328.',
           'Verify the Opinion and original locality evidence before resolving historical name priority.',target='Philothamnus irregularis')
    assess('TANTILLA NIGRICEPS',25,'nigriceps','Kennicott, 1860','SSAR retains nigriceps and the specialist account places fumiceps in its synonymy.',
           'Check the historical comparative name before interpreting locality annotations.','ss p. 52')
    assess('UMBRIVAGA MERTENSI',1,'mertensi','(Roze, 1964)','The specialist account traces the original Umbrivaga name to Erythrolamprus. The later file uses the same combination.',
           'Confirm the old label and diagnostic characters.',target='Erythrolamprus mertensi',history='Umbrivaga mertensi Roze, 1964')
    assess('PSEUDEMYS RUBRIVENTRIS',133,'rubriventris','(LeConte, 1830)','The turtle checklist and SSAR recognize rubriventris without a separate Plymouth taxon. The historical bangsi designation remains relevant to the original labels.',
           'Track preparations of a single individual separately. Do not infer another animal from a second number.','tt pp. 180–181, rubriventris','ss p. 61')
    assess('PSEUDEMYS SUWANNIENSIS',2,'concinna','Carr, 1937','The turtle checklist, SSAR and CM 9.3 place suwanniensis under concinna as a subspecies.',
           'Recheck the original voucher and characters of the contact populations.','tt p. 178, concinna','ss p. 61',target='Pseudemys concinna suwanniensis',history='Pseudemys concinna suwanniensis Carr, 1937')

def cases(item,refs,out,numbers):
    from evidence import opinion,PRO
    def note(seq,key,text,*extra,kind='Topotype to check',original='',related=''):
        for c in ([seq] if isinstance(seq,str) and seq[0].isalpha() else numbers(str(seq))):
            item(c,kind,text,refs('sixnsi' if key=='sipedon' else 'r9'+key,'ipt',*extra),original,related)
    match='Topotype evidence'
    loc='Locality conflict'
    para='Paratype evidence'
    comp='Comparison only'
    cor='Ameiva corax Censky & Paulson, 1992'
    for c,tag in enumerate([113,127,128,129],39503):
        note(c,'corax',f'The original series lists the number and Klinikowski’s 23 May 1962 event. ASFS X{tag} distinguishes it from the holotype ASFS X100. Compare the two island wordings on the Harvard record and in the description.','cens92','m977137',kind=para,original=cor)
    for c in range(115546,115565):
        note(c,'corax',f'The published interval includes this number. The 6 June 1987 Censky and Carty event agrees. CMFS {c-52302} is independent of the catalogue sequence.','cens92',kind=para,original=cor)
    note(115565,'corax','The paratype list ends at 115564. CMFS 63263 has the matching Censky and Carty event and a melanistic annotation. Neither establishes inclusion. Check the field ledger, original manuscript and any correction.','cens92','orig72',kind='Catalogue conflict',original=cor,related=115564)
    for c in range(117970,117983):
        note(c,'corax',f'The description lists the number with Censky and Carty on 8 April 1989. CMFS {c-54628} has the same date but the museum also credits both McCoys. Check the collecting ledger.','cens92',kind='Collector conflict',original=cor)
    note('148040-148053 148057-148062','corax','The island agrees with the original account. The 1997 event postdates the 1992 description and falls outside the named paratype series. Review the diagnosis independently.','cens92',kind=comp)
    tig='Cnemidophorus tigris punctatus Walker & Maslin, 1965'
    transferred={40214:'Colorado',40215:'Colorado',40217:'Colorado',40218:'Colorado',40317:'Kansas',40328:'Kansas',
                 40319:'FMNH',40337:'FMNH',40333:'AMNH',40335:'AMNH',40338:'USNM',40353:'USNM'}
    retained=set(numbers('40216 40219 40310-40316 40318 40320-40327 40329-40332 40334 40336 40339-40352 40354-40356 40426-40429'))
    tags=[5774,5776,5778,5779,5781,5782,5783,5784,5785,5786,5788,5790,5791,5792,5794,5796,5798,5800,5801,5802,5803,5804,5805,5807,5808,5809,5810,5811,5812,5814,5816,5817,5818,5872,5873,5874,5878,5879,5880,5882,5883,5884,5886,5888,5890,5891,5892]
    for c in numbers('40214-40219 40310-40356 40426-40429'):
        assert (c in retained)!=(c in transferred)
        if c<40310:evt=f'CJM {c-34451} belongs to the 28 March 1965 party.'
        elif c<=40356:evt=f'CJM {tags[c-40310]} belongs to the 29 March–1 April 1965 interval at the type bay.'
        else:evt='The 12 April 1965 Durden event is distinct from the earlier McCoy series.'
        if c in transferred:
            msg=' The 1982 list omits this number. CM reports zero remaining and transfer to '+transferred[c]+'. Verify the receiving number and the original series.'
        else:msg=' The 1982 supplement explicitly lists this Mexican number. Check the original description and any subsequent transfer.'
        note(c,'tigris',evt+msg,SUP,kind='Transfer to check' if c in transferred else para,original=tig)
    note('48570-48586 53764','tigris','The 1968 or 1970 event postdates the description. The original type-area comparison does not resolve the diagnostic pattern for this later series.',SUP,kind=comp)


    for c,tag in [(53198,18708),(53199,18709),(54566,19605)]:
        where=' The Madrid list misprints the first number as 63198, a different frog record. Both the original designation and appendix give 53198.' if c==53198 else ''
        note(c,'algirus',f'Busack and colleagues list this CM paratype separately from MNCN 11941, the holotype. CMFS {tag} is from the Facinas series.'+where,'bus06','mad13',kind='Catalogue conflict' if where else para,original='Psammodromus jeanneae Busack, Salvador & Lawson, 2006')
    for c in (60946,60950):
        item(c,para,f'The description and Madrid catalogue list the exact CM paratype. CMFS {c-36961} belongs to the 24 August 1975 Madrid event. The holotype is MNCN 36792.',
             refs('bus06','mad13','ipt'),'Psammodromus manuelae Busack, Salvador & Lawson, 2006',
             specific=opinion(PRO,'The named paratype and locality link the individual determination to manuelae, treated as a synonym of algirus.',
                              'Keep the type role under the original name. Check voucher characters before approval.',refs('bus06','mad13','r9algirus','ipt'),'(Linnaeus, 1758)','Psammodromus algirus',{'Species':'algirus'}))
    note('60947-60949','algirus','The intervening 1975 records share the event with the two listed paratypes. Neither the original list nor the Madrid account includes this number. Verify the original determination independently.','bus06','mad13',kind=comp,related=60946)
    for seq,place in [('51084','the Alcalá series'),('53389','the Benalup series'),('53410 53412','the Benalup series despite the Facinas reference in CM'),('55453-55454 55487-55488','the Barbate series')]:
        note(seq,'algirus','The specimen appendix explicitly groups this number in '+place+'. It separates these referred specimens from the Facinas paratypes. Check the basis of the topotype annotation.','bus06','mad13',kind='Voucher evidence',related=53198)
    out['45867']['refs'].update(refs(SUP))
    out['45867']['text']+=' The 1982 supplement also lists 45867 as holotype and cites Schwartz in 1969.'
    for c in range(45870,45875):
        t=f'ASFS V{c-45190} has the 23 August 1963 event.' if c<45874 else 'ASFS V13968 dates to 9 July 1968, matching the event date for the separate Harvard paratype.'
        item(c,para,'The supplement explicitly lists this lewisi paratype. '+t,refs(SUP,'har92065','jh69','ipt'),out['45867']['original'],45867)
    note(41517,'liocephalus','The supplement gives this exact Mexican number under loweryi. CM records the LSU transfer and Newman number R-219 in May 1947. Verify the original institutional number.',SUP,kind=para,original='Gerrhonotus liocephalus loweryi Tihen, 1948')
    note(65824,'liocephalus','The June 1948 record has LSUMZ 612, MN R-323 and DEH 9626. The locality agrees at regional scale. Reconcile the original series and exchange ledger before assigning any role.',SUP,related=41517)
    note(38970,'munoai','The specialist account includes CM 38970 with the MHNM 063 sample. The September 1956 event and two collectors agree. Trace the individual component within the original lot.',kind='Paratype to check',original='Leptotyphlops munoai Orejas-Miranda, 1961')
    note(55380,'munoai','The named 1971 site agrees with the published locality. This event postdates the 1961 description and is distinct from the transferred 1956 sample.',kind=match,related=38970)
    for c,tag in zip([*range(152047,152055),*range(152066,152073)],[135,137,138,141,143,144,147,148,214,216,219,220,225,226,227]):
        history=' CM records a 2005 exchange and zero remaining. Verify the receiving accession.' if c in [152066,152067] else ''
        note(c,'versicolor',f'The 2005 annotation for the October 1983 record predates the disputed neotype. The city agrees with the historical restriction. Check the USNM 142{tag} field entry and the original source of the series.'+history,kind='Transfer to check' if history else 'Topotype to check')
    for seq,date in [('45937-45953','23 December 1965'),('45954-45958','4 July 1966')]:
        note(seq,'torquatus','The '+date+' series is from the district used for the 1950 restriction. That broad match does not resolve the exact site or establish a link to the mixed historical type series.')
    note('20409-20422','distichus','The June 1941 collection agrees with the island in the nominate account. Shreve’s October 1941 identification is a separate event. The species was described in 1861.',kind=match)
    note(61195,'distichus','AVB 465 in March 1976 agrees with the ocior type town and island. Harvard records the holotype R-81140 in June 1966.','m981140',kind=match)
    for c,sex in [('S9035','male'),('S9036','female')]:
        note(c,'lionotus','The '+sex+' in the January 1934 Harvard exchange series comes from the mountain cited for elgonis. Confirm elevation and receiving labels separately.')
    note('38146-38151','johnstoni','The original remark qualifies the comparison. The Ugandan forest named on the 1960 records differs from the mountain region given for the original type. Three horns alone cannot resolve the assignment.',kind=loc)
    note('60756-60757','darlingtoni','The 1972 station matches the type region. Check elevation and Crombie’s 1976 determination against the revised diploglossid account. The holotype is MCZ 44374.')
    note(19357,'magister','ACT 289 of September 1940 places the specimen near the confluence by the original fort region. Verify the side of the boundary and the historical restriction.','ss pp. 33–34')
    note('38355-38356','draconoides','The 1961 site is on the southern peninsula. Check the intended nominal form. CM reports loss on the Banta loan in 1965 and zero remaining.','ss pp. 26–27',kind='Disposition to check')
    note('38360-38362','hyperythrus','The November 1961 dune event matches the stated locality of nominate hyperythrus. Keep this distinct from the Callisaurus loan records. The specialist account traces lectotype USNM 5299.',kind=match)
    note('40170-40172','burti','The August 1964 expedition gives the place and offset cited for Taylor’s burti. This is a later collection from the type area. Verify the subspecies treatment.','ss pp. 24–25',kind=match)
    note('S8124','arubensis','FM 2639 from 1908 has only island-level provenance. The account gives the island and names two RMNH syntypes. No point locality can be established.')
    note(43128,'sonorae','CJM 6707 of July 1966 matches the locality for flagellicaudus. The current synonymy does not make this the type locality for the independently named sonorae.','ss pp. 25–26',kind=match)
    note(65043,'klugei','The May 1971 material from the named Brazilian locality predates the description. Check the original Vanzoia series and Vanzolini determination. The published holotype is MZUSP 22531.')
    note(18840,'beattyi','The lot of 34 is from an island in the range but differs from the printed locality for beattyi. That locality is itself questioned. Check Beatty’s labels for the 1939 series and the intended name.',kind=loc)
    note('S4380','boulengeri','Harvard R-18600 matches the number, Loveridge and 6 September 1922 and supplies the kilosae type station. Its record still lists a whole animal. Check the exchange before equating these holdings or treating it as a syntype.','m918600',kind='Transfer to check')
    note('S4381','boulengeri','This 15 May 1922 male is from the broader area of kilosae. Broadley’s 1985 determination and a shared town do not establish a match to Harvard R-18600 or the BMNH syntypes.','m918600',related='S4380')
    note('S4402','aenea','The locality, Loveridge and 11 July 1918 match the event of Harvard’s R-18355 holotype. The exchanged CM record lacks that Harvard identifier. Check the original Scelotes series before accepting any type status.','m918355',kind='Type series to check')
    note(58344,'regius','The July 1961 Broadley record matches the locality named for regius and precedes publication. The exchange was in 1974. Check the original series against former UM/H 1210.')
    note(58345,'mossambicus','UM 9953 agrees with the type mountain. The December 1965 collection follows the description. Neither cited Natal Museum type has this number.')
    note('58349-58350','mitchelli','The December 1970 Broadley records agree with the named mountain and drainage. Verify the precise forest limits and 1974 exchange.')
    note(58356,'ocellatus','UM 3395 of November 1962 fits the western mountain range. The holotype is former UM 1199. Verify the original series and publication chronology separately.')
    note('58367-58368','intermedius','The gorge in the 1962 Broadley series is near the named bridge. The type account gives a directional offset. Verify the collecting station for nyasae.')
    note(60591,'nigra','The undated locality agrees with the type town. Preserve UM 21014 1160 as written. It does not identify the holotype UM 6698 or an unambiguous paratype.')


    note('20631-20639','vulpinus','The locality agrees with gloydi. This is one of nine hatchlings from twelve eggs laid in July 1941 by a female from the site. The September hatch event does not establish a wild capture of this individual.','ss p. 49')
    note('S9484','sipedon','The July 1936 gift names the type island of insularum, but the baseline province is Saskatchewan. CM 9.3 gives Ontario. Verify the original gift and Conant and Clay series independently of this geographical discrepancy.','ss p. 48',kind=loc)
    note('41668-41670','validus','The 1965 Anderson, Giacosie and Conant event is on the named drainage. The offset differs from that published for thamnophisoides. Numbers sent to Conant in 1966 do not establish original inclusion.')
    note('23730 24771','irregularis','Loveridge’s 1951 annotation cites caesius. The West African peninsula in CM differs from the Ghanaian origin given for irregularis. Check Cloquet’s locality and the scope of Opinion 328 before interpreting the claim.')
    note('R864','imperialis','The 1907 Texas record names a town across the international boundary from the printed locality of nominate imperialis. Verify the original label and the locality history.','ss p. 39')
    note(38917,'schmidti','KCP 1874 was found dead in November 1963 at the named locality. UMMZ 73043 is the earlier male holotype.',kind=match)
    note('S8454','nigriceps','The recorded Texas offset matches the former fumiceps locality but differs from the original nigriceps route. Check Smith’s 1938 examination and whether this synonym was intended.','ss p. 52')
    note(61862,'mertensi','The June 1976 site agrees with the reserve of the 1964 taxon. Compare the station label within the reserve to the original locality.')
    note(67070,'willardi','DEH 9858 of August 1972 agrees at mountain-range scale with amabilis. Reconcile the offset and drainage before accepting a precise match.')
    note(16856,'concinna','The May 1935 event agrees with the spring cited for suwanniensis and precedes Carr’s publication. Check the original series before inferring a role.','tt p. 178, concinna','ss p. 61')
    note('S8800','rubriventris','The July 1935 female is represented here by the shell, dismounted in 1978. Its town is consistent with the historical bangsi locality. Check the exact water body and earlier mounting records.','tt pp. 180–181, rubriventris',related='S8801')
    note('S8801','rubriventris','The articulated limb skeleton explicitly refers to 8800. Sex, month, collector and town agree. These two preparation records refer to one animal. Confirm the tag and the intended nominal form bangsi.','tt pp. 180–181, rubriventris',kind='Associated preparation',related='S8800')

