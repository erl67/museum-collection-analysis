"""Trace old numbers separately from current numbers and distinguish dispatches from inferred receipts."""
from pathlib import Path
import json
import re

BASE=Path(__file__).resolve().parents[1]/'private'
SUP='ann51 McCoy & Censky (1982), p. 321, former and current Megalophrys numbers'
CHI='yr23 1935 report, pp. 345, 349 and 382, research, exchanges and Carnegie entry'
FM={r['catalogNumber']:r for r in json.loads((BASE/'h23fm225.json').read_bytes())['results']}
# 22576 is a Davis turtle. The surrounding series has 54 lizard entries, but
# the annual report counts animals. The agreement cannot by itself prove a transfer.
LIZ=[str(i) for i in range(22524,22576)]+['22577','22594']
assert len(LIZ)==54 and all(FM[n].get('fieldNumber') for n in LIZ) and FM['22576']['genus']=='Emys'

def sources(cite):
    cite('yr23','Field Museum of Natural History. Annual reports of the Director for 1933–1935. Reports 10.',
         'https://archive.org/details/annualreporto19331935fiel/page/382/mode/1up','1935, p. 382, Carnegie Museum exchange')
    for k,name,url,loc in [
        ('har23s','Museum of Comparative Zoology. Shreve (1941), register of specimens cited.',
         'publications/showPublication.cfm?publication_id=10845','Gastrotheca boliviana griswoldi, type status and former series'),
        ('har23dup','Museum of Comparative Zoology. MCZ A-127282.',
         'guid/MCZ%3AHerp%3AA-127282','Previous lot, paratype citation and cataloguing history'),
        ('har23t','Museum of Comparative Zoology. A-84601–84650. Original amphibian register.',
         'media/15702','First ten lines, numbers, collectors, receipt and designation'),
        ('har23n','Museum of Comparative Zoology. MCZ R-173550.',
         'guid/MCZ%3AHerp%3AR-173550','Broadley (1972), p. 21, UM 12242, paratopotype and collecting event'),
        ('har23a','Museum of Comparative Zoology. MCZ A-65972.',
         'guid/MCZ%3AHerp%3AA-65972','Rivero citation, collector number and date'),
        ('har23b','Museum of Comparative Zoology. MCZ A-65973.',
         'guid/MCZ%3AHerp%3AA-65973','Rivero citation, collector number and date')]:
        cite(k,name,'https://mczbase.mcz.harvard.edu/'+url,loc)
    for key,org,n in [(3970855677,'NMZB-UM',12191),(3970852255,'NMZB-UM',12273),
                       (3970852278,'NMZB-UM',12242),(1319264672,'USNM',201604),
                       (1320125064,'USNM',201605),(668678059,'FMNH',1289),(668678060,'FMNH',1350),
                       (668678087,'FMNH',109929),(668678088,'FMNH',109930),(668678089,'FMNH',109931)]:
        cite('m23'+str(n),f'{org} {n}. Original museum record via GBIF.',
             f'https://www.gbif.org/occurrence/{key}/verbatim','Museum number or occurrence identifier, event and available type fields')
    for n in (22503,22506,22507,22531,22532,22533,22534,22535,22538,22539,22540,22541,
              22555,22566,22567,22568,22569,22573,22575,22577,22583,22588,22589,22591,22592):
        key=FM[str(n)]['key']
        cite('cmfm'+str(n),f'Field Museum. FMNH {n}. Museum record via GBIF.',
             f'https://www.gbif.org/occurrence/{key}/verbatim','Field number and original collecting and identification fields')

