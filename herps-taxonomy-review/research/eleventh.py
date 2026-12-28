"""Voucher comparisons from the Boulton expedition and Brussels exchanges.
Published ranges are independent of CM group membership. A candidate number
is never a join key across repositories. The two 1931 source stations are
compared privately. Only generalized event statements are rendered.
"""
import json, sqlite3
from seventh import accounts
from supplement import BASE
HARVARD={38383:5632,38384:5646,39723:5726,39724:5727,39725:5848,39726:5849,39728:5622,39729:5890,39730:5902,39731:5744,39732:5745}
ACCOUNTS={
    'ic11capensis':'https://reptile-database.reptarium.cz/Ichnotropis/capensis',
    'ge11punctatus':'https://reptile-database.reptarium.cz/Pachydactylus/punctatus',
    'ge11laevigatus':'https://reptile-database.reptarium.cz/Chondrodactylus/laevigatus',
    'ge11bibronii':'https://reptile-database.reptarium.cz/Chondrodactylus/bibronii',
    'ge11capensis':'https://reptile-database.reptarium.cz/Lygodactylus/capensis',
    'ge11barnardi':'https://reptile-database.reptarium.cz/Rhoptropus/barnardi',
    'ge11biporosus':'https://reptile-database.reptarium.cz/Rhoptropus/biporosus',
    'ge11taeniostictus':'https://reptile-database.reptarium.cz/Rhoptropus/taeniostictus',
    'ge11angolensis':'https://reptile-database.reptarium.cz/Psammophis/angolensis',
    'ge11pulitzerae':'https://reptile-database.reptarium.cz/Chondrodactylus/pulitzerae',
    'ge11turneri':'https://reptile-database.reptarium.cz/Chondrodactylus/turneri',
    'ge11polylepis':'https://reptile-database.reptarium.cz/Dendroaspis/polylepis',

    'r11planiceps':'https://reptile-database.reptarium.cz/Agama/planiceps',
    'r11anchietae':'https://reptile-database.reptarium.cz/Agama/anchietae',
    'r11cyanocephalus':'https://reptile-database.reptarium.cz/Acanthocercus/cyanocephalus',
    'r11atricollis':'https://reptile-database.reptarium.cz/Acanthocercus/atricollis',
    'r11arietans':'https://reptile-database.reptarium.cz/Bitis/arietans',
    'r11bilineatus':'https://reptile-database.reptarium.cz/Causus/bilineatus',
    'r11lichtensteinii':'https://reptile-database.reptarium.cz/Causus/lichtensteinii',
    'r11rhombeatus':'https://reptile-database.reptarium.cz/Causus/rhombeatus',
    'r11bicolor':'https://reptile-database.reptarium.cz/Limnophis/bicolor',
    'r11typus':'https://reptile-database.reptarium.cz/Dispholidus/typus',
    'r11multimaculatum':'https://reptile-database.reptarium.cz/Lycophidion/multimaculatum',
    'r11dilepis':'https://reptile-database.reptarium.cz/Chamaeleo/dilepis',
    'r11bayonii':'https://reptile-database.reptarium.cz/Trachylepis/bayonii',
    'r11varia':'https://reptile-database.reptarium.cz/Trachylepis/varia',
    'r11albopunctata':'https://reptile-database.reptarium.cz/Trachylepis/albopunctata',
    'r11striata':'https://reptile-database.reptarium.cz/Trachylepis/striata',
    'r11wahlbergii':'https://reptile-database.reptarium.cz/Trachylepis/wahlbergii',
    'r11nigrolineatus':'https://reptile-database.reptarium.cz/Gerrhosaurus/nigrolineatus',
    'r11multilineatus':'https://reptile-database.reptarium.cz/Gerrhosaurus/multilineatus',
    'r11belliana':'https://reptile-database.reptarium.cz/Kinixys/belliana',
    'r11subrufa':'https://reptile-database.reptarium.cz/Pelomedusa/subrufa',
    'r11muriceus':'https://reptile-database.reptarium.cz/Hemidactylus/muriceus',
    'as11subpunctata':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-subpunctata',
    'as11uzungwensis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-uzungwensis',
    'as11mascareniensis':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ptychadenidae/Ptychadena/Ptychadena-mascareniensis',
    're11bivittata':'https://reptile-database.reptarium.cz/Ichnotropis/bivittata',
    're11melanoleuca':'https://reptile-database.reptarium.cz/Naja/melanoleuca',
    're11subfulva':'https://reptile-database.reptarium.cz/Naja/subfulva',
    're11congica':'https://reptile-database.reptarium.cz/Atractaspis/congica',
    're11angusticeps':'https://reptile-database.reptarium.cz/Dendroaspis/angusticeps',
    're11shrevei':'https://reptile-database.reptarium.cz/Dipsadoboa/shrevei',
    're11semivariegatus':'https://reptile-database.reptarium.cz/Philothamnus/semivariegatus',
    're11sundevallii':'https://reptile-database.reptarium.cz/Elapsoidea/sundevallii',
    're11guentherii':'https://reptile-database.reptarium.cz/Elapsoidea/guentherii',
    're11fuliginosus':'https://reptile-database.reptarium.cz/Boaedon/fuliginosus',
    're11angolensis':'https://reptile-database.reptarium.cz/Boaedon/angolensis',
    're11phillipsii':'https://reptile-database.reptarium.cz/Psammophis/phillipsii',
    're11mossambicus':'https://reptile-database.reptarium.cz/Psammophis/mossambicus',
    're11miopropus':'https://reptile-database.reptarium.cz/Chamaesaura/miopropus',
    'rm11katanganus':'https://reptile-database.reptarium.cz/Pachydactylus/katanganus',
    'rm11anchietae':'https://reptile-database.reptarium.cz/Eumecia/anchietae',
    'rm11hackarsi':'https://reptile-database.reptarium.cz/Leptosiaphos/hackarsi',
    'rm11perrotetii':'https://reptile-database.reptarium.cz/Trachylepis/perrotetii',
    'rm11pulcherrima':'https://reptile-database.reptarium.cz/Trachylepis/pulcherrima',
    'rm11attenboroughi':'https://reptile-database.reptarium.cz/Trachylepis/attenboroughi',
    'rm11punctulata':'https://reptile-database.reptarium.cz/Trachylepis/punctulata',
    'rm11spilogaster':'https://reptile-database.reptarium.cz/Trachylepis/spilogaster',
    'rm11chimbana':'https://reptile-database.reptarium.cz/Trachylepis/chimbana',
    'ka11':'https://reptile-database.reptarium.cz/Kladirostratus/acutus',
    'r11punctatus':'https://reptile-database.reptarium.cz/Dispholidus/punctatus',
    'as11albolabris':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Hylarana/Hylarana-albolabris',
    'as11adiscifera':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Hylarana/Hylarana-adiscifera',
    'as11darlingi':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Hylarana/Hylarana-darlingi',
}

FM_DATASET='e48d6c49-34a3-4df6-8206-121c061f190d'

def fieldmuseum():
    raw=json.loads((BASE/'fm1931.json').read_bytes())
    assert raw['count']==len(raw['results'])==204 and raw['endOfRecords']
    index={}
    older=json.loads((BASE/'fm1930.json').read_bytes())
    assert older['count']==len(older['results'])==10 and older['endOfRecords']
    for r in raw['results']+older['results']:
        if not (r.get('fieldNumber') or r.get('typeStatus')):continue
        number=r['catalogNumber']
        x=json.loads((BASE/('fmv'+number+'.json')).read_bytes())
        assert x['key']==r['key'] and x['datasetKey']==r['datasetKey']==FM_DATASET
        data={k.split('/')[-1]:v for k,v in x.items()}
        assert all(data.get(k)==r.get(k) for k in ['catalogNumber','occurrenceID','fieldNumber','institutionCode','collectionCode'])
        assert data['institutionCode']=='FMNH' and number not in index
        index[number]=data
    assert len(index)==81
    return index

