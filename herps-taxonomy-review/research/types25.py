"""Documentary type-series checks and the Carnegie–LSU exchanges.
Former numbers, dated correspondences and lot-level hypotheses have different force.
"""
from pathlib import Path
import json
from names25 import links

BASE=Path(__file__).resolve().parents[1]/'private'
def data(stem):
    raw=json.loads((BASE/(stem+'.json')).read_bytes())
    return raw['key'],{k.split('/')[-1]:v for k,v in raw.items() if k.startswith('http')}

MUSEUMS={
    2629118596:('ENCB-IPN','1315'),1322452154:('USNM','USNM 164857'),1322662336:('USNM','USNM 164858'),
    1320965883:('USNM','USNM 164856'),1057463048:('NHMUK','1975.777'),
    668484113:('FMNH','167035'),668484114:('FMNH','167036'),1318454301:('USNM','USNM 166837')}
# 11814–32 are all checked, including 11818, the Jaeger exchange explicitly sent to LSU.
# None can stand in for the missing Incachaca receipt.
SHIP={
    'R2277':(11814,'Oxyrhabdium modestum','Taylor, Bunawan and 1912 agree. Carnegie gives a collection interval through 1913.'),
    'R2500':(11815,'Calamaria gervaisii','Taylor, Manila and August 1918 match. Louisiana uses gervaisii, as in the later CM entry.'),
    'R2462':(11816,'Lycodon aulicus','Taylor, La Carlota and 1915 agree. The historical aulicus identification does not decide the current species.'),
    'S9272':(11817,'Calabaria reinhardtii','Good, Lolodorf and 27 March 1936 agree. Louisiana already uses Calabaria. Check AIG 1547 on the tag.'),
    '39025':(11818,'Liophis miliaris','Jaeger, Pinhal, Osório and 30 November 1964 agree. Verify CPJ 3 on the recipient tag.'),
    'S4778':(11819,'Anilius scytale','LSU preserves 4778 as the field number, with Steinbach, scytale and 1922. Verify the place transcription independently. CM gives Buena Vista and LSU gives Buenaventura.'),
    'R12':(11820,'Lystrophis pulcher','Steinbach and January 1911 agree. LSU uses pulcher and gives Sara Province. Griffin’s semicinctus agrees with CM at 151 ventrals, 416 mm overall and 45 mm tail. Compare those measurements before linking the two names.'),
    'R2782':(11821,'Oxyrhopus rhombifer','The species, Steinbach and November 1919 agree. CM gives Buena Vista and LSU gives Buenaventura. Verify the place and number independently.'),
    'R312':(11822,'Liophis poecilogyrus','The name and collector match, but LSU gives Buenaventura and November 1919. CM gives Santa Cruz de la Sierra without a date. Compare Griffin’s 141 ventrals, 494 mm overall and 69 mm tail before accepting the match.'),
    'R2697':(11823,'Philodryas olfersii','The month in November 1919 is compatible with the CM interval. Steinbach agrees. Only LSU supplies a species. Verify the original tag before adopting olfersii.'),
    'R2768':(11824,'Xenodon','Steinbach agrees. LSU stops at genus and gives November 1919 instead of April. CM’s Buena Vista also differs from Buenaventura. Verify both labels.'),
    'R92':(11825,'Liophis typhlus','The name and collector match, but LSU gives Buenaventura and November 1919. CM gives Santa Cruz de la Sierra. Griffin includes 92 with 162 ventrals and a 95 mm tail, but prints 541 mm overall against 514 mm at CM. Verify the measurements and the type tag.'),
    '38864':(11826,'Hypsirhynchus ferox','Whiteman, the Haitian station and April 1963 agree. Verify GW 573 independently of his other snake, GW 579.'),
    'R132':(11827,'Erythrolamprus bizona','Smith, Bonda and May 1901 agree. The recipient uses bizona, where CM uses aesculapii. Compare the original number 16 and the 185 ventrals.'),
    '38842':(11828,'Epicrates fordi','Whiteman and April 1963 agree. Louisiana questions the locality transcription and uses a single final i. Check GW 579 before revising either detail.'),
    '32602':(11829,'Epicrates striatus','Both collectors, the Bahamian station and 27 March 1954 agree. Check NDR 1681. The old species name on the receipt does not test the modern placement.'),
    '147712':(11830,'Alsophis vudii','Worthington and December 1908 agree with the CM collecting interval. LSU gives South Bimini, outside the listed nominate range. CM lacks a precise origin and reports reuse of R 1321. Check both labels.'),
    '32564':(11831,'Tropidophis pardalis','Both collectors, Black Land and 19 March 1954 agree. Check NDR 1659. This is separate from the 27 March exchange specimen.'),
    '38021':(11832,'Helicops leopardina','Parodiz, the Argentine station and May 1961 agree. Confirm the co-collector spelling and the original number.')}
