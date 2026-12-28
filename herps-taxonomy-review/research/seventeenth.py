"""H017. Exchange counterparts, type status and number collisions.

FIELD contains candidate comparisons, including rejected ones. No number in
this table alone licenses a transfer. OTHER includes deliberately unordered
recipient sets. The institution's own fields take precedence over GBIF matches.
"""
import json
from fourteenth import record
from supplement import BASE
from seventh import accounts

FIELD={
    '3348':('22501', 668588211, '3348'),
    '3349':('22502', 668588212, '3349'),
    '2426':('22504', 668588214, '2426'),
    '2851':('22505', 668588215, '2851'),
    '3414':('22508', 668588218, '3414'),
    '3313':('22509', 668588219, '3313'),
    '8430':('22510', 668701996, '8430'),
    '3300':('22511', 668588220, 'A3300/F319'),
    '3446':('22512', 668588221, '3446'),
    '3594':('22514', 668588223, '3594'),
    '3315':('22517', 668588226, '3315'),
    '3316':('22518', 668588227, '3316'),
    '3682':('22519', 668588228, '3682'),
    '3683':('22520', 668588229, '3683'),
    '3264':('22521', 668588230, '3264'),
    '3265':('22522', 668588231, '3265'),
    '4588':('22523', 668588232, '4588'),
    'P2645':('22524', 668588233, '2645'),
    'P1977':('22525', 668568200, '1977'),
    'P2356':('22526', 668568325, '2356'),
    'P2365':('22527', 668568324, '2365'),
    'P2465':('22528', 668568318, '2465'),
    'P2473':('22529', 668568319, '2473'),
    'P1949':('22546', 668588250, '1949'),
    'P2493':('22547', 668588251, '2493'),
    'P2501':('22548', 668588252, '2501'),
    'P1973':('22557', 668588261, '1973'),
    'P2264':('22558', 668588262, '2264'),
    'P2220':('22561', 668588265, '2220'),
    'P2221':('22562', 668588266, '2221'),
    'P1777':('22563', 668588267, '1777'),
    'P1758':('22565', 668588269, '1758'),
    'P1897':('22570', 668588274, '1897'),
    'P1938':('22571', 668588275, '1938'),
    'P2408':('22572', 668588276, '2408'),
    'R297':('22578', 668588282, '297'),
    'R2943':('22581', 668588284, '2943'),
    'R2964':('22582', 668588285, '2964'),
    'R2255':('22585', 668588288, '2255'),
    'R96':('22587', 668588290, '96'),
    'R2678':('22590', 668588293, '2678'),
    '40319':('154773', 668677274, '40319'),
    '40337':('154774', 668677273, '40337'),
}
OTHER={
    '90348':('UMMZ', 1987065840, '90348'),
    '90347':('UMMZ', 1987170624, '90347'),
    '35943':('UCM', 1061356753, 'UCM:Herp:35943'),
    '35945':('UCM', 1061356767, 'UCM:Herp:35945'),
    '35944':('UCM', 1061356735, 'UCM:Herp:35944'),
    '35946':('UCM', 1061356825, 'UCM:Herp:35946'),
    '36365':('UCM', 1061357259, 'UCM:Herp:36365'),
    '36364':('UCM', 1061357227, 'UCM:Herp:36364'),
    '36366':('UCM', 1061357217, 'UCM:Herp:36366'),
    '36363':('UCM', 1061357245, 'UCM:Herp:36363'),
    '95795':('KU', 686802382, '95795'),
    '95796':('KU', 686802383, '95796'),
    '159520':('USNM', 1317550904, 'USNM 159520'),
    '159521':('USNM', 1319204503, 'USNM 159521'),
    '158168':('USNM', 1320452130, 'USNM 158168'),
    '158169':('USNM', 1320640095, 'USNM 158169'),
    '182297':('KU', 686888997, '182297'),
    '182298':('KU', 686888998, '182298'),
    '182299':('KU', 686888999, '182299'),
    '182300':('KU', 686889000, '182300'),
}