def sources(cite):
    accounts(cite,ACCOUNTS)
    cite('nzg11','Ceríaco, Agarwal, Marques & Bauer (2020). Hemidactylus hannahsabinae. Zootaxa 4861, treatment via Plazi.',
        'https://tb.plazi.org/GgServer/html/03AE1365FFE6FF13FF2EFDBCBF43F90C','p. 95 onward, opening comparison with nzingae, figure 1 and designation of ANSP 32189')
    cite('sch36','Schmidt, K. P. (1936). The amphibians of the Pulitzer Angola expedition. Annals of Carnegie Museum 25.',
        'https://www.biodiversitylibrary.org/part/226719','pp. 129–130, Rana subpunctata and Rana albolabris')
    cite('lang11','Lang, M. (1990). Annotated catalogue of the type-specimens from the herpetological collection of the Royal Belgian Institute of Natural Sciences, Brussels. Working Documents 59.',
        'https://biblio.naturalsciences.be/rbins-publications/working-documents-of-the-royal-belgian-institute-of-natural-sciences/59-1990-annotated-catalogue-of-the-type-specimens-from-the-herpetological-collection-of-the-royal-belgian-institute-of-the-natural-sciences-brussels/irscnb_p5535_0251e8x_59-text.pdf','')
    cite('up11','Schmidt, K. P. & R. F. Inger (1959). Amphibians exclusive of the genera Afrixalus and Hyperolius. Exploration du Parc National de l’Upemba 56.',
        'https://biblio.naturalsciences.be/rbins-publications/institut-des-parcs-nationaux-du-congo/exploration-du-parc-national-de-lupemba/56-1959-mission-zending-g-f-de-witte-amphibians/irscnb_p2321_rbins20272_56-7-274-red.pdf','')
    cite('con11','Conradie, W., C. Keates, L. Verburgt, N. L. Baptista & J. Harvey (2023). Contributions to the herpetofauna of the Angolan Okavango–Cuando–Zambezi river drainages. Part 3. Amphibians. Amphibian & Reptile Conservation 17.',
        'https://repository.up.ac.za/bitstream/handle/2263/92688/Conradie_Contributions_2023.pdf?sequence=1','pp. 19 and 49–50, Amnirana adiscifera, figure 38 and map 37')
    cite('sk11','Ceríaco, L. M. P. et al. (2024). The Trachylepis (Squamata, Scincidae) of Angola. Bulletin of the American Museum of Natural History 465.',
        'https://doi.org/10.1206/0003-0090.465.1.1','')
    cite('har39727','Museum of Comparative Zoology. MCZbase, Herpetology R-39727.',
        'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-39727','Collector number 5862, January 1931, Schmidt type identification and disposition')
    for n,former in HARVARD.items():
        cite('har'+str(n),'Museum of Comparative Zoology. MCZbase, Herpetology R-'+str(n)+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-'+str(n),
             'Collector number '+str(former)+', collecting event, identifications and parts')
    for n,d in fieldmuseum().items():
        if d.get('fieldNumber')=='see notes' and n!='18485':continue
        cite('fm'+n,'Field Museum. Amphibians and Reptiles, FMNH '+n+'.',
             'https://www.gbif.org/occurrence/'+str(d['key']),
             'Museum fields in the verbatim record, collection event and '+('field number '+d['fieldNumber'] if d.get('fieldNumber') else 'type designation'))
