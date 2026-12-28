"""H019. Reassess type roles against descriptions, donor catalogues and ledgers.
Keep historic type flags, identification and the route of an exchange independent.
"""
import json
from fourteenth import record
from supplement import BASE

FL={14276:(167776,1324149060),14278:(167777,1324149062),14279:(167778,1324149077)}
MI={1987070966:('76697','5829-31','1931-01-12',('S5829','S5830','S5831')),
    1987172924:('80391','5935','1931-01-08',('S5935',)),
    1987185502:('80393','5927','1931-01-08',('S5927',))}
RAVINE={14182:(668663950,'FMNH 92809 via Bishop'),14184:(668598719,'FMNH 33900'),
        14185:(1987070480,'UMMZ 86162'),14186:(543710420,'CAS-SU 4459 via Stanford'),
        14187:(476568660,'MCZ A-24089'),14188:(1321043724,'USNM 108549')}
# Manually transcribed exchange cohorts. Exclude the Umtali and Michigan transfers.
CHI={18491:'5698 5700 5702 5704 5706 5710',18495:'5796 5800 5804 5808 5812 5816 5820 5824 5828 5836',
     18507:'5847 5851 5852 5853 5855 5856',18509:'5869 5880 5891 5893',18517:'5945 5949 5955 5956',
     18518:'5864 5867 5870 5872 5874 5878 5885 5889 5896 5900',
     18520:'5772 5776 5780 5784',18521:'5658 5662 5663 5664 5665 5666 5670',18522:'5675 5679 5683'}
ILL={'39879':57323,'38800':57325,'R308':57333,'32139':57334,'R97':57335,'29656':57336,'R2610':57337,'R2680':57338}
JULY=(25748,25749,25750,25751,25752,25753,25764,25765,25766,25767)
def fields(file):
    return {k.split('/')[-1]:v for k,v in json.loads((BASE/file).read_bytes()).items()}
def ext(k):
    return fields(f'gb19{k}.json')
def watch(k):
    return 'dest19'+str(k)
