"""H013. Original Caribbean series, Whiteman field numbers and competing blindsnake names."""
from contextlib import closing
import json
import sqlite3
from seventh import accounts
from supplement import BASE, index

COPE='repSphaerodactyluscopei'
DATES='Bauer and colleagues date Thomas’s paper to 1966 despite its 1965 imprint. The journal uses 1965. The working authorship follows the bibliography and the later revision.'
FIELDS={
    65118:6976,65119:6985,65120:6989,65121:6991,65122:6992,65123:6999,
    65124:7007,65125:7016,65126:7021,65127:7032,65128:7065,
    65129:7140,65130:7145,65131:7146,65132:7147,65133:7151,
    66226:7709,66227:7773,66228:7774,66232:7900,66233:7901,66234:7946
}
ACCOUNTS={
    'om13':'Sphaerodactylus/omoglaux',
    'am13':'Antillotyphlops/monastus',
    'ag13':'Antillotyphlops/geotomus',
    'ar13':'Antillotyphlops/richardii',
    'ac13':'Antillotyphlops/catapontus',
    'an13':'Antillotyphlops/naugus'
}

def sources(cite):
    cite('bis13','Bishop, S. C. (1934). Description of a new salamander from Oregon, with notes on related species. Proceedings of the Biological Society of Washington 47, 169–172.',
         'https://archive.org/details/proceedingsofbi471934biol/page/170/mode/1up','pp. 169–171, six adults, measurement table on p. 170 and original type on p. 171')
    accounts(cite,{k:'https://reptile-database.reptarium.cz/'+p for k,p in ACCOUNTS.items()})
    cite('st13','Schwartz, A. & R. Thomas (1965). Subspeciation in Sphaerodactylus copei. Quarterly Journal of the Florida Academy of Sciences 27, 316–332.',
         'https://www.biodiversitylibrary.org/part/91663','pp. 322, 326–327 and 330, indexed text of the original accounts and material')
    cite('tm13','Thomas, R. (1966). Leeward Islands Typhlops. Proceedings of the Biological Society of Washington 79, 255–265.',
         'https://www.biodiversitylibrary.org/part/44297','pp. 257 and 260–261, indexed text of the two type lists and diagnoses')
    cite('to13','Thomas, R. (1982). A new dwarf Sphaerodactylus from Haiti. Proceedings of the Biological Society of Washington 95, 81–88.',
         'https://www.biodiversitylibrary.org/part/48239','p. 81, indexed original description, type and paratypes')
    cite('vi13','Thomas, R. (1966, imprint 1965). A reassessment of the Virgin Islands Typhlops with the description of two new subspecies. Revista de Biología Tropical 13.',
         'https://tropicalstudies.org/rbt/attachments/volumes/vol13-2/02-Thomas-Typhlops.pdf','pp. 190–193, both designation lists and comparison of labial flare and pigment')
    cite('pub13','Revista de Biología Tropical. Volume 13, number 2. Article record for R. Thomas.',
         'https://doi.org/10.15517/rev.biol.trop.1965.28628','Journal issue and stated publication date of 1 December 1965')
    cite('ba13','Bauer, A. M., J. D. Daza, A. Herrera-Martínez & O. E. Ospina (2021). The herpetological contributions of Richard Thomas. The Anatomical Record 304, 2095–2109.',
         'https://doi.org/10.1002/ar.24687','Bibliography of Richard Thomas, entry for the Virgin Islands reassessment with 1966 and 1965 dates')
    cite('th13','Thomas, R. & S. B. Hedges (2007). Eleven new species of snakes of the genus Typhlops from Hispaniola and Cuba. Zootaxa 1400.',
         'https://www.hedgeslab.org/pubs/184.pdf','p. 24, elevation of naugus and lists of the two island groups')
    cite('ant13','Hedges, S. B., A. B. Marion, K. M. Lipp, J. Marin & N. Vidal (2014). A taxonomic framework for typhlopid snakes from the Caribbean and other regions. Caribbean Herpetology 49.',
         'https://www.caribbeanherpetology.org/pdfs/ch49.pdf','pp. 25 and 44, table 3 and Antillotyphlops diagnosis and species list')
    cite('sp13','ICZN. International Code of Zoological Nomenclature, 4th ed. Subsequent spellings.',
         'https://code.iczn.org/formation-and-treatment-of-names/article-33-subsequent-spellings','Articles 33.3.1 and 33.4, prevailing usage and personal-name endings')
    loc={
        62559:'Collector number 5825 and 1960 paratype history',
        77161:'Holotype, 22 July 1962, specimen and tissue records',
        77220:'Holotype, V3939, collecting date and citation spelling',
        77221:'Holotype, V3694, discrepant year and original citation',
        81112:'Holotype and date, 5 August 1965',
        81115:'Holotype and date, 8 August 1965',
        81116:'Harvard paratype, collection date and type identification'
    }
    for n,f in FIELDS.items():
        raw=' '.join((BASE/f'hmc{n}.txt').read_text(encoding='utf8').split())
        assert f'R-{n}' in raw and f'collector number: {f} ' in raw
        if n<66000:
            assert ('Holotype' if n==65128 else 'Paratype')+' of Sphaerodactylus copei enodurus' in raw
        loc[n]='Whiteman collector number '+str(f)+', collecting date and '+('type identification' if n<66000 else 'comparison with material listed near Miragoâne')
    for n,detail in loc.items():
        cite('hv13'+str(n),f'Harvard Museum of Comparative Zoology. MCZbase, Herpetology R-{n}.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-'+str(n),detail)

