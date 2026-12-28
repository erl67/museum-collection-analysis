"""Published series compared with credit, event and number, including both blank status fields."""
ACCOUNTS={
    'asmo7':'https://reptile-database.reptarium.cz/Lygodactylus/grotei',
    'asp7':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Rhacophoridae/Rhacophorinae/Rhacophorus/Rhacophorus-pardalis',
    'asc7':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Leptodactylidae/Leiuperinae/Physalaemus/Physalaemus-cuvieri',
    'ast7':'https://reptile-database.reptarium.cz/Brachymeles/taylori',
    'asb7':'https://reptile-database.reptarium.cz/Liotyphlops/bondensis',
    'em':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-electromorphus',
    'asa7':'https://reptile-database.reptarium.cz/Liotyphlops/albirostris',
    'aspc7':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Pelophylax/Pelophylax-chosenicus',
}

def accounts(cite,urls):
    for key,url in urls.items():
        if 'amnh.org' in url:
            title='Frost. Amphibian Species of the World 6.2. '+url.split('/')[-1].replace('-',' ')
        else:
            title='Uetz et al., eds. The Reptile Database. '+' '.join(url.split('/')[-2:])
        cite(key,title+'.',url,'Type account, combinations, distribution and comments')

def sources(cite):
    accounts(cite,ACCOUNTS)
    for num,loc in [('R-119381','Schwartz & Thomas, 1977, p. 63'),('R-92065','Schwartz, 1969, p. 80'),
                    ('R-56322','Schwartz, 1968, p. 250'),('R-54256','Brown, 1956, p. 13'),
                    ('R-18543','Loveridge, 1920, p. 135'),('A-24089','Netting & Mittleman, 1938, CM 14187')]:
        cite('har'+num[2:],'Museum of Comparative Zoology, Harvard University. MCZbase, Herpetology '+num+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+num,'Paratype citation and event. '+loc)
    for key,doi,entry in [('jh99','1565535','Wilson, Vaughan & Dixon (1999). Another new species of Tantilla of the taeniata group from Chiapas, Mexico'),
                          ('jh77','1563292','Schwartz & Thomas (1977). Two new species of Sphaerodactylus from Hispaniola'),
                          ('jh69','1563226','Schwartz (1969). Two new subspecies of Leiocephalus from Hispaniola')]:
        cite(key,entry+'. Journal of Herpetology.','https://doi.org/10.2307/'+doi,'Crossref journal metadata, author list and date of issue')
    cite('nr38','Netting & Mittleman (1938). Description of Plethodon richmondi, a new salamander from West Virginia and Ohio. Annals of the Carnegie Museum 27, 287–293.',
         'https://archive.org/details/annalsofcar2719381939carn/page/290/mode/1up','pp. 288–290, plate XXX, fig. 1')
    cite('lin21','Linares-Vargas et al. (2021). The status of the anomalepidid snake Liotyphlops albirostris and the revalidation of three taxa based on morphology and ecological niche models. The Anatomical Record 304, 2264–2278.',
         'https://doi.org/10.1002/ar.24730','Materials and methods, asterisks and osteology. Referred material under bondensis bondensis, albirostris and caracasensis')
    cite('pem','Port Elizabeth Museum. Herpetology type specimens.','https://www.bayworld.co.za/pemherptypes','Lygodactylus capensis mossambica, PEM R16092 and account of dispersal')