DROP='No separate subspecies'
def names(add,refs,NO,PRO,HOLD):
    from evidence import OPEN
    def a(label,n,sources,why,check,author='',name='',changes=None,alternative='',status=None):
        add(label,n,status or (PRO if changes else NO),why,check,refs('ipt',*sources),author,name,changes,alternative=alternative)
    a('RANA DARLINGI',6,['as11darlingi','as11adiscifera','con11','up11 p. 48, original designation'],
      'The former darlingi concept combined western and eastern frogs. Conradie and colleagues restored the western form in Amnirana based on morphology, earlier lineage work and comparison to the holotype. Frost treats Amnirana within Hylarana.',
      'The three numbered paratypes have separate conclusions. Keep the fourth Angolan record and two southern records independent. Check the South African locality in particular.',
      alternative='CM 9.3 retains Amnirana darlingi on all six.',status=HOLD)
    a('RANA ALBOLABRIS',91,['as11albolabris','as11adiscifera','con11','sch36'],
      'The name now appears in Hylarana under Frost. It historically covered frogs later separated as adiscifera. One original expedition number remains here despite the separation.',
      'Resolve the historical lot and compare toe discs and webbing by series before a general recombination. CM 9.3 uses Amnirana.',status=HOLD)
    a('PTYCHADENA MASCARENIENSIS SUBPUNCTATA',3,['as11mascareniensis','as11subpunctata','as11uzungwensis','sch36','up11 pp. 102–104 and 117–123'],
      'Schmidt’s list under subpunctata included material later identified as uzungwensis. The 1959 revision and Frost treat these as separate species. Two later CM strings read supunctata.',
      'Reconcile the three zero-count entries with their recipients before assigning one modern species. Verify the spelling against the original labels.',status=HOLD)
    a('PTYCHADENA UZUNGWENSIS',5,['as11uzungwensis','up11 pp. 117–123, species account','sch36'],
      'The form originally named under mascareniensis has species rank in Frost. Two Angolan records carry later determinations apart from Schmidt’s broad subpunctata.',
      'Verify each voucher against the 1959 diagnosis. Retain the other collecting series separately.','(Loveridge, 1932)')
    a('MABUYA CHIMBANA',1,['rm11chimbana','rm11spilogaster','rm11attenboroughi','sk11 pp. 30–35, account of attenboroughi'],
      'Chimbana remains a valid name in Trachylepis. Broadley rejected that identification here. The subsequent spilogaster treatment also predates recognition of a distinct Angolan lineage.',
      'The separate proposal on the voucher is based on an explicit type designation. It does not put chimbana in synonymy.',status=HOLD)
    a('MABUYA VARIEGATA PUNCTULATA',3,['rm11punctulata','sk11 p. 119, Namibian comparisons'],
      'The Reptile Database places triebneri under punctulata. Ceríaco and colleagues explicitly stop short of elevating the Namibian form and use cf. triebneri. CM 9.3 uses triebneri without qualification for the pair.',
      'Keep the Angolan record separate from the two Namibian vouchers. Recheck the latter against type material and any subsequent revision.',status=HOLD)
    a('MABUYA BAYONII',16,['r11bayonii','sk11 pp. 39–40, examined and additional material'],
      'The African skink now belongs to Trachylepis. The revision lists both examined and additional CM material. Its current combination also agrees with the later museum determination.',
      'Transfer the genus only. Distinguish examined animals from additional records and check the missing transfers.','(Bocage, 1872)','Trachylepis bayonii',{'Genus':'Trachylepis'})
    a('MABUYA VARIA',71,['r11varia','r11albopunctata','sk11 pp. 24–25, albopunctata lists'],
      'The former varia complex includes Angolan albopunctata. CM 9.3 uses Trachylepis albopunctata for 51 and T. varia for 20. The revision includes historical numbers that cross catalogue boundaries.',
      'Separate examined material from the additional list and verify dispersed lots. A range of numbers cannot establish an individual redetermination.',status=HOLD)
    a('MABUYA STRIATA',60,['r11striata','r11wahlbergii','r11albopunctata','sk11 pp. 24 and 127–128, examined material'],
      'CM 9.3 separates 39 wahlbergii and 21 striata in Trachylepis. The Angolan revision names specimens under both wahlbergii and albopunctata that must be traced within this historical determination.',
      'Check the prefix, label, body pattern and original material for each disputed number. No uniform replacement is supported.',status=HOLD)
    a('Not found',2,['angola p. 15, Bitis arietans','r11arietans'],
      'This is a catalogue placeholder with no taxonomic content. The two records have separate histories of loss or disposal. One has independent published evidence.',
      'Keep the empty ranks intact pending register and accession evidence.',status=OPEN)
    a('AGAMA ANCHIETAE ANCHIETAE',64,['r11anchietae','angola p. 9, entry 15'],
      'Schmidt used a trinomial. The working checklist treats mehelyi under anchietae and lists no separate nominate subspecies. CM 9.3 uses the binomial.',
      'Omit only the nominate rank. Reassess exceptional populations separately.','Bocage, 1896','Agama anchietae',{'Subspecies':DROP})
    a('AGAMA ATRICOLLIS',17,['r11atricollis','r11cyanocephalus','angola p. 9, entry 16'],
      'The former tree agama series falls in Acanthocercus. CM 9.3 separates atricollis, cyanocephalus and ugandaensis. The receiving catalogue retains a broader atricollis for exchanged Angolan animals.',
      'Check the scalation and original tags against the revised species limits before assigning the three lineages.',status=HOLD)
    a('GERRHOSAURUS NIGROLINEATUS NIGROLINEATUS',7,['r11nigrolineatus','r11multilineatus','angola p. 11, entry 20'],
      'Schmidt used nigrolineatus under flavigularis. The later CM determinations divide between nigrolineatus and multilineatus. The latter has a disputed application documented by the specialist account.',
      'Check pattern and head shields of the three Angolan vouchers and any recipient photographs before reassignment.',status=HOLD)
    a('DISPHOLIDUS TYPUS PUNCTATUS',4,['r11punctatus','r11typus','lang11 p. 23, paratypes'],
      'The specialist database recognizes punctatus as a species following the separate treatment also used by Trape & Collet. The Boulton specimens have later Hughes determinations and the Congo record is a documented paratype.',
      'Apply rank elevation only to this named form. Revisit Hughes’s characters before treating an unexamined Angolan snake as independently confirmed.','Laurent, 1955','Dispholidus punctatus',{'Species':'punctatus','Subspecies':DROP},
      'Hughes (2021), Trape (2023) and CM 9.3 use a subspecies.')
    a('DISPHOLIDUS TYPUS KIVUENSIS',1,['r11typus','lang11 p. 23, kivuensis'],
      'The specialist account continues to recognize kivuensis under typus. Its nominal series is distinct from the neighboring punctatus entry.',
      'Check the Laurent description and the exchange label before refining the assignment.','Laurent, 1955')
    a('LYCOPHIDION CAPENSE MULTIMACULATUM',4,['r11multimaculatum','angola p. 13, entry 29'],
      'The spotted form originally associated with capense is recognized at species rank in Lamprophiidae. CM 9.3 agrees on all four records.',
      'Retain the original sex and scale evidence. Verify the dispersed individuals under the modern diagnosis.','Boettger, 1888','Lycophidion multimaculatum',
      {'Family':'Lamprophiidae','Species':'multimaculatum','Subspecies':DROP})
    a('LAMPROPHIS FULIGINOSUS',22,['re11fuliginosus','re11angolensis','angola p. 13, entry 28'],
      'Boaedon is now used for the house snake complex. The historic Angolan voucher is exceptional in CM 9.3, which assigns it to angolensis while keeping the others in fuliginosus.',
      'Compare the individual shield counts with the revised species boundaries and check former determinations before a common proposal.',status=HOLD)
    a('PSAMMOPHIS PHILLIPSI',37,['re11phillipsii','re11mossambicus','angola p. 14, entry 32'],
      'The recorded spelling differs from phillipsii. CM 9.3 uses several spellings across that species and mossambicus. Both working accounts place the genus in Psammophiidae.',
      'Separate the historical identifications from spelling corrections. Review scale counts, sex and labels before combining changes.',status=HOLD)
    a('NAJA MELANOLEUCA',35,['re11melanoleuca','re11subfulva','angola pp. 14–15, entry 36'],
      'The earlier forest cobra concept has been divided. CM 9.3 separates one subfulva and retains the older binomial on the rest.',
      'Check the Angolan male using scalation and pattern. The other series need separate geographic and diagnostic review.',status=HOLD)
    a('DENDROASPIS ANGUSTICEPS',11,['re11angusticeps','angola p. 15, entry 37'],
      'An old assignment in Dendraspis is questionable in Angola. The later catalogue retreats to Dendroaspis alone in three cases.',
      'Compare head shields and the original series before identifying the three disputed specimens beyond genus.',status=HOLD)
    a('ELAPSOIDEA SUNDEVALLII',1,['re11sundevallii','re11guentherii','angola p. 14, entry 35'],
      'Schmidt used guentheri. CM 9.3 adopts guentherii, whereas the archive gives sundevallii. The two modern species accounts are distinct.',
      'Compare the historical scale counts and colour pattern against both diagnoses. The spelling history alone cannot resolve the later disagreement.',status=HOLD)
    a('CAUSUS LICHTENSTEINII',8,['r11lichtensteinii','r11bilineatus','r11rhombeatus','angola p. 15, entry 38'],
      'The checklist distinguishes all three names encountered for the exchanged snake. The other lichtensteinii records do not inherit that conflict.',
      'Reconcile the receiving date and examine the head pattern and scale counts of the disputed animal.',status=HOLD)
    a('KINIXYS BELLIANA',10,['tt pp. 338–341, Kinixys','r11belliana','angola p. 4, entry 4'],
      'The former widespread belliana was divided. TTWG uses Gray, 1830 with parentheses. The Reptile Database lists Gray, 1831. The series includes uncertain provenance and several regions.',
      'Compare shell, hinge development, provenance and alternative assignments for each series. Do not decide from geography alone.',status=HOLD)
    a('PELOMEDUSA SUBRUFA SUBRUFA',7,['tt pp. 82–87, Pelomedusa','r11subrufa','angola p. 3, entry 1'],
      'The broad helmeted terrapin has been split into multiple species. The former nominate race cannot be mapped uniformly across the Angolan and southern African records.',
      'Check plastral scalation, maturity and provenance by voucher. Retain the historic galeata name as a comparison.',status=HOLD)

    a('AGAMA PLANICEPS',27,['r11planiceps','angola p. 9, entry 14'],
      'The working account recognizes planiceps separately from mwanzae. The expedition list and later Carnegie names are consistent at the species level.',
      'Compare the dispersed animals using original numbers, scalation and adult head pattern. Do not attach the similarly numbered skink.','Peters, 1862')
    a('BITIS ARIETANS',67,['r11arietans','angola p. 15, entry 40'],
      'The puff adder remains in Bitis. Schmidt’s series and the later museum names support retaining the binomial without adding a geographic race.',
      'Check the original register for both the exchanged specimens and the separate missing entry.','(Merrem, 1820)')
    a('CAUSUS RHOMBEATUS',19,['r11rhombeatus','r11bilineatus','angola p. 15, entry 38'],
      'The night adder remains a recognized species. Two other snakes from the original broad series have since been identified differently.',
      'Keep the historical series distinct from the current group. Verify head markings and scales on each available snake.','(Lichtenstein, 1823)')
    a('CAUSUS BILINEATUS',1,['r11bilineatus','r11rhombeatus','angola p. 15, entry 38'],
      'The voucher has a later individual determination separate from the original rhombeatus entry. The current account recognizes bilineatus and CM 9.3 retains it.',
      'Check the annotated label, diagnostic stripes and scalation. Do not extend this determination to the other four historical numbers.','Boulenger, 1905')
    for suffix,n in [('',24),(' DILEPIS',106)]:
        a('CHAMAELEO DILEPIS'+suffix,n,['r11dilepis','angola p. 12, entry 26'],
          'The specialist checklist retains the flap-necked chameleon and its nominate form. The expedition list used the broader species name. '+('CM 9.3 retains the nominate assignment.' if suffix else 'The species entry carries no infraspecific assignment.'),
          'Verify occipital flaps, head ornament and sex for each series before refining the determination. The Field Museum also uses quilensis for material without precise former numbers.','Leach, 1819')
    a('LIMNOPHIS BICOLOR',3,['r11bicolor','angola pp. 12–13, entry 27'],
      'Schmidt used Helicops. The current account places bicolor in Limnophis and distinguishes bangweolicus. The CM name already reflects the generic placement.',
      'Compare the published female series and head shields with the labels, including the exchanged animal.','Günther, 1865')
    a('DISPHOLIDUS TYPUS',18,['r11typus','r11punctatus','angola p. 14, entry 34'],
      'The broad historical concept overlaps punctatus. The later Hughes determinations are confined to part of Schmidt’s Angolan series. The remaining binomials lack an equivalent examination record.',
      'Check each shield count and exchange history before assigning a segregate or restricting the name to typus in the narrower sense.',status=HOLD)
    a('ICHNOTROPIS BIVITTATA',21,['re11bivittata','ic11capensis','har39726','angola p. 11, entry 19'],
      'Bivittata remains recognized in Ichnotropis. Schmidt and CM 9.3 agree on the binomial. Wagner revised one transferred specimen to capensis, also a recognized species.',
      'Compare the scale rows and labels in the scattered transfers. Check the basis of the MCZ determination before assigning a common species.','Bocage, 1866',status=HOLD)
    a('ATRACTASPIS CONGICA',1,['re11congica','angola p. 15, entry 39'],
      'The current account accepts congica in Atractaspididae. The historical voucher and later CM determination agree at species rank.',
      'Recompare the original ventral and subcaudal counts with the voucher and check the sex.','Peters, 1877')
    a('DIPSADOBOA SHREVEI',1,['re11shrevei','angola pp. 13–14, entry 31'],
      'Loveridge described shrevei in Crotaphopeltis. The specialist account recognizes it in Dipsadoboa as recorded here.',
      'Check the published counts against the specimen and review regional variation before adding any subspecies.','(Loveridge, 1932)')
    a('PHILOTHAMNUS SEMIVARIEGATUS',8,['re11semivariegatus','angola p. 13, entry 30'],
      'The checklist and later CM determination support the binomial. The original expedition account provides counts for one voucher.',
      'Use head shields, colour pattern and ventrals to verify the individual series. The published counts belong to one animal.','(Smith, 1840)')
    a('CHAMAESAURA MIOPROPUS',3,['re11miopropus','angola p. 10, entry 18'],
      'The checklist accepts miopropus and dates it to 1895. Schmidt cited 1894 and qualified his comparison. No divergent CM 9.3 determination was found.',
      'Verify the original issue date and check the Angolan animal’s limb remnants against the diagnosis.','Boulenger, 1895')
    for label,page,former,author in [('NANUS',95,'derbianus','Laurent, 1956'),('RHODESIANUS',96,'sinuatus','Hewitt, 1927')]:
        a('PELUSIOS '+label,1,['tt p. '+str(page),'angola pp. 3–4, Pelusios'],
          'Schmidt called this terrapin '+former+'. Loveridge subsequently used subniger. The later individual determination agrees with a species recognized in the 2025 turtle checklist.',
          'Compare the shell, plastral hinge and original measurements with the later label before treating the determination as verified.',author)
    a('PACHYDACTYLUS CAPENSIS KATANGANUS',2,['rm11katanganus','lang11 p. 16, lot 2.189'],
      'The specialist account treats the former race of capensis as a distinct species. The later CM determination agrees for both exchanged paratypes.',
      'Elevate only the documented form. Verify the original de Witte series and both labels.','de Witte, 1953','Pachydactylus katanganus',{'Species':'katanganus','Subspecies':DROP})
    a('EUMECIA ANCHIETAE WITTEI',2,['rm11anchietae','lang11 pp. 16–17, lot 2.426'],
      'The named form wittei remains listed under anchietae. The exchange catalogue links both CM numbers to Laurent’s series.',
      'Compare the 1964 account and original labels for individual dates and characters.','Laurent, 1964')
    a('LEPTOSIAPHOS MELEAGRIS HACKARSI',2,['rm11hackarsi','lang11 p. 17, lots 2.030–2.032'],
      'De Witte used Lygosoma. Lang documents the later species treatment in Panaspis. The working checklist and CM 9.3 use Leptosiaphos hackarsi.',
      'Elevate the named form. The date and category of the two type records need separate reconciliation.','(de Witte, 1941)','Leptosiaphos hackarsi',{'Species':'hackarsi','Subspecies':DROP})
    a('MABUYA PERROTETII UPEMBAE',2,['rm11perrotetii','lang11 p. 18, lot 2.255'],
      'The current account retains upembae under perrotetii in Trachylepis. Both CM determinations in the later release agree.',
      'Transfer the genus only. Verify both labels against the dispersed paratype lot.','(de Witte, 1953)','Trachylepis perrotetii upembae',{'Genus':'Trachylepis'})
    a('MABUYA QUINQUETAENIATA PULCHERRIMA',2,['rm11pulcherrima','lang11 p. 18, lot 2.346'],
      'The former quinquetaeniata subspecies is recognized at species rank in Trachylepis. Both paratype numbers are separately documented by Lang.',
      'Limit the transfer and elevation to this named form. Compare the published scale and pattern characters.','(de Witte, 1953)','Trachylepis pulcherrima',{'Genus':'Trachylepis','Species':'pulcherrima','Subspecies':DROP})
    a('RHAMPHIOPHIS ACUTUS WITTEI',2,['ka11','lang11 p. 24, lots 2.389 and 2.394'],
      'Lang records Broadley’s treatment of wittei in the nominate form. The current account assigns acutus to Kladirostratus in Psammophiidae.',
      'Verify the head shields and original series. Preserve the historical type name on both females.','(Günther, 1888)','Kladirostratus acutus acutus',{'Family':'Psammophiidae','Genus':'Kladirostratus','Subspecies':'acutus'},
      'CM 9.3 uses Psammophylax acutus acutus.')
    a('PELUSIOS CASTANEUS LUTESCENS',1,['tt p. 101, williamsi','lang11 p. 27, lot 2.454'],
      'Lang records Broadley’s historical placement with castaneus. The turtle checklist and CM 9.3 place lutescens under williamsi as in Laurent’s original combination.',
      'Change only the species component. Check the paratype record against Laurent and the exchange ledger.','Laurent, 1965','Pelusios williamsi lutescens',{'Species':'williamsi'})
    a('RHOPTROPUS BIPOROSUS',4,['ge11biporosus','repRhoptropusboultoni','angola pp. 7–9, entry 13'],
      'Four members of the original boultoni series carry Bauer’s individual biporosus determinations. The specialist accounts recognize the two species separately.',
      'Retain the later determinations and preserve the original paratype history. Compare pore counts and labels for each.','FitzSimons, 1957')
    a('RHOPTROPUS BARNARDI',5,['ge11barnardi','ge11taeniostictus','angola pp. 6–7, entry 12'],
      'Barnardi remains recognized. Two exchanged geckos retain this name at both museums. The two animals later separated by Pasteur are outside this group.',
      'Compare the patterns and scalation before inferring whether any further specimens belong to taeniostictus.','Hewitt, 1926')
    a('RHOPTROPUS TAENIOSTICTUS',2,['ge11taeniostictus','ge11barnardi','angola pp. 6–7, entry 12'],
      'The specialist account recognizes the species described after Schmidt’s barnardi report. The two retained animals carry Pasteur’s subsequent determinations.',
      'Compare the labels and diagnostic characters with Laurent’s material before confirming the vouchers.','Laurent, 1964')
    a('PACHYDACTYLUS LAEVIGATUS',3,['ge11laevigatus','ge11turneri','angola p. 5, geckos'],
      'The species belongs to Chondrodactylus under the working checklist. The same former number occurs under turneri at the recipient museum, despite CM 9.3 using laevigatus.',
      'Check original labels and dorsal tubercles in the exchanged series before a common change.',status=HOLD)
    a('PACHYDACTYLUS LAEVIGATUS LAEVIGATUS',1,['ge11laevigatus','ge11turneri','angola p. 5, geckos'],
      'Fischer’s species now belongs to Chondrodactylus. The working account and CM 9.3 use a binomial for the recorded nominate form.',
      'This is a name comparison for the retained animal. Confirm the diagnosis separately from its transferred companion.','(Fischer, 1888)','Chondrodactylus laevigatus',{'Genus':'Chondrodactylus','Subspecies':DROP})
    a('PACHYDACTYLUS BIBRONII BIBRONII',3,['ge11bibronii','ge11laevigatus','ge11turneri','angola p. 5, stellatus'],
      'Current accounts distinguish bibronii, laevigatus and turneri in Chondrodactylus. CM 9.3 separates two bibronii from one laevigatus. The latter has an intervening determination as turneri.',
      'Compare the individual tubercles and original tags. The historical assignment to stellatus needs reconciliation.',status=HOLD)
    a('PACHYDACTYLUS SP',2,['ge11turneri','ge11laevigatus','angola p. 5, stellatus'],
      'These indeterminate records are no longer placed in the same genus in CM 9.3. The receiving collection suggests a more precise identification in one case.',
      'Check the transfer label and diagnostic structures. Do not use the receiving name to fill either missing epithet.',status=HOLD)
    a('PACHYDACTYLUS PUNCTATUS PUNCTATUS',1,['ge11punctatus','angola p. 5, brunnthaleri'],
      'The record carries Loveridge’s revised nominate determination. The specialist account retains that form and lists brunnthaleri in synonymy. Its heading and subspecies list differ by one year.',
      'Check the original publication date before attaching authorship to the trinomial. CM 9.3 uses the broader binomial.')
    a('LYGODACTYLUS CAPENSIS CAPENSIS',5,['ge11capensis','angola p. 4, entry 6'],
      'The specialist account lists capensis without a nominate race. CM 9.3 retains the trinomial. Only a part of the historical series is documented in the expedition account.',
      'Check the status of the former subspecies and compare precloacal pores and scale characters across localities before reducing the rank.',status=HOLD)
    a('PSAMMOPHIS ANGOLENSIS',2,['ge11angolensis','angola p. 14, entry 33'],
      'The working treatment assigns the sand snake genus to Psammophiidae. The species name agrees with Schmidt and both CM determinations.',
      'Change only the family. Check the individual female’s counts and retain the other voucher separately.','(Bocage, 1872)','Psammophis angolensis',{'Family':'Psammophiidae'})

