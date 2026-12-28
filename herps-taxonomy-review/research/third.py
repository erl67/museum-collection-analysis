"""H003. Original flags are independent of later type history."""
ASW = {
    'nanay':'Anura/Bufonidae/Atelopus nanay',
    'dunni':'Caudata/Plethodontidae/Plethodontinae/Plethodon dunni',
    'disc':'Anura/Alytidae/Discoglossus galganoi',
    'quech':'Anura/Bufonidae/Rhinella quechua',
    'fluv':'Anura/Bufonidae/Peltophryne fluviatica',
    'riv':'Anura/Hylidae/Dendropsophus riveroi',
    'fue':'Anura/Hylidae/Boana xerophylla',
    'mood':'Anura/Dicroglossidae/Dicroglossinae/Fejervarya moodiei',
    'parv':'Anura/Dicroglossidae/Dicroglossinae/Limnonectes parvus',
    'spin':'Anura/Rhacophoridae/Rhacophorinae/Nyctixalus spinosus',
    'grand':'Anura/Ranidae/Hylarana grandocula',
    **{n:'Anura/Ceratobatrachidae/Ceratobatrachinae/Platymantis '+n for n in ['hazelae','dorsalis','laticeps']},
    **{n:'Anura/Megophryidae/Megophryinae/Megophrys '+n for n in ['ligayae','stejnegeri']},
    **{n:'Anura/Brachycephaloidea/Eleutherodactylidae/Eleutherodactylinae/Eleutherodactylus '+n for n in
       'alcoae lamprotes glaphycompus apostates warreni chlorophenax sommeri lucioi rhodesi'.split()}
}
def sources(cite):
    for key,s in ASW.items():
        path,name=s.rsplit('/',1)
        cite(key,'Frost, D. R. (2026). Amphibian Species of the World 6.2. American Museum of Natural History.',
             'https://amphibiansoftheworld.amnh.org/Amphibia/'+path+'/'+name.split()[0]+'/'+name.replace(' ','-'),name+', type account, combinations and comment')
    for cat in ['R-20089','R-20090','R-11865','A-10473','A-10474']:
        cite('mcz'+cat[2:],'Museum of Comparative Zoology, Harvard University. MCZbase, Herpetology '+cat+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+cat,cat+', type citations, identifiers, catalogue remarks and parts')
    for key,name in [('namR','Panaspis namibiana'),('nzing','Hemidactylus nzingae'),('sax','Anolis saxatilis'),
                     ('cyclR','Cyclocorus lineatus'),('dumer','Micrurus dumerilii')]:
        cite(key,'Uetz et al., eds. The Reptile Database. '+name+'.',
             'https://reptile-database.reptarium.cz/'+name.replace(' ','/'),name+', classification, types and synonymy')
    cite('orig72','ICZN. International Code of Zoological Nomenclature, 4th ed.',
         'https://code.iczn.org/types-in-the-species-group/article-72-general-provisions/','Articles 72.4.1, 72.4.1.1 and 72.4.5, inclusion in a type series')
    cite('pit','Pitogo et al. (2026). Southern Philippine forest frogs confused with P. dorsalis. Zootaxa 5884, 271–300.',
         'https://doi.org/10.11646/zootaxa.5884.2.3','Abstract, evidence for reinstatement. Placement on p. 292 reported by Frost')
    cite('orr','Orrico et al. (2017). Taxonomy of Hypsiboas crepitans. Salamandra 53, 99–113.',
         'https://antoinefouquet.wordpress.com/wp-content/uploads/2012/09/orrico_et_al2017.pdf','pp. 104, 107–108, holotype of H. fuentei and fig. 5D')
    cite('nam','Ceríaco, L. M. P., W. R. Branch & A. M. Bauer (2018). A new species of African snake-eyed skink from central and northern Namibia. Zootaxa 4527, 140–150.',
         'https://doi.org/10.11646/zootaxa.4527.1.12','pp. 142–146, paratypes, fig. 2 and table 1, CM 130371')
    cite('corr','Ceríaco et al. (2020). A correction to a recent review of the genus Hemidactylus from Angola. Zootaxa 4861, 92–106.',
         'https://doi.org/10.11646/zootaxa.4861.1.6','Abstract, historical material reassigned. Individual number requires the full correction')
    cite('lev','Leviton, A. E. (1967). Contributions to a review of Philippine snakes IX. The snakes of the genus Cyclocorus. Philippine Journal of Science 94(4).',
         'https://researcharchive.calacademy.org/research/herpetology/philippine_collection/phil_pdfs/pjs_94_519.pdf','Cover imprint and pp. 529–530, original paratype list')
    cite('bus','Busack, S. D. (1986). Biochemical and morphological differentiation in Spanish and Moroccan populations of Discoglossus and the description of a new species from southern Spain. Annals of Carnegie Museum 55.',
         'https://archive.org/details/annalsofcarnegi551986carn/page/54/mode/1up','p. 54, original designation, list and diagnosis')
    cite('vol7','Holland, W. J., ed. (1920). Memoirs of the Carnegie Museum 7.',
         'https://archive.org/details/memoirsofcarnegi07carn','Prefatory note p. iii and contents p. v. Issue 3 appeared in November 1916')
    cite('griff','Griffin, L. E. A catalog of the Ophidia from South America. Memoirs of the Carnegie Museum 7. BHL dates this account to 1916.',
         'https://www.biodiversitylibrary.org/part/34484','pp. 216–217, Elaps colombianus, type allocation and measurements')

