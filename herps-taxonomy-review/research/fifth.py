"""Later CM type designations and associated material. Keep the name and the type role separate."""
import series

def sources(cite):
    for n,key in [(39,'negie3919'),(41,'4119691970'),(44,'negie44'),(46,'negie4619'),(47,'negi471978'),(48,'negi481979'),(51,'negi511982'),(54,'negi541985'),(59,'negie5919')]:
        cite(f'ann{n}',f'Annals of Carnegie Museum {n}. Digitized volume.',
             f'https://archive.org/details/annalsofcar{key}carn','')
    cite('gans05','Gans (2005). Checklist and bibliography of the Amphisbaenia of the world. Bulletin of the American Museum of Natural History 289.',
         'https://bioone.org/journalArticle/Download?urlId=10.1206%2F0003-0090%282005%29289%3C0001%3ACABOTA%3E2.0.CO%3B2#page=19','p. 18, Amphisbaena plumbea and minuta')
    cite('sao','Schools & Hedges (2024). A new forest lizard fauna from Caribbean islands. Zootaxa 5554.',
         'https://treatment.plazi.org/GgServer/xhtml/03C887D9FF4FFF6FFF07BB53FE88E067','pp. 208–212, Panolopus saonae, material examined, diagnosis and discussion')
    cite('chi','Johnson, Mata-Silva & Wilson (2014). The type locality of Tantilla johnsoni and related issues. Mesoamerican Herpetology 1(2).',
         'https://mesoamericanherpetology.com/uploads/3/4/7/9/34798824/mh_1-2_other_contributions.pdf#page=25','Opening paragraph, locality discussion and fig. 1')
    cite('bale','Schwartz (1974). Anolis baleatus. Bulletin of the Museum of Comparative Zoology 146.',
         'https://www.anoleannals.org/wp-content/uploads/2011/11/schwartz_1974.pdf#page=38','')
    cite('west','Schwartz & Henderson (1988). West Indian amphibians and reptiles, a check-list. Milwaukee Public Museum Contributions in Biology and Geology 74.',
         'https://www.mpm.org/sites/default/files/files%20and%20dox/C%26R/library/bio-geo/%23074%20MPM%20Contributions%20in%20Biology%20and%20Geology%20Number%2074.pdf','')
    cite('lewi','American Museum of Natural History. Leiocephalidae species account list, 19 January 2010.',
         'https://www.amnh.org/content/download/37823/558376/file/Leiocephalidae_19_Jan_2010.pdf#page=11','Leiocephalus lunatus lewisi, original reference and type, PDF p. 11')
    cite('jalisco','Berry, Seidel & Iverson (1997). Kinosternon chimalhuaca. Chelonian Conservation and Biology 2(3).',
         'https://iucn-tftsg.org/wp-content/uploads/file/Articles/Berry_etal_1997.pdf#page=3','p. 331 and fig. 1, holotype, allotype and paratypes')
    cite('anold','de Queiroz (2023). Authorship of the name Anolidae. Herpetological Review 54.',
         'https://repository.si.edu/server/api/core/bitstreams/034769c0-9912-4e95-99b0-21ccd6a5397b/content','pp. 211–212, Guilding, Cocteau and the priority of Anolidae')
    cite('iber','Carranza and colleagues (2004). Phylogeography of the false smooth snakes, Macroprotodon. Molecular Phylogenetics and Evolution.',
         'https://www.sciencedirect.com/science/article/pii/S1055790304002313','Abstract, support for brevis and the Iberian subspecies')
    series.register(cite,'H005')