HARVARD=['A-24584','A-24071','R-46197','R-46198','R-46199','R-20134','R-20135','R-20091','R-46681','R-20076','R-20077']
NAMES={
    "w17Brachymelesboulengeri": "https://reptile-database.reptarium.cz/Brachymeles/boulengeri",
    "w17Brachymelestalinis": "https://reptile-database.reptarium.cz/Brachymeles/talinis",
    "w17Brachymelesorientalis": "https://reptile-database.reptarium.cz/Brachymeles/orientalis",
    "w17Brachymelesschadenbergi": "https://reptile-database.reptarium.cz/Brachymeles/schadenbergi",
    "w17Sphenomorphusacutus": "https://reptile-database.reptarium.cz/Sphenomorphus/acutus",
    "w17Pinoyscincusabdictus": "https://reptile-database.reptarium.cz/Pinoyscincus/abdictus",
    "w17Cubophiscantherigerus": "https://reptile-database.reptarium.cz/Cubophis/cantherigerus",
    "w17Rhabdophislineatus": "https://reptile-database.reptarium.cz/Rhabdophis/lineatus",
    "w17Tropidophorusgrayi": "https://reptile-database.reptarium.cz/Tropidophorus/grayi",
    "w17cuneatus": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-cuneatus",
    "w17riparius": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-riparius",
    "w17planirostris": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus/Eleutherodactylus-planirostris",
    "w17corrugatus": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ceratobatrachidae/Ceratobatrachinae/Platymantis/Platymantis-corrugatus",
    "w17prosoblepon": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Centrolenidae/Centroleninae/Espadarana/Espadarana-prosoblepon",
    "w17spinosa": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Centrolenidae/Centroleninae/Teratohyla/Teratohyla-spinosa",
    "w17picta": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Microhylidae/Microhylinae/Kaloula/Kaloula-picta",
    "w17conjuncta": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Microhylidae/Microhylinae/Kaloula/Kaloula-conjuncta",
    "w17pleurostigma": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Microhylidae/Kalophryninae/Kalophrynus/Kalophrynus-pleurostigma",
    "w17leucomystax": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Rhacophoridae/Rhacophorinae/Polypedates/Polypedates-leucomystax",
    "w17boans": "https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Hylidae/Boana/Boana-boans"
}

def donor(key):
    raw=json.loads((BASE/f'rec17{key}.json').read_bytes())
    assert int(raw['key'])==key
    return {k.split('/')[-1]:v for k,v in raw.items()}

def sources(cite):
    accounts(cite,NAMES)
    cite('gn17','Goin, C. J. & M. G. Netting (1940). Rana sevosa. Annals of Carnegie Museum 28.',
         'https://archive.org/details/annalsofcar2819401942carn/page/138/mode/1up','pp. 137–138, type and 50 paratypes')
    cite('dc17','Cochran, D. M. (1961). Type specimens of reptiles and amphibians in the U.S. National Museum. Bulletin 220.',
         'https://repository.si.edu/handle/10088/10047','p. 76, Rana sevosa, USNM 109226')
    cite('mx17','Marx, H. (1976). Supplementary catalogue of type specimens of reptiles and amphibians in Field Museum of Natural History. Fieldiana, Zoology 69, 33–94.',
         'https://www.biodiversitylibrary.org/part/17597','p. 72, Mexican Cnemidophorus paratypes and cotypes')
    for num in HARVARD:
        assert (BASE/('har17'+num+'.html')).is_file()
        cite('h17'+num,'Museum of Comparative Zoology. MCZbase, Herpetology '+num+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+num,'Citations and catalogued item, identifiers, date and ledger remarks')
    for c,(num,key,earlier) in FIELD.items():
        d=donor(key)
        assert d['institutionCode']=='FMNH' and d['datasetKey']=='e48d6c49-34a3-4df6-8206-121c061f190d'
        assert d['catalogNumber']==num and d['fieldNumber']==earlier and (earlier==c.lstrip('PR') or (c,earlier)==('3300','A3300/F319'))
        cite('fm17'+num,'Field Museum. FMNH '+num+'. Verbatim record via GBIF.',
             f'https://www.gbif.org/occurrence/{key}/verbatim','Field number '+earlier+', collector, date, identification and type fields')
    for id_,(inst,key,num) in OTHER.items():
        d=donor(key)
        assert d['catalogNumber']==num and d['institutionCode']==inst
        cite('cat17'+id_,{'UMMZ':'University of Michigan Museum of Zoology','KU':'University of Kansas','USNM':'Smithsonian National Museum of Natural History','UCM':'University of Colorado Museum'}[inst]+'. '+(inst+' ' if inst not in num else '')+num+'. Verbatim record via GBIF.',
             f'https://www.gbif.org/occurrence/{key}/verbatim','Published identifiers, event, determination and original type fields')