# These separate rows keep similarly dated collections and author credits distinct.
FROGS=[
    ('45889','alcoae',1,1971,26,'Rodgers, 19 May 1969, ASFS V26794. The distance and direction in the type locality agree.'),
    ('54091','lamprotes',1,1973,253,'Thomas, 26 June 1971. The account gives about 2.5 km against 2 km in CM. Check the field notes before refining the locality.'),
    ('54092','glaphycompus',6,1973,257,'Joseph and Thomas, 22 June 1971. The town agrees apart from spelling. Its five flagged associates require their own list.'),
    ('54093','apostates',1,1973,262,'Joseph and Thomas, 24 June 1971. The approximate offset agrees. Distinguish the later chlorophenax event nearby.'),
    ('54138','warreni',2,1976,26,'ASFS V20253. CM credits local collectors for Warren and gives an August 1970 interval. The island and vicinity agree.'),
    ('56833','chlorophenax',1,1976,168,'ASFS V25120. CM credits a local collector on 26 June 1971. The offset agrees. Compare CM 54093, a different species and event.'),
    ('56837','sommeri',14,1977,68,'ASFS V38412, 19 June 1974. The locality offset agrees. This number also anchors the earlier subspecies of wetmorei.'),
    ('60537','lucioi',1,1980,105,'Sommer, 8 July 1979, ASFS V49833. The offset agrees. This is a separate type from the one described three pages later.'),
    ('60538','rhodesi',1,1980,108,'Local collector, 18 July 1979, ASFS V50029. The offset and elevation agree with the cited type locality.')
]
def names(add,refs,ss,NO,PRO,HOLD,OPEN):
    add('PANASPIS WAHLBERGI',14,HOLD,'Historical use of wahlbergi included more than one snake-eyed skink. Only one of these records occurs in the checked Namibian description.',
        'Check each specimen against the diagnosis and its collection event. Do not transfer the other thirteen with the paratype.',refs('nam','namR','ipt'))
    add('HEMIDACTYLUS LONGICEPHALUS',2,HOLD,'The two records received different later determinations. A description and its correction both affect the interpretation of Angolan material.',
        'Compare the two labels, dorsal markings and scales. The 2020 correction concerns ANSP 32189 and three AMNH specimens. The 2021 revision places that later species under nzingae.',refs('nzing','corr','nzg11','nz12','lbr12','ipt'),alternative='CM 9.3 calls one specimen H. nzingae. The Field Museum uses muriceus for the other.')
    add('ANOLIS WHITEMANI',1,HOLD,'The Reptile Database follows Köhler and colleagues in placing whitemani under saxatilis. The original list has no direct CM citation. Check the regional application of the revision.',
        'Compare Williams’s paratypes and the field tag with the revision, including its unassigned populations.',refs('sax','ipt','will'),alternative='CM 9.3 retains Anolis whitemani Williams, 1963.')
    add('ATELOPUS NANAY',1,NO,'Frost recognizes the original binomial. Both CM versions agree on the species.',
        'Confirm the separate paratype claim in Coloma’s original list.',refs('nanay','ipt'),'Coloma, 2002')
    add('PLETHODON DUNNI',10,NO,'Both the North American checklist and the specialist account recognize the same species and combination.',
        'Check labels independently of the type-series question for CM 8679.',ss('p. 18','dunni'),'Bishop, 1934')
    for label,number in [('CYCLOCORUS LINEATUS ALCALAI',18),('CYCLOCORUS LINEATUS',18)]:
        add(label,number,PRO,'The current reptile treatment places the Philippine genus in Cyclocoridae. The recorded name is retained at its existing rank.',
            'This family placement applies to the recorded genus only. Treat the exchange history and any finer determination separately.',
            refs('cyclR','lev','ipt'),'Leviton, 1967' if 'ALCALAI' in label else '(Reinhardt, 1843)',
            label.capitalize(),{'Family':'Cyclocoridae'},'The later CM classification uses Lamprophiidae for alcalai.')
    add('MICRURUS DUMERILII COLOMBIANUS',4,NO,'The specialist account recognizes the combination under Micrurus. Griffin printed colombianus. The later CM type text uses columbianus, although the determination itself has the original spelling.',
        'Keep the corrected publication year distinct from the unresolved exchange date.',refs('griff','dumer','ipt','mcz11865','vol7'),
        '(Griffin, 1916)',alternative='The CM type catalogue and later export cite 1915. The volume preface dates Memoir 3 to November 1916, in agreement with MCZ.',history='Elaps colombianus Griffin, p. 216')
    add('DISCOGLOSSUS JEANNEAE',100,HOLD,'Busack distinguished his species by three enzyme loci and morphology. Frost includes it in D. galganoi. A broad hybrid zone and disagreements over rank complicate translation of the larger series.',
        'Compare type-series labels and genetic sampling against each collecting event before deciding the rank and series coverage.',
        refs('disc','bus','ipt'), 'Busack, 1986',alternative='D. galganoi jeanneae treats the form as a subspecies. CM retains species rank.')
    add('BUFO QUECHUA',4,PRO,'Frost traces Gallardo’s species to Rhinella in the treatment by Chaparro Auza and colleagues. The CM catalogue identifies all four type numbers.',
        'Retain the specific epithet. Trace the transferred paratype separately.',refs('quech','cm p. 245, Bufo quechua'),'(Gallardo, 1961)','Rhinella quechua',{'Genus':'Rhinella'},history='Bufo quechua Gallardo, 1961')
    add('PELTOPHRYNE FLUVIATICA',11,NO,'Frost supports the feminine ending in Peltophryne. The original Bufo combination used fluviaticus.',
        'Check the ten flagged paratypes against the publication.',refs('fluv'),'(Schwartz, 1972)',history='Bufo fluviaticus Schwartz, 1972')
    add('HYLA RIVEROI',3,PRO,'Faivovich and colleagues transferred the species to Dendropsophus in 2005. The type account connects the former combination to CM 37433.',
        'The genus transfer preserves riveroi. Check the two associated numbers and the count of the larger lot separately.',refs('riv','ipt'),'(Cochran & Goin, 1970)','Dendropsophus riveroi',{'Genus':'Dendropsophus'},history='Hyla riveroi Cochran & Goin, 1970')
    add('HYLA FUENTEI',1,PRO,'Orrico and colleagues examined photographs of this very holotype. They placed fuentei in synonymy with the older xerophylla, now in Boana. The shared morphology supports the name change.',
        'Compare the specimen to figure 5D if the record is revised. Keep the type association with fuentei.',refs('orr','fue','ipt'),'(Duméril & Bibron, 1841)','Boana xerophylla',{'Genus':'Boana','Species':'xerophylla'},
        'CM 9.3 retains Hyla fuentei. Frost records the later nomenclatural debate and retains the synonymy.',history='Hyla xerophylla Duméril & Bibron, 1841 precedes Hyla fuentei Goin & Goin, 1968.')
    for cat,ep,n,year,page,event in FROGS:
        old='Eleutherodactylus '+('wetmorei ' if ep=='sommeri' else '')+ep
        why='Frost recognizes the same binomial and ties the name to CM '+cat+'.'
        if ep=='sommeri':why='Schwartz described a subspecies of wetmorei. Frost documents its elevation to the species already recorded here.'
        add('ELEUTHERODACTYLUS '+ep.upper(),n,NO,why,'Check the original diagnosis and labels before drawing conclusions about any individual beyond the documented type.',refs(ep),f'Schwartz, {year}',history=f'{old} Schwartz, {year}, p. {page}')

    add('PLATYMANTIS DORSALIS',13,HOLD,'Brown and Inger included laticeps in dorsalis. Pitogo and colleagues reinstated laticeps using comparisons of morphology, calls and genetic data. CM 3496 carries the name directly.',
        'Reassess the four other members of the original series and the remaining frogs individually, starting with labels and the 2026 diagnostic characters.',
        refs('t20 p. 317, Cornufer laticeps','cm p. 246','pit','laticeps','dorsalis','ipt'),alternative='The later CM export still assigns all thirteen to dorsalis.')
    add('LIMNONECTES CANCRIVORUS CANCRIVORUS',2,HOLD,'The former cancrivora complex includes Taylor’s moodiei. The later publisher distinguishes the two records. Only the name-bearing specimen is directly linked here.',
        'Revisit the second identification using diagnostic characters, including adult proportions, and independently documented provenance.',refs('mood','ipt','t20 p. 234','cm p. 249'),alternative='The older broad treatment united moodiei with cancrivora.')
    add('RANA GRANDOCULA',6,PRO,'Frost places the species in Hylarana and includes Rana philippinensis in its synonymy. Two different original holotypes therefore occur under one recorded name.',
        'This proposal concerns the genus only. Preserve the two separate name-bearing functions and check the contested field label on CM 3503.',
        refs('grand','t20 pp. 266 and 274','cm pp. 248–249','ipt'),'(Taylor, 1920)','Hylarana grandocula',{'Genus':'Hylarana'},
        'CM 9.3 uses Pulchrana as a genus. The broader Hylarana treatment retains the species in the same lineage.',history='Rana grandocula Taylor, 1920')
    for ep,n,old,detail,pp,cm in [
        ('hazelae',21,'Philautus hazelae','Platymantis hazelae retains the epithet. The original date conflicts with the later catalogue.','298','247'),
        ('parv',3,'Rana parva','The recorded Limnonectes parvus already reflects the transfer and agreement of the ending.','241','249'),
        ('spin',1,'Hazelia spinosa','The recorded Nyctixalus spinosus reflects the later combination and masculine ending.','292','246')]:
        name={'hazelae':'PLATYMANTIS HAZELAE','parv':'LIMNONECTES PARVUS','spin':'NYCTIXALUS SPINOSUS'}[ep]
        add(name,n,NO,detail+' Frost links the accepted usage to the Carnegie type.',
            'Retain the historical combination with its original type. Check labels for limits of the series.',refs(ep,'t20 p. '+pp,'cm p. '+cm),'(Taylor, 1920)',history=old+' Taylor, 1920')
    for ep,n,pp in [('ligayae',2,350),('stejnegeri',10,347)]:
        add('MEGOPHRYS MONTANA '+ep.upper(),n,PRO,'The original series anchors a separately recognized species. Frost treats Pelobatrachus as a subgenus of Megophrys. The recorded subspecies becomes the specific epithet.',
            'Apply the rank change to the named form. Check the earlier numbers, missing material and chronology independently.',refs(ep,'t20 p. '+str(pp),'cm p. 247','ipt'),
            'Taylor, 1920','Megophrys '+ep,{'Species':ep,'Subspecies':'No separate subspecies'},
            'Lyu and colleagues used Pelobatrachus at genus rank.'+(' CM 9.3 retains the longer generic spelling.' if ep=='stejnegeri' else ''),history='Megalophrys '+ep+' Taylor, 1920, original spelling')

