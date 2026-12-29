"""H022. Independent checks on type status and both ends of exchanges."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sqlite3

BASE=Path(__file__).resolve().parents[1]/'private'
def read(filename):
    return (BASE/filename).read_text(encoding='utf8')
def rows(stem):
    d=json.loads(read('h22'+stem+'.json'))
    assert d['endOfRecords'] and len(d['results'])==d['count']
    return d['results']
def raw(number):
    return {k.split('/')[-1]:v for k,v in json.loads(read(f'h22v{number}.json')).items()}

ANSP={9149:4947157102,9158:4947160406,9178:4947166625,9179:4947162564}
LEDGERS={'A-215':(14857,1367473),'A-269':(33339,1367582),'R-355':(37389,2450879),'R-397':(19206,2450963)}
FROGS={21508:7010,21509:7011,21510:6605,21511:6607,21512:6611,
       21515:6741,21516:6753,21517:6711,21518:6712,21519:7013,21520:7015,26993:6823}
CHICAGO={35551:5633,35552:5645,35553:5700,35554:5706,35555:5847,35556:5852}
DIRECT={39723:5726,39724:5727,39725:5848,39726:5849,39727:5862,39728:5622,
        39729:5890,39730:5902,39731:5744,39732:5745}
# Only unique, single-number donor tags with a same-day match to a recorded
# Field Museum exchange. No reconstruction of unnumbered or divided lots.
FIELD={5696:18502,5843:18501,5718:18530,5990:18523,5738:18508,5986:18536,
       5915:18526,5791:18506,5728:18492,5715:18527,5837:18499,5907:18534,5694:18497,
       5838:18503,5976:18490,5717:18529,5909:18535,5835:18498,5719:18531,5926:18496,
       5844:18505,5987:18537,5716:18528,5979:18532,5841:18504,5788:22405,5992:18524}

def sources(cite):
    def ia(k,title,identifier,loc):
        cite(k,title,'https://archive.org/details/'+identifier,loc)
    ia('boa22','Smith, H. M., D. Chiszar, K. Tepedelen & F. van Breukelen (2001). A revision of the bevelnosed boas (Candoia carinata complex). Hamadryad 26, 283–315.',
       'hamadryad25837818v26n2y2001/page/n86/mode/1up','pp. 291–292, paratypes of C. s. crombiei and collecting observations')
    ia('lara22','Lara-Góngora, G. (1983). Two new species of the lizard genus Sceloporus from the Ajusco and Ocuilan Sierras, Mexico. Bulletin of the Maryland Herpetological Society 19(1).',
       'bulletino181919821983mary','pp. 2–3 and 7, type series and figs. 1–4')
    ia('gad22','Gadow, H. (1906). A contribution to the study of evolution based upon the Mexican species of Cnemidophorus. Proceedings of the Zoological Society of London.',
       'proceedingsofzoo19061462zool','pp. 331–367, original series')
    ia('zwe22','Zweifel, R. G. (1959). Variation in and distribution of lizards of western Mexico related to Cnemidophorus sacki. Bulletin of the American Museum of Natural History 117, 61–116.',
       'bulletin-american-museum-natural-history-117-061-116','pp. 81 and 85, lectotype and Zapotlan cotype CNHM 2535')
    ia('par22','Zweifel, R. G. (1960). A new species of lizard (genus Cnemidophorus) from Mexico. American Museum Novitates 1998.',
       'newspecieslizar1998zwei','pp. 2 and 6–7, CNHM 1022 and the mixed australis series')
    ia('bip22','Gans, C. (2005). Checklist and bibliography of the Amphisbaenia of the world. Bulletin of the American Museum of Natural History 289.',
       'bulletin-american-museum-natural-history-289-001','p. 41, Bipes canaliculatus multiannulatus')
    for n,k in ANSP.items():
        d=raw(k)
        assert (d['institutionCode'],d['collectionCode'],d['catalogNumber'],d['typeStatus'],d['scientificName'])==('ANSP','HERP',str(n),'Syntype','Ameiva thoracica')
        if n>=9178:assert 'Carnegie Museum, sent 1966' in d['identificationRemarks']
        cite('an22'+str(n),f'Academy of Natural Sciences of Philadelphia. Herpetology {n}.',
             f'https://www.gbif.org/occurrence/{k}/verbatim','Type status, disposition and identification remarks')
    cite('bar22','Barbour, T. & A. Loveridge (1946). First supplement to typical reptiles and amphibians. Bulletin of the Museum of Comparative Zoology 96.',
         'https://mczbase.mcz.harvard.edu/media/3887410','p. 181, Pseudotriton duryi, Harvard exchange')
    cite('oh22','Ohio State University. Amphibians 2303.','https://www.gbif.org/occurrence/861691516/verbatim','Three specimens, date and collectors')
    cite('us22','Smithsonian Institution. USNM 84300.','https://www.gbif.org/occurrence/1320050815/verbatim','Type status, date and count')
    for key,(media,img) in LEDGERS.items():
        assert (BASE/f'h22led{img}.jpg').stat().st_size>500000
        cite('led22'+key,'Museum of Comparative Zoology. '+('Amphibian' if key.startswith('A') else 'Reptile')+' accession ledger.',
             'https://mczbase.mcz.harvard.edu/media/'+str(media),'Original number, donor, event and receipt')
    for num in [*FROGS,21513,21514,*DIRECT,*CHICAGO]:
        code=('A-' if num<30000 else 'R-')+str(num)
        assert 'MCZ Herpetology '+code in read('h22m'+code+'.txt')
        cite('har22'+str(num),'Museum of Comparative Zoology. Herpetology '+code+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+code,'Identification, original number and specimen history')
    colorado_sources(cite)
    cite('uc2232138','University of Colorado Museum. UCM Herp 35886.',
         'https://arctos.database.museum/guid/UCM:Herp:35886','Former number, collector tag, preparation and exchange, paratype annotation')

def cases(item,refs,out):
    def amend(cat,kind,text,*sources,retain=True):
        d=out[str(cat)]
        if kind:d['kind']=kind
        d['text']=text
        d['refs']={**(d['refs'] if retain else {}),**refs(*sources)}
    for c in (32806,32807):
        amend(c,'Outside type series','Burns, the collection site and 28 November 1953 match the additional series of eleven. Tighe explains that Burns treated these animals as intergrades and excluded them from the type series. CM explicitly denies a paratype role. Keep the number unflagged.',
              'tighe p. 52, Plethodon vandykei larselli, remarks','orig72 Article 72.4.1, excluded material','base21',retain=False)
    for c,tag,obs in [(29084,48,'The village name explains the Saipan wording in the CM remarks.'),
                      (29085,61,'The note about a tent in the island interior also appears in the account.'),
                      (29086,66,'The authors describe the tail hooked around bark, as in the CM field note.')]:
        amend(c,'Paratype evidence',f'Smith and Chiszar list CM {c} among seven paratypes of crombiei. {obs} Keep Lewellen’s 1944 specimen WL {tag} separate from the 1996 holotype USNM 521718.',
              'boa22','base21','ipt',retain=False)
    for c,num in [(43723,9178),(43724,9179)]:
        amend(c,'Syntype evidence',f'CM gives former number ANSP {num}. Philadelphia identifies this syntype as sent to Carnegie in 1966. The entry points to McCoy’s series annotation on ANSP 9149. Cope describes both sexes. ANSP also calls 9158 a syntype. The later holotype listing does not establish a lectotype selection here. Prefer syntype to the CM paratype label pending evidence of an explicit selection.',
              'an22'+str(num),'an229149','an229158','lecto Articles 74.5–74.7, subsequent use of holotype')
    amend('S8116','Paralectotype evidence','Gadow describes two males at the station and illustrates one in fig. 77A. Zweifel explicitly calls the former Chicago number, CNHM 2535, a cotype. The specialist account names CM 8116. The 1950 choice of BMNH 1892.2.8.33 as lectotype makes the remaining syntypes paralectotypes. Use that role provisionally and check the split tag before changing the catalogue.',
          'gad22 pp. 343–344, fig. 77A','zwe22','lecto Article 74.1, status of remaining syntypes')
    amend('S8113',None,'Gadow assigns one of four San Juan animals to typical gularis. Marx lists four under 1334 for meeki and names 1294 as lectotype. Match the CM split to the 72 mm female or one of the other three before deciding whether it is a paralectotype.',
          'gad22 pp. 331–334, San Juan series and diagnosis')
    amend('S8114',None,'Gadow discusses Ixtla and Iguala together and figures two animals. Neither the figures nor the text ties FM 1026 to one of them. Marx gives 1289 and 1350 for balsas. Seek the loan list for Meek’s 1901 material.',
          'gad22 pp. 363–367, fig. 83 and locality comparison')
    amend('S8115',None,'Zweifel lists twelve CNHM 1022 paratypes of parvisocius. Gadow’s twelve Cuicatlan lizards included two species. The 138 mm australis lectotype BMNH 1906.7.19.11 is too large for the new species. The shared count cannot equate the two sets. Trace when this FM 1022 animal left Chicago and check its snout–vent length and scales.',
          'par22','gad22 pp. 353–355, twelve Meek specimens')
    amend(10937,None,'USNM 84300 was selected as lectotype. Tighe names CM 10937 among five external claims against six possible paralectotypes. Harvard documents A-17540 as a Cincinnati exchange in 1932. Ohio State 2303 comprises three animals with the same day as CM and USNM. None identifies CM’s source tag. Resolve Cincinnati 449 versus 499 and the subdivision before crediting a paralectotype.',
          'tighe p. 55, Pseudotriton duryi, remarks','bar22','oh22','us22')
    amend(45933,None,'UCM 35751 records former CM 45933 and a disputed ledger designation. Gans reports 50 paratypes collected with ENCB 1315 and ten from a second station. The first station and Lorenzo agree with CM. The CM supplement starts at 45934. Check JLL 7 in the ENCB distribution list before accepting the role.',
          'bip22')
    for c in (105995,105996,105997):
        if c==105995:
            s='The locality and all three collectors match the original anahuacus paratype series MZHRL 0543. A second series, 0550, has a different station. Seek the 0543 exchange entry before assigning this animal.'
        else:
            s='Only MZHRL 0547 matches the CM station among the three palaciosi paratype series. '+('The collector agrees.' if c==105996 else 'The author lists himself as collector while CM includes others.')+' Confirm the split from 0547 on the exchange slip.'
        amend(c,None,s,'lara22 '+('pp. 2–3, fig. 2' if c==105995 else 'p. 7, fig. 4'))
    transfers(item,refs,out,amend)

def transfers(item,refs,out,amend):
    with sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        header=json.loads(db.execute("select v from meta where k='verbatim'").fetchone()[0])
        def original(c):
            [(text,)]=db.execute('select verbatim from records where cat=?',(str(c),))
            return dict(zip(header,text.split('\t')))
        for n,c in FROGS.items():
            v=original(c)
            assert v['individualCount']=='0' and 'EXCHANGED' in v['occurrenceRemarks']
            if c==6823:
                amend(c,'Transfer documented','Harvard’s accession ledger records C.M. 6823 as MCZ A-26993, a male received from Carnegie on 26 November 1951. The Boulton event on 16 January 1931 agrees. Chicago 21222 instead bears 6825. Harvard uses uzungwensis for this animal. Recheck that identification against Schmidt’s broader subpunctata series.',
                      'led22A-269 A-26993, original number and donor','har2226993','h22aPtychadenauzungwensis','base21')
                continue
            assert 'MCZ JAN 1936' in v['occurrenceRemarks']
            extra=(' The original number is in the sex column.' if c in (6605,6607,6611) else
                   ' The older entry uses Arthroleptis.' if n in (21519,21520) else '')
            item(c,'Transfer documented',f'Harvard entered {c} as MCZ A-{n} in the January 1936 Carnegie exchange. The Boulton collecting day agrees with CM ({v["eventDate"]}).'+extra,
                 refs('ipt','base21',f'led22A-215 A-{n}, Carnegie exchange','har22'+str(n)))
        for n,c in [(21513,6845),(21514,6846)]:
            v=original(c)
            assert v['individualCount']=='0' and original(c-200)['individualCount']=='1'
            item(c,'Number conflict',f'MCZ A-{n} fits this frog’s 16 January event and name, but Harvard gives {c-200}. That number belongs to another taxon collected on 8 January and still counted at CM. Schmidt retained {c}. Seek the original tag before linking the two catalogues.',
                 refs('base21','ipt',f'led22A-215 A-{n}, original number','har22'+str(n)))
        for n,num in CHICAGO.items():
            c='S'+str(num)
            assert '1933' in original(c)['occurrenceRemarks']
            if n<=35552:
                txt=f'Schmidt includes {num} among the 22 boultoni paratypes. CM records the 1933 Field Museum exchange. Harvard’s ledger records the same original number from Chicago as paratype MCZ R-{n}. Harvard lists it in collection. The CM date is blank and the 1966 list omits this number.'
                kind='Paratype transfer'
            else:
                txt=out[c]['text'].split(' Carnegie records')[0]+f' Carnegie records a 1933 exchange to Chicago. Harvard’s ledger identifies {num} from the Field Museum as MCZ R-{n}.'
                txt+=' Harvard gives the disposition as unknown.' if n<=35554 else ' Harvard lists the specimen in collection.'
                kind='Transfer documented'
            out[c]['refs']={k:l for k,l in out[c]['refs'].items() if not k.startswith(('fm18485','ch19'))}
            amend(c,kind,txt,'har22'+str(n),f'led22R-355 R-{n}, Field Museum exchange','base21')
        for n,num in DIRECT.items():
            c='S'+str(num)
            assert str(n) in out[c]['text']
            kind='Transfer documented' if out[c]['kind']=='Transfer evidence' else None
            amend(c,kind,out[c]['text'],f'led22R-397 R-{n}, original number {num}, Carnegie receipt in January 1936')
        by_collector,by_year=rows('fm1'),rows('fm4')
        assert {len(by_collector),len(by_year)}=={214,204}
        for num,fm in FIELD.items():
            c='S'+str(num)
            v=original(c)
            assert v['individualCount']=='0' and 'FMNH' in v['occurrenceRemarks'] and '1933' in v['occurrenceRemarks'],c
            for sample in (by_collector,by_year):
                [r]=[f for f in sample if f.get('fieldNumber')==str(num)]
                assert (r['catalogNumber'],r['eventDate'])==(str(fm),v['eventDate']) and 'Boulton' in r['recordedBy'],c
            assert out[c]['kind']=='Transfer evidence' and str(fm) in out[c]['text'],c
            assert 'fm'+str(fm) in out[c]['refs']
            amend(c,'Transfer documented',out[c]['text'],f'fm{fm} FMNH {fm}, field number {num} unique in both the Boulton and 1931 Angola searches')
        colorado(item,refs,out,amend,original)


# Recipient numbers fixed after reading both catalogues. Intervals on the left
# stay pooled even where there are as many numbers as animals on the right.
COLORADO={
 '44381-44382':(35757,35758),'53464(2)':(44964,44965),'399-400':(35755,35756),
 '44391':(35759,),'34524-5':(35930,35931),'34135-34137':(35752,35754),
 '21481':(35820,35825),'34244':(35919,),'34445':(35941,),'24899':(35870,),
 '53438(6)':(44974,44979),'38711':(35873,),'52460(6)':(44946,44951),
 '51345(6)':(44958,44963),'38712-13':(35921,35922),'37190':(35924,),
 '23054':(35872,),'30493':(35918,),'16644-7':(35932,35935),'36647':(35871,),
 '35265':(35883,),'41272':(31077,),'52238(6)':(44952,44957),'53213 (4)':(44980,44983),
 '35266-67':(35884,35885),'52534(4)':(44925,44928),'53274 (4)':(44911,44914),
 '53426(4)':(44984,44987),'53436-53437':(44966,44967),'30230':(35917,),
 '35002':(35925,),'32179':(35923,),'36378':(35879,),'52137 (6)':(44915,44920),
 '28732-3':(35939,35940),'39406-9':(35926,35929),'53883(6)':(44929,44934),
 '52583(5)':(44935,44939),'30018-20':(35936,35938),'21642':(35882,),
 '53413 (6)':(44968,44973),'31862-4':(35874,35876),'37002':(35920,),
 '52633(6)':(44940,44945),'52130':(44922,),'52131':(44921,),'53052':(44989,),
 '53179':(44990,),'41273':(31076,)}
NOTES={
 '399-400':'Colorado omits the P. The 6 February 1909 event falls within the CM collecting interval and the species, collector and 1968 exchange identify the P series.',
 '53464(2)':'The 1971 date is accession information. Leave the collecting day unknown.',
 '21481':'Colorado gives Goin and 10–11 April 1942. Separate the four sent to Louisiana.',
 '53438(6)':'Do not infer that sectioned CMFS 19210 went to Colorado.',
 '52460(6)':'CM explicitly pairs field numbers 18252, 18253, 18257, 18258, 18262 and 18264 with UCM 44949, 44947, 44946, 44948, 44950 and 44951 respectively. UCM 44950 returned from teaching to research in 2021.',
 '52238(6)':'Keep the separately stored CM preparations with their original lot.',
 '53426(4)':'Colorado uses algirus. The exchange does not settle the treatment of manuelae.',
 '36378':'The former number agrees but Colorado gives 21 August 1942, also the day for CM 21642. CM describes a March 1958 capture. Check the original receipt for a copied date.',
 '39406-9':'Colorado dates all four to 1 August 1951. CM gives 12 July for 39406. Check that tag separately.',
 '30018-20':'The day agrees. Colorado’s W. B. Green differs from N. Bayard Green at CM.',
 '52583(5)':'UCM 45446 was reported missing in 2009. The field number alternatives do not identify a particular individual.',
 '53413 (6)':'Colorado also records field number 19112 for UCM 44970.',
 '30230':'Colorado uses the first day of the 1–2 April interval.',
 '38712-13':'The recipient’s spring interval is broader than the March–April CM note.'}

def endpoints(label,bounds):
    nums=list(range(bounds[0],bounds[-1]+1))
    if label=='52583(5)':nums.append(45446)
    title=str(bounds[0])+(('–'+str(bounds[-1])) if len(bounds)>1 else '')+(' and 45446' if len(nums)>bounds[-1]-bounds[0]+1 else '')
    return nums,title

def colorado_sources(cite):
    for label,bounds in COLORADO.items():
        nums,title=endpoints(label,bounds)
        url=('https://arctos.database.museum/guid/UCM:Herp:'+title if len(nums)==1 else
             'https://api.gbif.org/v1/occurrence/search?datasetKey=8935e64a-f762-11e1-a439-00145eb45e9a'+
             ''.join('&catalogNumber=UCM%3AHerp%3A'+str(n) for n in nums))
        cite('uc22x'+str(nums[0]),'University of Colorado Museum. Herpetology '+title+'.',url,
             'Former Carnegie number, event and specimen history')

def colorado(item,refs,out,amend,original):
    ucm={int(r['catalogNumber'].split(':')[-1]):r for r in rows('ucmj')}
    assert len(ucm)==145
    r=ucm[35886]
    assert 'History: CM 32138' in r['otherCatalogNumbers'] and 'NDR 1434' in r['otherCatalogNumbers'] and 'Paratype' in r['occurrenceRemarks']
    amend(32138,'Transfer documented','Richmond’s original paratype is UCM 35886. Colorado explicitly gives CM 32138, NDR 1434, 27 May 1953, preparation on 1 June and the September 1964 exchange. The catalogue credits Carnegie for the data and records filing in the type cabinet in 2010. The 1966 CM list omits it.','uc2232138','base21')
    amend(32139,None,out['32139']['text']+' UCM 35886 shares NDR 1434 but explicitly gives 32138.','uc2232138')
    seen=set()
    for label,bounds in COLORADO.items():
        nums,title=endpoints(label,bounds)
        assert not seen.intersection(nums)
        seen.update(nums)
        for n in nums:
            token={44950:'CMNH 52460',44970:'CMNH 53413 (6)',45446:'History: CM 52583'}.get(n,'History: CM '+label)
            assert token in ucm[n]['otherCatalogNumbers'],(n,label)
        lo,hi=re.match(r'(\d+)(?:-(\d+))?',label).groups()
        hi=lo[:-len(hi)]+hi if hi else lo
        for num in range(int(lo),int(hi)+1):
            c=('P' if label=='399-400' else '')+str(num)
            v=original(c)
            assert 'EX' in v['occurrenceRemarks'],c
            kind='Transfer documented'
            if lo!=hi:
                assert len(nums)==int(hi)-int(lo)+1
                kind='Series transfer'
                text=f'Colorado records CM {label} together as UCM {title}. The exchange is documented for the series. Individual pairings remain unknown.'
            elif len(nums)>1:
                text=f'Colorado records {len(nums)} animals from this lot as UCM {title}. CM reports {v["individualCount"]} remaining.'
            else:
                text=f'UCM {title} explicitly records former CM {c}.'
                if label!='36378':
                    when=ucm[nums[0]]['eventDate']
                    assert when.startswith(v['eventDate']), (c,when,v['eventDate'])
                    if label!='30230':text+=f' The collecting {"day" if len(v["eventDate"])==10 else "month"} agrees ({v["eventDate"]}).'
            if label=='36378' or c=='39406':kind='Date conflict'
            if label in NOTES:text+=' '+NOTES[label]
            item(c,kind,text,refs('ipt','base21','uc22x'+str(nums[0])))