def sources(cite):
    cite('br25','Brandon, R. A. (1966). Systematics of the Salamander Genus Gyrinophilus. Illinois Biological Monographs 35.',
         'https://archive.org/details/systematicsofsal35bran/page/42/mode/1up','pp. 42 and 47, paralectotypes and material from Carter County')
    for n,p in [('main',171),('bun',241)]:
        cite('tay25'+n,'Taylor, E. H. (1922). The Lizards of the Philippine Islands. Bureau of Science publication 17.',
            f'https://archive.org/details/lizardsofphilipp00tayl/page/{p}/mode/1up',
            'pp. 170–172, curtirostris, variation and correction' if n=='main' else 'pp. 240–242, rivularis, variation and remarks')
    for key,(org,num) in MUSEUMS.items():
        ix,d=data('h25v'+str(key))
        assert ix==key and d['catalogNumber']==num
        title=num if num.startswith(org) else org+' '+num
        cite('mus25'+str(key),title+'. Museum catalogue via GBIF.',f'https://www.gbif.org/occurrence/{key}/verbatim',
             'Original entry, event and type or field information where recorded')
    assert sorted(n for n,_,_ in SHIP.values())==list(range(11814,11833))
    for n,ident,_ in SHIP.values():
        key,d=data('h25rec'+str(n))
        assert d['catalogNumber']==str(n) and d['scientificName']==ident and d['institutionCode']=='LSUMZ'
        cite('ls25'+str(n),f'LSU Museum of Natural Science. LSUMZ Herps {n}, {ident}. Museum catalogue via GBIF.',
             f'https://www.gbif.org/occurrence/{key}/verbatim','Original name, collector, date, location and field number where present')