def names(add,refs,NO,PRO,HOLD):
    add('SPHAERODACTYLUS COPEI CATAPLEXIS',20,NO,
        'The original description distinguishes head markings and pigmentation. Scale counts alone do not separate these forms. The regional checklist and current species account retain cataplexis.',
        'Verify the event year against the original tags. Check preserved pattern, sex and size individually. Neither the date conflict nor the later interpretation changes the original type role.',
        refs('st13 pp. 326–329, list continues onto p. 327','west p. 173, cataplexis',COPE,'ipt'),'Schwartz & Thomas, 1965')
    for sub,n,usnm,p,letter in [('ASTREPTUS',6,194029,4,'172'),('PELATES',21,194030,8,'173')]:
        add('SPHAERODACTYLUS COPEI '+sub,n,NO,
            'The later regional checklist and current specialist account retain '+sub.lower()+' under copei. The CM supplement lists these vouchers separately from the adjacent deuterus holotype.',
            'Compare the original ASFS tags, pigmentation and dorsal pattern with the 1975 diagnoses. Check possible intergradation. The description starting on p. '+str(p)+' is known through the catalogues here.',
            refs('ann51 McCoy & Censky, p. 327','west p. '+letter+', '+sub.lower(),COPE+' Synonymy, type locality and USNM '+str(usnm),'ipt'),'Schwartz, 1975')
    add('SPHAERODACTYLUS COPEI',14,NO,
        'The species name is retained across the regional and specialist accounts. Schwartz and Thomas distinguished populations around Haiti. CM records Shreve’s earlier identification on two of the Bahamian specimens.',
        'Retain species rank. Check head markings, color notes, scale characters and original field tags before assigning a subspecies. The regional interpretation of an introduced population cannot identify an individual.',
        refs('st13','ann39 Schwartz (1968), The geckos of the southern Bahama Islands, p. 255','west pp. 172–173, copei',COPE,'ipt'),'Steindachner, 1867')
    add('SPHAERODACTYLUS OMOGLAUX',1,NO,
        'The original species is retained in the same genus in the specialist account. Thomas explicitly included this Carnegie number in the type series.',
        'Check RT 7685 and the original jar label against the register. Sex and stage cannot be taken from the holotype.',
        refs('to13','om13','ipt'),'Thomas, 1982')
    for sub,key in [('monastus','am13'),('geotomus','ag13')]:
        raised=sub=='geotomus'
        change={'Genus':'Antillotyphlops','Subspecies':'Raised to species' if raised else 'No separate subspecies'}
        if raised:change['Species']='geotomus'
        add('TYPHLOPS MONASTUS '+sub.upper(),2,PRO,
            'Thomas distinguished the two historical forms by middorsal counts and the shape of the rostral. Thomas and Hedges list them as species in 2007. The 2014 revision places both in Antillotyphlops. '+('The former subspecies supplies the specific epithet.' if raised else 'The nominotypical repetition falls away at species rank.'),
            'Compare the scale counts, labial flare and labels against the described series. This is a name update for the designated vouchers.',
            refs('tm13','th13','ant13',key,'ann51 McCoy & Censky, p. 330','ipt'),'(Thomas, 1966)','Antillotyphlops '+sub,change,
            alternative='Pyron and Wallach retained a broader Typhlops, as indexed by the specialist account.')
    add('TYPHLOPS CATAPONTUS',2,HOLD,
        'This determination combines two separately designated paratypes. Thomas and Hedges recognized naugus at species rank on the diagnostic evidence in the original account. The later genus treatment lists both species.',
        'Keep each proposal with its own voucher. Check the two field tags and compare rostral shape, labial flare and pigmented rows. '+DATES,
        refs('vi13','th13','ant13','ac13','an13','pub13','ba13','ipt'),
        alternative='The later CM name treats both as Antillotyphlops catapontus. The original designation of 39612 differs.')
    add('TYPHLOPS RICHARDII',3,HOLD,
        'Hedges and colleagues place this species in Antillotyphlops and use richardi. The specialist account gives richardii for the 1844 name and retains that spelling. Article 33.4 treats switching these personal-name endings as a spelling change.',
        'Check the original printing on p. 290 and evidence of prevailing usage under Article 33.3.1. Verify the specimens against diagnostic head scales. The island alone does not establish the identification.',
        refs('ar13','ant13','sp13','ipt'),alternative='The later Carnegie release uses Antillotyphlops richardi. The specialist account uses Antillotyphlops richardii. Pyron and Wallach retained Typhlops.')