def names(add,refs,NO,PRO,HOLD):
    add('BRACHYMELES BOULENGERI',34,HOLD,'The reptile accounts distinguish boulengeri and talinis. Both putative Chicago counterparts use talinis. One is in the published type catalogue. Dates and one island conflict.',
        'Compare number tags, digits, midbody scales and interparietal characters. Recheck the two exchange vouchers separately from the other skinks.',
        refs('w17Brachymelesboulengeri','w17Brachymelestalinis','mar16 p. 454, talinis','ipt'),alternative='Brachymeles talinis is a candidate for the Negros specimen. Modern treatments also separate the Mindoro form from boulengeri.')
    add('BRACHYMELES SCHADENBERGI ORIENTALIS',39,PRO,'The reptile accounts distinguish orientalis at species rank and trace its original combination within schadenbergi. The later CM determination agrees.',
        'Check digit and scale characters before assigning the actual vouchers. The two Chicago counterparts retain the nominate subspecies of schadenbergi.',
        refs('w17Brachymelesorientalis','w17Brachymelesschadenbergi','ipt'),'Brown & Rabor, 1967','Brachymeles orientalis',
        {'Species':'orientalis','Subspecies':'Raised to species'},history='Brachymeles schadenbergi orientalis Brown & Rabor, 1967')
    add('SPHENOMORPHUS ACUTUS',22,NO,'The species account retains acutus with ZMB 4978 as name bearer. Both museum determinations of the exchanged animal agree.',
        'Check each remaining voucher independently using head scalation and proportions.',refs('w17Sphenomorphusacutus','ipt'),'(Peters, 1864)')
    add('ELEUTHERODACTYLUS CUNEATUS',1,HOLD,'CM questioned the identification of the soft juveniles. The Field Museum has riparius for the transferred animal. Frost restricts cuneatus to southeastern Cuba.',
        'Examine each surviving animal and the transferred voucher separately. Verify Link’s field entry before using locality to constrain the comparison.',
        refs('w17cuneatus','w17riparius','fm1722504','ipt'),alternative='A mixed lot is possible. One later identification cannot establish the identity of the entire lot.')
    add('ELEUTHERODACTYLUS PLANIROSTRIS PLANIROSTRIS',34,PRO,'Frost recognizes planirostris at species rank and separates goini, rogersi and casparii from the historical subspecies arrangement.',
        'Retain provenance for each island or introduced population. Verify the original concept before assigning any split species.',
        refs('w17planirostris','ipt'),'(Cope, 1862)','Eleutherodactylus planirostris',{'Subspecies':'No separate subspecies'})
    add('PLATYMANTIS CORRUGATUS',19,NO,'Frost uses corrugatus, tracing it to Hylodes corrugatus and recording corrugata as a historical combination. The Field Museum uses corrugatus.',
        'Keep the later Carnegie spelling separate. Check the island populations and diagnostic folds before narrowing any assignment.',refs('w17corrugatus','ipt'),'(Duméril, 1853)',history='Hylodes corrugatus Duméril, 1853')
    add('CENTROLENE PROSOBLEPON',8,HOLD,'Frost places prosoblepon in Espadarana. The apparent Chicago counterpart of CM 8430 is identified as Teratohyla spinosa, a separate species.',
        'Verify the actual transfer label, sex, humeral spine and peritoneal characters before applying either determination. Review the other seven separately.',
        refs('w17prosoblepon','w17spinosa','fm1722510','ipt'),alternative='Espadarana prosoblepon is the formal name comparison. Teratohyla spinosa concerns one voucher.')
    add('KALOULA PICTA',124,NO,'Frost retains picta in Kaloula and traces the name to Plectropus pictus. The two matching exchange records agree.',
        'Check the identification of individual island series independently of the 1915 pair.',refs('w17picta','ipt'),'(Duméril & Bibron, 1841)')
    add('HYLA BOANS',55,PRO,'Frost traces boans from Rana through Hyla and Hypsiboas to Boana and includes Trinidad in the account. The epithet remains unchanged.',
        'Compare calls and digit characters within the boans group where available. Check introduced or anomalous records independently.',refs('w17boans','ipt'),'(Linnaeus, 1758)','Boana boans',{'Genus':'Boana'},history='Rana boans Linnaeus, 1758')
    add('ALSOPHIS CANTHERIGERUS CANTHERIGERUS',22,PRO,'The reptile account transfers the nominate Cuban form to Cubophis while recognizing several former Alsophis forms as species.',
        'Transfer the genus only. Check island labels and scalation independently of the exchanged Link specimen.',refs('w17Cubophiscantherigerus','ipt'),'(Bibron, 1843)','Cubophis cantherigerus cantherigerus',{'Genus':'Cubophis'})
    add('RHABDOPHIS LINEATA',8,PRO,'The account gives lineatus in both the original Tropidonotus combination and current Rhabdophis. Both the later museum identification and the Chicago entry use that ending.',
        'Correct the epithet only. Verify the status of the specimen reported missing separately.',refs('w17Rhabdophislineatus','ipt'),'(Peters, 1861)','Rhabdophis lineatus',{'Species':'lineatus'},history='Tropidonotus lineatus Peters, 1861')
    add('KALOULA CONJUNCTA',36,NO,'Frost retains conjuncta in Kaloula and includes Mindanao within the species account. The two Chicago records agree at species level.',
        'Test other island assignments against the narrower populations discussed by Frost. No subspecies is added.',refs('w17conjuncta','ipt'),'(Peters, 1863)')
    add('KALOPHRYNUS PLEUROSTIGMA',32,HOLD,'Frost warns that published assignments outside Sumatra require caution, including Philippine records. The same legacy name occurs in both catalogues.',
        'Recover the series labels and compare calls and diagnostic skin and digital characters before narrowing the concept.',refs('w17pleurostigma','ipt'),alternative='Retain the historical species determination as evidence while assessing the Philippine populations separately.')
    add('POLYPEDATES LEUCOMYSTAX',175,HOLD,'Frost documents the use of leucomystax for several different species. One matching historical entry from Luzon cannot resolve the whole complex.',
        'Check original labels, calls or tissues and diagnostic adult characters by population.',refs('w17leucomystax','ipt'),alternative='A narrower species concept requires independent comparisons of the island and continental series.')
    add('TROPIDOPHORUS GRAYI',22,NO,'The current account retains Günther’s grayi and includes Negros in its distribution. The Chicago specimen agrees at species rank.',
        'Check the historical tag, keeling and limb characters before making individual comparisons.',refs('w17Tropidophorusgrayi','ipt'),'Günther, 1861')