def cases(item,opinion,refs,HOLD,out):
    def revise(c,text,*keys,kind=None):
        d=out[str(c)]
        if kind:d['kind']=kind
        d['text']=text
        d['refs'].update(refs(*keys))
    revise(10937,'Brandon explicitly identifies CM 10937 and MCZ 17540 as paralectotypes on p. 42 and lists the Carnegie specimen at Cascade Caves on p. 47. USNM 84300 is the lectotype. Tighe reports that Cincinnati entered the series as 449 despite the printed 499. The individual suffix remains unknown. Preserve CM’s original paratype entry as history.','br25',kind='Paralectotype evidence')
    for c in range(2253,2257):
        cat='P'+str(c)
        tag=out[cat]['text'].split(' All four')[0]
        revise(cat,tag+' Taylor’s 1915 comparison concerns Bunawan. In 1922 he distinguishes two further animals there from Lake Mainit material and seven from Luzon. The later account supports the lake series but does not show that the 1913 Carnegie animal entered the original description. Check the prepublication list.',
               'tay25main','orig72')
    revise('P2404','Taylor’s 1915 account mentions a large series. His 1922 comparison separates animals from the type station from others near Zamboanga. Bunawan and the stream habitat agree with CM, but the July 1912 record lacks a tag linking it to the original series. The June type is 1780. CM reports this animal missing in 1967.','tay25bun','orig72')
    for k,m in [(2629118596,6),(1322452154,5),(1322662336,5),(1320965883,5)]:
        d=data('h25v'+str(k))[1]
        assert d['year']=='1964' and int(d['month'])==m and (k==2629118596 or d['typeStatus']=='Paratype')
    for n,tag in [(45933,7),(45934,17),(45935,25),(45936,36)]:
        detail=('Colorado traces UCM 35751 to CM 45933 but questions the ledger role. The supplement begins at 45934. Verify the ENCB distribution entry.' if n==45933 else
            f'The supplement lists CM {n}. Keep that individual evidence separate from the disputed Colorado transfer.')
        revise(n,f'Lorenzo’s JLL {tag} is dated May 1964. USNM 164857–58 are May paratypes from Pizandaran. The Mexican entry for 1315 instead gives June at the matching distance. Neither month alone settles a type claim. '+detail,
            'mus252629118596','mus251322452154','mus251322662336')
    # The second station is useful for distinguishing the published lots.
    out['45933']['text']+=' USNM 164856 is from Los Nopales.'
    out['45933']['refs'].update(refs('mus251320965883'))
    for n,tag,day in [(60583,12191,11),(60584,12273,12)]:
        revise(n,f'Zimbabwe confirms UM {tag} in the 1966 series. CM gives {day} December at Malugwe Pan. London 1975.777 explicitly records UM 12236 from Sazale Pan. Like Harvard’s UM 12242, it is a different paratype. Check the Malugwe list on Broadley’s p. 21.','mus251057463048')
    for n,tag in [(89457,'F 225'),(89458,'USNMFS 092559J'),(89459,'USNMFS 092567N')]:
        revise(n,f'Greer’s 1983 determination precedes publication. The specialist account names CM as a paratype repository. Chicago 167035–36 share Fernando’s field number 9 and November 1966. Neither those animals nor USNM 120327 and 267734 identifies {tag}. Check Greer’s numbered series.',
               'mus25668484113','mus25668484114')
        out[str(n)]['refs'].update(links(refs,'Lankascincustaylori'))
    for n,tag in [(89352,'02382'),(89353,'02385')]:
        revise(n,f'Rivero’s JAR {tag} is dated 17 November 1968. Harvard’s comparisons are from July. USNM 166837, taken two days after this record, is a mucubajiensis paratype at another station. Check the November carbonerensis list on p. 603. Frost dates the 1972 imprint to 1974.','mus251318454301')


    assert data('h25rec11819')[1]['fieldNumber']=='4778'
    for n in range(11821,11826):
        d=data('h25rec'+str(n))[1]
        assert (d['eventDate'],d['locality'])==('1919-11','Buenaventura')
    for cat,(n,ident,detail) in SHIP.items():
        exchange='CM reports a 1966 LSU exchange' if cat=='39025' else 'CM records a January 1966 exchange to Rossman'
        direct=cat=='S4778'
        kind='Transfer documented' if direct else 'Transfer evidence'
        source=['ls25'+str(n)]
        if not direct:source.append('ls2511819')
        if cat in ('R92','R312','R2697','R2768','R2782'):
            detail+=' LSU repeats the same locality and month across 11821–25.'
            source.extend(['ls2511821','ls2511825'])
        text=exchange+' and zero remaining. '+('LSUMZ ' if direct else 'Possible recipient LSUMZ ')+str(n)+' ('+ident+'). '+detail
        if cat in out:
            assert out[cat]['kind']=='Transfer to check',cat
            revise(cat,text,*source,kind=kind)
            if cat=='R12':out[cat]['refs'].update(links(refs,'Xenodonpulcher Xenodonsemicinctus'))
        else:
            src=refs('ipt',*source)
            separate=None
            if cat=='147712':
                src.update(links(refs,'Cubophisvudii'))
                separate=opinion(HOLD,'The recipient locality would put this animal outside the listed nominate range.',
                         'Check the duplicated earlier catalogue number before using either island assignment.',src)
            item(cat,kind,text,src,specific=separate)
    item('R2796','Transfer to check','CM records another Steinbach snake sent to Rossman in January 1966. Neither the poecilogyrus nor the typhlus entry among LSU 11819–25 accounts for the Incachaca steinbachi. Locate the original shipping list before proposing a recipient number.',
          refs('ipt','ls2511819','ls2511822','ls2511825'))


    # Three changes at alternate catalogue numbers, in a single dated field series.
    revise(91035,'Vitt’s LJV 1528 now has the treefrog name used for 91034. The same pattern occurs at 91033 and 91037, all on 24 August 1982. Check the field book, toe discs and labels. The sequence does not establish a clerical error.')
    for c,why in [('145156','CG 576 is an articulated preparation without a precise origin. The later genus-only name also appears on 145155, a different Gans number. Check the 1958 notes before accepting the named form.'),
                  ('66532','DEH 882 is the Florida record now called alleghaniensis. The same name on 66531 concerns a different date and collector. Confirm the taxonomic concept and drainage before translating the later name.')]:
        item(c,'Voucher comparison',why,links(refs,'Pantherophisalleghaniensis Pantherophisquadrivittatus 48–49'))
    revise(127720,'CM now uses punctatus for CMFS 62834 without a named determiner or date. The preceding CMFS 62833 has the same day, station and later name. Compare the tags and original determinations before accepting this change from cinereus.')