def names(add,refs,NO,PRO,HOLD):
    add('PLETHODON ELECTROMORPHUS',126,NO,'SSAR and Frost recognize the northern ravine salamander separately from richmondi. Multiple paratypes of the latter carry this later determination. Their historic role survives the split.',
        'Retain the recorded name at group level. Check genetic vouchers and diagnostic evidence, particularly where cinereus hybridization is possible.',refs('ss p. 18','em','rich','tighe p. 50, remarks under richmondi'),'Highton, 1999')
    add('LIOTYPHLOPS ALBIROSTRIS',9,HOLD,'The old synonymy spans material now separated as bondensis. The revision refers specific Colombian, Panamanian and Venezuelan vouchers to different taxa.',
        'Compare head scales and confirm the numbers behind the published images. Restrict any change to a specimen independently supported by its type or voucher evidence.',refs('asa7','asb7','lin21','ipt'),
        alternative='The Reptile Database accepts bondensis while treating the separation of caracasensis from albirostris as provisional. The later CM file retains albirostris throughout.')
    add('PHYSALAEMUS CUVIERI',68,PRO,'The current classification includes Leiuperinae in Leptodactylidae. This family comparison holds across the unresolved cuvieri complex.',
        'Do not narrow the species on country alone. A poorly defined original locality and unresolved lineages limit the comparison. Check diagnostic and call evidence.',refs('asc7'),'Fitzinger, 1826','Physalaemus cuvieri',{'Family':'Leptodactylidae'})
    add('LYGODACTYLUS CAPENSIS GROTEI',1,PRO,'Grotei has species rank in the current checklist. The historical mossambica of this series falls in its synonymy. The later CM name agrees.',
        'Verify the transferred tag before settling the type role.',refs('asmo7','pem','ipt'),'Sternfeld, 1911','Lygodactylus grotei',{'Species':'grotei','Subspecies':'No separate subspecies'},history='Lygodactylus capensis mossambica Loveridge, 1920')
    add('BRACHYMELES BOULENGERI TAYLORI',1,PRO,'The account traces taylori from gracilis through boulengeri to an independent species. CM 9.3 agrees. The Stanford number supports the link to the historical series.',
        'Match the original tag and digit and scale characters against other Philippine species.',refs('ast7','cm p. 251','ipt'),'Brown, 1956','Brachymeles taylori',{'Species':'taylori','Subspecies':'No separate subspecies'},history='Brachymeles gracilis taylori Brown, 1956')
    add('RHACOPHORUS PARDALIS',2,NO,'Frost retains the recorded combination and includes Philippine material in its range. The duplicated numbers concern separate nominal taxa.',
        'Inspect Taylor’s tags and compare the webbing and coloration before a finer identification.',refs('asp7','ipt'),'Günther, 1858')
    add('RANA CHOSENICA',2,PRO,'Frost and CM 9.3 recognize the Korean taxon in Pelophylax. The adjectival ending changes with the genus.',
        'Verify these vouchers using morphological and lineage evidence in the area of possible introgression.',refs('aspc7','ipt'),'(Okada, 1931)','Pelophylax chosenicus',{'Genus':'Pelophylax','Species':'chosenicus'},
        alternative='Zhou et al. (2023) place chosenicus under plancyi. Frost reports that Borzée (2024) retained both and interpreted intergradation as introgression.',
        history='Rana nigromaculata chosenica Okada, 1931')

