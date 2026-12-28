"""Follow the original catalogues across changes of determination and custody."""
def sources(cite):
    for n in range(20128,20131):
        cite('bur'+str(n),f'Museum of Comparative Zoology, Harvard. MCZbase R-{n}.',
             f'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-{n}', 'Other identifiers and Carnegie exchange' if n==20128 else 'Remarks on loose tags, 4 June 2018, and exchange ledger')

def names(add,refs,HOLD):
    add('PHILODRYAS OLFERSII LATIROSTRIS',19,HOLD,
        'Griffin included one of these records under Liophis elaeoides. Its redetermination as Philodryas changes the identification question independently of its inclusion in the type series.',
        'Compare the ventral and subcaudal counts with Thomas’s determination and examine the remaining vouchers separately.',
        refs('griff pp. 187–189','cm p. 261','ipt'))

def cases(item,refs,opinion,PRO,out,numbers):
    out['38875'].update(kind='Catalogue conflict',text='The archive remark and CM 9.3 indicate a paratype, but Williams names MCZ 60055 as type and lists no CM 38875 or GW 619 among the paratypes. Discussion of Manneville does not identify this animal. Trace Whiteman’s tag and any prior number before accepting the designation.')
    out['38875']['refs'].update(refs('will'))
    for c,size in [(4223,'62'),(4224,'41.5'),(4225,''),(4226,'37')]:
        row=out[str(c)]
        row['refs'].update(refs('gall'))
        row['text']=('Gallardo explicitly identifies an adult female as the type. The Steinbach credit and locality agree with the 1966 catalogue. The archive has no collecting date. Check the tag.' if not size else
                     f'Gallardo lists this number as a paratype measuring {size} mm. The museum catalogue associates it with the type event. '+('CM reports exchange to Bokermann, WCAB 38035, April 1967. Check the destination.' if c==4226 else 'Check the recorded measurement against the tag.'))
    def more(anchor,cat,text,kind='Paratype evidence',extra=None,specific=None):
        r=out[str(anchor)]
        item(cat,kind,text,{**r['refs'],**(extra or {})},r['original'],str(anchor),specific)
    def burksi(why):
        return opinion(PRO,why,'Compare the label with the cited voucher and revised digit and scale characters before accepting this change.',
           refs('bur','repBrachymelesburksi','p17 p. 275','ipt'),'Taylor, 1917','Brachymeles burksi',{'Species':'burksi'},confidence='High')
    out['P1975']['specific']=burksi('The 2020 redescription identifies and illustrates Taylor’s name bearer. EHT 700, event and collecting credit agree with the P-series entry.')
    for c,field,event in [('P1976','705','Calapan in October'),('P1981','698','Sumagui in May')]:
        more('P1975',c,f'Siler and colleagues list an adult male paratype under the bare number. Taylor, {event} 1916 and EHT {field} distinguish the reptile from the unprefixed frog. The detailed account separates Calapan and Bansud even though the appendix groups the numbers.',
             specific=burksi('The revision assigns this listed Mindoro paratype to burksi. The detailed event and CM type catalogue identify the P-series voucher. CM 9.3 still gives bonitae.'))
    for c,field in [(1984,696),(1985,697)]:
        more('P1975','P'+str(c),f'The catalogue explicitly includes this Sumagui paratype from 3–10 May 1916. Verify EHT {field} against Taylor’s series. The revision does not explicitly refer this CM number.'+(' Check the separately mentioned embryo.' if c==1985 else ''))
    more('P1975','P1977','A 1935 transfer to the Field Museum and uncertain EHT 703 accompany this flag. Find a receiving number before associating it with a published paratype.','Transfer to check')
    for c,field in [(1983,701),(1987,702),(1988,707)]:
        more('P1975','P'+str(c),f'CM associates EHT {field} with this February 1925 exchange. Harvard records the three loose CM paper tags and three loose metal numbers together. R-20128 indexes R701, but R-20129 and R-20130 explicitly warn that assignments are uncertain. Do not equate this individual with the revision’s MCZ 20130.',
             'Identity conflict',refs('bur20128','bur20129','bur20130'))
    for c,field in [(65203,6644),(65204,6645)]:
        item(c,'Voucher conflict',f'The revision includes this adult male with the Boac material credited to Lumawig. CM gives Hahn, DEH {field}, January 1972, without a specific site. Check the original collection ledger before proposing burksi.',
             refs('bur','ipt','repBrachymelesburksi'),related='P1975')
    for c,field,sex in [(65206,6707,'male'),(65217,6772,'female'),(65220,6775,'female'),(65225,7811,'male'),(65227,7813,'female'),(65228,7814,'male'),(65230,7816,'male'),(65235,9530,'female')]:
        item(c,'Revised identification',f'The 2020 account names this adult {sex}. The CM record has DEH {field}, the cited collecting area, Lumawig and a date within 1971–72. Both CM snapshots retain the earlier bonitae determination.',
             refs('bur','ipt','repBrachymelesburksi'),related='P1975',specific=burksi('This exact Marinduque voucher was placed in burksi in the revision of the bonitae complex. The evidence is specimen-specific.'))
    out['P2052']['specific']=opinion(PRO,'The specialist account identifies this type and recognizes insularis following Zug. The type event independently identifies the P-series animal. CM 9.3 retains typus.',
        'Compare the type tag and original diagnosis with the revised treatment.',refs('p18 p. 237','cm p. 253','ipt','repHemiphyllodactylusinsularis'),'Taylor, 1918','Hemiphyllodactylus insularis',{'Species':'insularis'},confidence='High')
    more('P2052','P2053','The CM catalogue lists this number with the type and gives the same collecting data. Taylor and 20 May 1916 agree. Verify the diagnostic characters before applying the revalidation to this paratype.')
    more('R311','R309','Barbour names MCZ 11190 as paratype. CM records the same receiving number and a 1915 exchange. The Harvard entry agrees. Treat it as one animal across institutions.')
    more('R311','R310','The later CM catalogue lists 310. Barbour discusses three Link specimens but explicitly numbers the other two. Check inclusion and any exclusions in the original series independently of MCZ 11190.','Catalogue conflict')
    for n in numbers('44 59 91-102'):
        detail={92:'Rossman, January 1966',93:'MCZ, May 1916',97:'Illinois, 1965',100:'DZUSP, June 1977'}.get(n)
        more('R32','R'+str(n),'Griffin includes this number in the series. '+('The CM catalogue lists it. ' if n in [44,59,91,92,94,95,98,99,100] else 'It is absent from the 1966 list. ')+
             (f'CM records a transfer to {detail}. Trace the receiving number.' if detail else
              'CM reports it missing in 1982. Verify the inventory.' if n==96 else
              'Thomas redetermined it in 1976. Check the 192 ventrals and 96 paired subcaudals against the type series before assigning this individual.' if n==101 else
              'Reconcile the paper’s count with the original tags.'),
              'Transfer to check' if detail else 'Identification conflict' if n==101 else 'Catalogue conflict' if n in (96,102) else 'Paratype evidence')
    for n in numbers('2777 2797-2798 2780-2781 2804-2807'):
        more('R2808','R'+str(n),'Dixon explicitly lists this CM number as a paratopotype. The Steinbach credit and location agree. '+('CM records October 1921.' if n in [2777,2780,2781,2804] else 'CM has no date. Do not copy the holotype date.'))
    for n in numbers('29382 29384 32204 32137-32146 32244 32219'):
        note={32138:'CM records an exchange to Colorado in 1964.',32139:'CM records an exchange to Illinois.',32244:'CM records a loan loss in 1985.'}.get(n)
        more(32205,n,'Richmond lists this number as a paratype in the original description. '+('It is absent from the 1966 list. '+note+' Check the disposition ledger.' if note else 'The 1966 type catalogue independently lists it. Verify the original field label.'),
             'Disposition to check' if note else 'Paratype evidence')
    for c in range(9513,9516):
        more('S9512','S'+str(c),'Clay explicitly lists this number alongside the type in Sheppard’s series. Retain the published range of 15 January to 20 February 1937 instead of inferring an exact day.')

    printed=set(numbers('1 4 34-35 38 40 46 49 54-55 58 60-61 67-69 119-120 122-123 2710-2715 2723-2727 2729-2731 2771 2773 2801-2802 2814-2815 2819 2829 2856-2859 2877 2896 2902-2904 2913 2923-2926 2928 2933-2934 2959-2960 2963-2965'))
    incomplete=set(numbers('1 4 34-35 38 40 46 49 54-55 58 60-61 67-69 2752 2771 2829 2959-2960'))
    other=set(numbers('119-120 122-123 2856-2859 2928 2772 2773 2913'))
    for n in sorted(printed|{2722,2772,2922,2752,2943}):
        disposition={2801:'Transferred to DZUSP in 1977.',2964:'CM reports it missing.',2722:'Transferred to Colorado in 1965.',2772:'Transferred to Illinois in 1965.',2922:'Transferred to Illinois in 1965.'}.get(n)
        note=('The 1966 catalogue explicitly lists this number. ' if n in printed else 'The CM paratype flag lacks a corresponding number in the 1966 list. ')
        note+=('CM lacks a specific site. Do not supply the type locality from that list. ' if n in incomplete else
               'The archived place differs from the shared locality in the catalogue. Check the label. ' if n in other else
               'The CM place agrees with the type locality. ')
        note+=disposition+' Verify the disposition.' if disposition else 'Check inclusion in Amaral’s original series.' if n not in printed else 'Compare the label and labials with the revision.'
        more('R2728','R'+str(n),note,'Catalogue conflict' if n not in printed else 'Locality conflict' if n in other else 'Disposition to check' if disposition else 'Paratype evidence')
    for a,flags,link in [
        ('R109','108','Steinbach, date unrecorded'),('R42','47','Steinbach in Bolivia'),
        ('R206','207','Smith in Colombia'),('R264','263 265-267','the undated LeBoutelier series'),
        ('P988','985','Steinbach in Bolivia'),('P1040','1041-1042','Haseman in Bolivia'),
        ('P1891','1892-1893 1895 1898 1900-1904','Taylor’s December 1915 Negros collection'),
        ('R2606','2607-2609 2611-2614 2616','Taylor’s December 1915 Negros collection'),
        ('R2671','2672 2674-2675 2677 2679 2681','Taylor’s 1912–13 Bunawan series')]:
        for n in numbers(flags):
            more(a,a[0]+str(n),'The 1966 type catalogue explicitly lists this paratype with '+link+'. '+('Match the individual tag to the original field-number table.' if a=='R2671' else 'Check the original tag and subsequent disposition.'))
    for n in [2672,2674,2675,2677,2679,2681]:
        assert 'R'+str(n) in out
    for c in ['R2626','R2633','S8807','S8809']:
        more('S8806',c,'The 1966 catalogue lists this number with the type from Taylor’s Canlaon series. Preserve the original catalogue prefix when verifying the field number.')
    for a,c,where in [('S8806','S8808','MCZ, December 1942'),('S5619','S5620','Field Museum, 1933'),('S5619','S5622','MCZ, 1936'),
                      ('R2606','R2610','Illinois'),('R2606','R2615','MCZ, February 1925'),('R2671','R2673','MCZ, 1925'),('R2671','R2676','MCZ, 1925'),('R2671','R2680','Illinois')]:
        more(a,c,f'CM notes transfer to {where} and zero remaining. The 1966 catalogue omits this number. Trace the receiving entry before using the type flag as evidence of current holdings.','Transfer to check')
    more('R2671','R2678','Taylor’s table includes eleven animals. The 1966 list omits this number despite the compatible Bunawan interval. Check the field number and disposition.','Catalogue conflict')
    for n in (2669,2670):
        more('R2668','R'+str(n),'The 1913 Bunawan event fits the type series, but the CM catalogue prints 2869–70, numbers associated with South America. Establish the correspondence from Taylor’s field numbers before treating this as a typographical error.','Catalogue conflict')
    more('P2643','P2644','The catalogue gives 2544, which would identify a different gecko. P2644 has the relevant Lednicky collection, May–July 1917. Check the original register and label before correcting the citation.','Catalogue conflict')
