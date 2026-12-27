"""Revisit nine publication questions and the remaining 753 individually unscreened unresolved names."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import csv
import json
import re
import sqlite3
import sys
import tempfile

from research_b009 import DB, ROOT, digest, require
from research_b010 import raw
import research_b015 as prior
import other_specimens as other

BASE=ROOT/'research/B016'
OUT=BASE/'CMVP-B016-evidence.sqlite'
LEVELS=['Numbered account','Published context','Catalogue comparison']
INPUTS=[DB,other.OUT,ROOT/'research/B015/comparisons.json',*(BASE/(k+'.json') for k in ('groups','sources','priority','numbered'))]
def manifest():
    return {p.name:digest(p) for p in INPUTS}
def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def publication(v):
    """Positive site/series tests only. These publications do not establish a numbered specimen match."""
    n=v['cat']
    loc=v['loc'].split('|')[-1].strip()
    if loc=='BIG MULTI' and v['nam'].endswith('sp nov'):
        return {
            'Ignacius sp nov':('The paper counts 21 specimens compared with Ignacius under a proposed new genus and species. This site also has 21 records with this provisional name, plus five other Ignacius entries. Equal totals cannot identify the specimens.',['big'],[]),
            'Arctodontomys sp nov':('The table counts 19 specimens of an unnamed Arctodontomys and 18 of A. simplicidens. The catalogue has 21 and 17 here. Two further simplicidens records are from Big Multi Extension. These are different inventories and the table lacks specimen numbers.',['big'],[]),
            'Phenacolemur sp nov':('The table counts 37 P. simonsi and 41 P. pagei at this quarry. Neither tally identifies this right lower third molar. The site alone leaves both comparisons open.',['big'],[]),
            'Tinimomys sp nov':('The table counts 38 unnamed Tinimomys specimens. The catalogue has 25 tribos records here plus this entry. CM 69992 has the same right upper M2 description. The illustrated jaw CM 70062 provides a comparison, without identifying this isolated tooth.',['big','tin'],[69992,70062])
        }[v['nam']]
    if loc=='WHITE HILLS NO. 1':
        if v['nam']!='Domnina n sp':
            return ('The same locality contains three canine entries with different tentative higher identifications. The published Whitneyan age estimate is based on other animals, specifically rodents. It cannot determine these canines.',['white'],[c for c in [86389,86390,86408]if str(c)!=n])
        comparisons={
          85268:('Left upper P4–M2 overlaps the M1–M2 row of CM 85269. Compare wear and breaks.',[85269,85277]),
          85269:('The two left upper rows duplicate the first and second molar positions. Check for overlapping fragments.',[85268,85277]),
          85270:('The left upper M1 remains in a fragment. Compare the attachment to the longer rows.',[85268,85269]),
          85271:('This is the lower right incisor. CM 85278 includes part of another lower right incisor. Check overlap.',[85278]),
          85272:('Compare the isolated upper first molar with the left upper rows.',[85268,85269]),
          85273:('Confirm the claimed first molar position against the complete upper row.',[85268,85272]),
          85274:('Check the right upper second molar against the row in CM 85277.',[85277]),
          85275:('Compare the partial second molar with the right lower series in CM 85278.',[85278]),
          85276:('This left lower first molar overlaps the longer rows. Check for duplicate parts.',[85282,85283]),
          85277:('Compare the two right upper molars with the opposite side. Shared locality cannot establish a pair.',[85268,85269]),
          85278:('The right jaw preserves three anterior teeth but omits the fourth position in its description. Compare the left jaw in CM 85289.',[85289,85282]),
          85279:('The anterior tooth is only possibly lower. Compare its roots with the preserved lower sequences.',[85278,85289]),
          85280:('Check the last anterior tooth and first molar against both longer left rows.',[85282,85289]),
          85281:('Compare the last lower molar with the left row in CM 85282.',[85282]),
          85282:('This preserves the left fourth anterior tooth through the last molar. Check overlap with CM 85280 and 85289.',[85280,85289]),
          85283:('Both left lower positions recur in the two longer rows. Compare separately.',[85282,85289]),
          85287:('The right upper premolar has a counterpart in a jaw fragment. Check their bases.',[85288,85268]),
          85288:('The right premolar is in an upper jaw fragment. Check against the loose counterpart.',[85287,85268]),
          85289:('The third and fourth anterior teeth occur together. Compare the fourth with CM 85282 before interpreting tooth count.',[85282,85278])}
        if int(n) in (85284,85285,85286,85290):
            note='Four records describe the left upper incisor. Check which fragments could refit before counting individuals.'
            linked=[c for c in (85284,85285,85286,85290)if str(c)!=n]
        else:note,linked=comparisons[int(n)]
        return (note+' Korth and Tabrum infer a Whitneyan age for White Hills from rodents. Their work does not name this proposed shrew species.',['white'],linked)
    if loc=='EAGLE COAL MINE, BEAR CREEK' and v['nam'] in ('Paramys atavus','Acritoparamys atavus'):
        if n=='38710':
            return ('The right lower second molar is consistent in position with PU 14200 in Korth’s account and YPM-PU 14200 in Secord. Figure 12B instead prints 14220. The incisor could be a different model. Verify both cast numbers.',['ko30','ko29','sec'],[35195,11552])
        if n=='35195':
            return ('This AMNH cast is entered as an upper molar. Korth lists AMNH 22195 as a left upper fourth premolar. The donor and the locality cannot resolve the tooth mismatch. Check the original mold number.',['ko30','ko29'],[38710])
        return ('Korth and Secord list incisors CM 11552 and 11690. This number is absent from both lists. Dawson and Beard use Paramys for the Bear Creek species, while the other accounts use Acritoparamys. Shared locality cannot assign the isolated incisor.',['ko30','sec','dbe'],[11552,11690])
    if loc=='PIKERMI':
        detail={'2722':'Establish which teeth remain in this jaw.',
                '2722 A':'Separate the milk teeth by side and tooth generation.',
                '2722 B':'Confirm the tooth positions in this packet.',
                '2722 C':'Inventory the forelimb and hind limb fragments independently.',
                '2722 D':'Check whether the partial foot includes a measurable middle metatarsal.'}[n]
        return ('Pikermi is the type locality for both Hipparion brachypus and H. mediterraneum. The cited comparisons use different parts of the skeleton. Preserve this number in the five-part Bavarian exchange series. '+detail,['pik'],[a for a in ['2722','2722 A','2722 B','2722 C','2722 D']if a!=n])
    if loc.startswith('LC-1, SULLIVAN RANCH,'):
        if loc.endswith('LOWER GRAYS'):
            return ('This isolated upper tooth is the one Creodonta entry here marked Lower Grays. Stucky and Hardy describe a gray bed below the Main Red for skull CM 62590. Verify the unit independently. Gray sediment cannot link this tooth to the skull.',['sull'],[62590,43810])
        require(loc.endswith('MAIN RED'),loc)
        return ('At Davis or Sullivan Ranch the authors place the skull CM 62590 in gray mudstone below the main red layer. This record says Main Red. Check the level separately and keep the skull’s taxonomic determination confined to its own record.',['sull'],[62590,62095])
    if v['nam']=='Microtus epiratticeps':
        note={'8450':'Compare the left m1 with figure 43 and trace the 1962 Young exchange.',
              '8451':'Compare the right m1 with figure 43 and trace the 1962 Young exchange.',
              '8452':'Compare the upper teeth with figure 43. Figure 41 illustrates two other skull numbers.',
              '38570':'Check the IVPP gift for an original number and level independently of the Young exchange.'}[n]
        return ('Young described epiratticeps in 1934. The Mammal Diversity Database places the name under Alexandromys oeconomus. A separate review warns that the fossils once called epiratticeps may include several species. '+note,['epi','oecon','fortis'],[8452 if n!='8452' else 8450,38570 if n!='38570' else 8451])
    if v['nam']=='Microtus brandtioides':
        detail={'8447':'Compare this exchanged partial skull with figure 38 and check its locality 3 label.',
                '8448':'Use the loose lower teeth to compare the first molar with figure 40 after checking each socket.',
                '8449':'Compare the right lower first molar with the range of variation in figure 40.',
                '38569':'The IVPP gift lacks the locality 3 detail on the three Young exchange records.'}[n]
        return ('Young introduced brandtioides as a species in 1934. Later accounts distinguish several Chinese samples under this name, including material referred to fortis and material resembling living Brandt’s voles. '+detail,['brand','fortis'],[8447 if n!='8447' else 8448,38569 if n!='38569' else 8449])
    if loc=='POWDER WASH QUARRY':
        if v['nam']=='Didelphidae':
            return {
             '41727':('The published lower jaws include CM 35063 with teeth. This toothless jaw has a different number. The row cannot supply a species determination here.',['pw35','pw41'],[35063,41728]),
             '41728':('The printed list includes upper M4 CM 41729. This is part of a lower molar. An adjacent number supplies no species assignment.',['pw35','pw41'],[41729,41727]),
             '41731':('CM 41729 is an upper fourth molar referred to Peratherium innominatum. This record also describes an upper fourth molar, but its number is absent from that list.',['pw35','pw41'],[41729,41732]),
             '41732':('The printed series includes lower fourth molars CM 41183–41185. This fourth molar is also lower, but its number is absent from that series. Do not transpose digits.',['pw35','pw41'],[41184,41731])
            }[n]
        if v['nam']=='Eoryctes':
            note=('The catalogue describes a right upper molar. The other three records in this group are jaws.' if n=='13761' else
                  'The separate comparison CM 13859 is now catalogued as Oligoryctes. Check the original numbers independently.')
            return ('Table 3 explicitly quotes “Eoryctes” and cites a McKenna manuscript and Novacek (1977). It gives no number or species. '+note,['pw41'],[13859,13760 if n=='13761' else 13761])
        if v['nam']=='Insectivora':
            return ('Table 3 lists several possible insectivore comparisons including two species of Scenopagus. Its broad site list cannot identify this isolated tooth. Keep the quoted original term.',['pw41'],[])
        if n=='8741':
            return ('The upper-zone table includes Viverravus minutus, gracilis and sicarius. The site does not distinguish these alternatives or supply a number for this upper molar pair.',['pw41'],[23199])
        if n=='8852':
            return ('The upper-zone table lists Sciuravus eucristadens and an unnamed sciuravid. It gives no number for this skull, jaws and partial skeleton. Compare the original dental and skeletal associations.',['pw42'],[19618,19619])
    if n in ('24683','24684','24685'):
        detail={'24683':'These 121 right toothless halves and the 42 right jaws in CM 24682 give 163, agreeing with the published right count.',
                '24684':'These 71 left jaw halves with m1 and the 151 toothless ones give 222 left halves. The paper reports 221.',
                '24685':'The 151 toothless left halves and 71 toothed left halves total 222. The published sample has one fewer.'}[n]
        return (detail+' The printed range 24682–28685 ends at a Wyoming record. A reading of 24682–24685 is plausible but unverified. Do not assign the pooled species proportions to this packet.',['clark'],[a for a in [24682,24683,24684,24685,28685] if str(a)!=n])
    if loc=='SAMOS ISLAND':
        return ('A study of Samos skulls and long limb bones distinguishes seven hipparion species. These 18 island records carry two historical names and lack individual quarry designations in the locality field. Size and island alone cannot assign them.',['sam'],[])
    if loc=='VELES, MACEDONIA':
        test={'21452':'The P4–M2 span is shorter than the illustrated upper P4–M3 row.',
              '21453':'The P2–P4 span extends beyond the illustrated upper P2–P3.',
              '21454':'The two p2–p4 rows stop before the molars in the figured lower p2–m3 series.'}.get(n,
              'The site and old name cannot identify this object in the illustrated dental series.')
        return (test+' Schlosser gives no matching Carnegie number in the plate key. Preserve the separate issue with the recorded place and age.',['vel'],[])
    if loc=='SHODDY SPRINGS':
        return ('The Montana map report treats Shoddy Springs as an informal unit and discusses alternative ages. The museum gives a locality of that name and records Renova. Matching words alone cannot place this fossil in the mapped unit or change its age.',['shod'],[])
    wu=re.match(r'WU-(\d+)\b',loc)
    heights={'5':'107','18':'25','22':'87','24':'87','72':'91','80':'92','110':'99','116':'120','117':'123','156':'83','185':'about 334'}
    if wu and wu[1] in heights:
        detail=' The register omits the a/b suffix. Both subdivisions appear at 92 m.' if wu[1]=='80' else ''
        return (f'Townsend and colleagues plot locality {wu[0]} at {heights[wu[1]]} m in the regional section.'+detail+' This is a stratigraphic position. It supplies neither a numerical age nor a published identification of this specimen.',['uta'],[])
    return {
        '826':('Douglass used CM 827 and 1542 for the restoration. Neither is CM 826. Its unusual shell entry needs a tag and object check.',['bo3'],[827,1542]),
        '847':('The locality overlaps the reconstruction series but the author cites CM 827 and 1542. The skull and neck in this lot have their own number.',['bo3'],[827,1542]),
        '1543':('The reconstruction refers to CM 1542 from Flint Creek. This record describes limbs and feet from Smith River Valley under a different number.',['bo3'],[1542]),
        '65572':('The level 5 tooth is CM 45511, catalogued as a right upper M3. This is a left upper M3 with a different number. The publication cannot supply its level.',['pit'],[45511,45414]),
        '2501':('The account identifies the Peterson skeleton CM 492. The catalogue describes a life-size T. H. Mills model for this number without identifying the source skeleton.',['dap'],[492]),
        '42996':('Wells and Gingerich reconstruct LUVP 1 as part of a right upper molar. The lower molar notation here is incompatible with that description. The adjacent upper cast is a better comparison, but the source numbers are missing.',['ish'],[42997]),
        '42997':('This is the upper molar of the two Kumar and Sahni casts. Check for the inner half of a right M1 or M2 and an 11 mm distance between the two inner cusps as described for LUVP 1. The catalogue omits side and source number.',['ish'],[42996]),
        '42994':('The two-part lower jaw is consistent in element with the published lower p3–m2 of LUVP 15008. Check that series and breaks on the cast. LUVP 15009 is an upper row. No original number is given here.',['jig'],[42995]),
        '42995':('The partial upper jaw is consistent in element with LUVP 15009, the published upper P3–M2 series. Check those positions and the mold number independently. The companion lower cast cannot establish a match.',['jig'],[42994]),
        '9173':('The tag gives YPM and J. B. Hatcher. The type jaw YPM 10321 had two added lateral incisors. Check the replica for the configuration shown in figure 3 and a molded number. The donor alone cannot establish a match.',['tel'],[9566]),
        '9566':('The donor line names Hatcher without a Yale number. The other cast, CM 9173, names Yale. Compare both front tooth rows against the alterations described for YPM 10321 before linking either one.',['tel'],[9173])
    }.get(n)

# Specific cross-record tests use exact catalogue strings only after proving that each has one unique specimen key.
SPECIAL={
 '9002':('The jaw entry explicitly proposes a possible association with skull CM 9003. The skull entry does not confirm it. Check the bite and field labels before linking the two objects.',[9003]),
 '9003':('The possible association is stated on the right jaw CM 9002. Here the skull is described as crushed with upper teeth. No reciprocal determination is recorded in the preparation.',[9002]),
 '896':('The jaw lot explicitly includes part of a Mammut tooth. Check each object against the field register before proposing a separate number or changing any name.',[824]),
 '824':('The preparation explicitly records many teeth from many individuals. CM 896 has mixed contents at a different locality. Check both inventories independently.',[896]),
 '40613':('The catalogue explicitly states that the skulls, jaws and limbs came from several individuals found together. An association of individual elements cannot be assumed.',[]),
 '46581':('The preceding replica CM 46580 has Wyoming locality text. The next, CM 46582, repeats this Mongolia locality for a different animal. Check the cast ledger for a shifted label. Adjacency alone cannot restore the locality.',[46580,46582]),
 '80324':('The preparation distinguishes an extra unassociated m3 from the m2–m3 pair. Inventory it separately.',[]),
 '80329':('The preparation counts five unassociated teeth. Identify each position before treating any as a row.',[]),
 '80785':('The preparation explicitly identifies unassociated bones. Do not assume one individual.',[]),
 '2583':('The upper P4 and M1 are explicitly unassociated. A consecutive tooth sequence would imply an unsupported link.',[]),
 '60017':('The tooth description itself compares three forms. Check the complete right lower first molar against the comparison series before choosing among them.',[]),
 '75143':('The Badger locality record calls the element a tibiotarsus. Check the anatomical term and higher identification directly against the object and loan record.',[]),
 '69707':('The tooth is described as a possible incisor or premolar with an insectivore note under the questioned bat label. Establish the element before choosing an order.',[]),
 '1297':('The preparation lists a juvenile jaw and an extra jaw half. Check their side and tooth eruption before grouping them together.',[1296]),
 '12874':('Two left upper arm bones imply at least two animals if both are correctly sided. The other records under this name are dental or jaw material.',[11300,12863]),
 '70692':('The left jaw is described as toothless with an incisor fragment. Confirm which material remains in the packet. CM 70693 is an upper incisor.',[70693]),
 '70693':('The upper incisor cannot occupy a lower jaw socket. The fragment mentioned in CM 70692 requires a separate inventory.',[70692]),
 '3003 A':('The suffix is part of the number. Three jaws are listed. CM 9247 describes a jaw reproduced three times, which could be a different inventory.',[9247]),
 '9247':('Princeton is named here. Trace the mold identifier before comparing the three copies with the separate entry CM 3003 A.', ['3003 A']),
}

def derive():
    sources=load('sources')
    groups=load('groups')
    with prior.readonly(other.OUT) as old:
        queue={r[0]:tuple(r)[1:] for r in old.execute("""select specimen_id,identification_id,opinion_id,catalogue,original_name
            from screen where category='Screen only' and name_status='Unresolved' and earlier_individual_check=0""")}
    previous=other.read()['matches']
    with prior.readonly(DB) as db:
        rows=raw(db)
        meta={k:(date or '',year or '',qual or '') for k,date,year,qual in db.execute("""
          select specimen_id,verbatimEventDate,year,identificationQualifier from source_values join screening using(source_row)
          where specimen_id is not null""")}
        for gid,q in groups.items():
            q['ref']=[]
            for ref,url,cite,locator in db.execute("""select reference_id,url,citation,locator from opinion_references
                join publications using(reference_id) where opinion_id=? order by case role when 'primary' then 0 else 1 end,reference_id""",(q['op'],)):
                if not url or not url.startswith('https://') or len(url)>255 or '"' in url:continue
                key=ref+'/'+q['op']
                sources[key]=['Earlier name study',url,cite+'\n'+(locator or '')]
                q['ref']=[key]
                break
    bycat=defaultdict(list)
    same=defaultdict(list)
    for k,r in rows.items():
        bycat[r['cat']].append(k)
        same[r['gid'],r['loc'],r['form']].append(k)
    def lookup(n):
        candidates=bycat[str(n)]
        require(len(candidates)==1,'Ambiguous CM '+str(n))
        return candidates[0]
    def rec(n):return rows[lookup(n)]
    require(len(queue)==753 and len(groups)==148 and Counter(t[0]for t in queue.values())==
        {g:t['count']for g,t in groups.items()},'Changed population')
    for k,data in queue.items():
        v=rows[k]
        require((v['gid'],v['op'],v['cat'],v['nam'])==data and not v['flag'] and v['status']=='Unresolved',k)
        q=groups[v['gid']]
        require((q['op'],q['name'])==(v['op'],v['nam']) and q['ref'],v['gid'])
    require(sum(v['loc'].endswith('| BIG MULTI EXTENSION') and v['nam']=='Arctodontomys simplicidens' for v in rows.values())==2,'Extension')
    # Korth 1984, p. 34. Stop before the CU prefix and expand only the CM ranges.
    francesi='21144,21156,21157,21159,21161,21163-21166,21169,21171,21933,22221-22224,22226-22233,22249,22536,22842,26511,26512,26519,26521-26524,26594,27450,27451,29150-29152,29158,21965,30957,35839,36509-36516,36928,37166,37167,37169,37170,37173,37176,38727-38735'
    series=[str(n) for span in francesi.split(',') for n in range(int(span.split('-')[0]),int(span.split('-')[-1])+1)]
    require(len(set(series))==len(series)==68 and {n:rec(n)['nam']for n in series if rec(n)['nam']!='Acritoparamys francesi'}
          =={'21965':'Leptomeryx','30957':'Acritoparamys excavatus','35839':'Vulpavus'},'Francesi list')
    require('29165' not in series and rec('29165')['nam']=='Acritoparamys francesi','Check lead')
    clark=[rec(n)for n in (24682,24683,24684,24685)]
    require([r['prep'].split(' JAWS')[0]for r in clark]==['42 R','121 R','71 L','151 L']
         and all(r['loc'].endswith("CLARK'S CAVE")for r in clark) and rec(28685)['nam']=='Insectivora','Clark’s Cave packets')
    # Priority tests use the full comparison population, not just the nine selected rows.
    lists=json.loads(INPUTS[2].read_text('utf8'))
    require({r['cat'] for r in rows.values() if r['nam']=='Ancenycteris rasmusseni'}=={'93795','54093'}
        and 'CAST OF CM 54090' in rec(93795)['prep'] and rec(54090)['nam']=='Prosciurus clausulus'
        and rec(93795)['loc']==rec(54090)['loc']!=rec(54093)['loc'],'Bat and cast comparison')
    lag={key:set(map(str,ns))for key,ns in lists['lag']['pairs']}
    listed=set.union(*lag.values())
    local={v['cat']for v in rows.values()if v['loc']==rec(21241)['loc'] and v['ord']=='LAGOMORPHA'}
    require((len(local),len(listed),len(local & listed))==(39,35,32) and listed-local=={'18190','26750','361762'}
         and local-listed=={'17187','17189','17202','27650','62068','62123','62133'},'Rabbit lists')
    require(lag['Mandible'] & lag['Maxilla']=={'21241'} and '21242' in lag['Mandible']
         and '17190' in lag['R p3-m3, fig. 3'] and {n for n in local if 'R P/3-M/3' in rec(n)['prep'].replace('JAW, ','')}=={'17190','27652'},
         'Jaw and figure numbers')
    field={v['cat'] for v in rows.values()if v['loc']==rec(21241)['loc'] and v['field']=='12/68'}
    require(field==set(map(str,range(21234,21244))) and field&local=={'21240','21241','21242','21243'}
        and all(meta[lookup(n)][0]=='14 Jul 1968' for n in field),'Cameron Springs field series')
    require(all(rec(n)['nam']=='Teleoceras major' and rec(n)['loc']==rec(76173)['loc']for n in range(76173,76179)),
        'Mumm Quarry comparison series')
    field_totals=Counter(v['field']for v in rows.values())
    for n,serial in [(86717,'10348'),(86718,'10345'),(86748,'10351'),(86784,'10265')]:
        value='WMU VP '+serial
        require(rec(n)['field']==value and field_totals[value]==1,'Check '+value)
    require(all(meta[lookup(n)][0]=='02 Sep 2010' for n in (86717,86718,86747,86748,86749))
         and meta[lookup(86784)][0]=='31 Aug 2010','Field dates')
    printed={str(n) for _,ns in lists['walshi']['pairs']for n in ns}
    for tooth,count,missing in [('L M1/',18,'86718'),('L M2/',22,'86748')]:
        series=[r['cat'] for k,r in rows.items() if r['nam']=='Tuscahomys walshi' and r['prep'].split(';')[0]==tooth
                and meta[k][1].isdigit() and int(meta[k][1])<2012]
        require(len(series)==count and set(series)-printed=={missing},'Recheck left molar comparison')
    blue=[v for v in rows.values() if v['loc'].endswith('| BLUE ASH') and v['nam']=='Prosciurus clausulus']
    require(len(blue)==12 and [v['cat']for v in blue if v['prep'].replace(' ','').startswith('LP/4;')]==['76713'],'Blue Ash')
    for name,total in [('Ignacius sp nov',21),('Ignacius',5),('Arctodontomys sp nov',21),('Arctodontomys simplicidens',17),('Tinimomys tribos',25)]:
        require(sum(v['loc'].endswith('| BIG MULTI') and v['nam']==name for v in rows.values())==total,name)
    data={}
    def add(k,level,result,topic,evidence,proposal,need,refs,links,earlier=''):
        v=rows[k]
        prefix='P' if earlier else 'U'
        require(k not in data and not v['flag'] and (k in queue)==(not earlier) and len(refs) in (1,2,3),k)
        require(k not in links and len(set(links))==len(links) and len(set(refs))==len(refs),k)
        for code in refs:
            label,url,loc=sources[code]
            require(url.startswith('https://') and len(url)<=255 and '"' not in label+url and loc,code)
        data[k]=dict(id='CMVP-'+prefix+'-'+k[5:],sid=k,gid=v['gid'],op=v['op'],prior=earlier,
              level=level,result=result,topic=topic,finding=evidence,follow=proposal,need=need,
              qualifier=meta[k][2],decision='Pending',related=links,sources=refs)
    for n,result,question,evidence,proposal,need,related,refs in load('priority'):
        k=lookup(n)
        old=previous[k]
        require(old['gid']==rows[k]['gid'] and old['op']==rows[k]['op'],k)
        add(k,'Priority record',result,question,evidence,proposal,need,refs,list(map(lookup,related)),old['id'])
    for n,result,usage,evidence,proposal,refs,related in load('numbered'):
        k=lookup(n)
        require(k in queue,k)
        add(k,LEVELS[0],result,usage,evidence,proposal,{'Conflicting accounts':'Object register','Published level':'Level record',
            'Historical name':'Name history','Published caution':'Identification limit','Published anatomy':'Anatomy check'}[result],
            refs,list(map(lookup,related)))
    for k in sorted(queue,key=lambda s:(groups[rows[s]['gid']]['issue'],rows[s]['gid'],int(rows[s]['cat'].split()[0]),s)):
        if k in data:continue
        v=rows[k]
        q=groups[v['gid']]
        cat=v['cat']
        prep=v['prep'].split(';cast:')[0]
        cast=v['prep'].endswith('cast: YES')
        result=q['issue']
        need={'Name history':'Name source','Name conflict':'Original label','Provisional name':'Named description',
            'Historical grouping':'Classification','Identification limit':'Anatomy check','Alternative names':'Anatomy check',
            'Mixed material':'Lot inventory','Referral limit':'Specimen referral'}[result]
        level=LEVELS[2]
        refs=q['ref']
        evidence=[]
        links=[]
        context=publication(v)
        if context:
            note,refs,related=context
            evidence.append(note)
            links=list(map(lookup,related))
            level=LEVELS[1]
            if v['loc'].endswith('| WHITE HILLS NO. 1'):
                result,need='Dental comparison','Tooth position'
                refs=refs+q['ref']
            elif v['nam'] in ('Acritoparamys atavus','Paramys atavus'):
                result,need=('Cast comparison','Mold register') if cast else ('Different number','Name source')
            elif cat in ('24683','24684','24685'):
                result,need='Series discrepancy','Lot inventory'
            elif v['nam'] in ('Microtus epiratticeps','Microtus brandtioides'):
                result,need='Synonym proposal' if 'epiratticeps' in v['nam'] else 'Competing names','Original label'
            elif v['nam']=='Eoryctes':
                result,need='Manuscript name','Name source'
                refs=refs+q['ref']
            elif cat in ('42996','42997','42994','42995','9173','9566','2501'):
                result,need='Cast comparison','Mold register'
                refs=refs+q['ref']
            elif cat in ('826','847','1543','65572'):
                result,need='Different number','Object register'
            else:
                result,need='Locality comparison','Locality series'
        if cat in SPECIAL:
            text,related=SPECIAL[cat]
            evidence.insert(0,text)
            links+=list(map(lookup,related))
            result,need=('Label discrepancy','Original label') if cat in ('46581','60017','75143','69707') else ('Lot association','Lot inventory')
        elif cast and not context:
            result,need='Cast comparison','Mold register'
            evidence.append('This record is marked as a cast. '+('The source line reads “'+v['donor']+'”.' if v['donor'] else 'The collector or donor field is blank.'))
        elif not context:
            if 'ASSOC' in prep:
                result,need='Lot association','Lot inventory'
                evidence.append('The catalogue explicitly records associated material. Keep the relationship within this packet while checking the original label.')
            elif 'EDENTULOUS' in prep or 'ALVEOLI' in prep:
                evidence.append('The preparation mentions empty sockets or missing teeth. Check which crown characters remain observable.')
            elif re.search(r'\b(?:DP|DI|DC)(?:/|\d)|MILK|JUVENILE|ERUPTING',prep):
                evidence.append('The material includes a juvenile or replacement tooth indication. Compare the same growth stage.')
            elif '?' in prep or ' OR ' in prep:
                evidence.append('The preparation itself gives alternatives or a question. Resolve the anatomical reading before relying on it for identification.')
            elif '#/' in prep or '/#' in prep:
                evidence.append('At least one tooth position is unspecified in the catalogue. Establish its position first.')
        if not links and cat not in SPECIAL:
            peers=[p for p in same[v['gid'],v['loc'],v['form']] if p!=k]
            # Include peers outside the queue only when they have the same ID, verbatim locality and formation.
            def exact(field):
                return [p for p in peers if rows[p][field]==v[field]]
            def cardinal(n):
                return 'one other record' if n==1 else f'{n} other records'
            def pair(targets):
                return ' and '.join('CM '+rows[p]['cat'] for p in targets)
            comparable=exact('prep') if prep else []
            field=exact('field') if v['field'].strip().upper() not in ('','NONE','UNKNOWN','NO DATA','N/A','-') else []
            dated=[p for p in peers if meta[p][0]==meta[k][0]] if meta[k][0] else []
            if peers and v['loc'] and 'UNKNOWN' not in v['loc']:
                if not context:
                    evidence.append('Within this identification, '+cardinal(len(peers))+
                       (' shares' if len(peers)==1 else ' share')+' the locality and formation entries.')
                for candidates,how in [(field,'the field number '+v['field']),(comparable,'the exact preparation text'),(dated,'the recorded date '+meta[k][0])]:
                    if not candidates:continue
                    links=sorted(candidates,key=lambda s:rows[s]['cat'])[:2]
                    label=pair(links)
                    if len(candidates)>2:label+=f' and {len(candidates)-2} more'
                    evidence.append(label+(' shares ' if len(candidates)==1 else ' share ')+how+' here. Keep the records separate.')
                    break
                if not links and len(peers)<=2:
                    links=peers
                    evidence.append('Compare '+pair(links)+' at this locality. The preparation entries differ.')
            elif not context:
                if q['count']==1:
                    evidence.append('Only this record from the group enters this review. The original classification ends in “'+v['hc'].split('|')[-1].strip()+'”.')
                elif peers:
                    evidence.append('The place is unspecified. Matching locality text gives no independent evidence of origin.')
                else:
                    evidence.append('No other record with this identification has both the same locality and the same formation entry.')
        if not evidence:
            evidence.append('Check this preparation against the original identification label.')
        topic='Historical synonym of Alexandromys oeconomus?' if result=='Synonym proposal' else q['issue']
        add(k,level,result,topic,' '.join(evidence),q['check'],need,refs,links)
    require(len(data)==762 and Counter(v['result'] for v in data.values()if v['prior'])==dict(Supported=5,Likely=3,Partial=1),'Coverage')
    require(Counter(x['level']for x in data.values())==dict(zip(['Priority record']+LEVELS,[9,34,248,471])),'Evidence counts')
    require({v['gid'] for v in data.values()if v['result']=='Synonym proposal'}=={'CMI-9fe4c4bb85da228ff353'},'Name proposal scope')
    return data,rows,sources,groups

SCHEMA="""
create table provenance(file text primary key,sha256 text not null);
create table specimens(specimen_id text primary key,identification_id text not null,opinion_id text not null,
 catalogue text,original_name text,qualifier text,preparation text,locality text,field_number text,type_flag text);