def cases(item,refs,out,numbers):
    def link(anchor,cat,reason,kind='Paratype evidence',extra=None):
        r=out[str(anchor)]
        item(cat,kind,reason,{**r['refs'],**(extra or {})},r['original'],str(anchor))
    link(51741,51742,'Johnson and colleagues identify this male as the paratype. Welling, 11 September 1968 and ECWM 89 separate it from the August holotype. The same proposed locality restriction affects both records.','Locality to check')
    for c,d in [(65532,'1 February 1974'),(65533,'20 December 1973')]:
        link(65531,c,f'The original list and Gans identify this paratype of minuta. Hulse and McCoy call it an immature male. The {d} date agrees with CM. '+('The locality is shared with the type.' if c==65532 else 'The collecting site differs from the holotype site.'))
    for n in numbers('52041 52078 53163 53446 53879 53906 54699 54809 54842 55766'):
        link(53178,n,'Busack and McCoy include this exact number among ten CM paratypes of ibericus from Cádiz. Review the individual scale pattern against the diagnosis. The name comparison preserves the subspecies despite its omission in later CM.')
    for n,tag in enumerate(['F 50','F 65','AL 35b','AL 167a','AL 167b','AL 167c','AL 167d'],83456):
        link(83455,n,f'Gans and Fetcho refer the paratypes to the locality list. The CM number and {tag} agree there and in the record, allowing for case. '+('The July date should be checked independently of the August date given for the holotype.' if n<83458 else 'Keep this 1974 event separate from the 1972 holotype.'))
    for n,tag in zip(range(92650,92653),[55308,55313,55310]):
        link(92653,n,f'CMFS {tag} distinguishes this Golding record from the type, CMFS 55317. The collecting event agrees with the associated archive entries. Both CM versions flag this number. The specialist type entry names only the holotype. Verify the paratype list in Wallach and Boundy.','Paratype to check')
    for n in numbers('70115-70147'):
        status=('Kansas, August 1979' if n in (70115,70118,70139,70145) else
                'Instituto Miguel Lillo, 1980' if n in (70121,70142) else '')
        link(70114,n,'Hulse explicitly includes this number in the paratopotype series. '+
             ('CM records a transfer to '+status+' and zero remaining. Trace the receiving number before inferring current custody.' if status else
              'The designation links the locality. Retain the individual collecting date because this series spans several events.'),
             'Transfer to check' if status else 'Paratype evidence')
    for a,ids,note in [
       (54105,'54127-54130','Schwartz names this number in the Aria series of 30 November 1971. The date agrees with CM and differs from the holotype event.'),
       (54106,'54115-54118','The original description lists this number with Fowler and Schwartz, 17 July 1971. CM credits Fowler and has the same date. Check the full collecting credit.'),
       (60515,'60516-60518','Schwartz explicitly lists this number with the type data. CM agrees on 4 August 1977. The published ASFS series of the following day is distinct.'),
       (40635,'40630-40632','Schwartz lists this number in the Paulson series of 30 December 1963. The date agrees with CM. Keep it separate from the Thomas series of 1966.'),
       (40637,'40633-40634','Schwartz explicitly includes this number with the holotype data. CM has 26 January 1961, matching the printed date and differing by five years from the CM holotype entry.'),
       (56805,'56806','Thomas and Schwartz name this Leber paratype from 25 June 1964. The event in CM is one day before the type collection.'),
       (56805,'56807-56815','Thomas and Schwartz list this number in the 16 August 1971 series. CM has the same date. The paper distinguishes these animals from the 1964 series.'),
       (56816,'56817-56818','The original list explicitly identifies this Thomas paratype from 29 June 1969. The CM date agrees and is eight days later than the holotype.'),
       (34140,'34139 34141-34145','McCoy explicitly associates this number with the North Bimini type data. CM agrees on 15 March 1956. Keep the spelling richmondi.'),
       (34140,'32589','McCoy names this paratype from 23 March 1954. The CM date agrees and precedes the holotype collection by two years.'),
       (34140,'34112-34114','The printed list gives this number in the 10 March 1956 series. The CM date agrees and differs from the type event.'),
       (34140,'34130','The facsimile confirms CM 34130 from the laboratory site, 12 March 1956. The date agrees with CM.'),
       (40915,'40916-40920','McCoy explicitly lists this number with the type data. Richmond and 4 July 1965 agree with the record. The associated specimens are listed separately.'),
       (40985,'40955-40959','The original list identifies the Gun Point series collected on 9 July 1965. The CM date agrees and is one day earlier than the holotype.'),
       (40985,'40984 40988-40995','The original list names this paratype with the type data. The 10 July 1965 date agrees. Two intervening numbers need an exchange crosswalk.'),
       (41147,'41139-41146','McCoy explicitly lists this number with the type data. CM records 23 July 1965. A later ASFS series is listed separately.'),
       (41196,'41195 41197-41199','This is one of four CM numbers explicitly listed as paratypes. The 26 July 1965 event agrees with the designation.'),
       (60542,'41071-41079','Lee and Schwartz explicitly include this number in the Richmond series. CM agrees on 18 July 1965, preceding the holotype collection.'),
       (60542,'61137-61139','Lee and Schwartz include this number in the 2 March 1976 series. CM records the same date. The paper gives separate collecting credits for 61137 and 61138–39.')]:
        for n in numbers(ids):
            link(a,n,note)
    for n,ku in [(40986,234886),(40987,234887)]:
        link(40985,n,f'McCoy skips this CM number and names ASFS V11363–64 at the same event. CM records transfer to Schwartz in 1967 and KU {ku} in July 1990. The recorded count is zero. Check the intermediate tag before deciding which animal, if either, is in the original series.','Identity conflict')
    link(41196,41160,'McCoy mentions CM 41160 as a hatchling measuring 37.7 mm on p. 133, outside his explicit list of four paratypes on p. 132. The CM date is a day earlier. Article 72.4.6 distinguishes separately listed specimens. Check the register for another number before accepting the flag.','Type conflict')
    code=refs('orig72 Recommendation 72A, Articles 72.4.5 and 72.4.6')
    link(140201,140202,'The description and fig. 1 identify the female allotype. The 137.8 mm shell length is published. JFB 15273, sex and date agree. This opposite-sex specimen belongs to the type series as a paratype and carries no name-bearing function.','Allotype evidence',code)
    for n in range(140203,140216):
        sex=('juvenile' if n==140211 else 'male' if n in [140203,140204,140205,140206,140212,140213] else 'female')
        designation='paratopotype' if n<=140211 else 'other paratype'
        link(140201,n,f'The description explicitly includes this number as a {designation}. The published {sex} designation and collecting area agree with CM. '+('CM records the same date as the holotype.' if n<=140211 else 'CM places this second series on the following day.'))
    exam=refs('jalisco p. 336, specimens examined, and p. 331, type series and fig. 2','orig72 Article 72.4.6, other specimens listed separately','ipt')
    for n in range(140216,140247):
        if n==140246:
            item(n,'Citation conflict','The examined-material list includes 140246. Figure 2 prints CM 15235, the number of a frog. This male turtle has field number JFB 15235 and the figure’s locality. It is a plausible photographic voucher. Check the photograph log before linking it conclusively. It is outside the type series.',exam,related=140201)
        else:
            event='30 June' if n in (140229,140230,140231,140242,140245) else '29 June'
            item(n,'Comparative material',f'The paper names this number in the material examined, separately from the type series. Its locality group agrees with the CM event of {event} 1979. The publication documents use of this voucher without conferring type status.',exam,related=140201)
    for n in range(73876,73881):
        item(n,'Field number to check','Five distinct CM records share JFB O490, including the letter O, and the 29 June 1979 event. The remark says numbers were sent to Seidel in March 1980. No explicit matching CM number was found in the type or examined-material lists. Check the field register before merging or assigning a role.',exam,related=140201)
