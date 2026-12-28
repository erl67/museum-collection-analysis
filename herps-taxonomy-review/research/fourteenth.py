"""Type series across exchanges. All assertions refer to catalogue records.
Compare the two CM releases privately before composing public notes.
"""
from contextlib import closing
from functools import lru_cache
import json, sqlite3
from seventh import accounts
from supplement import BASE, index
R='https://reptile-database.reptarium.cz/'
SPECIAL=["Erythrolamprus/williamsi","Pseuderemias/savagei","Caraiba/andreae","Thamnophis/validus","Epictia/tenella","Parvoscincus/decipiens","Tropidophorus/misaminius","Bipes/canaliculatus","Lankascincus/taylori","Cyclocorus/nuchalis"]
MCZ={48773:'Original CM 1363, paratype and exchange ledger',48774:'Original CM 4891, paratype, date and exchange ledger',
     20144:'Collector code R975, ledger, identification and verbatim geography',
     20145:'Collector code R974, ledger, locality and questioned type status',
     11092:'Holotype and collecting year',51329:'Holotype and original name',
     71844:'Holotype and date',29677:'Amphibian holotype and original name'}
def sources(cite):
    recipients(cite)
    accounts(cite,{'h14'+p.split('/')[1]:R+p for p in SPECIAL})
    accounts(cite,{'h14bol':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Phyllomedusidae/Phyllomedusa/Phyllomedusa-boliviana'})
    for n,loc in MCZ.items():
        ident=('A-' if n==29677 else 'R-')+str(n)
        cite('hm14'+str(n),'Harvard Museum of Comparative Zoology. MCZbase, Herpetology '+ident+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+ident,loc)
    cite('gans14','Laurent, R. F. & C. Gans (1965). III. Lizards. In Gans, Laurent & Pandit, Notes on the herpetology of the Somali Republic. Annales du Musée Royal de l’Afrique Centrale, Zoologie 134.',
         'https://carlgans.org/wp-content/uploads/2019/08/notes_herp_somali_republic_part1.pdf','Part III byline and pp. 39–40, original diagnosis, female type and CM 38794–803')
    cite('shre14','Shreve, B. (1959). A new Phyllomedusa from Bolivia. Breviora 113, 1–4.',
         'https://www.biodiversitylibrary.org/part/47','p. 1, statement of allocation and complete type series')
    cite('gro14','Grobman, A. (1984). Scutellation variation in Opheodrys aestivus. Bulletin of the Florida State Museum, Biological Sciences 29, 153–170.',
         'https://doi.org/10.58782/flmnh.zosb5011','pp. 164–166, type series of carinatus and conanti')
    cite('ro14','Roze, J. A. (1958). A new species of the genus Urotheca (Serpentes, Colubridae) from Venezuela. Breviora 88, 1–5.',
         'https://www.biodiversitylibrary.org/part/23','pp. 1–2, type and three paratypes listed by repository')
    cite('wal14','Wallach, V. (2016). Morphological review and taxonomic status of the Epictia phenops species group of Mesoamerica. Mesoamerican Herpetology 3, 216–374.',
         'https://web.corral.tacc.utexas.edu/UAF/arctos/mediaUploads/20170607/wallach_epictia_paper_2016.pdf','Indexed text of the columbi and tenella accounts, PDF pp. 23 and 116, material and exchange numbers')
    cite('lan14','Lancini Villalaz, A. R. Crotalus vegrandis Klauber, redescripción y distribución. Instituto Butantan, Biblioteca Digital.',
         'https://bibliotecadigital.butantan.gov.br/arquivos/61/PDF/9.pdf','Indexed text, PDF p. 2, redescription, fig. 1 and the account of the female paratype')
    cite('sk14','Kanishka, A. S., A. D. Danushka & A. A. T. Amarasinghe (2020). A new species of Lankascincus with an overview of the L. gansi group. Taprobanica 9(1).',
         'https://www.thasun.info/~file/78_thasun_amarasinghe_new_species_lankascincus_sameerai-7edc8-3546_328.pdf?b4116753--=',
         'PDF pp. 4–5 and 18, account of gansi, diagnostic scales, comparative sampling and limitations')
    cite('lac14','DGHT, AG Lacertiden. Pseuderemias savagei.','https://lacertilia.de/AS/Taxon.php?Genus=41&Species=353','Species account and two-author attribution')

@lru_cache(None)
def record(c):
    with closing(sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        cols=[json.loads(db.execute('select v from meta where k=?',(k,)).fetchone()[0]) for k in ('verbatim','later')]
        t=db.execute('select typ,verbatim,raw from records join later on sid=exact_sid where records.cat=?',(str(c),)).fetchall()
        assert len(t)==1,c
        typ,a,b=t[0]
        v,p=[dict(zip(k,row.split('\t'))) for k,row in zip(cols,(a,b))]
        assert v['catalogNumber']==p['catalogNumber']==str(c) and v['occurrenceID']==p['occurrenceID'],c
        return typ,v,p

def names(register,refs,NO,PRO,HOLD):
    def add(label,*args,**kwargs):
        register(label.upper(),*args,**kwargs)
    add('Cyclocorus nuchalis taylori',12,PRO,'Leviton distinguished the southern population under nuchalis. The reptile account retains that subspecies in Cyclocoridae.',
        'CM 9.3 uses Lamprophiidae. The proposed family comparison does not confer type status on R2416 or resolve the separate R2291 problem.',
        refs('lev pp. 531–533, taylori','h14nuchalis','ann51 p. 329','ipt'),'Leviton, 1967','Cyclocorus nuchalis taylori',{'Family':'Cyclocoridae'})
    add('Pseuderemias savagei',10,NO,'The account lists the historical mucronata combination and accepts species rank. The lizard chapter names Laurent and Gans as its authors. This agrees with CM and the specialist lacertid list.',
        'The reptile database credits all three volume authors. Retain the chapter byline for this comparison. Check dorsal and ventral counts where an individual is disputed.',
        refs('gans14','h14savagei','lac14','ann51 p. 325','ipt'),'(Laurent & Gans, 1965)',history='Eremias savagei')
    add('Antillophis andreai nebulatus',16,PRO,'The species account uses Caraiba and restores andreae from Liophis andreae. It retains Barbour’s island form as a subspecies.',
        'The account gives a different page for nebulatus. The printed description is on p. 305. Check lateral pigment against the type, allowing for darkening in formalin.',
        refs('bar pp. 305–306 and plate XXVIII','h14andreae','hm1411092','cm p. 260','ipt'),'(Barbour, 1916)','Caraiba andreae nebulatus',{'Genus':'Caraiba','Species':'andreae'},history='Leimadophis nebulatus')
    add('Nerodia valida isabelleae',8,PRO,'The current account uses Thamnophis validus and retains Conant’s isabelleae. The CM catalogue also uses the longer ending and 1953. The later export uses isabellae and 1952.',
        'Preserve the original subspecific spelling. Inspect the separate, publication date and any corrected proof before changing the historical citation.',
        refs('h14validus','cm p. 262','ipt'),'(Conant, 1953)','Thamnophis validus isabelleae',{'Genus':'Thamnophis','Species':'validus'},history='Natrix valida isabelleae')
    add('Leptotyphlops tenellus',9,PRO,'Both Wallach and the current reptile account use Epictia tenella for Klauber’s name. The change of ending accompanies the genus transfer.',
        'Keep this as a nomenclatural comparison. The account questions the boundary with albifrons. Check scale counts and provenance, especially the separate Suriname material.',
        refs('wal14','h14tenella','cm p. 261','ipt'),'(Klauber, 1939)','Epictia tenella',{'Genus':'Epictia','Species':'tenella'},alternative='Older synonymy with albifrons remains a species-limit question.',history='Leptotyphlops tenella')
    add('Sphenomorphus decipiens',18,HOLD,'The current Parvoscincus account lists curtirostris in synonymy but restricts decipiens to Luzon and discusses possible recognition of curtirostris on Mindanao. Both islands occur here.',
        'Separate Taylor’s series and compare preanals, scale rows and measurements with the Luzon types. Resolve the two exchanges from tags. Moving every specimen to a single modern species would prejudge that work.',
        refs('pj12 pp. 101–103','h14decipiens','hm1420144','hm1420145','cm p. 256','ipt'),alternative='Parvoscincus decipiens in the narrow sense versus the unresolved Mindanao population.')
    add('Tropidophorus misaminius',10,NO,'The reptile account places Taylor’s 1915 rivularis under Stejneger’s earlier misaminius. The accepted binomial matches the CM determination.',
        'Check the interparietals and small scales over the labials. A common locality cannot assign every July animal to the type series.',
        refs('pj12 pp. 106–107, plate I','h14misaminius','cm p. 257','ipt'),'Stejneger, 1908')
    add('Bipes canaliculatus multiannulatus',4,HOLD,'CM uses multiannulatus. The reptile account places it under B. canaliculatus and dates it to 1966 following Gans. The CM catalogues cite 1964 and disagree on the volume.',
        'Inspect the original issue, ENCB 1315 and Lorenzo’s field-number list. Check annulation against the proposed race before dropping the name.',
        refs('ann51 p. 322','h14canaliculatus','ipt'),alternative='Undivided Bipes canaliculatus versus the historical subspecies.')
    add('Phyllomedusa boliviana',3,PRO,'Frost follows Cannatella’s synonymy of pailona with boliviana and places the leaf frogs in Phyllomedusidae. The species determination already reflects the synonymy.',
        'The family proposal leaves Shreve’s type associations intact. Check the transfer separately.',
        refs('shre14','h14bol','cm p. 247','ipt'),'Boulenger, 1902','Phyllomedusa boliviana',{'Family':'Phyllomedusidae'})
    for genus in ('Urotheca','Liophis'):
        add(genus+' williamsi',1,PRO,'Roze described this snake in Urotheca. The reptile account traces the intervening Liophis usage and places it in Erythrolamprus. Both Holt numbers have distinct published entries.',
            'Check the corresponding repository tag against the collecting day. The two paratypes were taken a month apart.',
            refs('ro14','h14williamsi','cm p. 264','ipt'),'(Roze, 1958)','Erythrolamprus williamsi',{'Genus':'Erythrolamprus'},history='Urotheca williamsi')
    add('Lankascincus taylori',3,NO,'The specialist account retains Greer’s species and lists CM among the depositories. Its single primary temporal contrasts with the two in the revised gansi diagnosis.',
        'Confirm the original number list and temporal shields. The account supplies no individual CM numbers.',
        refs('h14taylori','sk14','ipt'),'Greer, 1991')
    add('Opheodrys aestivus carinatus',1,PRO,'Grobman described carinatus with the Florida voucher in its series. The current SSAR list and reptile account treat aestivus without that subdivision.',
        'Retain carinatus in the designation history. Check keeling and ventral counts against the original diagnosis.',
        refs('gro14','ss p. 48, Opheodrys','repOpheodrysaestivus','ipt'),'(Linnaeus, 1766)','Opheodrys aestivus',{'Subspecies':'No separate subspecies'})


def cases(item,refs,numbers,out):
    cat=index()
    def one(c,kind,orig,detail,*src):
        typ,v,p=record(c)
        assert typ=='paratype' and p['typeStatus'].lower().startswith('paratype'),c
        zero=v['individualCount']=='0'
        assert (v['individualCount'],v['preparations']) in [('1','whole animal in alcohol'),('0','')],c
        assert zero==('EXCHANGED' in v['occurrenceRemarks'] or 'MISSING' in v['occurrenceRemarks']),c
        if str(c) in cat:
            _,role,page=cat[str(c)]
            assert role==typ and not zero and any(s.startswith(f'ann51 p. {page}') for s in src),c
        if not zero and v['fieldNumber']:
            detail+=f" CM gives the field entry {v['fieldNumber']}."
        if zero:detail+=' CM records zero remaining.'
        item(c,kind,detail,refs(*src,'ipt'),orig)
    ok='Paratype evidence'
    tr='Transfer to check'
    match='Transfer documented'
    issue='Type conflict'
    pending='Paratype to check'
    one('S7371',match,'Urotheca williamsi Roze, 1958',
        'CM records a 1945 exchange as USNM 121206. Roze lists that number as a male paratype with Holt and 30 March 1929, agreeing with EGH 181. The designation followed the transfer. Do not count the two identifiers as separate animals.',
        'ro14','h14williamsi','hm1451329','cm p. 264')
    one('S7393',ok,'Urotheca williamsi Roze, 1958',
        'Roze lists CM 7393, a male taken by Holt on 30 April 1929. CM’s station and the 1966 list agree. The March animal appears separately under USNM 121206. The earlier Roze determination predates publication.',
        'ro14','h14williamsi','cm p. 264')
    for n in range(38794,38804):
        ex=n==38800
        note='The 1982 list omits this number. CM records a 1965 exchange to H. M. Smith at Illinois. Trace the receiving number.' if ex else 'The 1982 catalogue independently includes this number.'
        one(n,tr if ex else ok,'Eremias savagei Laurent & Gans, 1965',
            f'Laurent and Gans include {n} in CM 38794–803 under 23 August 1961. Gans, the year and the station agree. CM supplies no day or sex. MCZ 71844 is a female from 20 August. '+note,
            'gans14','hm1471844','ann51 p. 325','h14savagei')
    for n in (36278,36279,36280):
        ex=n==36280
        note='CM leaves sex blank and records an exchange to W. C. A. Bokermann. The 1966 list stops at 36279. Look for his original receipt and any later renumbering.' if ex else 'CM records a male and Cannatella’s 1983 determination. McCoy and Richmond list the number.'
        one(n,tr if ex else ok,'Phyllomedusa pailona Shreve, 1959',
            f'Shreve explicitly includes CM {n} among three adult males with the data of MCZ 29677. Gans, Pereira, the station and 5 March 1954 agree. '+note,
            'shre14','cm p. 247','h14bol','hm1429677')
    for n in [*range(302,309),1535]:
        ex={302:'CM reports transfer to the Field Museum on 1 August 1935.',308:'CM records a 1965 exchange to H. M. Smith at Illinois.'}.get(n)
        months='May 1910' if n==1535 else 'May 1912 to June 1913'
        note=ex+' The 1966 list omits this number. Check the receiving register.' if ex else 'The 1966 list includes this number and agrees on the collecting interval.'
        one('R'+str(n),tr if ex else ok,'Leimadophis nebulatus Barbour, 1916',
            f'Barbour gives Carnegie 302–308 and 1535 and credits Link. CM R{n} has Link and {months}. This event is separate from MCZ 11092 in 1915. '+note,
            'bar pp. 305–306','cm p. 260','hm1411092','h14andreae')
    for n in range(29650,29658):
        ex=n==29656
        note='CM reports exchange to H. M. Smith at Illinois in 1965. The catalogue skips 29656. Obtain the 1953 list and the Illinois number before confirming inclusion.' if ex else f'McCoy and Richmond include {n}, with the same collector, period and station. Check Conant’s printed numbers and scale table.'
        one(n,tr if ex else ok,'Natrix valida isabelleae Conant, 1953',
            'The CM note spans December 1950 to January 1951 for Silverman, although only 1950 is indexed. '+note+' The later CM citation differs by a year.',
            'cm p. 262','h14validus')
    for n in [1360,1361,1362,1363,4888,4889,4890,4891,4892,4893]:
        cb=n<4000
        c=('R' if cb else 'S')+str(n)
        _,v,_=record(c)
        src=['wal14','cm p. 261','repEpictiacolumbi' if cb else 'h14tenella']
        a=f'Wallach lists the Worthington series from 1909, matching R{n} and the CM island.' if cb else f"Netting, the station and {int(v['eventDate'][-2:])} September 1927 agree with Wallach’s series."
        b={1361:'Wallach equates R1361 with SDSNH 32760 on 31 August 1939. CM names Klauber and the same year. Verify the receiving ledger for current disposition.',
           1363:'MCZ R-48773 explicitly carries CM 1363, the same year of collection, a Carnegie exchange and the paratype citation. The CM exchange date is 4 May 1945.',
           4890:'Wallach explicitly equates S4890 with SDSNH 32761, exchanged on 31 August 1939. He also repeats the old number in the list. Treat this as one individual. CM names Klauber.',
           4891:'MCZ R-48774 carries CM 4891, the same collecting date and Carnegie exchange. CM dates transfer to 4 May 1945, Wallach to 8 May. Check the shipping and receipt dates separately.'}.get(n)
        if n in (1363,4891):src.append('hm1448773' if cb else 'hm1448774')
        one(c,'Transfer date conflict' if n==4891 else match if b else ok,
            'Leptotyphlops '+('columbi' if cb else 'tenella')+' Klauber, 1939',a+' '+(b or f'McCoy and Richmond list {n} as a retained paratype. Check the original Klauber list against the tag.'),*src)
    out['R1364']['refs'].update(refs('wal14'))
    out['R1364']['text']='McCoy and Richmond give Worthington and 1909. Wallach identifies R1364 as the 183 mm holotype and separately accounts for all four paratypes including the two exchanges. Check the original measurement against the tag.'
    for n in (33513,33514,33516,33517,33518):
        b={33516:'CM records a transfer to Haas at Hebrew University on 11 April 1961.',33518:'CM records an exchange to the California Academy on 17 October 1962.'}.get(n)
        one(n,tr if b else ok,'Scincus richmondi Haas, 1961',
            f'Haas enumerates {n} among five associated specimens. Mathews and April 1954 agree. The combined three males, female and juvenile cannot be assigned by catalogue order. '+(b+' Trace the recipient number. The 1966 list omits it.' if b else 'The 1966 list includes it. Compare the prefrontals and scale rows before resolving philbyi versus mitranus.'),
            'haas p. 24, holotype and paratypes','cm p. 255','repScincusmitranus')
    one(17385,tr,'Crotalus vegrandis Klauber, 1941',
        'Lancini Villalaz reports the juvenile female paratype as 17385 in Klauber’s collection. Beatty and 1939 agree. CM reports the November 1941 exchange. The later CM citation to 1930 predates collection. Check the receiving number and Klauber’s original p. 334.',
        'lan14','cm p. 258','repCrotalusvegrandis')
    for n in range(45933,45937):
        ex=n==45933
        b='CM records the 1968 transfer to Colorado. The supplement starts at 45934. Check the missing number against the original list and Colorado register.' if ex else f'The supplement explicitly includes {n}. Verify the date of publication and the printed field list.'
        one(n,tr if ex else ok,'Bipes canaliculatus multiannulatus Álvarez',
            'Lorenzo and May 1964 fit the published account of the collecting party and year for ENCB 1315. '+b+(' The tag to trace is JLL 7.' if ex else ''),
            'ann51 p. 322','h14canaliculatus')

    for n in numbers('2289-2290 2292-2300'):
        one('R'+str(n),ok,'Cyclocorus nuchalis taylori Leviton, 1967',
            f'Leviton includes Carnegie {n} in 2289–2300. The supplement retains R{n} but omits intervening R2291. Taylor’s station agrees. CM brackets collection in 1912–1913. The holotype is CAS 15242 from a different collector and year.',
            'lev p. 532, taylori','ann51 p. 329','h14nuchalis')
    out['R2291'].update(kind='Type conflict',original='Cyclocorus nuchalis taylori Leviton, 1967, disputed inclusion',
        text='Leviton’s 2 December 1965 annotation assigns this specimen to lineatus alcalai, questions the station and denies paratype status. The later printed range for the different name nuchalis taylori includes CM 2291. His alcalai list omits it. The 1982 supplement explicitly breaks the taylori range at R2291. Inspect the tag and prepublication loan list before crediting either name.',
        refs=refs('lev pp. 529–530 and 532, both lists','ann51 p. 329','h14nuchalis','cyclR','ipt'))
    item('R2416','Voucher comparison','Taylor and the same station are consistent with the series. Leviton’s 1965 determination is recorded here. Neither his printed list nor the 1982 supplement includes 2416. Keep it separate from R2289–2300.',
        refs('lev p. 532','ann51 p. 329','h14nuchalis','ipt'))
    for n in range(2251,2257):
        obs='Taylor names Bureau of Science 1695 and mentions further specimens from the type station without enumerating CM numbers.'
        a='The 1966 list names this animal. Its event on 8 September 1912 agrees with the type.' if n<2253 else 'The 1913 lake event differs from the described station. '
        if n in [2253,2254]:
            a+='CM records a 17 February 1925 exchange. Harvard R-20144 and R-20145 carry R975 and R974 and cite Carnegie. Harvard questions the latter’s locality. Both CM tag fields are empty. Resolve the pair from the exchange sheet, without assigning them in numerical order.'
        elif n>2254:
            a+='McCoy and Richmond include this number. Establish whether Taylor had the lake series in the original description.'
        one('P'+str(n),ok if n<2253 else issue,'Sphenomorphus curtirostris Taylor, 1915',obs+' '+a,
            'pj12 pp. 101–103','cm p. 256','hm1420144','hm1420145','h14decipiens')
    for n in range(2403,2408):
        gap=n==2404
        a='CM reports the specimen missing in 1967. McCoy and Richmond already skipped 2404 in 1966. Verify inventory dates, the original tag and the reason for omission.' if gap else f'The 1966 list explicitly includes CM {n}.'
        one('P'+str(n),issue if gap else ok,'Tropidophorus rivularis Taylor, 1915',
            'Taylor identifies Bureau of Science 1780 from June 1912 and describes a large series of young and adults without CM numbers. The CM stream habitat fits but its July date differs from the holotype. '+a,
            'pj12 pp. 106–107, plate I','cm p. 257','h14misaminius')
    for n in [*numbers('27835-27838 27843-27846'),'R1878','S8218']:
        car=n=='S8218'
        if car:
            detail='Grobman lists CM 8218 as a male. The Florida station and offset agree despite spellings of the place. Clanton’s event was 20 January 1935. The holotype is AMNH 65637.'
        elif n=='R1878':
            detail='Grobman lists CM 1878 as a male from the second island. That island agrees with Phillips’s 20 January 1915 record. The R prefix matters here.'
        else:
            sex='female' if n<27840 else 'male'
            detail=f'Grobman lists CM {n} in the {sex} series from the type island. CM gives Conant and 28 April 1947, the event of CM 27847. November is the preparation date.'
        one(n,ok,'Opheodrys aestivus '+('carinatus' if car else 'conanti')+' Grobman, 1984',detail+' CM leaves sex open.',
            'gro14','repOpheodrysaestivus','ss p. 48, Opheodrys')
    out['27847']['text']='Grobman explicitly names CM 27847 as a male with 145 ventrals and 114 caudals. Conant, 28 April 1947 and the island agree. RC 783 and the November preparation date belong to the same record. CM leaves sex blank.'
    out['27847']['refs'].update(refs('gro14'))
    for n in numbers('67925-67931 67933-67940 89444 89453-89454 89457-89459'):
        _,v,p=record(n)
        tay=n>=89457
        name='Lankascincus '+('taylori' if tay else 'gansi')
        assert name.lower() in p['typeStatus'].lower()
        date='The collection date is absent.' if not v['eventDate'] else 'CM dates the collection to '+v['eventDate']+'.'
        if tay:
            b='A 1983 annotation calls this Greer’s species A. The specialist account lists CM among paratype holders. Check for one primary temporal.'
        else:
            if 67931<=n<=67937:b='The date, collector, station and shared field number also apply to holotype 67932. Only that number is the holotype.'
            elif 67926<=n<=67928:b='Three entries share the same field number one day before the holotype event. Check the separate tags.'
            elif 67929<=n<=67940:b='The March and April series includes the holotype but this field number differs from its 092513.'
            elif n==89453:b='The label lacks a specific station. Comparison by range is especially weak.'
            else:b='The event differs from the 24 March 1977 holotype event.'
            b+=' The revised account separates sameerai. Check the two primary temporals and other diagnostic scales.'
        one(n,pending,name+' Greer, 1991',date+' '+b+' The two CM exports agree on the role. The numbered list in Greer remains to be verified.',
            'sk14','h14taylori' if tay else 'repLankascincusgansi')
    out['67932']['refs'].update(refs('sk14'))
    out['67932']['text']='The revision reports CM 67932 as an adult male of 34.0 mm snout to vent and marks it unexamined. Jayawickrama, date and station agree. Seven catalogue numbers share USNMFS 092513 including this one. The field code alone cannot identify the holotype.'

    reconcile(out,item,refs)

# The identifiers index the providers’ verbatim records, not GBIF's determinations.
ILL={57321:120565713,57322:120565714,57323:120545961,57324:120500054,
     57325:120577194,57326:120449960,57327:120449962,57328:120641154,
     57329:120641156,57330:120641161,57331:120385224,57332:120385227,
     57333:120379607,57334:120670300,57335:120531458,57336:120653351,
     57337:120579169,57338:120582112}
OTHER={
    'FMNH 22584':668588287,'CAS 93034':543684549,'HUJ 0000007920':5000896829,
    'SDNHM 34607':45014682,'UCM:Herp:35751':1061356534}
def key(k):return 'rec14'+str(k)
def recipients(cite):
    for label,i in [*((f'UIMNH {n}',k) for n,k in ILL.items()),*OTHER.items()]:
        data=json.loads((BASE/f'rece14{i}.json').read_bytes())
        d={k.split('/')[-1]:v for k,v in data.items()}
        assert str(data['key'])==str(i) and d['catalogNumber']==label.split()[-1]
        if label.startswith('UIMNH'):assert d['institutionCode']=='UIMNH' and not d.get('otherCatalogNumbers')
        if i==668588287:assert d['fieldNumber']=='302' and d['typeStatus']=='Paratype'
        if i==543684549:assert 'CM 33518' in d['occurrenceRemarks']
        if i==1061356534:assert 'CM 45933' in d['otherCatalogNumbers'] and 'no mention' in d['occurrenceRemarks']
        cite(key(i),label+'. Museum occurrence record, original fields supplied through GBIF.',
             f'https://www.gbif.org/occurrence/{i}/verbatim','Provider catalogue number, original determination, collector, date, status and remarks where supplied')

def reconcile(out,item,refs):
    def plus(c,src,txt,kind=None):
        r=out[str(c)]
        r['refs'].update(refs(*(key(n) for n in src)))
        r['text']+=' '+txt
        if kind:r['kind']=kind
    plus('R302',[668588287],'FMNH 22584 gives field number 302, Link, 1912, the original binomial and paratype status. Together with Barbour’s numbers and the directed exchange these support the mapping.','Transfer documented')
    out['R302']['text']=out['R302']['text'].replace(' Check the receiving register.','')
    plus(33518,[543684549],'CAS 93034 explicitly records exchange from CM 33518 and paratype of richmondi, catalogued as mitranus. The collector, month and locality agree.','Transfer documented')
    out['33518']['text']=out['33518']['text'].replace(' Trace the recipient number.','')
    plus(33516,[5000896829],'HUJ 0000007920 has richmondi in the original identification and agrees in collector, month and station. No CM number is given. Keep this as a candidate only.')
    plus(17385,[45014682],'SDNHM 34607 is a paratype from the same collector, station and year. That is strong circumstantial evidence, but the San Diego export lacks a CM number.')
    out['45933']['text']='UCM:Herp:35751 explicitly records CM 45933. Lorenzo, station and May 1964 agree. The Colorado ledger calls it a paratype. The recipient reports finding no mention in the description or related papers. The 1982 list begins at CM 45934. Check JLL 7 for an earlier number. CM records zero remaining.'
    plus(45933,[1061356534],'The exchange identity is secure. Series membership remains disputed.','Type conflict')
    item('P1894','Transfer date conflict','CM reports a 1965 exchange of Taylor’s specimen and zero remaining. UIMNH 57328 records the same historical species and collector but gives 21 December 1915, one day later. Check the tag before equating the numbers.',refs(key(ILL[57328]),'ipt'))
    pairs=[
        (14258,[57321,57322],'Both Illinois entries corroborate Tighe with Richmond and 22 October 1938. They do not identify which lettered animals were sent.'),
        (39879,[57323],'Wallace, Carr and 14 February 1933 agree. The recipient omits the field number.'),
        (36085,[57324],'The name, Allen and 1956 agree. A single receiving record is consistent with the reduction of this lot.'),
        (38800,[57325],'The name, Gans and 1961 agree. The original series includes this CM number.'),
        ('P2482',[57326,57327],'Both records give Taylor and 1912. They cannot be allocated individually to P2482 and P2505.'),
        ('P2505',[57326,57327],'Both records give Taylor and 1912. The order of the Illinois numbers cannot resolve this pair.'),
        ('P1770',[57329,57330],'Both name Taylor and divergens, but both give November 1952 against November 1916. Do not assign either number.'),
        ('P1773',[57329,57330],'Both name Taylor and divergens, but both give November 1952 against November 1916. Check both tags with P1770.'),
        ('R2772',[57331],'Steinbach and 1919 distinguish this lead from the 1922 exchange. The identification is only to species.'),
        ('R2922',[57332],'Steinbach and December 1922 distinguish this lead from the 1919 exchange. The identification is only to species.'),
        ('R308',[57333],'The name, Link and June 1913 fit the end of the interval.'),
        (32139,[57334],'Richmond and 27 May 1953 agree exactly. The recipient does not report the field number.'),
        ('R97',[57335],'Steinbach and the historical name agree. No collection date or measurements distinguish the animal.'),
        (29656,[57336],'Silverman and December 1950 fit the interval. The recipient uses isabellae and gives no type statement.'),
        ('R2610',[57337],'Taylor and 23 December 1915 fit the CM interval of 23–26 December.'),
        ('R2680',[57338],'Taylor and 1912 agree within the broad CM interval.')]
    for c,nn,note in pairs:
        plus(c,[ILL[n] for n in nn],'UIMNH '+' and '.join(map(str,nn))+'. '+note+(' No former CM number is present in the recipient export.' if c!=14258 else ''))