def sources(cite):
    for ref,title,url,loc in [
        ('gali19','Gali, F., A. Schwartz & A. Suarez (1988). A new subspecies of Leiocephalus personatus from Haiti. Proceedings of the Biological Society of Washington 101, 1–3.','https://archive.org/details/biostor-74676','p. 1, type, separate series and field numbers'),
        ('grip19','Crombie, R. I. (1986). Another new forest-dwelling frog from the Cockpit Country of Jamaica. Transactions of the San Diego Society of Natural History 21, 145–153.','https://archive.org/details/biostor-40465','p. 146, 59 paratopotypes, CM 112377–78'),
        ('hua19','Laurent, R. F. (1985). Description de Liolaemus huacahuasicus spec. nov. Spixiana 8, 241–249.','https://archive.org/details/biostor-48970','pp. 241–243, paratypes, FML 00683–84'),
        ('fml19','Scrocchi, G. J. & S. Kretzschmar (2017). Catálogo de los especímenes tipo de la Colección Herpetológica de la Fundación Miguel Lillo. Acta Zoológica Lilloana 61, 87–135.','https://www.lillo.org.ar/journals/index.php/acta-zoologica-lilloana/article/view/v61n2a01','pp. 110–111, FML 00683 and exchanges to Carnegie'),
        ('skin19','Batuwita, S. (2019). A review of the lizards of the endemic genus Lankascincus from Sri Lanka. Bulletin of the Museum of Comparative Zoology 162.','https://archive.org/details/bulletin-museum-comparative-zoology-162-003-211','Material examined under gansi and taylori, figs. 22–23, 36–43 and table 3'),
        ('ped19','Berger-Dell’Mour, H. & W. Mayer (1989). Pedioplanis husabensis. Herpetozoa 1.','https://lacerta.de/AF/Bibliografie/BIB_4368.pdf','Original designation and list of twenty SMWN paratypes'),
        ('ill19','University of Illinois Museum of Natural History. Amphibian and reptile catalogue.','https://api.gbif.org/v1/occurrence/search?institutionCode=UIMNH&limit=30&'+'&'.join('catalogNumber='+str(i) for i in range(57321,57339))+'','UIMNH 57321–57338, collector, date and historical identifications'),
        ('h19send','Harvard Museum of Comparative Zoology. Reptile accession ledger.','https://mczbase.mcz.harvard.edu/media/17690','R-18600, last row, pencil entry in Original Number, sex and collection date'),
        ('h19gris','Harvard Museum of Comparative Zoology. Amphibian accession ledger.','https://mczbase.mcz.harvard.edu/media/15212','A-24102–06, name, date, paratype marks and redistributed duplicates')]:
        cite(ref,title,url,loc)
    for n in (156222,156227,156228,156231,107864,107865):
        a=n<150000
        num=('A-' if a else 'R-')+str(n)
        txt=(BASE/(f'a19g{n-107863}.txt' if a else f'ga19{n}.txt')).read_text(encoding='utf8')
        assert num in txt and ('Paratopotype' if a else '1971-07-12/1971-07-13') in txt
        cite('har19'+str(n),'Harvard Museum of Comparative Zoology. Herpetology '+num+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+num,'Collector, collection date and catalogue entry')
    for i,field in enumerate([*range(25742,25748),*range(25760,25764)]):
        assert f'MCZ-FS-V{field}' in (BASE/f'ga19{156222+i}.txt').read_text(encoding='utf8')
    for n in CHI:
        z=fields(f'fmv{n}.json')
        assert z['catalogNumber']==str(n) and z['fieldNumber']=='see notes' and 'Boulton' in z['recordedBy']
        cite('ch19'+str(n),f'Field Museum. Amphibians and Reptiles {n}.',
             f'https://www.gbif.org/occurrence/{z["key"]}/verbatim','Collector, collection day, name and field-number annotation')
    for k in [*MI,*(j for i,j in FL.values()),*(i for i,j in RAVINE.values()),
              1320484362,1320328541,1317454261,1322169516,668602743,668500466,1450582194,1450582984,
              1317271954,1318974975,1318336095,1320554676,1319890362,6392029582,120530548,120640745]:
        z=ext(k)
        num=z['catalogNumber']
        if not num.startswith(z['institutionCode']):num=z['institutionCode']+' '+num
        cite(watch(k),num+'. Verbatim specimen record via GBIF.',
             f'https://www.gbif.org/occurrence/{k}/verbatim','Catalogue and field identifiers, event and type field')
    assert all((BASE/f).stat().st_size>50000 for f in ('gali19.pdf','grip19.pdf','hua19.pdf','fml19.pdf','led1915212.jpg','led1917690.jpg','skin19.txt'))