def cases(item,refs,opinion,PRO,out,numbers):
    item(130371,'Unflagged paratype','The authors list the unsexed adult, illustrate it in life and give a 35.6 mm snout–vent length. Freed and the date 3 April 1992 match PSF 3698. One distance differs by 4 km. The published designation supersedes the tentative wording in CM 9.3.',
        refs('nam','ipt'),'Panaspis namibiana Ceríaco, Branch & Bauer, 2018',
        specific=opinion(PRO,'The paratype list, photograph and scale table identify this exact skink within the revised species.','Compare the separated prefrontals and the original tag with table 1 before an update.',refs('nam','namR','ipt'),'Ceríaco, Branch & Bauer, 2018','Panaspis namibiana',{'Species':'namibiana'},confidence='High'))
    item('S5724','Unflagged paratype lead','The published series as transcribed by the specialist database lists CM 5724, an adult male with the Boultons and the same 10 January 1931 event. Literal CM 5724 is a salamander. The S-prefixed gecko lacks sex in this export and the provinces disagree. Check the correction, Boulton camp evidence, tag and scales before accepting nzingae.',
        refs('nzing','corr','ipt'),'Hemidactylus nzingae Ceríaco, Agarwal, Marques & Bauer, 2020')
    item(117018,'Unflagged paratype lead','CM 9.3 attributes this record to Coloma’s 2002 series. The Ecuadorian collection event in 1987 is consistent with the account. Frost identifies QCAZ 1922 as the name bearer. The original paratype list is still needed to confirm this Carnegie number.',
        refs('nanay','ipt'),'Atelopus nanay Coloma, 2002')
    item(38875,'Unflagged paratype lead','A remark in the baseline and a later explicit type entry agree. Match Whiteman’s GW 619, April 1963, to the list in Williams, Breviora 197, pp. 1–8. An exact listing has not yet been verified.',
        refs('ipt','sax'),'Anolis whitemani Williams, 1963')
    item(8679,'Unflagged paratype lead','Tighe identifies CM 8679 and lists five additional specimens. Jewett, the Oregon locality and the 27 January 1934 event fit a non-holotype animal. USNM 95196 is the holotype. Under Article 72.4.5 inclusion in the series matters even without a paratype label. Confirm inclusion against Bishop and the accession ledger. Tighe repeats the CM remark.',
        refs('tighe p. 45, Plethodon dunni','orig72','dunni','ipt'),'Plethodon dunni Bishop, 1934')
    orig='Cyclocorus lineatus alcalai Leviton, 1967'
    item('R2625','Catalogue conflict','Leviton’s printed CM ranges stop at 2335 and omit 2625. The later CM designation cites volume 96(1), while the separate is volume 94(4). The shared Taylor event cannot identify this animal. Check whether the claim transposed digits of 2325.',
        refs('lev','ipt','mcz20090'),orig,'R2325')
    item('R2321','Unflagged paratype','Leviton lists MCZ 20089. Harvard documents an attached paper tag 2321, metal R152 and a Carnegie exchange. CM records a 17 February 1925 exchange and zero remaining. The December 1915 event agrees. Verify the exchange ledger and retain one animal across the two institutional records.',
        refs('lev','mcz20089','ipt'),orig,'R2325')
    for i in numbers('2318-2320 2322-2327 2329-2335'):
        if i==2325:
            item('R2325','Catalogue conflict','Leviton lists 2325 inside a CM range and also MCZ 20090. Harvard records attached paper tag 2325 and metal R154. CM documents exchange on 17 February 1925 and a zero count. Treat the two citations as a probable double count pending ledger confirmation.',
                 refs('lev','mcz20090','ipt'),orig,'R2321')
        else:
            item('R'+str(i),'Paratype evidence','Leviton includes this number in the Negros series. The Taylor record is dated December 1915. Verify the individual tag before treating the printed total as a count of distinct animals.',refs('lev','ipt'),orig,'R2325')
    for c,kind,reason,related in [
        ('R197','Holotype evidence','Griffin singles out 197. The June Smith event, 623 mm total length, 56 mm tail and 207 ventrals agree. The paper reports a female.', 'R198'),
        ('R198','Type conflict','Griffin explicitly lists 198 as a female paratype. The 508 mm total, 55 mm tail and 206 ventrals agree. CM records a 5 May 1916 exchange and zero remaining. MCZ R-11865 cites number 198, Bonda and Carnegie, but gives January 1909 against Griffin’s June. Check the transfer ledger. The original holotype flag conflicts with the description.', 'R197'),
        ('R2031','Collector conflict','Griffin reports a male paratype with 187 ventrals and 44 subcaudals, crediting Mrs. Smith. The counts agree, but CM credits H. H. Smith. Verify the original field label.', 'R197'),
        ('R2033','Count conflict','Griffin lists a female paratype. Lengths 597 and 64 mm and 203 ventrals agree. The printed table gives 33 paired subcaudals against 23 in the CM remark. Recount from the specimen.', 'R197')]:
        item(c,kind,reason,refs('griff','cm pp. 259–260, Elaps colombianus','ipt',*(['mcz11865'] if c=='R198' else [])),'Elaps colombianus Griffin, 1916',related)
    item(54657,'Count conflict','Busack names this adult female. Collector and date agree, with slightly different bearings. The heading gives 21 paratypes, but the printed list yields 22 animals in 19 CM records, including four under 53884. Preserve the discrepancy pending tag and erratum checks.',
        refs('bus','disc','ipt'),'Discoglossus jeanneae Busack, 1986',53884)
    batch=[('52126','female','The date matches and the printed distance fits one of several alternatives.'),
           ('52128-52129','female','The October 1969 date and approximate converted distance match one alternative.'),
           ('52475-52476','male','The date agrees. The printed town and offset differ from the archive.'),
           ('53087','male','The printed bearing is northwest. The archived bearing is northeast. Compare the field itinerary.'),
           ('53119','male','The description gives 10 April 1970. CM gives 11 April. Check CMFS 18516.'),
           ('53324','male','The June 1970 date and converted distance agree.'),
           ('53884','female','Busack distinguishes a–d. CM counts four animals under one record spanning seven field numbers. Do not assign the suffixes by sequence.'),
           ('54244','female','The November 1970 date agrees. The printed interval does not select one endpoint.'),
           ('54581','female','Busack distinguishes this female from the male under the next number on the same March date.'),
           ('54582','male','Busack distinguishes this male from the preceding female on the same March date.'),
           ('54608-54610','female','The date agrees. Preserve the published interval within the broader route in CM.'),
           ('54704','male','The May 1971 date and rounded distance agree.'),
           ('55742-55743','male','The January 1972 event matches. Do not select one of the alternative offsets from the printed range.'),
           ('55744','female','The January 1972 event matches. The author distinguishes this female from the two preceding males.')]
    for seq,sex,reason in batch:
        for c in numbers(seq):
            kind='Date conflict' if c==53119 else 'Locality conflict' if c in [52475,52476,53087] else 'Count conflict' if c==53884 else 'Paratype evidence'
            item(c,kind,'Busack lists this '+sex+' material. '+reason+' The original CM sex field is empty.',refs('bus','ipt'),'Discoglossus jeanneae Busack, 1986',54657)
    item(4225,'Holotype evidence','The CM type catalogue and Frost agree on 4225. The Bolivian locality and Steinbach credit match. No collecting date is supplied. Inspect Gallardo’s p. 4 and the tag.',refs('quech','cm p. 245','ipt'),'Bufo quechua Gallardo, 1961',4226)
    for c in (4223,4224,4226):
        item(c,'Transfer to check' if c==4226 else 'Paratype evidence','The 1966 list explicitly includes this number with the holotype’s collection data. '+('The record documents exchange in April 1967 to Bokermann, WCAB 38035. Verify the receiving series before counting holdings.' if c==4226 else 'Verify the original list and label date.'),refs('cm p. 245','quech'),'Bufo quechua Gallardo, 1961',4225)
    item(54074,'Holotype evidence','The type locality offset in Frost agrees with CM. The field reference is ASFS V32126, 25 October 1971. Check Schwartz p. 226 for the complete series and sex.',refs('fluv','ipt'),'Bufo fluviaticus Schwartz, 1972')
    item(37433,'Holotype evidence','Frost cites this number at the Colombian locality, matching the Allen record of 1956. Check the designation on p. 284 and trace the other preparations independently.',refs('riv','ipt'),'Hyla riveroi Cochran & Goin, 1970')
    item(44218,'Holotype evidence','The revisers identify a female and illustrate the type at 57 mm snout–vent length. The export lacks sex. The published locality matches the 1966 De la Fuente record, CMFS 16268.',refs('orr','fue','ipt'),'Hyla fuentei Goin & Goin, 1968')
    for cat,ep,n,year,page,event in FROGS:
        item(cat,'Holotype evidence','Frost identifies CM '+cat+' as holotype. '+event+' Review the original account on p. '+str(page)+' for sex, measurements and series membership.',
            refs(ep,'ipt'),'Eleutherodactylus '+('wetmorei ' if ep=='sommeri' else '')+ep+' Schwartz, '+str(year),
            {'54093':'56833','56833':'54093','60537':'60538','60538':'60537'}.get(cat,''))

    links=lambda k,a,b:refs(k,'t20 p. '+str(a)+', original designation','cm p. '+str(b)+', type list','ipt')
    item(3496,'Holotype evidence','Taylor designated his number 197, September 1912. The station, month and collector match. The 1966 catalogue records CM 3496 under the former synonymy. The 2026 revision restores the species.',
        {**links('laticeps',317,246),**refs('pit')},'Cornufer laticeps Taylor, 1920',3497,
        opinion(PRO,'Taylor’s own name bearer fixes the application of the reinstated name despite the later CM determination.','Confirm the original tag and compare with the redescription before updating CM.',refs('pit','laticeps','cm p. 246','t20 p. 317','ipt'),'(Taylor, 1920)','Platymantis laticeps',{'Species':'laticeps'},'Both exports still say dorsalis.',confidence='High'))
    item(3724,'Date conflict','Taylor’s printed page names 1240, November 1914, plate 1 figure 5. The type catalogue also gives 1914. CM gives November 1917. Do not silently change the date. The original number and locality support the name association.',
         links('mood',234,249),'Rana moodiei Taylor, 1920','',
         opinion(PRO,'CM 3724 is the name bearer for moodiei. Its generic placement and specific rank follow Frost.','Reconcile the year with the Taylor register. Do not propagate this finding to CM 62741.',links('mood',234,249),'(Taylor, 1920)','Fejervarya moodiei',{'Genus':'Fejervarya','Species':'moodiei','Subspecies':'No separate subspecies'}))
    for c,k,a,b,original,detail,related in [
        (3420,'spin',292,246,'Hazelia spinosa','Taylor 406, August 1912. Date and collecting station agree, although the export lacks the field identifier.',0),
        (3421,'parv',241,249,'Rana parva','Taylor F409, August 1912. The event agrees. The catalogue associates two additional numbers.',3422),
        (3427,'hazelae',298,247,'Philautus hazelae','Taylor prints F293, 25 December 1916. The type catalogue gives 25 December 1915. CM reports F 293 in a December 1915 interval. Confirm the year from the field register.',3428),
        (3394,'stejnegeri',347,247,'Megalophrys stejnegeri','Taylor F315, 10 August 1912. The type catalogue supplies the same day. The archive has year only. Keep the finer date as separate evidence.',3396),
        (84521,'ligayae',350,247,'Megalophrys ligayae','Taylor prints F325, Lednicky, May 1918. CM and the type catalogue give May 1917. The December 1981 renumbering ties this specimen to old 3304. Check the original tag.',84522),
        (3501,'grand',274,248,'Rana grandocula','The original specifies F334, August 1912. The archive field string begins with 334 but includes 506. The competing field-catalogue claim for 3503 requires the Taylor correspondence.',3503),
        (84523,'grand',266,249,'Rana philippinensis','Taylor 662, 12 August 1913. The date agrees with CM and the type catalogue. The 1981 renumbering explicitly links 3306 to 84523. This is a separate nominal species in synonymy.',3501)]:
        item(c,'Date conflict' if c in (3427,84521) else 'Holotype evidence',detail,links(k,a,b),original+' Taylor, 1920',related or '')
    for seq,k,a,b,org,anchor in [('3422-3423','parv',241,249,'Rana parva',3421),('3497-3500','laticeps',317,246,'Cornufer laticeps',3496),
        ('3502-3505','grand',274,248,'Rana grandocula',3501),('3428-3429 3432-3436 3438 3441-3442 3445','hazelae',298,247,'Philautus hazelae',3427),
        ('3395-3399 84517-84520','stejnegeri',347,247,'Megalophrys stejnegeri',3394),('84522','ligayae',350,247,'Megalophrys ligayae',84521)]:
        for c in numbers(seq):
            src=links(k,a,b)
            kind='Paratype evidence'
            note='The 1966 catalogue includes this number with the holotype’s event. The CM month and year agree. Check the individual field tag.'
            if anchor==3496:
                src.update(refs('pit'))
                note+=' The 2026 reinstatement requires a fresh comparison with the diagnosis before assigning this paratype.'
            if anchor==3427:
                if c in (3438,3441,3442,3445):
                    kind='Catalogue conflict'
                    note='The CM flag extends beyond the 1966 ranges 3428–29 and 3432–36. Check the original series against the field number and the conflicting collection years.'
                else:
                    kind='Date conflict'
                    note='The number occurs in the 1966 list. The CM 1915 interval matches that catalogue, while the original holotype account gives 1916.'+(' The field tag is missing.' if c==3434 else '')
            if c==3503:
                kind='Type conflict'
                note='The CM remark reports a competing field-catalogue type entry. The field number is 335, while Taylor designated F334. The 1966 list places 3503 among the paratypes.'
            if anchor==3394:
                if c in (3396,3397):
                    kind='Transfer to check'
                    note='CM records a 1925 exchange and zero animals. Harvard A-10473 and A-10474 document two Carnegie exchanges of this species and event. Neither entry assigns an original CM number. Do not pair the two by numerical order.'
                    src.update(refs('mcz10473','mcz10474'))
                elif c==84517:
                    kind='Custody conflict'
                    note='Former CM 3300 is absent from the 1966 list. CM reports the animal missing in 1981. The original series and subsequent custody remain uncertain.'
                else:
                    note=('The earlier CM number '+str(3301+c-84518)+' is in the 1966 series. CM documents renumbering in 1981.' if c>=84518 else 'The catalogue explicitly includes this number.')+' CM records Taylor and the year, without the precise day.'
            if anchor==84521:
                kind='Date conflict'
                note='The former number 3305 is the sole listed paratype. CM reports May 1917 as in the 1966 catalogue, one year before Taylor’s printed type event.'
            item(c,kind,note,src,org+' Taylor, 1920',anchor)