def cases(item,refs,out):
    def revise(c,kind,txt,*links,related=None):
        d=out[str(c)]
        if kind:d['kind']=kind
        if related is not None:d['related']=str(related)
        d['text']=txt
        d['refs'].update(refs(*links))
    for n in range(3300,3304):
        new=n+81217
        old=out[str(n)]
        assert old['kind']=='Type conflict' and out[str(new)]['original'].startswith('Megalophrys stejnegeri')
        flag=('The paratype flag on this Staurois duplicates the older number. Review the flag here and count the type only under its new number.'
              if n>3300 else 'The Field Museum tag A3300/F319 points to the renumbered horned frog. This Staurois has no type flag.')
        revise(n,'Number collision',f'McCoy and Censky list former A{n} as CM {new}. The December 1981 entry under {new} confirms that pairing. '+flag,
               SUP,'ipt',related=new)
        if n>3300:
            old['refs'].pop('fm1722511',None)
            old['refs'].pop('mar16',None)
            revise(new,'Paratype evidence',f'The 1982 supplement assigns former A{n} to the paratypes now numbered 84517–84520. The CM renumbering identifies this exact member of the 1966 list under holotype 3394. Present-day CM {n} is a separate Staurois.',SUP,'ipt',related=n)
        else:
            revise(new,'Paratype evidence','The 1982 supplement explicitly includes former A3300, omitted in 1966. CM reports it missing at renumbering. Marx lists FMNH 22511 as a paratype. Its A3300/F319, Taylor and 1912 strongly support a Chicago match. The November entry differs from the holotype month. Check the dispatch before confirming custody.',
                   SUP,'mar16 p. 438, Megalophrys stejnegeri','fm1722511',CHI,related=n)
    for n in (3295,3296,3299):
        revise(n,None,'This Taylor frog shares the 1912 collecting interval of the other Staurois. The 1982 list assigns the old horned frog numbers to 84517–84520. There is no published type claim for this entry.',SUP)
    for n in (3304,3305,84521,84522):out[str(n)]['refs'].update(refs(SUP))
    # The other duplicate in the same block provides an independent test of the prefix.
    item('84577','Transfer documented','The December 1981 entry gives old A-3360 and a Field Museum exchange on 1 August 1935. FMNH 22507 has A-3360, Taylor, Luzon and April 1916 under Platymantis dorsalis. CM has zero remaining. The receipt does not settle the name.',refs('cmfm22507',CHI,'dorsalis','ipt'),related='3360')
    item('3360','Number collision','FMNH 22507 carries A-3360. The CM renumbering links that exchanged frog to 84577, with the matching April 1916 event. This 1917 Kaloula has a separate record and a positive count.',refs('cmfm22507',CHI,'ipt'),related='84577')
    # Exact former numbers in the Zimbabwe dataset are encoded in occurrenceID.
    for c,um,day in [(60583,12191,11),(60584,12273,12)]:
        revise(c,None,f'Zimbabwe records UM {um} as caesicaudata in the same park in 1966. CM supplies {day} December. Harvard traces its paratopotype to UM 12242. That animal and USNM 201604–05 are from a different pan. The UM record confirms identity but supplies no type status. Check Broadley’s p. 21 for this number.',
               'm23'+str(um),'har23n','m2312242','m23201604','m23201605')
    for c in range(18527,18531):
        revise(c,None,'The 1939 Griswold gift matches the collecting season. Harvard traces renumbered paratypes such as A-127282 back to the pooled A-24102–06 series. The citation register lists 1,893 paratype entries but no CM numbers. Check the distribution list for this gift before counting it.', 'har23s','har23dup')
    for c,tag in [(54053,'V973'),(54054,'V974')]:
        revise(c,None,f'Klinikowski’s ASFS {tag} belongs to the earlier station. Harvard’s register separates A-84601 from A-84602–10 on the same day. The first has the same collector but a different distance. The register gives no ASFS numbers and the CM supplement begins at 54055. Verify {tag} directly on Schwartz’s p. 218.','har23t')
    for c,tag in [(89352,'02382'),(89353,'02385')]:
        revise(c,None,f'Rivero’s JAR {tag} is dated 17 November 1968. Harvard’s two comparison paratypes are from July, with collector numbers 43866 and 22614. Their 1972 citation reflects the issue date. Frost dates publication to 1974. Check the November material on p. 603 for this tag.','har23a','har23b')
    revise('S8114',None,'FM 1026 and CM agree on June 1901. Marx’s two balsas lots, 1289 and 1350, are both dated 1903 by Chicago and come from other stations. Gadow also figures Ixtla and Iguala animals together without tag numbers. The two later lots cannot establish the status of this earlier split. Check Meek’s loan list.',
           'm231289','m231350','mar16 Cnemidophorus mexicanus var. balsas, lots 1289 and 1350')
    revise('S8115',None,'Chicago separately records FMNH 109929–31 as parvisocius paratypes with former number 1022. CM gives that same parent lot and a 1938 determination, before Zweifel’s 1960 description. The lot contained more than one form. Match the split date, size and midbody scales before assigning either type role.',
           'm23109929','m23109930','m23109931')
    transfers(item,refs,out,revise)


# Restrict the result to evidence at the receiving end where CM lacks a dispatch.
MATCHES={
 '3348':(22501,'Mindanao, 1912 and Kalophrynus pleurostigma'),
 '3349':(22502,'Mindanao, 1912 and Kalophrynus pleurostigma'),
 '3594':(22514,'Luzon, 1916 and Polypedates leucomystax'),
 '3264':(22521,'Mindanao, November 1912 and Kaloula conjuncta'),
 '3265':(22522,'Mindanao, November 1912 and Kaloula conjuncta'),
 'P1938':(22571,'Negros, December 1913 and Tropidophorus grayi'),
 'P2408':(22572,'Mindanao and Tropidophorus misaminius'),
 'R2255':(22585,'Mindanao, 1912 within the CM interval and Rhabdophis lineatus')}