def cases(refs,out):
    before={c:d['kind'] for c,d in out.items()}
    changed=set()
    def update(c,kind,message,*keys):
        c=str(c)
        n=out[c]
        assert c not in changed and message.strip() and n['refs'],c
        changed.add(c)
        if kind:n['kind']=kind
        n['text']=message
        n['refs'].update(refs(*keys))
    def more(c,message,*keys,kind=None):
        update(c,kind,out[str(c)]['text']+' '+message,*keys)
    def relate(c,d):
        assert str(d) in out
        out[str(c)]['related']=str(d)
    update('41196',None,'McCoy designated the adult male CM 41196 and four paratypes. His variation section explicitly delimits the series as CM 41195–99. The separately discussed hatchling CM 41160 is outside that series.','orig72 Article 72.4.6')
    relate(41196,41160);relate(41160,41196)
    update('R198','Paratype evidence','The original description fixes R197 as holotype and names this female as a paratype. Its 508 mm total, 55 mm tail and 206 ventrals agree. Harvard identifies R198 as paratype R-11865 in the 1916 exchange. Its date cell is blank. January belongs two lines above, while Griffin gives June. The catalogue holotype flag is contradicted by both primary sources.','orig72 Article 72.4.5')
    update('R216','Holotype evidence','Griffin designated Ophidia 216 as the type. Smith, 22 scale rows, 4 mm diameter, 180 mm total and 2 mm tail match. Both later catalogues agree on holotype, contradicting the baseline paratype flag. The 1916 issue date and a 2014 missing inventory record are separate matters.','code Article 73.1.1, original designation')
    update('3503','Paratype evidence','Taylor’s original F334 points to CM 3501. This animal has EHT 335. The museum’s correction cites Taylor’s 1943 letter, and the 1966 list places 3503 among the paratypes. Retain that role. The field-catalogue claim to the holotype is inconsistent with the original designation.','code Article 73.1.1','orig72 Article 72.4.5')
    update('3501',None,'Taylor designated F334 in August 1912. The first part of EHT 334-506 agrees. The museum’s correction under 3503 names this specimen and the 1966 list concurs. Retain 3501 as holotype.','code Article 73.1.1')
    relate(3503,3501);relate(3501,3503)
    update('41160','Outside type series','Exclude this hatchling from the original type series. McCoy names CM 41196 and four paratypes, then defines the series again as 41195–99. His separate mention of 41160 concerns a colour character at 37.7 mm. The 1982 supplement adds the hatchling, but a later listing cannot extend that explicit series.','orig72 Articles 72.4.6–7, separate mention and later claims')
    update('R101','Probable range error','The evidence favours excluding 101 from the elaeoides series. Griffin’s prose includes it, but the fourteen rows on p. 188 skip it. The male Philodryas on p. 213 matches this number, 407 mm total, 99 mm tail, 192 ventrals and 96 paired subcaudals. Compare the original tag before correcting the register.','orig72 Article 72.4.1.1')
    update('4346','Unsupported type flag','The 1966 reference under 4346 identifies the 1918 Loveridge gecko S4346, not the 1922 Steinbach frog. The later export removes the frog’s designation. Exclude this number from supported paratypes unless an independent frog description can be found.','orig72 Article 72.4.7','asmo7')
    relate('4346','S4346')
    update('45851','Probable number error','The evidence supports this paratype. Schwartz printed CM 45821, a snake collected in 1967. The 1982 catalogue gives 45851, the Warren gecko matching the January 1965 interval and station. Verify ASFS V8593 on the loan sheet before emending the printed number.','orig72 Article 72.4.1.1')
    update('R2291','Excluded by reviser','Do not credit a paratype here. Leviton’s 1965 annotation excludes it from alcalai. The published alcalai list omits it, and the 1982 catalogue breaks the printed range for nuchalis taylori at 2291. The station and actual identity still need the label.','orig72 Article 72.4.1.1')
    for c in (43723,43724):
        old=record(c)[1]['occurrenceRemarks'].split('ANSP ')[1].split('.')[0]
        update(c,None,f'ANSP {old} is the former number. Cope describes both sexes without selecting a single type in that account. ANSP 9158 is called holotype in the later treatment. Until the basis of fixation and original series membership are established, the 1982 paratype label cannot distinguish a paratype from a former syntype.','code Article 73.2','lecto')
    for c in (32806,32807):
        update(c,None,'The museum associates this specimen with Burns’s original material and expressly denies a paratype role. Leave it unflagged. The 1962 review counts ten animals without linking this tag. Only the original 1954 series language and the corresponding tags can establish inclusion.','orig72 Articles 72.4.1.1 and 72.4.7')
    for c in range(3300,3304):
        if c==3300:continue
        update(c,None,'Keep Staurois and the competing type citation separate. The 1966 catalogue lists 3301–03 with Megalophrys holotype 3394. The CM collection interval includes the type date, but no unique field tag connects them. FMNH 22511 bears A3300/F319. Test the presence of vomerine teeth on this frog.','orig72 Article 72.4.1.1')
    update('3300',None,'Field Museum 22511, a stejnegeri paratype marked A3300/F319, is from November 1912. CM 3300 is a retained Staurois from July–September. The 1966 series begins at 3301. Do not link the two 3300 records without the original tag.','orig72 Article 72.4.1.1')
    for j in range(2253,2257):
        c='P'+str(j)
        t='Harvard received two Carnegie animals as R-20144 and R-20145. Their tags R975 and R974 remain unpaired.' if j<2255 else 'The retained Taylor tag is '+('R977.' if j==2255 else 'R976, accompanied by metal tag 37.')
        update(c,None,t+' All four tag numbers are consecutive. This supports one series but cannot bridge the difference between the lake event and the original type station. Taylor’s unnumbered additional material needs the field list.','led36686','orig72 Article 72.4.1.1')
    update('P2404',None,'Taylor describes young and adults without giving CM numbers. Bureau of Science 1780 was collected in June and this entry is dated July. The stream habitat is consistent. Its omission in 1966 predates the 1967 missing report. Check the inventory and original tag.','orig72 Article 72.4.7')
    update('10937',None,'Tighe reports lectotype selection of USNM 84300 and conflicting Cincinnati numbers 449 and 499. If CM 10937 was an original syntype, its role would now be paralectotype. Check the 1930 list and donor ledger. The CM paratype label alone does not resolve that question.','orig72 Article 72.4.7')
    update('45933',None,'The exchange to UCM 35751 is documented. Lorenzo, May 1964 and the former number agree. Colorado flags the animal but could not trace the designation. The supplement starts at CM 45934. Check JLL 7 against the original material before crediting a paratype.','orig72 Article 72.4.7')
    for c in ('S8113','S8114','S8115','S8116'):
        test={
          'S8113':'Marx cites lectotype 1294 and four animals at CNHM 1334. The CM individual bears FM 1334. Prove membership of the split before applying paralectotype.',
          'S8114':'The tag FM 1026 and June 1901 agree with the transfer. Marx lists different balsas numbers. Trace this Meek specimen to Gadow’s original series before accepting a type role.',
          'S8115':'Marx records the twelve parvisocius paratypes as earlier cotypes of communis australis. These two roles can coexist. Check the FM 1022 lot division against the later lectotype selection.',
          'S8116':'The specialist account names CM 8116, and CM gives FM 2535. The London lectotype would make an original syntype a paralectotype. Verify Barber’s individual in the split from the Chicago lot.'}[c]
        update(c,None,test,'orig72 Article 72.4.7','lecto Article 74.1.3')
    for j,num in enumerate(JULY,83051):
        typ,v,p=record(j)
        assert (typ,v['fieldNumber'],v['eventDate'])==('paratype','AS V'+str(num),'1971-07-20')
        pair=(156222,156227) if j<83057 else (156228,156231)
        series='V25742–47' if j<83057 else 'V25760–63'
        update(j,'Date conflict',f'Confirmed paratype. Gali and colleagues name CM 83051–60 under 12–13 July 1971. The adjacent Harvard run {series} and USNM 197383 support those dates. CM’s 20 July entry matches the published holotype event instead. Verify V{num} before changing the day or station.','gali19',watch(1320484362),*('har19'+str(i) for i in pair))
    for c,fld in [(112377,'040474'),(112378,'040475')]:
        typ,v,p=record(c)
        assert v['fieldNumber']=='USNMFS '+fld and v['eventDate']=='1975-07-12'
        update(c,'Paratype evidence','Crombie lists CM 112377–78 as paratopotypes, alongside MCZ 107864–65 and USNM 250005–11. The date and collector agree. Keep the original paratype status and compare the directional wording on the field sheet separately.','grip19','har19107864','har19107865',watch(1320328541))
        relate(c,224755-c)
    for c,sx,suffix in [(76256,'female',3),(76257,'male',4)]:
        typ,v,p=record(c)
        assert (v['sex'],v['eventDate'],v['fieldNumber'])==(sx,'1974-12-21',f'FML 00683/{suffix}')
        update(c,'Paratype evidence',f'Laurent included FML 00683–84 in the original series. The donor’s catalogue explicitly identifies this {sx} in the transfer of two paratypes from lot 00683 to Carnegie. Halloy, 21 December 1974 and the sex agree.','hua19','fml19')
        relate(c,152513-c)
    update(38970,'Paratype evidence','The specialist account explicitly lists CM 38970 among paratypes from MHNM 063. Both collectors and September 1956 agree. The component letter is unknown. The cited 063H belongs to AMNH 91508.','r9munoai Types, MHNM 063, CM 38970 and AMNH 91508')
    update(17781,'Paratype evidence','The 1982 type catalogue lists all 17 animals under CM 17781. The count and the 18 August 1939 event agree. Retain the paratype association at lot level. A later determination under jordani or metcalfi does not change that historical role. Examine components separately for present identification.')
    for c in range(18527,18531):
        assert 'GIFT FROM MCZ' in record(c)[1]['occurrenceRemarks']
        update(c,None,'Harvard’s original register marks A-24102 as type and the following entries as paratypes. The Griswold gift and dates fit. A-24106 includes redistributed duplicates, and Chicago 38247 is another paratype. None gives this CM number. A receipt or former lot number is needed.','h19gris',watch(668602743))
    for c in [*range(67925,67932),*range(67933,67941),89444,89453,89454]:
        typ,v,p=record(c)
        assert typ=='paratype' and 'gansi' in p['typeStatus']
        code=v['fieldNumber']
        if 67931<=c<=67937:
            assert code=='USNMFS 092513'
            context='This is one of six flagged paratypes sharing the event and field code of holotype CM 67932. Batuwita lists the holotype separately.'
        elif 67926<=c<=67940:
            context='USNM 255203 is a different paratype from 22 March, earlier than this event. Batuwita’s examined CM specimen was 67932.'
        elif c==67925:context='USNM 255197 is another paratype, collected three days later. The revised account identifies CM 67932 as the type.'
        elif c==89444:context='CM cites Greer directly in the remarks. The 1976 event differs from the 1977 holotype and the Smithsonian comparison.'
        elif c==89453:context='The 1983 Greer annotation is an identification. There is no collection date here to compare with the dated Smithsonian material.'
        else:context='This 1972 event predates the type collection. It differs from the 1977 Smithsonian comparison as well.'
        update(c,None,context+f' Retain the catalogue role provisionally. Match {code} against Greer’s complete list before confirming it.','skin19',watch(1318974975 if c==67925 else 1317271954))
        relate(c,67932)
    for c in (89457,89458,89459):
        v=record(c)[1]
        assert 'GREER' in v['occurrenceRemarks']
        update(c,None,'The Greer determination predates publication. Batuwita cites USNM 120326 under taylori but also figures it as the deignani holotype. Smithsonian records identify 120327 and 267734 as taylori paratypes. Neither supplies the CM tag '+v['fieldNumber']+'. Check the original list.','skin19',watch(1318336095),watch(1320554676),watch(1319890362))
    for c in (29084,29085,29086):
        v=record(c)[1]
        update(c,None,'The 1944 Lewellen entry '+v['fieldNumber']+' is distinct from the 1996 USNM holotype and FMNH 189962, a paratype collected in 1963. Older material was included, so age alone does not exclude this specimen. Verify the tag on p. 291.',watch(668500466))
    for c in (26042,29548,'R1467'):
        label={26042:'Brown’s 1941 field number 2341',29548:'Swanson’s 1951 record with three eggs','R1467':'Atkinson’s May–June 1901 entry'}[c]
        update(c,None,label+' is distinct from the New Brunswick Museum’s 1967 and 1988 paratypes. The modern synonymy does not settle series membership. Match this earlier collecting event to Grobman’s list on p. 178.',watch(1450582194),watch(1450582984))
    update(118695,None,'The description lists twenty SMWN paratypes, 4420–23, 4425–26, 4529–30 and 5307–18. The CM date and collector match the event of holotype 4424. PEM R16099 carries former number 5311 from 1986. Recover the Windhoek tag before assigning a place in the series.','ped19',watch(6392029582))
    # Keep the remaining unconfirmed roles as such. Narrow the test to the
    # distinguishing numbers, not whether the current names are synonyms.
    for j in (60583,60584):
        v=record(j)[1]
        update(j,None,'The relevant identifier for the original list is '+v['fieldNumber']+'. The other CM specimen has a different tag and collecting day. Neither is the named holotype UM 12380. Check Broadley’s paratype list and the donor register.')
        relate(j,121167-j)
    for j in (92650,92651,92652):
        update(j,None,'Golding’s '+record(j)[1]['fieldNumber']+' is separate from holotype CMFS 55317. Neither the same day nor the absence of paratypes in a holotype-only account decides the role. Match this field number in Wallach and Boundy’s original list.')
    for j in (89352,89353):
        update(j,None,'Rivero’s '+record(j)[1]['fieldNumber']+' distinguishes this animal from the other 17 November 1968 record. Frost dates publication to 1974 and CM cites 1972. Use the original series on p. 603 to verify the tag regardless of the issue date.')
    for j in (54053,54054):
        update(j,None,'Search for '+record(j)[1]['fieldNumber']+' at the earlier collecting site. The 1982 series starts at CM 54055. Its same-day collecting date cannot extend the list to the preceding pair. Confirm against Schwartz’s original designation on p. 218.','orig72 Article 72.4.1.1')
    update('R214',None,'Match the female’s 158 ventrals, 434 mm total and 85 mm tail against the lamari list on p. 255. The cited holotype is a different female. The nesos list on p. 256 concerns a separate designation.')
    update('S4843',None,'Check Maingot’s 15 August 1927 entry against the nesos list on p. 256. USNM 166717, collected in 1967, is the holotype. Do not transfer the adjacent lamari account to this specimen.')
    for j in (105995,105996,105997):
        name='anahuacus' if j==105995 else 'palaciosi'
        update(j,None,'The undated Lara-Góngora material spans two names. Use the '+name+' series and the original exchange slip for this number. The collector alone cannot establish a designation.','orig72 Article 72.4.1.1')
    update(92899,None,'Rivero’s July 1968 record gives UPRM 03412. Check that number among the additional material on p. 20. The holotype is UPRM 2926, so a match to the type locality alone would not decide this claim.')
    update(90370,None,'Trace Jackson’s DEH 7986 through the Hahn collection to Broadley and Watson’s p. 494. The 1982 catalogue names CM 61611–12 only. Its omission does not establish exclusion of material later numbered by CM.','orig72 Article 72.4.1.1')
    for c in range(14272,14282):
        typ,v,p=record(c)
        assert typ=='paratype' and v['eventDate']=='1938-11-09' and v['individualCount']=='0'
        if c in FL:
            num,k=FL[c]
            z=ext(k)
            assert (z['catalogNumber'],z['otherCatalogNumbers'],z['typeStatus'],z['eventDate'])==(str(num),'CM '+str(c),'Paratype',v['eventDate'])
            update(c,'Transfer documented',f'Florida Museum UF {num} explicitly records CM {c} as a paratype. Richmond, the collecting site and 9 November 1938 agree. This identifies one of the ten gifts Tighe could not trace. The route from Richmond and Green to Florida is undocumented.',watch(k))
        else:
            update(c,None,'Original paratype given to Richmond and Green in 1938. Florida identifies CM 14276, 14278 and 14279 among the ten gifts. None of those entries corresponds to this number. The other seven still need a receiving register.',*(watch(k) for _,k in FL.values()))
    for c,(k,label) in RAVINE.items():
        z=ext(k)
        assert int(z['year'])==1938 and str(z['day'])=='15'
        old={14182:'Chicago gives the former number 14182 and a paratype designation.',14184:'The recipient names Richmond and Green and marks the specimen as a paratype.',14185:'Michigan records both collectors and the matching date. Tighe supplies the former number.',14186:'The Stanford amphibian catalogue at CAS marks this specimen as a paratype.',14187:'Harvard gives the former number 14187 and a paratype designation.',14188:'Cochran prints the former number. Smithsonian registration followed in November 1939.'}
        update(c,'Transfer documented',f'Tighe traces this original paratype to {label}. The 15 October 1938 collecting event agrees. '+old[c],watch(k))
    for key,(number,tag,date,cm) in MI.items():
        z=ext(key)
        assert z['catalogNumber']==number and z['fieldNumber']==tag and z['eventDate']==date and int(z['individualCount'])==len(cm)
        for c in cm:
            _,v,_=record(c)
            assert v['eventDate']==date and 'MUSEUM OF ZOOLOGY' in v['occurrenceRemarks'] and v['individualCount']=='0'
            if len(cm)>1:
                desc='Michigan groups all three Carnegie numbers 5829–31 in UMMZ 76697. The lot contains three animals. Both Boultons and 12 January agree with Schmidt’s series. This accounts for the 1935 transfer without assigning a separate jar to each number.'
            else:
                desc=f'Michigan gives field number {tag} on UMMZ {number}. One animal, both Boultons and 8 January 1931 agree with the Carnegie record in Schmidt’s series sent in September 1936.'
            update(c,'Transfer documented',desc,watch(key))
    update('S4380','Transfer documented','Harvard’s original ledger explicitly marks male R-18600 as sent to Carnegie. The former number, Loveridge and 6 September 1922 agree. Harvard’s online disposition is unknown. The transfer supports the link to S4380, while topotype describes origin only.','h19send')
    for num,cohort in CHI.items():
        z=fields(f'fmv{num}.json')
        for n in cohort.split():
            c='S'+n
            _,v,_=record(c)
            assert 'TO FMNH, 1933' in v['occurrenceRemarks'] and v['individualCount']=='0'
            assert v['eventDate']==f'1931-01-{int(z["startDayOfYear"]):02d}' and z['startDayOfYear']==z['endDayOfYear']
            text=out[c]['text'].split('CM records a transfer')[0].strip()
            assert 'recipient' not in text,c
            text+=f' Carnegie records a 1933 Chicago exchange. FMNH {num} agrees on collecting day, collectors and taxon at species level. Its field column refers to notes. This is a candidate for {len(cohort.split())} outgoing numbers, with no individual pairing established.'
            update(c,'Transfer evidence',text,'ch19'+str(num))
    update('S5713',None,'Schmidt includes this number. CM records the 1933 exchange and Broadley’s later determination. Chicago 18524 belongs to field number 5992 from a different day. Exclude that match. Check the receipt for the 15 January animal.','fm18524')
    for c in ('S5827','S5858','S5892','S5937'):
        text=out[c]['text'].split('CM records a transfer')[0].strip()
        update(c,None,text+' Carnegie sent this number to Broadley in 1967. Look for the Umtali accession separately from the Chicago and Michigan consignments.')
    # Match the entire 1965 accession block, using the neighbouring entries as controls.
    block={int(z['catalogNumber']):z for z in json.loads((BASE/'a19ill.json').read_bytes())['results']}
    assert set(block)==set(range(57318,57349)) and 'Anolis' in block[57320]['scientificName'] and 'Furcifer' in block[57339]['scientificName']
    for c,num in ILL.items():
        z=block[num]
        assert 'rec14'+str(z['key']) in out[c]['refs'] and '1965' in record(c)[1]['occurrenceRemarks'],c
        comment={
         '39879':'Wallace, Carr and 14 February 1933 agree. It lacks DBUF 43.',
         '38800':'Laurent and Gans list CM 38800 as a paratype. The recipient agrees on Gans and 1961.',
         'R308':'Barbour includes this number. Link and June 1913 fit the original interval. Harvard’s 1915 animal is distinct.',
         '32139':'Richmond lists the number as a paratype. The collector and 27 May 1953 agree.',
         'R97':'Griffin gives 163 ventrals, 425 mm total and 73 mm tail. Steinbach and typhlus match, but the recipient lacks measurements.',
         '29656':'Silverman and December 1950 fit. Illinois uses isabellae and gives no type statement. Check the description year separately.',
         'R2610':'Taylor and 23 December 1915 agree. The 1966 CM list omits this number.',
         'R2680':'Taylor and 1912 fit the recorded interval. The 1966 CM list omits this number.'}[c]
        update(c,'Transfer evidence',comment+f' UIMNH {num} is the only corresponding entry in the 57321–38 exchange sequence anchored by Tighe’s pair. The 1965 transfer is recorded at CM. A donor number is still needed for confirmation.','ill19 UIMNH 57321–38, especially '+str(num),'tighe p. 50, CM 14258, UIMNH 57321–22')
    for c in ('P1770','P1773'):
        update(c,None,'Keep the syntype role under the original collective designation. CM sent two in 1965. UIMNH 57329–30 fit the sequence and Taylor, but give November 1952 instead of 1916. Other Illinois frogs also bear the 1952 date, so it cannot simply be corrected by inference. Check both tags without assigning order.','ill19 UIMNH 57328–31',watch(120530548),watch(120640745))
    for c in (152066,152067):
        v=record(c)[1]
        update(c,'Transfer evidence',f'The two October 1983 Carnegie exchanges have two Smithsonian candidates, USNM 563009–10, with matching month, city and identification. Neither supplies the field entry {v["fieldNumber"]}. Do not pair by order. The 2005 topotype annotation gives no name-bearing role.',watch(1317454261),watch(1322169516))
    for c in ('3396','3397'):
        update(c,'Transfer evidence','The two 1925 Carnegie exchanges match the pair at MCZ A-10473–74 by species, collector and event. The original ledger gives neither former number. Treat the pair as a set. Adjacent paratype marks concern other species.')
    for c in ('P1951','P1953'):
        update(c,'Transfer evidence','The 17 February 1925 exchange is documented at both museums. Harvard R-20105–06 have Taylor numbers R636 and R642. Both match the June 1913 series. Neither source assigns a particular Taylor tag to this CM number.')
    for c in ('29143','4226'):
        ref='38032' if c=='29143' else '38035'
        assert 'WCAB '+ref in record(c)[1]['occurrenceRemarks']
        update(c,'Transfer evidence',out[c]['text'].rsplit('. ',1)[0]+'. The link is explicit at Carnegie. A separate receipt is missing.')
    for c in ('3264','3265','3348','3349','3594','P2408','P1938','R2255'):
        update(c,None,out[c]['text'].split(' Check the exchange')[0]+' No dispatch is recorded at Carnegie.')
    for c in ('70121','70142'):
        more(c,'The 2017 Fundación Miguel Lillo type catalogue gives no capillitas entry establishing this transfer. Its huacahuasicus exchange concerns different specimens.','fml19 Reptilia, Liolaemus accounts and exchange notes')
    for c in ('40317','40328','40333','40335','40338','40353'):
        v=record(c)[1]
        assert 'NOV 1965' in v['occurrenceRemarks']
        update(c,None,out[c]['text'].rsplit('. ',1)[0]+'. Match '+v['fieldNumber']+' against the November dispatch list before pairing the numbers.')
    more('20143','The 1941 Viosca tag PV 474 is the necessary match. A shared nettingi epithet on the Colorado Plethodon lot is unrelated.','cat1735943')
    update('139392',None,'The August 1948 date and JAF 1207 support a connection to the original dixi series. The account groups eight specimens under two codes. This is a single Carnegie animal. The field tag cannot establish which one without the Fowler accession record.')
    update('17385',None,'The juvenile female in Klauber’s collection was collected by Beatty in 1939. CM records the November 1941 transfer. Its later citation to 1930 predates collection. SDNHM 34607 is a paratype from the same collector, station and year. Check Klauber’s no. 17385 and the missing former number before accepting the match.')
    more('36280','Do not extend the WCAB numbers for the 1967 exchanges to this undated transfer.')
    for c in ('R92','R12','R312'):
        more(c,'The three Rossman exchanges share a shipping month. Use the separate scale and length series to identify each receiver entry.')
    more('R100','Keep this Vanzolini transfer separate from the two earlier transfers in the same type series.')
    update('R137',None,'Griffin’s Boa cooki no. 137 matches 270 ventrals and lengths of 904 and 170 mm. CM records an April 1927 transfer to the Museum of Zoology. UMMZ 63920 agrees geographically and retains the cookii name under ruschenbergerii. Neither donor number nor collector confirms the match.')
    for c in ('6714','6823','6825'):
        if c=='6825':update(c,None,'Chicago 21222 gives 6825 and Boulton but reports 12 January in both day fields. The CM event is 16 January. The date difference and the later uzungwensis determination need the original tag.','fm21222')
        else:update(c,None,out[c]['text'].split(' Check the receiving')[0]+' Chicago 21222 explicitly gives 6825, excluding this number.','fm21222')
    update('33516',None,'Haas lists CM 33516 among five animals, without assigning each a sex. For the April 1961 exchange to Hebrew University, HUJ 0000007920 matches Mathews, April 1954, station and richmondi identification. The receipt must still tie it to Carnegie by number.')
    intended={c for c,k in before.items() if k in ('Type conflict','Type-series conflict','Paratype to check','Transfer to check')}
    assert len(intended)==212 and intended<=changed,(len(intended),sorted(intended-changed))

