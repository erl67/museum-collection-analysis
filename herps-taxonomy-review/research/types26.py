"""H026. Distinguish field series, probable receipts and direct former numbers."""
from types25 import BASE,data
import json

def results(x):
    return json.loads((BASE/('h26'+x+'.json')).read_bytes())['results']

def sources(cite):
    cite('uc26','University of Colorado Museum. UCM:Herp:52144. Original museum entry via GBIF.',
         'https://www.gbif.org/occurrence/1061374634/verbatim','Steinbach, Buenavista, August 1918 and cataloguing note')
    cite('hu26','Hebrew University of Jerusalem. Jafura locality search in the museum export.',
         'https://api.gbif.org/v1/occurrence/search?institutionCode=HUJ&q=Jafura','Jafura records, compared with the Mathews and Scincus entries')
    cite('nu26','AG Lacertiden. Nucras caesicaudata.','https://lacertilia.de/AS/Taxon.php?Genus=38&Species=153','Types, ZFMK 34213, ex UM 12235')
    cite('ku26','University of Kansas. Herpetology catalogue via GBIF, Sonora, March 1965.',
         'https://api.gbif.org/v1/occurrence/search?institutionCode=KU&year=1965&month=3&stateProvince=Sonora','Locality, dates and catalogue numbers of the two Cholla Bay entries')
    cite('f26','Field Museum. Amphibians and reptiles from Angola, 1931. Museum catalogue via GBIF.',
         'https://api.gbif.org/v1/occurrence/search?limit=300&datasetKey=e48d6c49-34a3-4df6-8206-121c061f190d&country=AO&year=1931','Field numbers in Boulton material, particularly 21218–22')
    cite('mi26','University of Michigan Museum of Zoology. Herpetology catalogue via GBIF.',
         'https://api.gbif.org/v1/occurrence/search?institutionCode=UMMZ&collectionCode=UMMZ-Herps&catalogNumber=63920&catalogNumber=63921&catalogNumber=63922&catalogNumber=63923&catalogNumber=63924','Original locality and collector, 63920–24')