def cases(item,refs,out,numbers):
    from evidence import opinion,PRO
    def more(c,text,*src):
        out[str(c)]['text']+=' '+text
        out[str(c)]['refs'].update(refs(*src))
    more(40637,'Harvard cites R-56322 with its separate 1955 collection, which cannot settle the sex or date for CM 40637.','har56322')
    more('S5724','Schmidt pairs 5724 with 5932 in the January 1931 series. The second gecko is an earlier collection from the same camp.','angola p. 4, account 5')
    item('S5932','Comparison only','Schmidt lists this gecko with 5724. The 8 January date distinguishes it from the later type citation for 10 January. CM reports exchange to the Field Museum in 1933 and zero remaining. Trace its receiving number separately.',refs('angola p. 4, account 5','nzing','ipt'),related='S5724')
    for c,role,other in [(3304,'holotype',84521),(3305,'paratype',84522)]:
        item(c,'Number collision',f'The old number for a ligayae {role} now occurs on a different tree frog. The Taylor record from April 1913 differs from Lednicky’s Palawan series. The renumbering points to CM {other}.',refs('cm p. 247','t20 p. 350','ipt'),related=other)
    more(3306,'The same numeral under Rana philippinensis belongs to the separate record now catalogued as 84523.','cm pp. 245–249, Chaperina and Rana')
    item('34854','Catalogue conflict','McCoy and Richmond print 34954. Their SU 18597 matches the Stanford number on 34854, with the same Negros collecting party and February–March 1955 interval. Harvard confirms a separate Brown paratype. Verify the transfer ledger and Breviora list.',refs('cm p. 251','ast7','har54256','ipt'),'Brachymeles gracilis taylori Brown, 1956','34954')
    item('34954','Number collision','The printed number in the Brachymeles list leads to a Korean frog collected by Linhart in 1956. SBL 396 excludes the Philippine skink with the Stanford number.',refs('cm p. 251','aspc7','ipt'),related='34854')
    item('S4346','Paratype evidence','The printed gecko number matches the female with Loveridge and 11 July 1918. CM notes a Harvard exchange. Harvard and Port Elizabeth document other members of this series. Check the transfer number and original designation in view of mixed syntype and paratype terminology.',refs('cm p. 254','asmo7','har18543','pem','ipt'),'Lygodactylus capensis mossambica Loveridge, 1920','4346')
    item('4346','Type conflict','This is Steinbach’s Bolivian frog of October 1922. The 1966 entry under the same digits names a Mozambican gecko collected in 1918. CM 9.3 leaves the frog’s type field blank. No nominal species for the frog’s paratype flag has been established. Check the original register.',refs('cm p. 254','asc7','ipt'),related='S4346')


    def bond(basis,level):
        return opinion(PRO,basis,'Confirm the historical label and the modern head-scale interpretation before any catalogue action.',refs('lin21','asb7','ipt'),'(Griffin, 1916)','Liotyphlops bondensis',{'Species':'bondensis'},
                       alternative='The later museum file retains albirostris. The proposal follows the revalidation and stops at species.',confidence=level,history='Helminthophis bondensis Griffin, 1916')
    item('R216','Type conflict','Griffin designates a male, Ophidia 216, from Smith in May. All 22 scale rows, 4 mm diameter, 180 mm total and 2 mm tail agree. The 1966 catalogue and CM 9.3 call it holotype. Both cite 1915 but the issue appeared in 1916. The baseline says paratype, records zero and notes the specimen missing in 2014. Confirm the inventory independently.',
         refs('griff pp. 165–166, type and measurements','vol7','cm p. 259','lin21','asb7','ipt'),'Helminthophis bondensis Griffin, 1916',
         specific=bond('The type fixes the application of bondensis. The revision restores it in Liotyphlops and lists CM 216 without marking it as reexamined.','High'))
    item(39565,'Voucher conflict','Linares-Vargas et al. explicitly mark CM 39565 as examined under the nominate form of bondensis. The locality agrees with the Colombian specimen with field number 166. Their osteology methods mention 44656, which leads to a different genus in CM. Verify the skull figure and its source separately.',
         refs('lin21','asb7','ipt'),related='R216',specific=bond('The examined voucher list identifies this number and locality independently of the ambiguous reference to skeletal material.','Moderate'))
    item(39566,'Comparison only','The same collecting event has field number 167. The revision specifically lists 39565. Check the second animal independently for the rostral and frontal characters.',refs('lin21','ipt'),related=39565)
    for c in (44652,44653):
        item(c,'Voucher evidence','The revision refers this exact Herrera number to albirostris without its examination mark. Both Panamanian records carry SDB 329 and 10 August 1960. Trace the two tags before matching photographs.',refs('lin21','asa7','ipt'),related=89305-c)
    item('S7345','Locality conflict','The revision refers 7345 under caracasensis without a review mark. The Venezuelan S record cites the earlier revision but its city differs from the published grouping. Check the prefix and label before using this referral.',refs('lin21','asa7','ipt'))
    item(90256,'Voucher evidence','The revision discusses this Venezuelan number in comparing the prefrontal and rostral scales and refers it to caracasensis without marking it as reviewed. Confirm the Hahn tag and character interpretation.',refs('lin21','asa7','ipt'))
    for c,note in [(90257,'A second Hahn record shares the site of 90256.'),(90818,'This Venezuelan record is from a separate 1974 event.')]:
        item(c,'Comparison only',note+' The published list under caracasensis does not name this number. Compare the head scales independently.',refs('lin21','asa7','ipt'),related=90256)

    series='Plethodon richmondi Netting & Mittleman, 1938'
    def par(c,text,kind='Paratype evidence',extra=()):
        item(c,kind,text,refs('nr38','tighe p. 50, richmondi, other type material and remarks','cm p. 242','ipt',*extra),series,14189)
    more(14189,'The original describes an adult male of 102 mm with 21 costal grooves. NDR 657 recurs among the paratypes.','nr38','tighe p. 50, richmondi')
    par(14101,'The original page explicitly lists 14101 in Wayne County. The direction and distance match Richmond’s 27 April 1938 record. Tighe repeats this number. It is absent from the 1966 list and both CM status fields are empty. Check the original tag and later disposition.','Unflagged paratype')
    for c in numbers('5278-5279 5285 5294-5296 5303-5308 5985-5986 8775'):
        detail={
            5285:'The four animals match the printed a–c and f. CM gives four field numbers. Preserve one lot.',
            5294:'Plate XXX, fig. 1 identifies an adult female. CM reports a sectioned testis, and the later file says male. Compare MGN 3039 with the photograph and separate slide.',
            5295:'The 1939 Chicago gift explains the zero count. Tighe traces the specimen to CA 7817.',
            5296:'The 1939 gift to Klauber left zero in CM. Tighe traces it to SDNHM 32680.',
            5303:'The record mentions a sectioned testis and separate slides. Retain the link to MGN 3070.',
            5985:'The paper lists a and b. The present record has one animal and MGN 3958. Trace the second tag before assigning either suffix.',
            5986:'The 14 June 1932 record is separate from the lettered 5985 entry.',
            8775:'The June 1933 record has a two-day collecting interval.'
        }.get(c,'The CM event is '+('14' if c<=5279 else '18')+' June 1931.')
        kind={5294:'Sex conflict',5985:'Count conflict',5295:'Transfer evidence',5296:'Transfer evidence'}.get(c,'Paratype evidence')
        par(c,'The original lists this Wheeling number under richmondi. '+detail+' Its later allocation to electromorphus is distinct from that type role.',kind,('em',))
    for c,detail in {
        5599:'The initial list gives only the county. Martin and the June–July 1931 interval agree with the later catalogue.',
        6079:'Richmond and the 28 October 1932 event agree with the later catalogue. Compare separately with 14101 from the same county.',
        6097:'The original locality and Zucchero credit in the catalogue agree. The historical date is approximate.',
        7515:'Neill’s 1934 entry agrees with the first year of the two records grouped in the catalogue.',
        9773:'Neill’s 1935 entry agrees with the second year of the two records grouped in the catalogue.',
        11256:'Brooks and Lewis and the August 1936 interval agree with the catalogue.',
        14072:'The original place agrees with Boggess’s 1938 entry. The number is absent from the 1966 account.',
        14136:'The original gives a different town and bearing from Richmond’s March 1938 record. Check the field notes and original ledger.'
    }.items():
        par(c,'The 1938 series and Tighe include this number. '+detail,'Locality conflict' if c==14136 else 'Paratype evidence')
    for c in range(14102,14105):
        par(c,'The Lawrence County series includes this Ohio number. Richmond and 26 April 1938 agree. The distance from the boundary differs tenfold between CM and the 1966 list. Verify the decimal against the field entry.','Locality conflict',('em',))
    for c,destination in enumerate(['FMNH 92809 via Bishop','ANSP 23055 via Dunn','FMNH 33900','UMMZ 86162','CAS-SU (Amp) 4459 via Stanford','MCZ A-24089','USNM 108549'],14182):
        detail={14187:' Harvard explicitly cites the former CM number and matching date.',14188:' Tighe reports USNM registration on 1 November 1939.'}.get(c,'')
        par(c,'The original paratype shares the 15 October 1938 NDR 657 event. CM records a 1939 gift and zero remaining. Tighe traces it to '+destination+'.'+detail,'Transfer evidence',('har24089',) if c==14187 else ())
    for c in range(14190,14216):
        detail={14212:' The original describes this juvenile at 23 mm, including an 8 mm tail. The export leaves stage blank.',
                14213:' CM mentions a photograph by Brownell. Trace the image separately.',
                14214:' CM gives a separate 10 November preparation date.',
                14215:' CM gives a separate 10 November preparation date.'}.get(c,'')
        par(c,'Both published lists include this number. Richmond and Green, 15 October 1938 and NDR 657 match the holotype event. The field number is shared across the series.'+detail)
    par(14258,'The original counts 43 animals. The 1966 publication lists 40 and CM now gives 39. Tighe traces two to UIMNH 57321–57322. CM describes four transfers in prose but names five lettered components. Reconcile these against the lot cards.','Count conflict')
    for c in range(14264,14269):
        par(c,'The original and catalogue agree on this number. Richmond’s record is dated 31 October 1938. '+('All three counts agree on eleven animals in the lot.' if c==14264 else 'This single record is separate from the eleven-animal lot.'))
    par(14271,'The original series extends to 14281. This number is retained in the 1966 account and agrees with Richmond’s 9 November 1938 event.')
    for c in range(14272,14282):
        par(c,'The original includes this number. CM reports a 1938 gift to Richmond and Green and zero remaining. Tighe could not locate the transferred animals. Trace the receiving inventory.','Transfer to check')
    for c in (34063,34064):
        item(c,'Paratype evidence','McCoy and Richmond list this Virginia number with Auffenberg and Grobman on 30 August 1951. Tighe confirms the popei series, with UF 8226 as holotype. This nominal subspecies is now included within richmondi.',refs('tighe pp. 50–51, popei','cm p. 242','rich','ipt'),'Plethodon richmondi popei Highton & Grobman, 1956')