def cases(item,refs,out,numbers):
    from evidence import opinion,PRO
    from contextlib import closing
    with closing(sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)) as con:
        h=json.loads(con.execute("select v from meta where k='verbatim'").fetchone()[0])
        v={c:dict(zip(h,s.split('\t'))) for c,s in con.execute("""
            select cat,verbatim from records where cat glob 'S5*' or cat in
            ('5655','115685','115686','6647','6714','6763','6823','6825','6754','6755','6756','6788','6793',
             '64495','64496','68377','68378','68380','68381','65465','65466','65472','65473',
             '68996','68997','69261','69262','62248','41651')""")}
    def more(c,text,*sources,kind='',related=''):
        note=out[c]
        note['refs'].update(refs(*sources))
        note['text']+=' '+text
        if kind:note['kind']=kind
        if related:note['related']=related
    sk='sk11 pp. 30–35, paratypes on p. 32 and measurements in table 4'
    author='Ceríaco, Marques, Parrinha, Tiutenko, Weinell, Butler & Bauer, 2024'
    assert v['S5655']['eventDate']=='1930-11-13' and v['S5655']['individualCount']=='1'
    item('S5655','Unflagged paratype',
         'The original description lists CM 5655, an adult male of 62 mm snout to vent. The Boulton credit, locality, 13 November 1930 date and Schmidt’s earlier chimbana report identify this single preserved skink. CM leaves sex, stage and both releases’ type fields blank. The holotype is CAS 263386. The unprefixed CM number belongs to salamanders.',
         refs(sk,'angola p. 12, entry 25','ipt','rm11attenboroughi'),'Trachylepis attenboroughi '+author,'5655',
         opinion(PRO,'The describing authors explicitly trace this voucher from the old chimbana report into the type series of the newly distinguished Angolan species. Broadley had already questioned chimbana.',
                 'Verify the original tag and the male’s measurements against table 4. Keep the type flag as a separate question.',
                 refs(sk,'rm11attenboroughi','ipt'),author,'Trachylepis attenboroughi',{'Genus':'Trachylepis','Species':'attenboroughi'},
                 'CM 9.3 uses Trachylepis spilogaster.',confidence='High'))
    item('5655','Number collision','The literal number represents four North American salamanders, MGN 3446–3449, dated 15 August 1931. The Angolan paratype citation omits the skink’s S prefix. Keep these distinct.',refs(sk,'ipt'),related='S5655')
    for c in ('115685','115686'):
        item(c,'Published comparison','The revision explicitly compares this Namibian specimen with sequenced material. CM gives '+v[c]['fieldNumber']+' and 30 May 1986. The authors use cf. triebneri pending broader sampling. CM 9.3 removes that qualification. Check the original diagnostic comparison.',refs('sk11 p. 119, Namibian material','rm11punctulata','ipt'))
    item('41651','Missing identification','The register has no original data and marks this entry discarded. It has zero animals. The other placeholder has separate published evidence that cannot supply this record’s name.',refs('ipt'),related='S5722')
    frogs='up11 p. 48, holotype and four paratypes'
    for c in ['6754','6756','6788']:
        assert v[c]['eventDate']=='1931-01-12' and not v[c]['sex'] and not v[c]['lifeStage']
        detail=('The authors identify this adult female at 72.1 mm.' if c=='6754' else 'This subadult is one of three measured at 42.8–45.7 mm collectively, including CNHM 21170. The paper gives no individual length.')
        item(c,'Paratype evidence','Schmidt originally listed this frog under albolabris. The Boulton event on 12 January 1931 fits the type station and interval. Schmidt and Inger explicitly include this number and McCoy and Richmond confirm it. '+detail+' Sex and stage are blank at CM. The remarks cite the later association with darlingi.',
             refs('sch36','cm p. 248, adiscifera',frogs,'ipt'),'Rana albolabris adiscifera Schmidt & Inger, 1959',
             specific=opinion(PRO,'The description says that all four paratypes agree with the holotype in diagnostic characters. Conradie and colleagues restored the western species after examining the holotype and comparing webbing and digit tips. Frost places it in Hylarana.',
                'Check the webbing, toe tips and original Schmidt and Inger labels. This conclusion is limited to a named paratype.',
                refs('con11','as11adiscifera',frogs,'ipt'),'(Schmidt & Inger, 1959)','Hylarana adiscifera',{'Genus':'Hylarana','Species':'adiscifera'},
                'Conradie and colleagues use Amnirana adiscifera. CM 9.3 retains Amnirana darlingi.'))
    for c,other,day in [('6755','6793','12'),('6793','6755','16')]:
        assert v[c]['individualCount']=='0' and v[c]['eventDate']=='1931-01-'+day
        item(c,'Unflagged type-series lead','Schmidt lists five albolabris. This '+day+' January 1931 Boulton record is one of two retained by Schmidt in 1935 with zero at CM. The other three CM numbers reappear explicitly as paratypes. FMNH 21171 is the 61.5 mm adult male holotype and 21170 a subadult paratype. Both Field records span 12–16 January and lack the former numbers. Check tags or accession correspondence before associating either animal.',
             refs('sch36',frogs,'fm21170','fm21171','ipt'),related=other)
    for c,detail in [('6647','Loveridge revised the 8 January voucher in 1951.'),
                     ('6763','Loveridge revised the 12 January voucher in 1951.'),
                     ('6714','Schmidt retained this 12 January specimen. CM 9.3 calls it subpunctata and the archive count is zero.'),
                     ('6823','CM marks this 16 January animal exchanged and gives zero. CM 9.3 reads supunctata. Check the receiving register.'),
                     ('6825','Schmidt retained this specimen. FMNH 21222 carries field number 6825 and the Boulton credit under uzungwensis. Its start date is 12 January versus 16 January at CM. CM 9.3 reads supunctata. Check the event interval and transfer before linking.')]:
        item(c,'Transfer to check' if v[c]['individualCount']=='0' else 'Published comparison',
             'Schmidt included this number in a broad subpunctata series in 1936. '+detail,
             refs('sch36','up11 pp. 102–104 and 117–123','ipt',*(['fm21222'] if c=='6825' else [])))
    for spec,pg,lot,orig in [
        ('57195 63361',6,'1.329','17–21'),('57194 63432',7,'1.280','23–27'),('63072-63073',8,'1.126',''),
        ('63081-63082',9,'1.172',''),('63089',9,'1.113',''),('63052-63053',9,'1.057',''),
        ('62677-62678',11,'1.402','139–143'),('62680-62681',11,'1.501','143–145'),('62705-62706',13,'1.234','111–117')]:
        for n in numbers(spec):
            note='Lang independently lists this CM number from Brussels lot '+lot+'.'
            if lot in ('1.113','1.057','1.402','1.501'):note+=' That lot also supplied other museums. The transfer number alone cannot identify a single animal.'
            if orig:note+=' The original description predates the exchange. Match its series by event and tags.'
            more(str(n),note,'lang11 p. '+str(pg)+', lot '+lot, *(['up11 pp. '+orig] if orig else []))
    for c in ['46069','46070']:
        more(c,'Lang prints this CM pair under obscura, Brussels lot 1.195. The 1953 event and CM supplement support desaegeri. The separate CM obscura pair dates to 1945. Verify the exchange ledger before correcting either list.',
             'lang11 p. 12, obscura','up11 pp. 85–90, original obscura series',kind='Catalogue conflict',related='62699' if c=='46069' else '62700')
    for c in ['62699','62700']:
        more(c,'The 1945 series includes eleven at the relevant station. Lang’s printed CM numbers under obscura instead point to a 1953 pair. Check the lot against former tags. Do not transfer the printed numbers.',
             'up11 pp. 85–90, original series','lang11 p. 12, lot 1.195',related='46069' if c=='62699' else '46070')
    for spec,pg,lot,orig,comment in [
        ('64495-64496',16,'2.189','Pachydactylus capensis katanganus de Witte, 1953',
         'The CM remarks narrow November to days 19–22. Lang also flags an erroneous type locality in a later reference. Compare the original series.'),
        ('68377-68378',17,'2.426','Eumecia anchietae wittei Laurent, 1964',
         'The male holotype and female allotype are separate Brussels entries 2.407 and 2.408. Verify the dates against Laurent.'),
        ('68380-68381',17,'2.032','Lygosoma meleagris hackarsi de Witte, 1941',
         'The CM date of 21 April falls outside the listed intervals. Lang calls 2.030 and 2.031 syntypes but also includes those numbers in a paratype range. CM 9.3 spells the original epithet megeagris. Reconcile the category, spelling and dates against de Witte, p. 138.'),
        ('65465-65466',18,'2.255','Mabuya perrotetii upembae de Witte, 1953',
         'The seven redistributed specimens went to four institutions. Check the individual numbers against de Witte, pp. 101–103.'),
        ('65472-65473',18,'2.346','Mabuya quinquetaeniata pulcherrima de Witte, 1953',
         'Both members of this transferred pair went to CM. The separate male holotype is 2.288. Check the July event against de Witte.'),
        ('68996',23,'2.138','Dispholidus typus kivuensis Laurent, 1955',
         'Lang places the holotype at MRAC 17505. Keep this designation separate from the adjacent punctatus entry.'),
        ('68997',23,'2.120','Dispholidus typus punctatus Laurent, 1955',
         'The Bredo record is distinct from the kivuensis paratype. Lang gives MRAC 17395 for the punctatus holotype.'),
        ('69261',24,'2.389','Rhamphiophis acutus wittei Laurent, 1956',
         'CM records a female. Its December event is distinct from the April specimen. Lang cites MRAC 18611 for the holotype.'),
        ('69262',24,'2.394','Rhamphiophis acutus wittei Laurent, 1956',
         'CM records a female. Its date is the start of a 9–17 April interval. Lang gives MRAC 18611 for the holotype.'),
        ('62248',27,'2.454','Pelusios williamsi lutescens Laurent, 1965',
         'The turtle is separate from the March holotype 2.451. Lang’s referral to 1956 in the paratype line conflicts with the heading’s 1965. Compare Laurent, pp. 16–17.')]:
        for n in numbers(spec):
            c=str(n)
            d=v[c]
            assert d['typeStatus']=='paratype' and d['individualCount']=='1' and d['preparations']=='whole animal in alcohol'
            item(c,'Date conflict' if lot=='2.032' else 'Paratype evidence',
                 'Lang explicitly cross-references this CM number under Brussels lot '+lot+' in the paratype series. The Hahn reference is '+d['fieldNumber']+' and the recorded event is '+d['eventDate']+'. '+comment,
                 refs('lang11 p. '+str(pg)+', lot '+lot,'ipt'),orig)
    fm=fieldmuseum()
    def receiving(n):
        a=fm[str(n)]
        assert a['country']=='Angola' and 'Boulton' in a['recordedBy']
        return a
    def transfer(c):
        rem=v[c]['occurrenceRemarks']
        assert v[c]['individualCount']=='0'
        for key,where in [('FMNH','the Field Museum in 1933'),('FIELD MUSEUM','the Field Museum in 1933'),
                          ('MCZ','MCZ'),('MUSEUM OF ZOOLOGY','the Museum of Zoology'),('BROADLEY','Broadley in 1967'),('EXCHANGED TO G PASTEUR','Pasteur in 1967'),('EXCHANGED TO PASTEUR','Pasteur in 1967')]:
            if key in rem:return 'CM records a transfer to '+where+' and zero remaining.'
        raise ValueError(c)
    out['S5620']['text']=out['S5620']['text'].split(' Trace')[0]
    assert receiving(18478)['fieldNumber']=='5620'
    more('S5620','FMNH 18478 gives field number 5620, the Boultons, 1930 and paratype status under the former pulitzerae name. That supports the transfer. Confirm the physical label.','fm18478',kind='Paratype transfer')
    out['S5622']['text']=out['S5622']['text'].split(' Trace')[0]
    more('S5622','Schmidt explicitly names 5622 with 5620 as paratypes. MCZ R-39728 confirms collector number 5622, the designation, the type station and Bauer’s revised identification. Its 16 January 1931 date differs from the 9 October 1930 holotype date. Schmidt gives the paratypes’ locality without specifying a day. Check the original tag.','angola pp. 5–6, paratypes and plate I','har39728',kind='Paratype transfer')
    for n,number in [(5861,18481),(5862,39727),(5933,18482),(5934,None)]:
        c='S'+str(n)
        day=12 if n<5900 else 8
        assert v[c]['eventDate']==f'1931-01-{day:02}'
        extra=[]
        note=f'Schmidt explicitly named this Boulton specimen from {day} January 1931. The station and date agree. '
        if number:
            note+=transfer(c)+' The 1966 list includes only 5934 among these four. '
            if n==5862:
                note+='MCZ R-39727 gives collector number 5862 and the original laurae identification. CM notes a December 1935 exchange.'
                extra=['har39727']
            else:
                a=receiving(number)
                assert a['fieldNumber']==str(n) and int(a['day'])==day and a['typeStatus']=='Paratype'
                note+=f'FMNH {number} carries field number {n}, the same day, both collectors and the laurae paratype designation.'
                extra=['fm'+str(number)]
        else:
            note+='McCoy and Richmond list it as a paratype. This is the one of the four with a positive count at CM.'
        item(c,'Paratype transfer' if number else 'Paratype evidence',note,
             refs('angola pp. 4–5, laurae','cm p. 254','ipt','repLygodactylusangolensis',*extra),'Lygodactylus laurae Schmidt, 1933','S5860')
    more('S5860','The original also designates 5861 and 5862 from the same event and 5933 and 5934 collected four days earlier. Three of those four went elsewhere.','angola pp. 4–5, type and paratypes','fm18481','fm18482','har39727')
    assert receiving(18485)['fieldNumber']=='see notes'
    for n in numbers('5624-5633 5635-5646'):
        c='S'+str(n)
        d=v[c]
        kept=n in set(numbers('5624-5625 5627 5630 5635-5637 5639-5641 5643-5644'))
        note='Schmidt explicitly includes this number among the 22 boultoni paratypes at the type station. The Boulton credit agrees and the CM date is blank. '
        note+=('McCoy and Richmond also list this number.' if kept else 'The 1966 list omits this number.')
        extra=[]
        if d['individualCount']=='0':
            note+=' '+transfer(c)
            if 'FMNH' in d['occurrenceRemarks']:
                note+=' FMNH 18485 is a Boulton paratype with no exposed former number. It cannot identify this individual.'
                extra.append('fm18485')
            if n==5641:note+=' Check the apparent overlap between the reported transfer and later listing.'
        if n in (5639,5640,5643,5644):
            note+=' Bauer’s 1994 identification as biporosus follows Pasteur’s examination. Preserve the original paratype association separately.'
            extra.append('ge11biporosus')
        item(c,'Paratype transfer' if d['individualCount']=='0' else 'Paratype evidence',note,
             refs('angola pp. 7–9, paratype range and plate I','cm p. 255','repRhoptropusboultoni','ipt',*extra),
             'Rhoptropus boultoni Schmidt, 1933','S5634')
    more('S5634','The two printed paratype ranges exclude this number. Four of the paratypes have since been identified as biporosus.','angola pp. 7–9, plate I','ge11biporosus')
    out['S5932']['text']=out['S5932']['text'].split(' Trace')[0]
    more('S5932','FMNH 18476 gives field number 5932, both Boultons and 8 January under muriceus, with no type flag. The specialist nzingae list includes 18476. Check the corrected series and recipient label before assigning the later status.',
         'fm18476','r11muriceus','corr',kind='Date conflict')
    out['S5724']['text']=out['S5724']['text'].split(' Check the correction')[0]
    more('S5724','The correction concerns ANSP 32189, now the holotype of hannahsabinae, and three AMNH animals. It does not reassign this CM number. FMNH 18476 bears field number 5932 and a date two days earlier. Check the original nzingae list and compare dorsal pattern, sex and scales on the CM voucher.','fm18476','nzg11','angola p. 4, entry 5',related='S5932')
    more('S5932','The corrected account identifies a different paratype, ANSP 32189, as the holotype of hannahsabinae. It does not resolve the Field Museum date.','nzg11')
    more('S5967','The alternative S5697 is itself a published agama collected six days later and exchanged in 1967. This supports a transposition in the list.','angola pp. 9–10, entries 15 and 17',related='S5697')

    # The printed sequences, including omitted numbers, are transcribed independently
    # from Schmidt. Keep the site tokens private and test them against the CM source.
    checked=set()
    def series(spec,where,taxon,site,days,description='',kind='Published comparison',sources=(),related=''):
        for n in numbers(spec):
            c='S'+str(n)
            assert c not in out and c not in checked,c
            d=v[c]
            assert d['country']=='Angola' and 'BOULTON' in d['recordedBy'] and d['locality'].startswith(site),c
            date=d['eventDate']
            if n==5711:
                assert not date
            elif site in ('GAUCA','CHITAU'):
                assert date.startswith('1931-01-') and int(date[-2:]) in days,(c,date)
            else:
                assert date==days,(c,date)
            checked.add(c)
            description_now=description(n) if callable(description) else description
            if isinstance(description_now,tuple):
                detail,classification=description_now
            else:
                detail,classification=description_now,kind
            extra=list(sources)
            event='The Boulton credit agrees' if classification in ('Locality conflict','Omitted number') else 'The Boulton credit and station agree'
            if not date:event+=' and the CM date is blank.'
            else:event+='. CM gives '+date+'.'
            note=('Schmidt lists '+str(n)+' under '+taxon+'. ' if taxon else '')+event
            if detail:note+=' '+detail
            if d['individualCount']=='0' and n!=5722:
                note+=' '+transfer(c)
                if classification=='Published comparison':classification='Transfer to check'
            candidates=[]
            for j,a in fm.items():
                if a.get('fieldNumber')==str(n) or (n==5768 and a.get('fieldNumber')=='5768/18520'):
                    receiving(j)
                    candidates.append(j)
            for j in candidates:
                a=fm[j]
                extra.append('fm'+j)
                if j=='18510':
                    assert n==5839
                    note+=' FMNH 18510 repeats field number 5839 for a skink dated 8 January. It cannot establish a second transfer of this agama.'
                    classification='Number collision'
                    continue
                assert a['year']==('1931' if date.startswith('1931') else '1930'),c
                day=a.get('day','')
                if day and day!=str(int(date[-2:])):
                    assert n in (5720,5974)
                    note+=f" FMNH {j} carries field number {n} under "+a['scientificName']+f' but gives {day} January. Check the original dates.'
                    classification='Date conflict'
                else:
                    assert d['individualCount']=='0' or n in (5730,5960,5963)
                    note+=' FMNH '+j+' gives '+a['fieldNumber']+' under '+a['scientificName']+(' for the same day.' if day else ' with the Boulton credit in 1930.')
                    if classification=='Transfer to check':classification='Transfer evidence'
            if d['individualCount']=='0' and not candidates and n!=5722:
                note+=' Confirm the recipient number against the exchange register.'
            item(c,classification,note,refs('angola '+where,'ipt',*extra),related=related)
    west='GAUCA'
    east='CHITAU'
    late=(12,14,15,16)
    early=(8,10)
    coast='PICO AZEVE'
    river='MUCUNGU'
    series('5964-5966','p. 3, entry 1','Pelomedusa galeata',river,'','Keep this undated subset apart from the January animals. Check the original plastral characters.')
    series('5969 5972','p. 3, entry 1','Pelomedusa galeata',east,[16],lambda n:'The account describes a hatchling with an open umbilical scar and a 25 × 19.5 mm shell. CM records a juvenile.' if n==5972 else 'CM records retention by Schmidt under galeata in 1933.')
    series('5973','p. 3, entry 1','Pelomedusa galeata',west,[10],'The January station separates this voucher from the hatchling. CM cites Loveridge’s later subrufa placement.')
    series('5970','p. 3, entry 2','Pelusios derbianus',east,[16],'Schmidt reports six growth rings on a 103.6 × 72.1 mm shell. CM credits Loveridge in 1940 and Broadley in 1980 with successive determinations.')
    series('5971','pp. 3–4, entry 3','Pelusios sinuatus',east,[16],'Schmidt gives a 150 × 100 mm shell with proportionally larger abdominal shields than 5970. The remarks trace Loveridge and Broadley determinations.')
    series('5968','p. 4, entry 4','Kinixys belliana',east,[16],'The shell, 197 × 128 mm, was the largest of the four. Compare its colour and hinge development separately.')
    series('5974-5976','p. 4, entry 4','Kinixys belliana',west,early,lambda n:{
        5974:'Schmidt reports a tick on one side of the hinge. Both recorded days lie in the printed interval.',
        5975:'Schmidt inferred a second-year animal with no visible hinge, shell 73.3 × 61.8 mm. The CM stage is blank.',
        5976:'The account describes ticks at both sides of the hinge. Compare the original shell and parasite notes.'}[n])
    series('5649-5650','p. 4, entry 6','Lygodactylus capensis capensis',river,'',lambda n:
        'The author found five pores in both specimens. '+('He noted enlarged subcaudals in this specimen.' if n==5649 else 'He reports the tail missing from this second specimen.'))
    series('5618','p. 5, entry 8','Pachydactylus punctatus brunnthaleri',coast,'','Schmidt compared Werner’s description. CM cites Loveridge’s 1943 placement under the nominate form.')
    series('5621 5623','p. 5, entry 9','Pachydactylus laevigatus',coast,'',lambda n:
        'Schmidt described flat unkeeled tubercles. Loveridge assigned the nominate form in 1943.' if n==5621 else
        ('The published tubercles are flat and unkeeled. The receiving determination differs from CM 9.3 laevigatus. Check the dorsal scales.','Identification conflict'),sources=['ge11laevigatus','ge11turneri'])
    for n,day in [(5647,'18'),(5961,'25')]:
        series(str(n),'p. 5, entry 10','Pachydactylus stellatus','MULONDO','1930-11-'+day,
               'The pair was collected on different days. '+('Loveridge used turneri according to the remarks. CM 9.3 uses laevigatus.' if n==5647 else 'The recorded exchange name is stellatus. CM 9.3 leaves the species open in Chondrodactylus.'),
               'Identification conflict',sources=['ge11turneri','ge11laevigatus'])
    series('5651-5654','pp. 6–7, entry 12','Rhoptropus barnardi',river,'',lambda n:
        'Pasteur redetermined this animal in 1967. CM now uses taeniostictus.' if n in (5652,5654) else 'The transferred animal lacks the 1967 determination recorded for the two retained geckos.')
    series('5617','p. 9, entry 14','Agama planiceps',coast,'','Schmidt gives 9 October 1930. Check the event in the field register before filling the date.')
    series('5694 5833-5835 5837 5842-5843 5845','p. 9, entry 14','Agama planiceps',east,late,'The number belongs to the nine January animals, distinct from the October comparison.')
    series('5839','p. 9, entry 14','Agama planiceps',east,late,'The printed species and date interval fit the agama.',related='S5939')
    anch='Schmidt reports 72 animals across 62 printed numbers. Check lot counts individually.'
    series('5697','p. 9, entry 15 and p. 10, plate II','Agama anchietae anchietae',east,[16],
           'The 1966 type catalogue prints this number for a monitor. The published agama series, later exchange and date exclude this record. See the monitor S5967 collected on 10 January.',
           'Number collision',['cm pp. 256–257'],'S5967')
    series('5698-5710 5793-5831 5836','p. 9, entry 15','Agama anchietae anchietae',east,late,anch)
    series('5726-5728 5923-5926','p. 9, entry 15','Agama anchietae anchietae',west,early,anch)
    series('5729','p. 9, entry 15','Agama anchietae anchietae',west,[10],'CM gives two animals originally and records juvenile stage. The two consecutive recipient records account for both under a single former number.','Lot reconciliation')
    series('5695-5696 5832 5838 5840-5841 5844 5846','p. 9, entry 16','Agama atricollis',east,late,
           'One of eight in the original series. Compare scalation with the later Acanthocercus assignments before restricting the species.')
    series('5919','p. 10, entry 18','Chamaesaura miopropus',east,[14],'Schmidt was hesitant about the identification. Check the reduced limbs and original label before treating it as secure.')
    series('5725 5927-5928','p. 11, entry 19','Ichnotropis bivittata',west,early,'The paper differentiates this three-number subset from the series on 12 January.')
    series('5847-5859','p. 11, entry 19','Ichnotropis bivittata',east,[12],'The number falls in the consecutive thirteen from the later station.')
    series('5922','p. 11, entry 20','Gerrhosaurus flavigularis nigrolineatus',west,[8],'This is the earlier of the two collecting events. Check the modern multilineatus comparison separately.')
    series('5791-5792','p. 11, entry 20','Gerrhosaurus flavigularis nigrolineatus',east,[12],'The printed pair was collected four days after the other specimen. Check the later multilineatus comparison separately.')
    def bayonii(n):
        if n==5939:return ('The revision omits this exchanged number. FMNH 18510 has a compatible date and skink name but prints 5839, a number also used for an agama. Check the handwritten tag before suggesting a transposition.','Number collision')
        if n==5880:return ('The revision lists the next animal but no explicit 5880 in this account. Recheck the exchange.','Transfer to check')
        s='The revision includes this number as '+('examined material.' if n in (5866,5881,5736,5739) else 'additional material.')
        if n in (5736,5738,5739):s+=' Its broad albopunctata list also spans this number. Verify the species from the tag before treating the range as evidence.'
        return s
    bay=['sk11 pp. 24–25 and 39–40, overlapping material lists']
    series('5736 5738-5739 5935 5937 5940 5943','pp. 11–12, entry 21','Mabuya bayonii',west,early,bayonii,sources=bay)
    series('5939','pp. 11–12, entry 21','Mabuya bayonii',west,[8],bayonii,sources=bay+['fm18510','fm18500'],related='S5839')
    series('5866 5869 5880-5881 5890-5891 5893 5902','pp. 11–12, entry 21','Mabuya bayonii',east,[12],bayonii,sources=bay)
    striata=['sk11 pp. 24–25 and 127–128, albopunctata and wahlbergii']
    def striped(n):
        if n==5882:return ('The revision lists this animal under wahlbergii. The archive retains an alcohol preparation alongside a zero count. Check the tag and disposition.','Preparation conflict')
        if n in (5863,5873,5879,5887):return 'The revision explicitly lists this number in material examined for wahlbergii. Check the prefix and characters on the original voucher.'
        if n in (5950,5952):return ('The revision lists this number in examined albopunctata material. CM 9.3 uses wahlbergii. Compare original labels, photographs and scales.','Identification conflict')
        if n==5936:return ('The later CM determination is wahlbergii. Compare the transferred animal with the receiving determination of striata.','Identification conflict')
        return 'The published number and day fit the original series. The revised account’s examined set cannot establish a new identification for the entire run.'
    series('5863-5865 5867-5868 5870-5879 5882 5885-5889 5892 5894-5901 5903-5904','p. 12, entry 22','Mabuya striata',east,[12],striped,sources=striata)
    series('5936 5938 5950 5952','p. 12, entry 22','Mabuya striata',west,[8],striped,sources=striata)
    series('5884','p. 12, entries 22–23','',east,[12],'The number falls between series in the paper. Schmidt reports 37 striata but prints only 36 numbers. This gap is a lead only. Check the label and expedition register.','Omitted number',striata)
    varia=['sk11 pp. 24–25, albopunctata specimens and additional material']
    series('5671 5883','p. 12, entry 23','Mabuya varia',east,late,'The date and station support this part of the list. Resolve the modern assignment from the voucher independently of the adjacent range.',sources=varia)
    def disputed(n):
        s='Schmidt groups this number with a different station on 12–16 January. CM gives the earlier event. '
        if n in (5744,5745):return s+'CM records striata and later wahlbergii. The revision’s broad additional list breaks at these two MCZ transfers.'
        if n==5750:return s+'The revision lists 5750 as examined for albopunctata at the station printed by Schmidt. Resolve the conflicting event before accepting that match.'
        return s+'The later albopunctata list includes overlapping and irregular number ranges. Reconcile the field register and tags.'
    series('5731-5735 5737 5740-5764','p. 12, entry 23','Mabuya varia',west,[10],disputed,'Locality conflict',varia)
    def varied(n):
        if n==5730:return ('The original 47 juveniles less 17 exchanged leave the reported 30. One receiving number does not establish how many arrived or whether this lot is uniform.','Lot reconciliation')
        if n==5960:return ('CM gives 15 originally and ten juveniles remaining after five were exchanged. Three receiving numbers can be traced. Check the other two in the register.','Lot reconciliation')
        if n==5963:return ('Four originally less one retained by Schmidt agree with three juveniles at CM. The Field record supplies a candidate for the fourth animal.','Lot reconciliation')
        if n==5953:return 'The revision lists 5953 as examined under albopunctata. The later determination agrees. Compare this specimen individually with the disputed preceding records.'
        return 'The revision includes this number in the additional albopunctata material. Verify against the voucher before treating that list as a redetermination.'
    series('5730 5941-5942 5944-5949 5951 5953-5960 5962-5963','p. 12, entry 23','Mabuya varia',west,(6,8,10),varied,sources=varia)
    series('5648','p. 12, entry 24','Mabuya punctulata',river,'','The printed number and station agree. CM cites Broadley’s 1975 determination. Keep the two later Namibian specimens apart.',sources=['rm11punctulata'])
    def chameleon(n):
        if n==5711:return 'Schmidt gives 12–16 January 1931 for this station. CM credits a later determination to de Witte. Check the register before restoring any date.'
        if n==5790:return ('CM reports eight juveniles, two sent to the Field Museum and six remaining. No one recipient number is established.','Lot reconciliation')
        if n==5931:return ('A single catalogue number covers four juveniles. Do not count this lot as one individual or assume uniform subspecies.','Lot reconciliation')
        if n==5768:return 'The recipient uses a compound field number including 18520. Check the subdivision of that lot.'
        return 'The account lists 77 animals in two collecting intervals. The published binomial alone cannot verify the nominate race.'
    series('5657-5670 5672-5693 5711 5765-5790','p. 12, entry 26','Chamaeleo dilepis',east,late,chameleon)
    series('5723 5929-5931','p. 12, entry 26','Chamaeleo dilepis',west,early,chameleon)
    series('5912-5913 5990','pp. 12–13, entry 27','Helicops bicolor',east,(14,16),'Schmidt reports three females and CM records this animal as female. The account gives series counts without individually keyed scalation.')
    series('5916','p. 13, entry 28','Boaedon lineatus',east,[14],'The female has 198 ventrals and 64 caudals in the account. Compare the later angolensis assignment with those counts.','Identification conflict')
    series('5713 5917 5992','p. 13, entry 29','Lycophidion capense capense',east,(14,15,16),'Schmidt gives counts for two females without selecting two of these three numbers. Sex is blank here. CM credits Broadley’s 1985 determination.')
    series('5921','p. 13, entry 29','Lycophidion capense capense',west,[8],'The only male from this station has 171 ventrals and 37 caudals in the account. CM leaves sex blank.')
    series('5994','p. 13, entry 30','Philothamnus semivariegatus',east,[16],'Schmidt reports a male with 191 ventrals and 125 subcaudals. The recorded sex agrees.')
    series('5911','pp. 13–14, entry 31','Crotaphopeltis shrevei',east,[14],'The male has 216 ventrals and 82 caudals, total length 925 mm. Schmidt compared the separate type. Do not assign that role here.')
    series('5905','p. 14, entry 32','Psammophis sibilans',east,[14],'Schmidt’s female with 166 ventrals and 92 caudals agrees with the CM sex field. A 1986 Butler note says male. Recheck both sex and species.','Sex conflict')
    series('5656','p. 14, entry 33','Psammophis angolensis','HUMBE','1930-11-13','The printed and recorded sex agree. Schmidt reports 152 ventrals and 82 subcaudals for this female.')
    series('5906-5907 5909 5986-5989','p. 14, entry 34','Dispholidus typus',east,(14,16),lambda n:
           'Eight animals are reported under seven numbers. '+('Hughes revised this animal to punctatus in 1985.' if n in (5906,5988,5989) else 'The Hughes determinations for retained animals cannot resolve this transfer.'),sources=['r11punctatus'])
    series('5914','p. 14, entry 35','Elapsoidea guentheri',east,[14],'The printed female has 150 ventrals and 20 subcaudals. Compare the labels under sundevallii and guentherii and the 28 transverse light lines.','Identification conflict')
    series('5908','p. 14, entry 36','Naja nigricollis',east,[14],'The published male has 206 ventrals and 63 caudals. Reconcile the original identification with the later forest cobra names before assigning a species.','Identification conflict')
    series('5977-5978','p. 15, entry 37','Dendraspis angusticeps','MULONDO','1930-11',lambda n:
           'The male measures '+('2480 mm overall with a 615 mm tail.' if n==5977 else '2365 mm overall with a 515 mm tail. The recipient uses polylepis.')+' CM 9.3 leaves the species open. Check head shields and scale counts.',
           'Identification conflict',['ge11polylepis'])
    series('5910','p. 15, entry 37','Dendraspis angusticeps',east,[14],'The only female is distinguished from the two November males. CM 9.3 gives only the genus. Recheck the oculars and temporals.','Identification conflict')
    series('5720 5915 5920 5991 5993','p. 15, entry 38','Causus rhombeatus',east,(14,16),lambda n:
        {5720:'CM retains lichtensteinii. The recipient uses a third name. Check the label and scalation.',
         5993:'CM reports a later redetermination. The current identification is bilineatus.'}.get(n,'One of the five published snakes. The revised names on two others do not establish a change here.'),sources=['r11rhombeatus','r11bilineatus'])
    series('5918','p. 15, entry 39','Atractaspis congica',east,[14],'The published and recorded sex agree. The female has 221 ventrals and 20 caudals, five entire.')
    series('5712 5714-5719 5721 5979-5985','p. 15, entry 40','Bitis arietans',east,(14,15,16),'The account spans sixteen numbers. One other number in the list is a missing entry in the archive.')
    series('5722','p. 15, entry 40','Bitis arietans',east,[14],'The printed list explicitly includes this number and date interval. CM says it may be missing, records zero and supplies no identification. Verify the register before proposing a name.','Missing identification',['r11arietans'])
    for number,n in HARVARD.items():
        c='S'+str(n)
        assert 'EXCHANGED TO MCZ' in v[c]['occurrenceRemarks'] and v[c]['individualCount']=='0'
        if n==5622:continue
        page=' '.join((BASE/f'hmc{number}.txt').read_text(encoding='utf8').split())
        assert f'collector number: {n} ' in page and 'Boulton' in page and 'Angola' in page
        title='MCZ R-'+str(number)+' gives collector number '+str(n)
        extra=[]
        kind='Transfer evidence'
        if n in (5632,5646):
            assert 'Paratype of Rhoptropus' in page and 'Date Collected: 1930 ' in page
            title+=' and lists a Boulton paratype from 1930 as a whole animal in alcohol. '
            if n==5646:
                title+='Harvard identifies it as biporosus while retaining the boultoni paratype status. CM 9.3 uses boultoni. Check the revised determination and original tag.'
                extra=['ge11biporosus']
                kind='Identification conflict'
            else:
                title+='Harvard uses the nominate form of boultoni.'
                kind='Paratype transfer'
        else:
            assert 'Date Collected: '+v[c]['eventDate'] in page
            title+=' and the same collecting day. '
            if n in (5726,5727):title+='The agama identification agrees. Harvard lists the disposition as unknown.'
            if n==5848:title+='The record retains bivittata, distinct from Wagner’s revision of the next animal.'
            if n==5849:
                title+='Wagner revised this animal to Ichnotropis capensis in 2018. Both CM releases retain bivittata. Compare head and body scales.'
                extra=['ic11capensis']
                kind='Identification conflict'
            if n in (5890,5902):title+='Rosado’s 2017 identification places it in the nominate form of Trachylepis bayonii.'
            if n in (5744,5745):
                title+='Harvard agrees with the earlier CM event and uses Trachylepis varia. Recheck the original transfer labels.'
                if n==5744:title+=' The Harvard record also separates the skull and jaw from the body. Count this as a single animal.'
                kind='Locality conflict'
        out[c]['text']=out[c]['text'].replace(' Confirm the recipient number against the exchange register.','')
        more(c,title,'har'+str(number),*extra,kind=kind)
    assert all('S'+str(n) in out for n in range(5617,5995))