def cases(item,refs,numbers,out):
    from evidence import opinion,PRO
    # The four dated rows on printed page 170 are not individually numbered.
    assert out['8679']['kind']=='Unflagged paratype lead'
    out['8679'].update(
        text='Bishop described six adults. Four share the CM station and 27 January 1934 date. The table gives one female at 59.5 mm and three males at 51, 61 and 59 mm snout to vent, without catalogue numbers. The 13 January female is the holotype, USNM 95196. Tighe identifies CM 8679 and repeats the museum’s series note. Article 72.4.5 makes the other members paratypes. Confirm inclusion from the accession ledger or tag. The table cannot identify which animal reached Carnegie.',
        refs=refs('bis13','tighe p. 45, Plethodon dunni','orig72 Articles 72.4.1, 72.4.1.1, 72.4.5 and 72.4.7, membership and evidence','dunni','ipt'))
    expected=set(numbers('20383-20390 37805-37806 37883-37886 39445-39464 56776-56781 56783-56803 83302 40591-40594 39611-39612 90782-90784'))
    assert len(expected)==71
    with closing(sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)) as con:
        h,l=[json.loads(con.execute('select v from meta where k=?',(k,)).fetchone()[0]) for k in ('verbatim','later')]
        rs={int(c):(dict(zip(h,v.split('\t'))),dict(zip(l,p.split('\t')))) for c,v,p in con.execute(
            'select r.cat,r.verbatim,l.raw from records r join later l on l.exact_sid=r.sid where r.cat in ('+
            ','.join('?' for _ in expected)+')',tuple(map(str,expected)))}
    assert set(rs)==expected
    with closing(sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)) as con:
        raw=con.execute("select verbatim from records where cat='8679'").fetchone()[0]
    b=dict(zip(h,raw.split('\t')))
    assert b['eventDate']=='1934-01-27' and 'EAGLE CREEK' in b['locality'] and b['individualCount']=='1'
    assert not any(b[k] for k in ('sex','lifeStage','typeStatus','fieldNumber')) and 'TYPE SERIES' in b['occurrenceRemarks']
    supplement=index()
    def check(n,date,collector,tag='',count=1,flag=True):
        v,p=rs[n]
        assert v['recordedBy']==collector and (v['eventDate'],v['fieldNumber'])==(date,tag),n
        assert not v['sex'] and not v['lifeStage'] and int(v['individualCount'])==count,n
        assert v['preparations']==('whole animal in alcohol' if count else ''),n
        assert v['typeStatus']==('paratype' if flag else '') and bool(p['typeStatus'])==flag,n
        assert (p['fieldNumber'],p['eventDate'])==(tag,date),n
        return v,p
    def book(n):
        _,role,p=supplement[str(n)]
        assert role=='paratype' and p in (327,330)
        return f'ann51 McCoy & Censky (1982), p. {p}, CM {n}'
    def hv(keys):
        return ['hv13'+str(k) for k in keys]
    for n in range(39445,39465):
        v,p=check(n,'1964-07-24','NATIVES')
        assert v['locality']=='CAMP PERRIN' and '27:236' in p['typeStatus']
        item(n,'Year conflict',f'The description explicitly includes CM {n} in 39445–39464 on p. 327. The station and collecting credit agree. The authors and the 1966 CM catalogue give 24 July 1962. Both digital records give 1964. The later citation transposes p. 326 to 236. Harvard’s holotype dates to 22 July 1962 and its paratype R-62559 to a different 1960 series. Check the Carnegie register before any date correction.',
            refs('st13 pp. 326–327, X2765 and CM range','cm p. 256, cataplexis','hv1377161','hv1362559','ipt'),
            'Sphaerodactylus copei cataplexis Schwartz & Thomas, 1965')
    for lo,hi,tag,day,sub,site,usnm in [
        (56776,56781,26070,29,'astreptus','PAILLANT','194029'),
        (56783,56789,26017,20,'pelates','AQUIN','194030'),
        (56790,56803,25884,17,'pelates','AQUIN','194030')]:
        for n in range(lo,hi+1):
            code='ASFS V'+str(tag+n-lo)
            v,p=check(n,'1971-07-'+str(day),'THOMAS, RICHARD',code)
            assert site in v['locality'] and sub in p['typeStatus']
            detail=('The six paratypes share this event.' if sub=='astreptus' else
                'This is the seven-animal event. The adjacent 14 have earlier field numbers and dates.' if day==20 else
                'These 14 animals precede the seven with lower CM numbers by three days.')
            item(n,'Paratype evidence',f'The supplement explicitly includes CM {n}. Both releases record Thomas and {code} on {day} July 1971. {detail} The specialist account identifies USNM {usnm} as the holotype. Confirm the field code and original list in Schwartz (1975).',
                refs(book(n),COPE+' Types and type locality, '+sub,'ipt'),'Sphaerodactylus copei '+sub+' Schwartz, 1975')
    for n,site,keys,fields in [(37805,'MARBIAL',range(65118,65129),[6982,6986,6993,7008,7017,7020,7022,7044]),
                               (37806,'BASCAP',range(65129,65134),[7134,7135,7141,7142,7143,7144,7148])]:
        tag=rs[n][0]['fieldNumber']
        assert list(numbers(tag.replace(',','')))==fields
        v,p=check(n,'1961' if n==37805 else '1961-04-24','WHITEMAN, LUC',tag,len(fields),False)
        assert site in v['locality'] and set(fields).isdisjoint(FIELDS.values())
        detail=('The station matches the original type station. CM gives the year only. None of the eight field numbers matches the holotype MCZ R-65128 or ten paratypes at this station.' if n==37805 else
                'The date, collector and station agree with five listed paratypes. The seven CM field numbers specifically skip 7140 and 7145–7147. None matches MCZ R-65129–65133.')
        item(n,'Voucher comparison',detail+' The paper uses enochrus. The Harvard type citations read enodurus. Check individual tags within this lot. The evidence does not assign type status.',
             refs('st13 p. 322, enochrus and original MCZ list',COPE,'ipt',*hv(keys)),related=37806 if n==37805 else 37805)
    for n,tag in [(37883,7674),(37884,7763),(37885,7898),(37886,7899)]:
        earlier=n<37885
        v,p=check(n,'1961-08-'+('12' if earlier else '14'),'WHITEMAN, LUC','LW '+str(tag),1,False)
        assert ('BUTETE' if earlier else 'PEMEL') in v['locality'] and tag not in FIELDS.values()
        keys=[66226,66227,66228] if earlier else [66232,66233,66234]
        item(n,'Voucher comparison',f'Whiteman {tag} has a station and date compatible with Harvard’s comparison series. The three published MCZ records from that station have field numbers '+', '.join(str(FIELDS[k]) for k in keys)+'. No tag matches. The authors described intermediate patterns in this region. Check the individual pattern and tag before assigning a subspecies.',
            refs('st13 p. 330, vicinity of Miragoâne',COPE,'ipt',*hv(keys)))
    for n in range(20383,20391):
        retained=n in (20384,20385,20386,20390)
        v,p=check(n,'1941-06','CAMPBELL, GEORGE R',count=int(retained),flag=False)
        assert 'SHREVE' in v['occurrenceRemarks'] and 'Nassau' in v['locality']
        if n in (20384,20385):
            detail='Shreve used anthracinus in October 1941 and expressed doubt about the distinction in the note preserved by CM.'
        elif n==20387:
            detail='Shreve examined this material in October 1941. The January 1942 exchange leaves zero at CM. Verify the recipient and incoming number.'
        elif not retained:
            detail='CM says Shreve retained this animal at Harvard in '+('1945' if n==20383 else 'October 1941')+'. The count is zero. Verify the receiving number independently.'
        else:
            detail='Shreve’s October 1941 determination is recorded without the earlier epithet attached to two other entries. Keep this specimen separate.'
        item(n,'Voucher comparison' if retained else 'Transfer to check',detail+' Schwartz placed the Bahamian material called anthracinus under cataplexis. The introduced population is a lead for comparison only.',
             refs('ann39 Schwartz (1968), p. 255, Bahamian list','west p. 173, introduced population',COPE,'ipt'))
    v,p=check(83302,'1979-08-01','THOMAS, RICHARD','RT 7685')
    assert 'FOND PARISIEN' in v['locality']
    item(83302,'Paratype evidence','Thomas explicitly lists 83302 with the same data as USNM 221840. The date, station and collector agree. RT 7682 is a separate entry in the list. The holotype is an adult female. CM supplies neither sex nor stage for RT 7685.',
         refs('to13','om13','ipt'),'Sphaerodactylus omoglaux Thomas, 1982')

    for n,day,place,detail in [
        (40591,'02','SWEENEYS','The paper names 40591 individually. The site, date and collector agree. The holotype MCZ R-81112 was collected three days later.'),
        (40592,'02','UPPER GALWAY','The station, collector, distance and day agree. CM gives the direction as NI while Thomas prints NE. Check the original label. MCZ R-81112 was collected three days later.'),
        (40593,'07','CARLISLE','The account lists 40593–40594 from the type station on 7 August. The collecting credit and day match. Harvard’s holotype R-81115 and its paratype R-81116 were collected the next day.'),
        (40594,'07','CARLISLE','Thomas gives this number as the last of the CM pair collected on 7 August. The site and collector match. Harvard’s paratype R-81116 shares the holotype date of 8 August instead.')]:
        v,p=check(n,'1965-08-'+day,'THOMAS, RICHARD')
        assert place in v['locality']
        sub='monastus' if n<40593 else 'geotomus'
        item(n,'Locality conflict' if n==40592 else 'Paratype evidence',detail+' The export supplies no sex or field tag.',
            refs('tm13 p. '+('257' if n<40593 else '260')+', original designation',book(n),'ipt',
                 *hv([81112] if n<40593 else [81115,81116])),
            'Typhlops monastus '+sub+' Thomas, 1966',n+1 if n%2 else n-1)

    for n,tag,day,collector,island,sub in [
        (39611,'RT V 3942','18','THOMAS, RICHARD','Anegada','catapontus'),
        (39612,'DCL V 3740','13','LEBER, DAVID C','Virgin Gorda','naugus')]:
        v,p=check(n,'1964-08-'+day,collector,tag)
        assert v['island']==island and p['scientificName']=='Antillotyphlops catapontus'
        assert sub in p['typeStatus'].lower()
        first=n==39611
        change={'Genus':'Antillotyphlops'}
        if not first:change['Species']='naugus'
        evidence=('Thomas explicitly lists 39611 with the same event as the holotype. Station, date and Thomas credit agree. Harvard records V3939 on MCZ R-77220 and misspells the epithet in its citation. RT V 3942 belongs to the CM entry.' if first else
            'Thomas explicitly assigns 39612 to naugus. Leber, the station and 13 August 1964 agree. The later CM type text also names naugus, while its identification reads catapontus. The holotype is Harvard’s R-77221, V3694. Harvard gives 1962 for that other specimen against 1964 in print. Do not transfer its date to DCL V 3740.')
        reason=('The original paratype and the later CM identification support catapontus. The 2014 revision transfers this species to Antillotyphlops.' if first else
            'The individual designation, event and later type text support naugus. Thomas and Hedges raised naugus to species rank using the diagnostic characters in the original description. The 2014 revision lists it separately from catapontus in Antillotyphlops.')
        cited=refs('vi13 pp. 190–193, CM 39611 and 39612','ba13','pub13','th13','ant13','ac13','an13','ipt')
        item(n,'Paratype evidence' if first else 'Identification conflict',evidence,
             refs(book(n),'vi13 p. '+('190' if first else '192')+', designation','ipt','hv1377220' if first else 'hv1377221'),
             'Typhlops richardi '+sub+' Thomas, 1966',39612 if first else 39611,
             opinion(PRO,reason,'Check '+tag+' against the original tag, labial flare and pigmented rows. '+DATES,cited,
                '(Thomas, 1966)','Antillotyphlops '+sub,change,
                alternative='Pyron and Wallach retained the broad genus Typhlops.' if first else 'Both CM determinations retain catapontus. Verify the history of any subsequent reidentification.'))
    for n,day in [(90782,'1972-01-24'),(90783,'1970-01-20'),(90784,'1971-12-17')]:
        tag='DEH '+str(10744+n-90782)
        v,p=check(n,day,'MACLEAN, WILLIAM P',tag,flag=False)
        assert v['island']=='Saint Thomas' and 'HAHN' in v['occurrenceRemarks'] and p['scientificName']=='Antillotyphlops richardi'
        item(n,'Spelling conflict',f'MacLean collected the Hahn specimen {tag} on {day}. The DEH sequence is not chronological. The later record changes the genus and the ending richardii to richardi. No documented type link follows from a shared island. Check the original label and vertebral counts.',
            refs('ar13','ant13','vi13 pp. 189–190, comparisons with animals from the Virgin Islands','sp13','ipt'))