def cases(refs,out):
    def change(c,txt,*sources,kind=None):
        d=out[str(c)]
        if kind:
            assert d['kind']=='Transfer to check'
            d['kind']=kind
        d['text']=txt
        d['refs'].update(refs(*sources))
    probable='Transfer evidence'
    assert [x['key'] for x in results('uo') if x.get('fieldNumber')=='6825']==[668587456]
    assert data('h26v668587456')[1]['fieldNumber']=='6825'
    change(6825,'CM says Schmidt retained this frog in 1935. FMNH 21222 explicitly gives 6825 and Boulton. Only this entry in the 1931 Angola export carries that number. Accept the transfer link only. Chicago dates it 12 January like 21218–21, while CM gives 16 January as for 6823. Verify the day and Chicago’s uzungwensis determination independently.','f26','led22A-269',kind='Transfer documented')
    assert [x['key'] for x in results('un')]==[5000896829]
    assert data('rece145000896829')[1]['identifiedBy']=='Georg Haas'
    change(33516,'Haas includes this number among five paratypes. CM sent it to Haas in 1961. HUJ 7920 is the sole Jafura result, determined by Haas as richmondi, with Mathews and April 1954. Of the six CM types only 33516 and 33518 have zero remaining. CAS 93034 accounts for 33518. HUJ 7920 is a candidate pending a former number.','rec14543684549','hu26',kind=probable)
    for j in [120641156,120641161]:
        r=data('h26v'+str(j))[1]
        assert (r['stateProvince'],r['scientificName'],r['month'],r['year'])==('Mindoro','Sphenomorphus coxi divergens','11','1952')
    for c in ('P1770','P1773'):
        change(c,'Retain the syntype claim separately. CM sent two Taylor divergens to Illinois in 1965. UIMNH 57329–30 match both the full trinomial and Mindoro in November, inside the exchange sequence anchored at 57321–22. Treat them as a possible pair only. Illinois says 1952, after Taylor’s 1922 description, versus 1916 at CM. Check the tags and year before matching either individual.','tighe p. 50, Illinois pair from CM 14258',kind=probable)
    assert [x['key'] for x in results('ud')]==[1061374634]
    u=data('h26v1061374634')[1]
    assert u['catalogNumber']=='UCM:Herp:52144' and u['eventDate'].startswith('1918-08')
    change('R2722','CM records a 1965 Colorado exchange. UCM 52144 matches Steinbach, Buena Vista and August 1918 under Bothrops neuwiedi. The 1979 cataloguing note gives no CM number or type role. The 1966 CM list omits R2722. Seek the Colorado accession entry before accepting the link or the paratype claim.','uc26')
    assert sorted(x['catalogNumber'] for x in results('ui') if 'Cholla Bay' in x.get('locality',''))==['95795','95796']
    for c,field in [(40317,5784),(40328,5801)]:
        change(c,f'CJM {field} was one of two Cholla Bay whiptails sent to Kansas in November 1965. KU 95795–96 are the only pair from the station in the March Sonora return. Both give 29 March, inside CM’s 29 March–1 April interval. Probable lot only. Neither entry supplies a collector, old number or type status. Do not pair by order.','ku26',kind=probable)
    change('R137','Griffin’s cooki 137 agrees at 270 ventrals, 904 mm total and 170 mm tail. UMMZ 63920 from Bonda was first entered as Boa cookii. The June 1901 series also includes CM R138 and R142. CM retained R138 and sent R142 to Harvard in 1916. The neighboring Steinbach lots 63921–24 are Bolivian. Michigan gives no Smith credit or collection date for 63920. Check the April 1927 exchange receipt.','mi26')
    for c,tag in [(60583,12191),(60584,12273)]:
        change(c,f'Zimbabwe corroborates UM {tag} from 1966. CM places it at Malugwe Pan. The ZFMK paratype 34213 came from UM 12235, London’s 1975.777 from UM 12236 and Harvard’s from UM 12242. None is this number. Verify UM {tag} in Broadley’s original list on p. 21.','nu26')
    for c in range(2253,2257):
        d=out['P'+str(c)]
        tag=d['text'].split(' Taylor’s 1915')[0]
        change('P'+str(c),tag+' Taylor’s 1915 comparison names only Bunawan. His 1922 count of 15 would leave five for Lake Mainit after the type, two more from its station and seven from Luzon, if the count covers all three sites. The four Carnegie animals fit numerically. Their inclusion in 1915 still needs a contemporary list.')
    change('S8114','CM gives Meek’s FM 1026, June 1901. Gadow discusses about 71 balsas and illustrates Ixtla and Iguala together as nos. 6, 11 and 12 without a museum crosswalk. Chicago’s 1289 and 1350 are 1903 lots at other stations. Match the 1901 loan to Gadow’s comparison table before inferring a type role.','gad22 pp. 363–367, fig. 83 and comparison table')
    for numbers,tag,n,other in [
        ([67926,67927,67928],'092509',4,'67919, filed as fallax'),
        ([67929],'092510',2,'67920, filed as fallax'),
        ([67930],'092511',4,'67921, filed as fallax, and two Nessia'),
        ([67931,*range(67933,67938)],'092513',8,'holotype 67932 and a frog, 67879'),
        ([67938],'092514',6,'67923, filed as fallax, and four frogs'),
        ([67940],'092516',2,'67924, filed as fallax')]:
        for c in numbers:
            change(c,f'USNMFS {tag} occurs on {n} CM records, including {other}. It identifies a collecting series. Batuwita lists CM 67932 as holotype. Neither the shared code nor the separate Smithsonian paratype establishes this animal’s role. Check CM {c} in Greer’s original list.','skin19 Lankascincus gansi, material examined')
    change(67939,'CM gives USNMFS 092515, Diyadawa, 5 April 1977. Preserve the unsuffixed code. CM 89420 carries 092515E for a different skink on the same day. Batuwita’s CM material is the holotype 67932. Check 67939 by catalogue number in Greer’s series.')