def transfers(item,refs,out,revise):
    for c,(n,event) in MATCHES.items():
        num=c.lstrip('PR')
        row=FM[str(n)]
        assert row['fieldNumber']==num and row['recordedBy']=='E. H. Taylor' and out[c]['kind']=='Transfer to check'
        extra=' Chicago supplies September 1917 where CM has no date.' if c=='P2408' else ''
        revise(c,'Transfer evidence',f'FMNH {n} gives {num}, Taylor, {event}. CM lists this number as missing with zero remaining. The 1935 report confirms a Carnegie exchange and other entries in this Chicago series retain exact CM tags.{extra} Probable receipt. The individual dispatch remains undocumented.',CHI)
    def new(c,kind,n,text,*more):
        item(c,kind,text,refs('cmfm'+str(n),CHI,'ipt',*more))
    new('4525','Transfer documented',22506,'CM identifies 4525-B as MGN 1107, sent to Chicago on 1 August 1935. FMNH 22506 records 4525b, Netting, Barbados and 1927. The two earlier Michigan animals and eight remaining animals are separate.')
    new('5479','Transfer documented',22503,'CM names MGN 2504 in the 1 August 1935 Chicago exchange. FMNH 22503 records 5479g under the earlier Eleutherodactylus combination, with matching collector, island and year. The positive CM count refers to a lot.')
    for c,n,reason in [
        ('P659',22575,'The number 659, Link, May 1910 and the Cuban island match at species rank.'),
        ('P885',22531,'Link’s 885 from May 1910 agrees at species rank. CM noticed the absence in 1958.'),
        ('P2009',22539,'Taylor, field number 2009, Mindanao, 1912 and Draco bimaculatus agree. CM noted the absence in 1995.'),
        ('R261',22588,'Field 261, Le Boutelier and the filed species agree. No date separates alternatives. The Bolivian identification needs checking.'),
        ('R2842',22592,'Field 2842, Steinbach, May 1919 and the department agree. Chicago records spixii princeps and CM gives spixii. Check the identification separately.')]:
        new(c,'Transfer evidence',n,f'FMNH {n} is a probable receipt for this missing number. {reason} The report confirms an exchange with Carnegie but gives no dispatch number.')
    new('P2243','Lot reconciliation',22541,'CM lists the base and A–V, X–Z, leaving W out. FMNH 22541 records 2243w under Draco volans. The catalogue counts are 26 and later 25. The Weber initials differ. Check the exchange tag before using the gap to account for either total.')
    new('P2245','Lot reconciliation',22540,'CM lists the base and A–Q, S and T, leaving R out. FMNH 22540 gives 2245r under Draco volans. The Weber initials differ. Neither this single gap nor the shared series explains the drop from 20 to 17.')
    new('P2611','Lot reconciliation',22567,'CM lists C and H missing. FMNH 22567 gives 2611h, Taylor, Mindoro and steerei under the former genus. That accounts for an H tag. FMNH 22566 gives 2611 without a suffix. It cannot be assigned to C. CM still counts seven animals.','cmfm22566')
    new('P2046','Lot reconciliation',22573,'The CM note describes a base and A–I despite a count of one. Chicago 22573 has 2046i, Taylor, Sulu and 1917. The 2046g on 22555 has the same year but a different island. Check the split list before associating both tags.','cmfm22555')
    new('P900','Identification conflict',22577,'Chicago 22577 gives Link, 900 and the Cuban island in May 1910 under elegans. CM calls this juvenile cinereus and records a 1965 check before a 1983 missing report. Confirm the tag and age pattern before inferring a transfer.','h23rSphaerodactyluselegans')
    for c,n,detail in [
        ('P727',22532,'Link, homolechis, the island and May 1910'),
        ('P740',22533,'Link, homolechis, the island and May 1910'),
        ('S6599',22534,'Netting, lividus, Montserrat and 1929'),
        ('S4899',22535,'Netting, roquet, Martinique and 1927'),
        ('P918',22538,'typica, Cuba and September 1914, with Vallin recorded only in Chicago'),
        ('P1811',22568,'Taylor, the island group and variegatus, without a date'),
        ('P1816',22569,'Taylor, the island group and variegatus, without a date'),
        ('R2280',22589,'Taylor, Mindanao, modestum and the first year of the CM interval'),
        ('S8207',22591,'Clanton, Florida, 17 January 1935 and alleni')]:
        num=c[1:]
        assert FM[str(n)]['fieldNumber']==num
        new(c,'Custody conflict',n,f'FMNH {n} gives {num}, {detail}. CM counts one animal. The annual report documents an exchange, but the field number alone cannot establish that this specimen left CM. Compare both tags before changing the count.')
    new('R1533','Voucher comparison',22583,'FMNH 22583 gives 1533, pardalis and May 1910. Neither collector is named and CM lacks a station. The Chicago island cannot be supplied as a missing CM locality from this coincidence.')