create table group_checks(identification_id text primary key,opinion_id text unique,original_name text,
 records integer,issue text,next_check text);
create table findings(finding_id text primary key,specimen_id text unique references specimens,previous_finding_id text unique,
 evidence_level text, result text, question_or_usage text, evidence text, proposal text, next_step text,
 decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')), notes text);
create table sources(reference_id text primary key,label text,url text,locator text);
create table citations(finding_id text references findings,position integer,reference_id text references sources,
 primary key(finding_id,position),unique(finding_id,reference_id));
create table related(finding_id text references findings,position integer,other_specimen_id text references specimens,
 primary key(finding_id,position),unique(finding_id,other_specimen_id));
create table name_links(identification_id text primary key references group_checks, cited_name text, comparison_name text,
 relation text, authority_source text references sources, contrasting_source text references sources, scope text);
create view proposed_synonyms as
 select n.*, f.finding_id, s.specimen_id, f.decision, f.notes from name_links n join specimens s using(identification_id)
 join findings f using(specimen_id) where f.result='Synonym proposal';
create view review as select * from findings join specimens using(specimen_id);
create view coverage as select g.*,
 sum(evidence_level='Numbered account') numbered,sum(evidence_level='Published context') context,
 sum(evidence_level='Catalogue comparison') catalogue_only
 from group_checks g join review r using(identification_id) where previous_finding_id is null group by identification_id;
"""
def read(path=OUT):
    with prior.readonly(path) as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall(),'Database integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed. Preserve findings and make a new version.')
        require(db.execute("""select count(*) from review where decision='Pending' and notes is null and type_flag=''""").fetchone()[0]==762,
                'Preserve existing decisions')
        require(db.execute('select count(*) from coverage where numbered+context+catalogue_only=records').fetchone()[0]==148,'Incomplete groups')
        out={r['id']:dict(r,related=[],refs=[]) for r in db.execute("""select finding_id id,specimen_id sid,identification_id gid,opinion_id op,
         coalesce(previous_finding_id,'') prior, evidence_level level,result,question_or_usage topic,evidence finding,
         proposal follow,next_step need,qualifier,decision from review order by
         case evidence_level when 'Priority record' then 1 when 'Numbered account' then 2 when 'Published context' then 3 else 4 end,
         result,original_name,cast(catalogue as integer),specimen_id""")}
        for a,b,c,d in db.execute('select finding_id,label,url,locator from citations join sources using(reference_id) order by finding_id,position'):
            out[a]['refs'].append([b,c,d])
        for a,b in db.execute('select finding_id,other_specimen_id from related order by finding_id,position'):
            out[a]['related'].append(b)
        require(db.execute("select count(*) from proposed_synonyms where decision='Pending' and comparison_name='Alexandromys oeconomus'").fetchone()[0]==4,'Name-only proposals')
        require(len(out)==762 and all(v['refs'] for v in out.values()),'Missing results')
        return {x['sid']:x for x in out.values()}

def check_exports(data):
    """Check the handoff files character for character against the saved database."""
    def rows(name):
        with (BASE/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    items=rows('specimens')
    group_rows=rows('identifications')
    with prior.readonly(OUT) as db:
        for expected,actual in zip(db.execute("select * from review order by finding_id"),items,strict=True):
            x=data[expected['specimen_id']]
            require(all(actual[k]==(expected[k]or'')for k in expected.keys())
                and actual['links']==' | '.join(a[1]for a in x['refs'])
                and actual['related_ids']==' | '.join(x['related']),expected['finding_id'])
        for expected,actual in zip(db.execute('select * from coverage order by records desc,identification_id'),group_rows,strict=True):
            require(all(actual[k]==str(expected[k])for k in expected.keys()),expected['identification_id'])
    require(len(items)==762 and len(group_rows)==148,'CSV coverage')

def build():
    data,rows,sources,groups=derive()
    ids=set(data).union(*(x['related']for x in data.values()))
    refs=sorted({r for x in data.values()for r in x['sources']})
    with tempfile.TemporaryDirectory(dir=BASE) as work:
        new=Path(work)/OUT.name
        with closing(sqlite3.connect(new)) as db:
            db.execute('pragma foreign_keys=on')
            db.executescript(SCHEMA)
            db.executemany('insert into provenance values(?,?)',manifest().items())
            db.executemany('insert into group_checks values (?,?,?,?,?,?)',[
                (gid,x['op'],x['name'],x['count'],x['issue'],x['check'])for gid,x in groups.items()])
            db.executemany('insert into specimens values(?,?,?,?,?,?,?,?,?,?)',[
                (k,v['gid'],v['op'],v['cat'],v['nam'],data.get(k,{}).get('qualifier'),v['prep'],v['loc'],v['field'],v['flag'])
                for k in sorted(ids) for v in [rows[k]]])
            db.executemany('insert into sources values(?,?,?,?)',[(a,*sources[a])for a in refs])
            db.execute('insert into name_links values(?,?,?,?,?,?,?)',(
                'CMI-9fe4c4bb85da228ff353','Microtus epiratticeps','Alexandromys oeconomus','Historical synonym',
                'oecon','fortis','Name history only. Identification of each fossil remains unresolved.'))
            for k,v in data.items():
                db.execute("insert into findings values(?,?,?,?,?,?,?,?,?,'Pending',null)",
                   (v['id'],k,v['prior'] or None,v['level'],v['result'],v['topic'],v['finding'],v['follow'],v['need']))
                for table,attr in [('citations','sources'),('related','related')]:
                    db.executemany('insert into '+table+' values(?,?,?)',[(v['id'],i,r)for i,r in enumerate(v[attr])])
            db.commit()
        saved=read(new)
        for k,x in data.items():
            x['refs']=[sources[r]for r in x.pop('sources')]
        require(saved==data,'SQLite serialization')
        with prior.readonly(new) as db:
            for name,query in [('identifications','select * from coverage order by records desc,identification_id'),
                  ('specimens',"""select *, (select group_concat(other_specimen_id,' | ') from
                   (select other_specimen_id from related where related.finding_id=review.finding_id order by position)) related_ids,
                   (select group_concat(url,' | ') from (select url from citations join sources using(reference_id)
                   where citations.finding_id=review.finding_id order by position)) links from review order by finding_id""")]:
                cursor=db.execute(query)
                with (new.parent/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f)
                    w.writerow([h[0] for h in cursor.description])
                    w.writerows(cursor)
        for f in new.parent.iterdir():
            existing=BASE/f.name
            if existing.exists():require(digest(existing)==digest(f),'Preserve existing '+f.name)
        for f in list(new.parent.iterdir()):
            if not (BASE/f.name).exists():f.replace(BASE/f.name)
    print('Pending',Counter(v['level']for v in read().values()),len(refs),'references',len(ids),'specimen keys',digest(OUT))

if __name__=='__main__':
    if sys.argv[1:]==['check']:
        data,rows,sources,groups=derive()
        for x in data.values():x['refs']=[sources[r]for r in x.pop('sources')]
        require(data==read(),'Recomputed record differs')
        check_exports(data)
        print('Recomputed 762 checks, 148 groups, comparison lists and both CSV exports')
    else:
        build()