def cases(item,refs,numbers,out):
    def improve(c,text,extra,kind=None,append=False):
        x=out[c]
        x['refs'].update(extra)
        x['text']=(x['text']+' ' if append else '')+text
        if kind:x['kind']=kind

    # The original includes 19 CM paratypes among 50. Two of them no longer
    # appear at CM in 1966. Both have explicit previous numbers elsewhere.
    series=list(map(str,numbers('4944 5407-5408 18116-18117 18184-18197')))
    assert len(series)==19 and len(set(series))==19
    improve('16809','The original specifies the adult male CM 16809, Viosca, 11 April 1926. The later CM catalogue gives the same number, station and date.',refs('gn17 p. 137, name-bearing specimen'))
    for c in series:
        if c in ('18116','18117'):continue
        origin='5407–08' if c in ('5407','5408') else '4944 and 18116–17 and 18184–97'
        old=out[c]['text']
        assert old.startswith('The CM catalogue lists this paratype number')
        improve(c,'Goin and Netting explicitly include '+origin+' on p. 138. The 1966 catalogue attributes this specimen to Springer.'+old.split('Mississippi series.',1)[-1],refs('gn17 p. 138, paratype list'))
    improve('18116','Goin and Netting explicitly list 18116. Cochran identifies USNM 109226 as former CM 18116 and gives 21 October 1930, matching the event. Carnegie records the exchange on 15 August 1940 and zero remaining. The omission from the 1966 catalogue is consistent with that transfer.',
            refs('gn17','dc17'),'Transfer documented')
    improve('18117','The original explicitly lists 18117. Harvard A-24584 records CM 18117, the same 21 October 1930 event and paratype status. Carnegie records the exchange on 23 September 1942 and zero remaining. A-24071 has a different number and day.',
            refs('gn17','h17A-24584','h17A-24071'),'Transfer documented')
    improve('14188','Cochran independently prints former CM 14188 with Richmond and Green and the same October day.',
            refs('dc17 Plethodon richmondi, USNM 108549'),append=True)

    # Use the Field Museum's explicit field strings. An accession candidate
    # does not override a positive count at Carnegie or a conflicting event.
    seen=set()
    def link(c,*args):
        seen.add(c)
        return refs('fm17'+FIELD[c][0],'ipt',*args)
    def new(c,kind,text,*additional):
        typ,v,p=record(c)
        assert not typ and not p['typeStatus'],c
        item(c,kind,text,link(c,*additional))
    def update(c,kind,text,*additional,append=False):
        improve(c,text,link(c,*additional),kind,append)
    for c in ('3348','3349','3264','3265','3594','P1938','P2408','R2255'):
        typ,v,p=record(c)
        assert v['individualCount']=='0' and 'MISSING' in v['occurrenceRemarks']
        ident,source={
            '3348':('Taylor, Mindanao and 1912 match the historical pleurostigma entry.','w17pleurostigma'),
            '3349':('Taylor, Mindanao and 1912 match the second pleurostigma record.','w17pleurostigma'),
            '3264':('Taylor and the November 1912 collecting month agree for conjuncta.','w17conjuncta'),
            '3265':('The field number distinguishes this Taylor animal from 3264 in the same November 1912 series.','w17conjuncta'),
            '3594':('Taylor, Luzon and 1916 agree under the historical leucomystax identification.','w17leucomystax'),
            'P1938':('Taylor, Negros and December 1913 agree under grayi.','w17Tropidophorusgrayi'),
            'P2408':('Taylor, Mindanao and misaminius agree. FMNH gives September 1917 where CM lacks a date.','h14misaminius'),
            'R2255':('Taylor and Mindanao agree. FMNH gives 1912 within the CM interval and uses lineatus.','w17Rhabdophislineatus')}[c]
        num,_,tag=FIELD[c]
        new(c,'Transfer to check',f'CM reports zero remaining and marks this number missing. FMNH {num} has field number {tag}. {ident} Check the exchange ledger before treating the missing specimen as transferred.',source)
    for c,why,source in [
        ('2851','Link, the island and 1912 within the CM interval agree. The recipient uses planirostris without a subspecies.','w17planirostris'),
        ('3414','The Taylor event on Negros in December 1915 matches. The Chicago entry retains corrugatus where the later CM spelling is corrugata.','w17corrugatus'),
        ('3682','Taylor, Luzon, 1915 and the species picta agree. Keep it separate from the next animal in the exchange.','w17picta'),
        ('3683','Taylor, Luzon, 1915 and the species picta agree. The field number separates this entry from 3682.','w17picta'),
        ('4588','Netting, 1929 and the original Hyla name agree. CM separates collection on 8 October from preparation the following day.','w17boans'),
        ('P1973','The Taylor entry gives Agusan, 1912 and the same acutus determination as CM.','w17Sphenomorphusacutus'),
        ('R297','Link and the original island agree. The 1912 recipient year falls within the CM interval. Chicago uses Cubophis.','w17Cubophiscantherigerus')]:
        typ,v,p=record(c)
        num,_,tag=FIELD[c]
        assert v['individualCount']=='0' and 'FMNH' in v['occurrenceRemarks'] and '1935' in v['occurrenceRemarks']
        new(c,'Transfer documented',f'CM records a 1935 transfer and zero remaining. FMNH {num} gives field number {tag}. '+why,source)
    new('2426','Mixed lot to check','CM reports one animal sent to Chicago on 1 August 1935 and still lists 20. FMNH 22504 gives field 2426, Link and 1910 under riparius. Goin questioned some soft young in 1946. Do not assume every animal was redetermined or subtract another animal from the CM count.','w17cuneatus','w17riparius')
    new('8430','Identification conflict','FMNH 22510 matches field 8430, Netting and the Canal Zone in 1934. CM records a 1935 transfer and zero remaining. Chicago uses Teratohyla spinosa against Carnegie’s later Espadarana prosoblepon. Recover the determination slip.','w17spinosa','w17prosoblepon')
    new('3446','Custody conflict','FMNH 22512 has 3446, Taylor, hazelae and December 1915. CM records one animal and says the field tag is absent. Check whether this was part of a divided lot or a former number before inferring a transfer.','hazelae')
    new('P2264','Identification conflict','FMNH 22558 records field 2264 with Taylor, Luzon and May 1916 but calls it curtirostris. CM records one animal under decipiens. Verify both original labels before linking those determinations.','h14decipiens')
    update('3313','Date conflict','FMNH 22509 gives field 3313, Taylor, Mindanao and April 1912 under Chaperina fusca. CM reports a transfer and zero remaining. The recipient supports the export month against June 1913 in the CM type catalogue. Chicago supplies no type designation.')
    for c in ('3315','3316'):
        update(c,'Date conflict',f'The same digits occur at FMNH {FIELD[c][0]} under Rhacophorus appendiculatus, July 1912. CM retains a Chaperina in alcohol dated April. Reject a number-only match.',append=True)
    update('3300','Type conflict','FMNH 22511 is a published stejnegeri paratype. Chicago gives A3300/F319, Taylor and November 1912. CM 3300 is a positive-count Staurois with a July–September interval and no recorded transfer. The 1966 stejnegeri list begins at 3301. Verify both tags before linking the numbers.',
           'mar16 p. 438, Megalophrys stejnegeri','t20 pp. 347–349, F315, variation and plate 10','stejnegeri')
    for c in ('3301','3302','3303'):
        improve(c,'FMNH 22511 bears A3300/F319. Its November 1912 entry raises a numbering question but does not identify any of 3301–03. Compare the tags and Taylor’s described absence of vomerine teeth.',
                refs('fm1722511','mar16 p. 438, Megalophrys stejnegeri'),append=True)
        out[c]['related']='3300'
    update('P2645','Lot reconciliation','FMNH 22524 carries 2645, Taylor, Mindoro and April 1916 under planicaudus. CM still counts nine. Check for a separately transferred hatchling before inferring a reduction or an additional type.',append=True)
    update('P1977','Transfer documented','FMNH 22525 records a paratype of Brachymeles burksi with field number 1977, Taylor, Mindoro and May 1916. CM records the 1935 exchange and zero remaining. Preserve the question mark on EHT 703. Verify the animal against the revision independently of its recipient identification.')
    new('P2356','Transfer conflict','CM records a 1935 exchange. FMNH 22526 carries 2356 with Taylor but gives Negros, December 1916 and talinis. CM gives Mindoro in April and boulengeri. Check for a misapplied tag or transcription before linking the animals.','w17Brachymelestalinis','w17Brachymelesboulengeri')
    new('P2365','Unflagged paratype lead','CM records a 1935 transfer and zero remaining. Both Marx and the Field Museum identify 22527 as a talinis paratype. Field number 2365, Taylor and Negros agree, but CM gives 28 December 1915 and FMNH gives December 1916. Trace the tag before attaching the later type role to this record.','mar16 p. 454, Brachymeles schadenbergi talinis','w17Brachymelestalinis')
    for c in ('P2465','P2473'):
        new(c,'Identification conflict',f'FMNH {FIELD[c][0]} retains {c[1:]}, Taylor, Agusan and 1912. CM records transfer in 1935 with zero remaining. The Field Museum uses nominate schadenbergi, different from the CM attribution to orientalis. Check the original digits and scales.','w17Brachymelesorientalis','w17Brachymelesschadenbergi')
    for c,num,role,context in [('P1949','22546','agusanensis','The 1966 catalogue and the later examined series both omit 1949.'),
            ('P2493','22547','annulatus','The 1966 CM catalogue includes 2493 but gives 1913. Both exports and FMNH support 1912.'),
            ('P2501','22548','annulatus','The 1966 CM catalogue skips 2501 and neither CM release assigns a type role.')]:
        assert FIELD[c][0]==num
        update(c,'Custody conflict' if c!='P2501' else 'Unflagged type-series lead',f'Marx and FMNH list {num} as a paratype of {role}. The FMNH field number {c[1:]} and Taylor event agree with this positive-count CM entry. {context} Check the tags and 1935 ledger before equating the material or counting a second animal.',
               'mar16 p. 460, Gymnodactylus type series')
    for c in ('P2220','P2221'):
        why=f'FMNH {FIELD[c][0]} lists field number {c[1:]}, Taylor, Agusan and 1912 as a paratype of Sphenomorphus abdictus abdictus. CM retains one animal under jagori and supplies no type statement. Recover the exchange ledger and Brown and Alcala’s original list.'
        new(c,'Unflagged paratype lead',why,'w17Pinoyscincusabdictus','repPinoyscincusjagori')
        out[c]['specific']=dict(status='Needs review',name='',change={},author='',confidence='Low',history='',
            why='The potentially corresponding animal at Chicago is assigned to a different species. The current jagori account explicitly warns of confusion with abdictus.',
            limit='Hold the group proposal for this record. Verify both repository tags and compare diagnostic scalation.',
            alternative='Pinoyscincus abdictus abdictus if the recipient and the later designation are established.',refs=out[c]['refs'].copy())
    for c in ('P1758','P1777'):
        num,_,tag=FIELD[c]
        label='May and the divergens determination' if c=='P1758' else 'November and the broader jagori determination'
        update(c,'Transfer documented',f'FMNH {num} records {tag}, Taylor and Mindoro in 1916 with {label}. The month agrees with the CM specimen exchanged in 1935. The Field Museum provides no designation. Taylor designated no single type. Preserve the CM syntype flag pending a later fixation search.')
    new('P1897','Unflagged paratype lead','Marx lists FMNH 22570 as an arborens paratype. The recipient gives field number 1897 with Taylor, Negros and 1915. CM records 21 December and still counts one, without type status. Compare original tags and the transfer ledger before applying the designation.','mar16 p. 472, arborens','repInsulasaurusarborens','p17 p. 373')
    for c in ('R2943','R2964'):
        x='CM retains one animal despite omission from the 1966 type list.' if c=='R2943' else 'CM reports the specimen missing despite inclusion in the 1966 type list.'
        update(c,'Custody conflict',f'FMNH {FIELD[c][0]} carries {c[1:]} with Steinbach, the matching month of 1922 and bolivianus, without a type claim. {x} Check original tags and any exchange or split before equating these numbers.')
    update('R96','Transfer evidence','Griffin includes 96. CM reports it missing in 1982 and the 1966 catalogue omits it. Marx lists FMNH 22587 as an elaeoides paratype and the donor field reads 96 under Steinbach. A strong recipient lead pending an exchange or accession entry.','mar16 p. 484, Liophis elaeoides')
    update('R2678','Custody conflict','Taylor counted eleven animals. The 1966 CM catalogue omits 2678. Marx lists FMNH 22590, which records paratype status, field number 2678, Taylor and 1912. CM still counts one animal. Verify the tag and any split or transfer before treating them as the same specimen.','mar16 p. 496, Typhlops longicauda')
    for c in ('40319','40337'):
        num,_,tag=FIELD[c]
        v=record(c)[1]
        update(c,'Transfer documented',f'FMNH {num} explicitly gives field {tag}, McCoy and March 1965, and identifies a punctatus paratype. CM records {v["fieldNumber"]} and a November 1965 exchange. Marx lists two Mexican paratypes. The later CM supplement omits this number.','mx17')
    assert seen==FIELD.keys(),(seen^FIELD.keys())

    improve('S8115','Marx lists all twelve parvisocius paratypes as also cotypes of communis australis. Both historic roles could apply. Verify the actual split and the later lectotype selection before assigning a current role.',refs('mx17'),append=True)
    improve('S8808','CM records EHT 199, zero remaining and exchange on 10 December 1942. MCZ R-46681 matches Taylor, the station and 23 December 1915. Harvard cites the Carnegie exchange and lists a paratype of Calamaria gervaisii iridescens following Barbour and Loveridge. Its collector number M8808 differs in prefix. Check the tag.',refs('h17R-46681'),'Transfer evidence')
    improve('R2615','CM records zero after the 17 February 1925 exchange. MCZ R-20091 cites the Carnegie exchange and designates a mcnamarae paratype. Taylor, the station and December 1915 agree. Harvard records the loose R-193 tag reattached in 2019. CM has no field number here. Check the shipping list before assigning this recipient.',refs('h17R-20091'),'Transfer evidence')
    for c in ('R2673','R2676'):
        extra=' CM explicitly mentions longicauda in the remarks.' if c=='R2676' else ''
        improve(c,'CM records the 17 February 1925 exchange and zero remaining.'+extra+' The Harvard ledger identifies two Carnegie exchanges. MCZ R-20076 and R-20077 are longicauda paratypes with Taylor numbers R101 and R104. Both match the 1912–13 interval and station. The two CM entries lack field numbers. Keep the pair unordered.',refs('h17R-20076','h17R-20077'),'Transfer evidence')
    for c,num,month,count in [('P1760','20134','May','nine'),('P1775','20135','November','twelve')]:
        improve(c,f'Taylor counted {count} in the {month} 1916 series. CM records a February 1925 exchange and zero remaining. MCZ R-{num} matches Taylor, Mindoro and the month. Harvard records the Carnegie exchange and infers a divergens syntype from the event, without an old CM number. Its jagori jagori identification differs from Carnegie’s coxi placement. Verify the label and any later fixation.',refs('h17R-20134','h17R-20135'),'Transfer evidence')
    for c,num,when in [('20383','46197','1945'),('20388','46198','October 1941'),('20389','46199','October 1941')]:
        improve(c,f'CM reports retention by Shreve in {when} and zero remaining. MCZ R-{num} gives CM{c}, Campbell, June 1941 and a Carnegie exchange. Harvard uses anthracinus. Schwartz treated Bahamian material under cataplexis. Verify the determination separately from the exchange.',refs('h17R-'+num),'Transfer documented')

    def matches(*ids):
        return refs('ipt',*['cat17'+str(i) for i in ids])
    improve('20387','Shreve examined this gecko in October 1941. CM records exchange in January 1942 and zero remaining. UMMZ 90348 matches field 20387, Campbell, June 1941 and copei. Michigan gives the 14th and records presentation to Hanlon. Check that disposition before inferring present custody.',matches(90348),'Transfer documented')
    item('20450','Transfer documented','CM records Shreve’s October 1941 determination and January 1942 exchange with zero remaining. UMMZ 90347 matches field 20450 and Campbell in June 1941, giving the 14th. Michigan uses corticola at species rank. This does not establish the subspecies.',refs('cat1790347','repSphaerodactyluscorticola','ipt'),related='20387')
    for c in numbers('17427-17430'):
        typ,v,p=record(str(c))
        assert not typ and not p['typeStatus'] and v['individualCount']=='0' and 'COLORADO' in v['occurrenceRemarks']
        item(c,'Transfer evidence','CM records a September 1964 exchange with zero remaining. Colorado 35943–46 each list the same former CM range 17427–30, Brooks and the interval 22 July to 25 August 1939. The exchange is documented as a set. The recipient entries do not distinguish the four former numbers.',refs('net',*matches(*range(35943,35947))))
    for c in ('40214','40215','40217','40218'):
        tag=record(c)[1]['fieldNumber']
        improve(c,f'{tag} is recorded as transferred to Colorado with zero remaining. UCM 36363–66 are four paratypes matching McCoy, the station and 28 March 1965. All were catalogued by Maslin on 5 December 1968. None gives this old tag. Compare the original labels before pairing individuals.',matches(*range(36363,36367)),'Transfer evidence')
    for c in ('40317','40328','40338','40353'):
        ku=c in ('40317','40328')
        tag=record(c)[1]['fieldNumber']
        options='KU 95795–96 agree on the station and 29 March but give neither a type designation nor former numbers.' if ku else 'USNM 158168–69 and 159520–21 are punctata paratypes from the station with overlapping March dates. No former numbers distinguish the two pairs.'
        improve(c,f'CM gives {tag}, 29 March–1 April 1965, zero remaining and a November exchange. {options} Recover the recipient accession list and check the original type series.',matches(*((95795,95796) if ku else (158168,158169,159520,159521))),'Transfer to check')
    for c in ('70115','70118','70139','70145'):
        tag=record(c)[1]['fieldNumber']
        n,day=(182297,'10 February') if c in ('70115','70118') else (182299,'5 January')
        improve(c,f'Hulse lists this paratopotype. CM records {tag} and a 28 August 1979 exchange with zero remaining. Kansas lists KU {n} and {n+1} as capillitas paratypes from the station on {day} 1975. Both agree with this event. Neither gives the CM field number. Check both tags before pairing individuals.',matches(n,n+1),'Transfer evidence')

