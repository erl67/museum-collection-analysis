"""Match a unique published designation or a former number, without distributing pooled receipts."""
from pathlib import Path
import json

BASE=Path(__file__).resolve().parents[1]/'private'
def original(k):
    fn='h24kMI' if k==1987186298 else 'rece1445014682' if k==45014682 else 'h24v'+str(k)
    raw=json.loads((BASE/(fn+'.json')).read_bytes())
    assert raw['key']==k
    return {x.split('/')[-1]:v for x,v in raw.items() if x.startswith('http')}

def sources(cite):
    cite('klaub24','Klauber, L. M. (1941). A new species of rattlesnake from Venezuela. Transactions of the San Diego Society of Natural History 9, 333–336.',
         'https://archive.org/details/biostor-69895','pp. 334–335, type and sole paratype')
    for k,org,n in [(4947141692,'ANSP',23055),(45006800,'SDNHM',32680),(1987186298,'UMMZ',63921),
                    (1987130771,'UMMZ',63922),(1987166951,'UMMZ',63923),(1987205061,'UMMZ',63924)]:
        assert original(k)['catalogNumber']==str(n)
        cite('dest24'+str(n),f'{org} {n}. Original museum record via GBIF.',
             f'https://www.gbif.org/occurrence/{k}/verbatim','Catalogue number, event, available former numbers and remarks')

ANGOLA='yr23 1933 report, p. 102, Department of Zoology accessions from Carnegie Museum'
FM={5650:(18477,668584840),5653:(18483,668584846),5651:(18484,668584847),5965:(18486,668584849),
    5966:(18487,668584850),5969:(18488,668584851),5974:(18489,668584852),5976:(18490,668584853),5768:(140233,668458602)}

def cases(refs,out):
    def revise(c,kind,text,*links):
        d=out[str(c)]
        if kind:
            assert d['kind'] in ('Transfer to check','Transfer evidence')
            d['kind']=kind
        d['text']=text
        d['refs'].update(refs(*links))
    receipt=original(45014682)
    assert (receipt['catalogNumber'],receipt['scientificName'],receipt['typeStatus'].lower(),receipt['year'])==('34607','Crotalus vegrandis','paratype','1939')
    revise(17384,None,'Klauber explicitly designates CM 17384 as the type. He reports an adult male measuring 636 mm overall with a 64 mm tail, 169 ventrals and 30 subcaudals. The sex field is blank at CM. The only paratype is 17385.','klaub24')
    revise(17385,'Transfer documented','Klauber names just one paratype, CM 17385, a female measuring 454 mm overall with a 32 mm tail, 172 ventrals and 22 subcaudals. CM records the November 1941 exchange to Klauber. SDNHM 34607 matches the unique designation, Beatty, station and 1939 collection. The link relies on that uniqueness because San Diego lacks a former number. Replace the later 1930 citation with the 1941 description on review.','klaub24')
    out['17384']['related']='17385'
    out['17385']['related']='17384'
    assert original(45006800)['eventDate']=='1931-06-17' and original(45006800)['typeStatus'].lower()=='paratype'
    revise(5296,'Transfer documented','CM gave MGN 3041 to Klauber in 1939. Tighe explicitly traces CM 5296 to SDNHM 32680. San Diego confirms the paratype role under richmondi, Netting, the Wheeling station and 17 June 1931. The later use of electromorphus does not affect that role.','dest2432680')
    assert original(4947141692)['otherCatalogNumbers']=='Carnegie Mus. 14183' and original(4947141692)['year']=='1941'
    revise(14183,'Transfer documented','ANSP 23055 explicitly gives Carnegie 14183 and identifies a richmondi paratype. Tighe traces the route through Dunn. Philadelphia’s 1941 year conflicts with the 15 October 1938 collection and 1939 gift. Verify the receipt date and keep the original collecting event.','dest2423055')
    # Check the individual numbers even where the five-turtle total also agrees.
    for n,(dest,occ) in FM.items():
        d=original(occ)
        assert d['catalogNumber']==str(dest) and d['recordedBy']=='Rudyerd Boulton, Laura Boulton'
        assert d['fieldNumber']==('5768/18520' if n==5768 else str(n))
        c='S'+str(n)
        assert 'fm'+str(dest) in out[c]['refs']
        if n in (5974,5976):
            out[c]['refs'].update(refs(ANGOLA))
            continue
        msg=f'The Field Museum lists a 1933 exchange of Angolan reptiles with Carnegie. FMNH {dest} gives the Boultons and '
        if n==5768:
            assert (d['month'],d['day'])==('1','12')
            msg+='5768/18520 for the same chameleon and 12 January 1931. This traces the transferred animal to a separate Chicago number. Check the subdivision of 18520 independently.'
        elif n==5969:
            assert (d['month'],d['day'])==('1','16')
            msg+='5969 under subrufa on 16 January 1931. Schmidt used galeata. The five turtle entries 18486–90 each carry a distinct CM number.'
        else:
            assert d['year']=='1930'
            msg+=f"{n} under {d['scientificName']}. The 1930 year is Chicago’s. The CM date remains blank."
            if n in (5965,5966):msg+=' The five Chicago turtle entries 18486–90 account for the five reported receipts individually.'
        revise(c,'Transfer documented',msg+' CM records the transfer with zero remaining.',ANGOLA)
    # Adjacent records supply a counterexample to a same-donor inference.
    for occ in (1987186298,1987130771,1987166951,1987205061):assert original(occ)['recordedBy']=='JOSE STEINBACH'
    revise('R137',None,'Griffin’s Boa cooki 137 agrees at 270 ventrals and lengths of 904 and 170 mm. CM records an April 1927 transfer. UMMZ 63920 matches the Colombian locality but has no collector or CM tag. Adjacent 63921–24 are Bolivian Steinbach lots. They cannot supply the missing donor link for Smith’s specimen.',*['dest24'+str(n) for n in range(63921,63925)])

