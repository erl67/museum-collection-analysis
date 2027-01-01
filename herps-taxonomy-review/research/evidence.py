"""Dated, independent name opinions and document checks. No catalogue writes.
A locator in a specialist account refers to that account, not inspection of every paper it cites.
"""
from pathlib import Path
import re
DATE='2026-12-29'
ACCESSED='2026-12-28'
VERSION='H036'
SOURCES={}
def cite(key,title,url,where):
    SOURCES[key]=[title,url,where,ACCESSED]
cite('ss','Nicholson, K. E., ed. (2025). Scientific and Standard English Names of Amphibians and Reptiles of North America North of Mexico, 9th ed. SSAR, 26 March.',
     'https://ssarherps.org/wp-content/uploads/2025/03/9th-Edition-Scientific-and-Standard-English-Names-of-Amphibians-and-Reptiles.pdf','')
cite('tt','Turtle Taxonomy Working Group (2025). Turtles of the World, 10th ed. Chelonian Research Monographs 10, 1–575.',
     'https://doi.org/10.3854/crm.10.checklist.atlas.v10.2025','')
cite('cm','McCoy, C. J. & N. D. Richmond (1966). Herpetological type-specimens in Carnegie Museum. Annals of Carnegie Museum 38.',
     'https://archive.org/details/biostor-238057','')
cite('t20','Taylor, E. H. (1920). Philippine Amphibia. Philippine Journal of Science 16.',
     'https://archive.org/details/biostor-51703','')
cite('t22','Taylor, E. H. (1922). The Lizards of the Philippine Islands. Bureau of Science publication 17.',
     'https://archive.org/details/lizardsofphilipp00tayl/page/194/mode/1up','p. 194, original description and variation')
cite('ennen','Ennen, J. R., J. E. Lovich, B. R. Kreiser, W. Selman & C. P. Qualls (2010). Genetic and morphological variation between populations of the Pascagoula map turtle in the Pearl and Pascagoula rivers with description of a new species. Chelonian Conservation and Biology 9, 98–113.',
     'https://iucn-tftsg.org/wp-content/uploads/file/Articles/Ennen_etal_2010.pdf','pp. 104–105, type series, diagnosis and fig. 5. Appendix 1, p. 113')
cite('brown','Brown, R. M., A. Prue, K. O. Chan, M. Gaulke, M. B. Sanguila & C. D. Siler (2017). Taxonomic reappraisal of the Northeast Mindanao Stream Frog, Sanguirana albotuberculata (Inger 1954), validation of Rana mearnsi, Stejneger 1905, and description of a new species from the Central Philippines. Herpetological Monographs 31, 182–203.',
     'https://cameronsiler.com/wp-content/uploads/2019/11/2017.Brown_.etal_.Sanguirana.acai_.pdf','p. 190, Sanguirana acai, Paratypes (paratopotypes), CM 116128')
cite('auff','Auffenberg, W. (1955). A reconsideration of the racer, Coluber constrictor, in eastern United States. Tulane Studies in Zoology 2, 89–155.',
     'https://www.biodiversitylibrary.org/part/39895','p. 105, diagnosis and holotype of C. c. helvigularis')
cite('ipt','Marques, M. (2026). CM Herps Collection. Carnegie Museums, IPT version 9.3, 18 December.',
     'https://ipt.carnegiemnh.org/ipt/resource?r=cm_herps&v=9.3','Later publisher record matched by occurrence identifier and exact catalogue number')
cite('code','ICZN. International Code of Zoological Nomenclature, 4th ed.',
     'https://code.iczn.org/types-in-the-species-group/article-73-name-bearing-types-fixed-in-the-original-publication-holotypes-and-syntypes/','Article 73.2, syntypes')
for key,taxon in [('pin','Pinoyscincus coxi'),('ern','Graptemys ernsti'),('gib','Graptemys gibbonsi'),('pea','Graptemys pearlensis')]:
    genus,species=taxon.split()
    cite(key,'Uetz et al., eds. The Reptile Database. '+taxon+'.','https://reptile-database.reptarium.cz/species?genus='+genus+'&species='+species,'Types and synonymy')
for key,path in {
    'atel':'Anura/Phyllomedusidae/Callimedusa/Callimedusa-atelopoides',
    'ttom':'Anura/Phyllomedusidae/Callimedusa/Callimedusa-tomopterna',
    'chap':'Anura/Microhylidae/Microhylinae/Chaperina/Chaperina-fusca',
    'sang':'Anura/Ranidae/Sanguirana/Sanguirana-luzonensis','acai':'Anura/Ranidae/Sanguirana/Sanguirana-acai',
    'bishop':'Caudata/Ambystomatidae/Ambystoma/Ambystoma-bishopi','siren':'Caudata/Sirenidae/Siren/Siren-nettingi',
    'sevos':'Anura/Ranidae/Lithobates/Lithobates-sevosus','eury':'Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-tynerensis',
    'acris':'Anura/Hylidae/Acris/Acris-blanchardi','kalmi':'Anura/Hylidae/Pseudacris/Pseudacris-kalmi',
    'amphib':'Anura/Bufonidae/Anaxyrus/Anaxyrus-americanus','fowl':'Anura/Bufonidae/Anaxyrus/Anaxyrus-fowleri',
    **{k:'Caudata/Plethodontidae/Plethodontinae/Plethodon/Plethodon-'+n for k,n in [('net','nettingi'),('rich','richmondi'),('alb','albagula')]}
}.items():
    cite(key,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',
         'https://amphibiansoftheworld.amnh.org/Amphibia/'+path,path.split('/')[-1].replace('-',' ')+', name history and references')
import second
second.sources(cite)
import third
third.sources(cite)
import series as catalogues, fourth
catalogues.sources(cite)
fourth.sources(cite)
import fifth
fifth.sources(cite)
import sixth
sixth.sources(cite)
import seventh
seventh.sources(cite)
import eighth
eighth.sources(cite)
import ninth
ninth.sources(cite)
import tenth
tenth.sources(cite)
import eleventh
eleventh.sources(cite)
import twelfth
twelfth.sources(cite)
import thirteenth
thirteenth.sources(cite)
import fourteenth
fourteenth.sources(cite)
import fifteenth
fifteenth.sources(cite)
import sixteenth
sixteenth.sources(cite)
import seventeenth
seventeenth.sources(cite)
import eighteenth
eighteenth.sources(cite)
import nineteenth
nineteenth.sources(cite)
import twentieth
twentieth.sources(cite)
import twentyfirst
twentyfirst.sources(cite)
import types22,names22
types22.sources(cite)
names22.sources(cite)
import names23,types23,hellbenders23
def cite23(key,title,url,where):
    assert key not in SOURCES,key
    SOURCES[key]=[title,url,where,DATE]
names23.sources(cite23)
names23.extra_sources(cite23)
types23.sources(cite23)
hellbenders23.sources(cite23)
import names24,types24
names24.sources(cite23,SOURCES)
types24.sources(cite23)
import names25,types25
names25.sources(cite23,SOURCES)
types25.sources(cite23)
import names26,types26
DATE='2026-12-30'
names26.sources(cite23,SOURCES)
types26.sources(cite23)
import names27,types27
DATE='2026-12-31'
names27.sources(cite23)
types27.sources(cite23)
import names28,types28
names28.sources(cite23)
import names29,types29
names29.sources(cite23)
types29.sources(cite23)
HOLDS={**twentieth.HOLDS,**names22.HOLDS,**names23.HOLDS,**names24.HOLDS,**names25.HOLDS,**names26.HOLDS,**types27.HOLDS,**types28.HOLDS,**types29.HOLDS}
assert len(HOLDS)==len(twentieth.HOLDS)+len(names22.HOLDS)+len(names23.HOLDS)+len(names24.HOLDS)+len(names25.HOLDS)+len(names26.HOLDS)+len(types27.HOLDS)+len(types28.HOLDS)+len(types29.HOLDS)

from importlib import import_module
editions=[import_module(f'edition{n}').E for n in range(30,int(VERSION[1:])+1)]
extraPro={}
extraNo={}
preserve=set()
for e in editions:
    assert not (set(HOLDS)|set(extraPro)|set(extraNo)) & (set(e.holds)|set(e.proposed)|set(e.retain))
    for k,src in e.sources.items():
        assert src[1] not in {v[1] for v in SOURCES.values()},src[1]
        cite23(k,*src)
    HOLDS.update({c:v[:2] for c,v in e.holds.items()})
    extraPro.update(e.proposed)
    extraNo.update(e.retain)
    preserve.update(e.keep)

def additional(groups,ops):
    ranks={}
    for e in editions:
        add=e.profiles(groups,ops,opinion,refs)
        assert not ranks.keys()&add.keys()
        ranks.update(add)
    return ranks

def extra_case(c,d,o):
    for e in editions:
        if (case:=e.exception(c,d,o)):return case

def portions():
    common=(opinion,refs,NO,PRO)
    earlier=twentieth.portions(*common)
    followup=names22.portions(*common)
    assert not earlier.keys() & followup.keys()
    current=names24.portions(names23.portions({**earlier,**followup},*common),*common)
    return names26.portions(names25.portions(current,*common),*common)

def within(*args):
    return twentieth.within(*args) or names22.within(*args) or names23.within(*args) or names24.within(*args) or names25.within(*args) or names26.within(*args)

NO='No change'
PRO='Proposed change'
HOLD='Needs review'
OPEN='Unresolved'
def opinion(status,why,limit,refs,author='',name='',change=None,alternative='',confidence='Moderate',history=''):
    return dict(status=status,why=why,limit=limit,refs=refs,author=author,name=name,change=change or {},
                alternative=alternative,confidence=confidence,history=history)
def refs(*args):
    result={}
    for entry in args:
        key,_,s=entry.partition(' ')
        assert key in SOURCES and (s or SOURCES[key][2]),entry
        result[key]=s or SOURCES[key][2]
    return result
def ss(pp,*args):
    return refs('ss '+pp,*args)
def opinions(groups):
    result={}
    def add(label,n,*args,**kwargs):
        match=[g for g,x in groups.items() if x['name']==label and x['n']==n]
        assert len(match)==1 and match[0] not in result,(label,n,match)
        result[match[0]]=opinion(*args,**kwargs)
    for label,n,key,author,history in [
        ('Phyllomedusa atelopoides',1,'atel','(Duellman, Cadle & Cannatella, 1988)','Phyllomedusa atelopoides, Herpetologica 44, p. 91'),
        ('Phyllomedusa tomopterna',4,'ttom','(Cope, 1868)','Pithecopus tomopternus, Proceedings of the Academy of Natural Sciences of Philadelphia 20, p. 112')]:
        add(label,n,PRO,'Frost places this leaf frog in Callimedusa following Duellman, Marion & Hedges (2016). The genus moves with the leaf frogs to Phyllomedusidae under the same classification. The specific epithet stays unchanged.',
            'Applies to the recorded name. Confirm the voucher characters and any tissue association independently.',refs(key,'ipt'),author,
            'Callimedusa '+label.split()[1],{'Family':'Phyllomedusidae','Genus':'Callimedusa'},'The broader Hylidae treatment retains leaf frogs within that family. This review follows the narrower family in Frost.',history=history)
    add('SPHENOMORPHUS COXI DIVERGENS',34,PRO,'The Reptile Database places this subspecies in Pinoyscincus following the Philippine skink revision. It retains divergens under coxi. Taylor described divergens under jagorii.',
        'Transfer the genus only. Taylor found variable frontoparietal division, so that scale alone cannot confirm a particular skink. Compare tags and complete scalation.',refs('pin','t22','ipt'),'(Taylor, 1922)','Pinoyscincus coxi divergens',{'Genus':'Pinoyscincus'},history='Sphenomorphus jagorii divergens Taylor, 1922 → Sphenomorphus coxi divergens')
    add('CHAPERINA FUSCA',18,NO,'Frost retains Chaperina fusca and treats Taylor’s C. beyeri as a junior synonym. The CM type series concerns beyeri. The name fusca has a separate name-bearing specimen.',
        'Keep the name mapping distinct from the disputed dates and numbers. Compare the original jars and field book for the Mindanao series.',refs('chap','t20 p. 333, plate 3 fig. 3','cm p. 245'), 'Mocquard, 1892',history='Chaperina beyeri Taylor, 1920')
    add('RANA LUZONENSIS',16,PRO,'Frost records the transfer to Sanguirana and treats the Baguio name Rana guerreroi as a synonym. McCoy and Richmond link the CM series to guerreroi.',
        'This is a generic recombination under that synonymy. Check the original field tags and comparisons with related Luzon frogs before a new determination.',refs('sang','t20 pp. 255–256','cm p. 249'),'(Boulenger, 1896)','Sanguirana luzonensis',{'Genus':'Sanguirana'},history='Rana luzonensis Boulenger, 1896. Rana guerreroi Taylor, 1920, later treated under Rana everetti luzonensis.')
    add('RANA EVERETTI',6,HOLD,'Brown and colleagues separated a West Visayan lineage historically included in everetti. They explicitly assign one member here to Sanguirana acai.',
        'The remaining five need individual comparisons against S. everetti and allied Philippine taxa. Check original labels and diagnostic proportions.',refs('brown','acai','ipt'),alternative='A blanket transfer to S. everetti would obscure the documented paratype.')
    add('COLUBER CONSTRICTOR PRIAPUS',34,HOLD,'The North American checklist retains priapus and helvigularis as separate subspecies. Auffenberg designated one number in this group as the holotype of helvigularis.',
        'Retain the species. Check chin and labial pigmentation and individual labels before deciding each subspecies.',ss('p. 39, Coluber constrictor','auff','ipt'),alternative='The later publisher release singles out the name-bearing specimen. Its placement cannot decide the rest.')
    add('AMBYSTOMA CINGULATUM BISHOPI',8,PRO,'Frost traces recognition of bishopi at species rank to Pauly, Piskurek & Shaffer (2007, p. 415). SSAR separates it from A. cingulatum. The CM series is the one cited for the original subspecies.',
        'Apply the name at species rank. Verify the transferred paratype separately from this nomenclatural decision.',ss('p. 10','bishop','cm p. 236'),'Goin, 1950','Ambystoma bishopi',{'Species':'bishopi','Subspecies':'Raised to species'},history='Ambystoma cingulatum bishopi Goin, 1950')
    add('RANA CAPITO SEVOSA',22,PRO,'The holotype anchors the name originally published as Rana sevosa. Frost and SSAR treat it as a species of Lithobates. The ending changes with the generic combination.',
        'This maps the name only. Check vouchers outside the described series against L. capito and investigate possible exchanges.',ss('p. 7','sevos','cm p. 249','ipt'),'(Goin & Netting, 1940)','Lithobates sevosus',{'Genus':'Lithobates','Species':'sevosus','Subspecies':'Raised to species'},'CM’s later release uses Rana sevosa. Both treatments recognize the species. They differ on genus.',history='Rana sevosa Goin & Netting, 1940 → Rana areolata sevosa')
    add('SIREN INTERMEDIA NETTINGI',41,PRO,'SSAR and Frost accept the species separation following Fedler and colleagues’ mitochondrial and nuclear sampling. The original name is tied to the Arkansas holotype.',
        'The boundary with remaining intermedia lineages needs specimen evidence. Recheck costal grooves, morphology and voucher-linked sequence data.',ss('p. 20, Siren','siren','cm p. 244','ipt'),'Goin, 1942','Siren nettingi',{'Species':'nettingi','Subspecies':'Raised to species'},'The 18 December release retains the subspecies combination.',history='Siren intermedia nettingi Goin, 1942')
    add('EURYCEA TYNERENSIS',20,NO,'SSAR and Frost retain the species. The CM syntype is independently listed under that original combination.',
        'Keep population and life-history differences separate from the name. Check larval retention and collecting-series labels for finer comparisons.',ss('p. 16','eury','cm p. 239'),'Moore & Hughes, 1939')
    add('ACRIS CREPITANS BLANCHARDI',366,PRO,'Frost documents the original placement under gryllus, the later combination under crepitans, and species recognition. SSAR lists blanchardi and crepitans separately.',
        'Apply to name usage. Verify individual frogs at range contacts with diagnostic morphology and voucher-linked call or sequence evidence.',ss('p. 1','acris','cm pp. 244–245'),'Harper, 1947','Acris blanchardi',{'Species':'blanchardi','Subspecies':'Raised to species'},history='Acris gryllus blanchardi Harper, 1947')
    add('PSEUDACRIS KALMI',94,NO,'SSAR and Frost retain kalmi as a species. The 1966 catalogue records a period when it was classified under triseriata.',
        'Compare chorus-frog vouchers at contact zones with calls and the original series.',ss('p. 8','kalmi','cm p. 248'),'Harper, 1955',history='Pseudacris nigrita kalmi → Pseudacris triseriata kalmi')
    add('PSEUDACRIS FERIARUM',373,HOLD,'SSAR recognizes feriarum while flagging population structure and occasional interspecific hybridization. A prior triseriata combination occurs in this collection.',
        'Cross-check each earlier determination, call voucher and hybrid-zone assignment before endorsing the whole series.',ss('p. 8, feriarum and Anderson et al. discussion'),'(Baird, 1854)')
    add('PSEUDACRIS CRUCIFER CRUCIFER',1505,PRO,'SSAR lists the spring peeper at species level alone and retains Pseudacris. The later CM release also collapses this repeated epithet.',
        'Remove only the subspecies distinction under this standard. Keep the original population label for comparisons.',ss('pp. 7–8, Pseudacris and P. crucifer','ipt'),'(Wied-Neuwied, 1838)','Pseudacris crucifer',{'Subspecies':'No separate subspecies'})
    for name,n,auth,pp,ref in [('americanus',2466,'(Holbrook, 1836)','p. 1','amphib'),('woodhousii',211,'(Girard, 1854)','p. 3','ipt')]:
        add(('Bufo '+name+' '+name).upper(),n,PRO,'SSAR uses Anaxyrus for this North American toad and retains the nominate subspecies. The genus is the only proposed change.',
            'Preserve the existing subspecies assignment provisionally. Check contact populations for intergradation and verify cranial crests and parotoids.',ss(pp,ref),auth,'Anaxyrus '+name+' '+name,{'Genus':'Anaxyrus'})
    add('BUFO WOODHOUSII FOWLERI',1339,PRO,'SSAR distinguishes Fowler’s toad from A. woodhousii, citing Masta and colleagues on genetic differentiation. Frost also treats fowleri as a species.',
        'Retain possible hybrids for separate examination. Check cranial crests, parotoids and linked call vouchers.',ss('p. 2, fowleri','fowl'),'(Hinckley, 1882)','Anaxyrus fowleri',{'Genus':'Anaxyrus','Species':'fowleri','Subspecies':'Raised to species'})
    add('BUFO TERRESTRIS',711,HOLD,'The SSAR combination is Anaxyrus terrestris. Later CM determinations split this group between that species and A. americanus.',
        'Compare high cranial knobs, parotoids and original labels before assigning a species across the series.',ss('pp. 1–3, Anaxyrus','ipt'),'(Bonnaterre, 1789)',alternative='Some records move to the American toad in the later release.')
    # Scope individual comparisons to an exact verbatim group, including case and classification variants.
    for old,n,authority,source,judgment,limit in [
        ('ALBAGULA',33,'Grobman, 1944',ss('pp. 18–19','alb','cm p. 241'),'The Texas type anchors the name raised from P. glutinosus albagula. SSAR retains species rank.','Check the outlying lots separately against the broader slimy salamander complex.'),
        ('NETTINGI',159,'Green, 1938',ss('p. 19','net','cm p. 241'),'The historical combination under richmondi is superseded in both SSAR and Frost. The West Virginia holotype fixes nettingi.','Verify the remaining series against the diagnosis and voucher tags.'),
        ('RICHMONDI',222,'Netting & Mittleman, 1938',ss('pp. 18–19','rich','cm p. 242','ipt'),'SSAR retains richmondi and separates electromorphus. The original series reaches beyond the modern allocation of the name.','Check the ravine salamander series against Highton’s species limits. Preserve paratype status even when placement changes.'),
        ('CINEREUS',5499,'(Green, 1818)',ss('pp. 18–19','ipt'),'The species remains accepted but later CM identifications include P. punctatus and even a toad. These are incompatible species concepts for a single transfer.','Trace the discrepant numbers to their cards. Check limb proportions, dorsal pattern and possible data-entry shifts.'),
        ('GLUTINOSUS',2412,'(Green, 1818)',ss('pp. 18–19, P. grobmani discussion','ipt'),'The broad slimy salamander concept includes multiple lineages treated as species by SSAR. Later CM names include albagula and ocmulgee.','Test series against type-linked populations and nuclear evidence. Uncertain contact-zone lots need individual diagnoses.'),
        ('JORDANI',392,'Blatchley, 1901',ss('pp. 18–19','ipt'),'The old red-cheeked salamander series now spans several SSAR species. Later CM determinations include metcalfi and shermani.','Check original determinations, colour notes and voucher-linked genetic evidence in contact zones.'),
        ('WEHRLEI',522,'Fowler & Dunn, 1917',ss('pp. 18–19, resurrected and newly described species'),'SSAR retains wehrlei but separates additional lineages formerly assigned to it. The historical scope is wider than the current concept.','Compare original vouchers and population assignments against Kuchta and Felix revisions before selecting a narrower name.')]:
        hold=old not in ('ALBAGULA','NETTINGI')
        add('PLETHODON '+old,n,HOLD if hold else NO,judgment,limit,source,authority,
            alternative='Joyce et al. (2019) considered a much wider P. glutinosus. SSAR retains several species pending stronger evidence.' if old=='GLUTINOSUS' else '')
    dusky={
        'FUSCUS':('(Green, 1818)','The northern dusky name survives in a narrower sense. Recent splits include bairdi and lycos.'),
        'FUSCUS FUSCUS':('(Green, 1818)','The repeated epithet presumes the older subspecies framework. SSAR separates several lineages formerly assigned to fuscus.'),
        'FUSCUS CONANTI':('Rossman, 1958','SSAR recognizes conanti at species rank but also splits off anicetus, campi and catahoula and notes hybridization.'),
        'CONANTI':('Rossman, 1958','The spotted dusky concept now excludes several populations described in 2023.'),
        'AURICULATUS':('(Holbrook, 1838)','The older southern dusky concept overlaps recent separations. The later publisher assigns some here to conanti.'),
        'MONTICOLA':('Dunn, 1916','SSAR separates cheaha from monticola. The later publisher also assigns part of the larger CM series to fuscus.'),
        'OCHROPHAEUS':('Cope, 1859','SSAR retains ochrophaeus alongside orestes, carolinensis and other mountain taxa. The historical mountain salamander label alone cannot resolve that complex.'),
        'QUADRAMACULATUS':('','SSAR reports this name as invalid in the black-bellied complex and recognizes multiple lineages, including amphileucus and mavrokoilius.'),
        'OCOEE':('Nicholls, 1949','SSAR describes several parapatric units and separates perlapsus and other mountain taxa.'),
        'MARMORATUS':('(Moore, 1899)','SSAR recognizes marmoratus, intermedius and aureatus in Desmognathus. The verbatim generic component already disagrees with Leurognathus in the name.')}
    stable={'AENEUS':'Brown & Bishop, 1947','BRIMLEYORUM':'Stejneger, 1895','IMITATOR':'Dunn, 1927','ORGANI':'Crespi, Browne & Rissler, 2010','SANTEETLAH':'Tilley, 1981','WELTERI':'Barbour, 1950','WRIGHTI':'King, 1936'}
    for gid,x in groups.items():
        if x['genus']!='Desmognathus': continue
        epithet=x['name'].upper().split(' ',1)[-1]
        public=ss('pp. 12–14, Desmognathus','ipt')
        if epithet in stable:
            result[gid]=opinion(NO,'SSAR retains '+x['name'].capitalize()+' at species rank within Desmognathus after the dusky salamander revisions. The later CM name is consistent with that combination.',
                'Keep the recorded concept. Check individual vouchers for diagnostic proportions and comparison with sympatric congeners before reidentification.',public,stable[epithet])
        elif epithet=='SP' or epithet.startswith('CF.'):
            result[gid]=opinion(OPEN,'The original leaves species open or offers only a comparison. SSAR distinguishes multiple similar dusky salamanders.',
                'Preserve the qualifier and genus. Examine toe tips, tail shape, body proportions and voucher-linked evidence.',public,confidence='Low')
        else:
            auth,why=dusky['MARMORATUS' if 'MARMORATUS' in epithet else epithet]
            if x['n']==2:why+=' The source also supplies a third epithet absent from the name string.'
            result[gid]=opinion(HOLD,why,'Retain Desmognathus as the working genus. Compare vouchers, type-linked diagnoses and genomic evidence before assigning populations.',public,auth)
    # All map-turtle labels. Pages are printed pagination in the tenth edition.
    turtle={
      'BARBOURI':('Carr & Marchand, 1942','162–163','Compare possible hybrids with ernsti.'),
      'CAGLEI':('Haynes & McKown, 1974','163','SSAR notes regional variation without a formal split.'),
      'ERNSTI':('Lovich & McCoy, 1992','163–164','The Conecuh type fixes the name. Examine possible contact with barbouri.'),
      'FLAVIMACULATA':('Cagle, 1954','164','Check the Alabama provenance and shell pattern against other sawbacks.'),
      'GEOGRAPHICA':('(LeSueur, 1817)','164–165','Its distinct lineage is supported even in the narrower classification discussed by SSAR.'),
      'GIBBONSI':('Lovich & McCoy, 1992','165','The Leakesville holotype fixes the restricted concept after the Pearl River split.'),
      'NIGRINODA':('Cagle, 1954','166','SSAR reports insufficient evidence for the delticola split.'),
      'OCULIFERA':('(Baur, 1890)','166–167','Revisit unusual material against the ring pattern and other sawbacks.'),
      'OUACHITENSIS':('Cagle, 1953','167','Some historical uses encompassed sabinensis. Test those series separately.'),
      'PEARLENSIS':('Ennen, Lovich, Kreiser, Selman & Qualls, 2010','168','Ennen et al. used morphology, pigmentation and mitochondrial comparisons to separate the Pearl River series from gibbonsi.'),
      'PSEUDOGEOGRAPHICA':('(Gray, 1831)','168–169','Retain species-only records at that rank. The two recognized subspecies require their own evidence.'),
      'PULCHRA':('Baur, 1893','170','Compare older broad-headed material with names split from pulchra, especially ernsti and gibbonsi.'),
      'SABINENSIS':('Cagle, 1953','170','Lindeman’s diagnosis and lack of observed intergradation support recognition despite incomplete resolution of the narrow-headed clade.'),
      'VERSA':('Stejneger, 1925','171','Both broader and narrower treatments distinguish this Texas lineage.')}
    for gid,x in groups.items():
        if x['genus']!='Graptemys': continue
        words=x['name'].split()[1:]; e=words[0]
        if e=='SP':
            result[gid]=opinion(OPEN,'The source supplies a genus and no species diagnosis. The current checklist recognizes several similar map turtles.',
                'Compare head pattern, shell keels and scute markings at the appropriate age. Retain the genus.',ss('pp. 58–59, Graptemys'),confidence='Low')
            continue
        if words[-1]=='SABINENSIS': e='SABINENSIS'
        auth,pages,note=turtle[e]
        extra={'PEARLENSIS':['ennen','pea'],'GIBBONSI':['ennen','gib'],'ERNSTI':['ern']}.get(e,[])
        src=ss('pp. 58–59, Graptemys','tt pp. '+pages+', G. '+e.lower(),*extra)
        reason='TTWG and SSAR recognize G. '+e.lower()+'. '+note
        limit='This assessment concerns the name. Verify each voucher against head markings, shell characters and documented collecting history.'
        alt=''
        if e in ('GIBBONSI','ERNSTI','PEARLENSIS','PULCHRA'):
            alt='SSAR weighs the broader single-species interpretation of Praschag et al. against Thomson et al. and maintains distinct species.'
        if e in ('OCULIFERA','FLAVIMACULATA','NIGRINODA'):
            alt='SSAR discusses combining sawbacks under oculifera. Both working checklists keep these species separate.'
        if e=='OUACHITENSIS':
            alt='A subspecies placement under pseudogeographica has also been suggested. Both working checklists retain species rank.'
        if words[-1]=='KOHNII':
            auth='(Baur, 1890)'
            reason='Both lists retain kohnii under pseudogeographica. SSAR notes a discordant molecular placement.'
            alt='Thomson et al. place kohnii outside the usual complex. Check wider genomic sampling before changing rank.'
        if len(words)>1 and e=='PSEUDOGEOGRAPHICA' and words[-1]!='KOHNII':
            reason='TTWG and SSAR recognize the nominate subspecies alongside kohnii. The original trinomial is retained at its stated rank.'
        if e=='SABINENSIS':
            src['tt']+=', annotations 14:18 and 21:53'
            result[gid]=opinion(PRO,reason,limit,src,auth,'Graptemys sabinensis',{'Species':'sabinensis','Subspecies':'Raised to species'},
                'Earlier checklists also allowed subspecies rank under ouachitensis. The later CM records still show both treatments.',history='Graptemys pseudogeographica sabinensis Cagle, 1953 → G. ouachitensis sabinensis')
            result[gid]['refs'].update(refs('ipt'))
        elif len(words)>1 and e in ('NIGRINODA','OUACHITENSIS'):
            result[gid]=opinion(PRO,reason+' Neither working list retains the nominate trinomial.',limit,src,auth,'Graptemys '+e.lower(),{'Subspecies':'No separate subspecies'},alt)
        else:
            result[gid]=opinion(HOLD if e in ('PULCHRA','FLAVIMACULATA','OCULIFERA','OUACHITENSIS') else NO,reason,limit,src,auth,alternative=alt)
    second.names(add,refs,ss,NO,PRO,HOLD,OPEN)
    third.names(add,refs,ss,NO,PRO,HOLD,OPEN)
    catalogues.names(catalogues.entries('H004'),add,refs,NO,PRO,HOLD)
    fourth.names(add,refs,HOLD)
    catalogues.names(catalogues.entries('H005'),add,refs,NO,PRO,HOLD)
    sixth.names(add,refs,NO,PRO,HOLD)
    seventh.names(add,refs,NO,PRO,HOLD)
    eighth.names(add,refs,NO,PRO,HOLD)
    ninth.names(add,refs,NO,PRO,HOLD)
    tenth.names(add,refs,NO,PRO,HOLD)
    eleventh.names(add,refs,NO,PRO,HOLD)
    twelfth.names(add,refs,NO,PRO,HOLD)
    thirteenth.names(add,refs,NO,PRO,HOLD)
    fourteenth.names(add,refs,NO,PRO,HOLD)
    fifteenth.names(add,refs,NO,PRO,HOLD)
    sixteenth.names(add,refs,NO,PRO,HOLD)
    seventeenth.names(add,refs,NO,PRO,HOLD)
    eighteenth.names(add,refs,NO,PRO,HOLD)
    eighteenth.reassess(groups,result,refs)
    twentieth.names(add,refs,NO,PRO,HOLD)
    twentieth.reassess(groups,result,refs,opinion,NO,PRO)
    twentyfirst.names(add,refs,NO,PRO,HOLD)
    names22.names(add,refs,NO,PRO,HOLD)
    names23.names(add,refs,NO,PRO,HOLD)
    names23.amend(result,groups,opinion,refs,NO)
    names24.names(add,refs,NO,PRO,HOLD)
    names25.names(add,refs,NO,PRO,HOLD)
    names26.names(add,refs,NO,PRO,HOLD)
    names27.names(groups,result,opinion,refs)
    added,_=names28.evaluate(groups,opinion,refs)
    assert not added.keys() & result.keys()
    result.update(added)
    new,_=names29.evaluate(groups,opinion,refs)
    assert not new.keys() & result.keys()
    result.update(new)
    for e in editions:
        fresh,_=e.evaluate(groups,opinion,refs)
        assert not fresh.keys()&result.keys()
        result.update(fresh)
    return result

def individual():
    """Catalogue strings below transcribed from accounts or pre-checked in CM.
    Compile into frozen gbif/occurrence/catalogue/group bindings, never name joins.
    """
    out={}
    def item(c,kind,text,refs_,orig='',related='',specific=None):
        assert str(c) not in out,c
        out[str(c)]=dict(kind=kind,text=text,refs=refs_,original=orig,related=str(related),specific=specific)
    def numbers(series):
        for pair in series.split():
            a,b=(pair+'-'+pair).split('-')[:2]
            yield from range(int(a),int(b)+1)
    item(21462,'Unflagged holotype','Auffenberg explicitly designates this number. Coleman J. Goin, the 9 April 1942 event and locality agree. The description reports an adult female. CM 9.3 adds the sex, subspecies and type statement. Its Wilson reference is later than the original description.',
         refs('auff','ipt','ss p. 39'),'Coluber constrictor helvigularis Auffenberg, 1955',
         specific=opinion(PRO,'The original name-bearing specimen provides direct evidence for this subspecies under SSAR.','Check the label and published chin description before updating the record.',ss('p. 39','auff','ipt'),'Auffenberg, 1955','Coluber constrictor helvigularis',{'Subspecies':'helvigularis'},confidence='High'))
    item(116128,'Unflagged paratype','Brown et al. list this number as an adult male paratopotype. Date, Ross collecting credit and Negros locality agree. Sex is blank in the export. The authors distinguish the West Visayan frogs from everetti by morphology and lineage evidence. CM 9.3 records the same allocation.',
         refs('brown','acai','ipt'),'Sanguirana acai Brown, Prue, Chan, Gaulke, Sanguila & Siler, 2017',
         specific=opinion(PRO,'The authors explicitly included this voucher in the new species.','Confirm the USNM field tag and sex. The published paratype is separate from PNM 9800, the holotype.',refs('brown','acai','ipt'),'Brown, Prue, Chan, Gaulke, Sanguila & Siler, 2017','Sanguirana acai',{'Genus':'Sanguirana','Species':'acai'},confidence='High'))
    for c in (157606,157522,157523,157643,157644):
        item(c,'Field record','The Peruvian field series records '+('a partial hind foot' if c==157644 else 'a hind foot')+' taken for tissue. The exact later CM record carries the new combination. No independently linked sequence or tissue accession was established. Count the derivative with its voucher.',refs('ipt'))
    for c in numbers('1758-1778'):
        route={1758:'FMNH in 1935',1760:'MCZ in 1925',1770:'the University of Illinois in 1965',1773:'the University of Illinois in 1965',1775:'MCZ in 1925',1777:'FMNH in 1935'}.get(c)
        note=('Taylor counted nine in the first Mindoro series.' if c<=1766 else 'Taylor counted twelve in the second Mindoro series.')
        note+=' The collector and month agree with the Reptile Database series.'
        if route:
            note+=' The 1966 catalogue omits this number. CM reports transfer to '+route+'. Trace the receiving number before counting surviving types.'
        else:
            note+=' The 1966 catalogue lists the numeric portion as a syntype.'
        note+=' Taylor designated no single type. CM 9.3 combines paratype and syntype wording. Retain the syntype flag pending a later designation search.'
        item('P'+str(c),'Transfer to check' if route else 'Syntype evidence',note,refs('cm p. 256','t22','pin','code','ipt'),'Sphenomorphus jagorii divergens Taylor, 1922')
    item(18525,'Syntype evidence','McCoy and Richmond list this number, both collectors and the 29 May 1939 event. Frost includes it among the syntypes. CM 9.3 also uses paratype wording. Check the original series and any subsequent lectotype fixation before revising that status.',refs('cm p. 239','eury','code','ipt'),'Eurycea tynerensis Moore & Hughes, 1939')
    for c in numbers('3306-3319 3426'):
        orig='Chaperina beyeri Taylor, 1920'
        if c==3312:
            note='Taylor designated EHT 557 in June 1913. The 1966 catalogue assigns the holotype to CM 3312. The baseline instead records EHT 414 and April 1912. CM 9.3 carries both field numbers but still gives 1912. Compare the original register and jar tags. This is the type of beyeri, a synonym of fusca.'
        else:
            route={3308:'MCZ',3309:'MCZ',3311:'MCZ',3313:'FMNH',3319:'MCZ'}.get(c)
            note=('The 1966 list omits this number.' if c in [3308,3311,3313,3319] else 'The 1966 list includes this number as a paratype.')
            note+=' The catalogue assigns the series to June 1913, whereas this export gives April 1912. Check the original series ledger.'
            if route: note+=' The record notes an exchange to '+route+'. Confirm the receiving accession.'
        item(c,'Date conflict',note,refs('cm p. 245','t20 pp. 333–334, diagnosis and type','ipt'),orig,'' if c==3312 else 3312)
    for c in numbers('3271-3283 3323-3325'):
        missing=c in {3272,3279,3282}
        note=('The baseline remarks link this record to a cotype label and a 1925 MCZ exchange. CM 9.3 calls it a paratype. It is absent from the 1966 list. Verify the MCZ number and exchange record.' if missing else
              'The number, Taylor collecting credit and Baguio series agree with the 1966 paratype account. The collection interval includes May 1915. The printed holotype is EHT 881, a separate identifier.')
        item(c,'Unflagged paratype lead' if missing else 'Paratype evidence',note,refs('t20 pp. 255–256','cm p. 249','ipt'),'Rana guerreroi Taylor, 1920')
    for c in range(29137,29145):
        note='The number, Nygren credit, collecting locality and 1949 date match the CM type catalogue.'
        if c==29143:note+=' CM records an April 1967 exchange to Bokermann as WCAB 38032. Verify the receiving register.'
        if c==29144:note+=' Check the CJM prefix against the CJG field series without silently changing it.'
        item(c,'Transfer to check' if c==29143 else 'Holotype evidence' if c==29137 else 'Paratype evidence',note,refs('cm p. 236','bishop'),'Ambystoma cingulatum bishopi Goin, 1950','' if c==29137 else 29137)
    for c in numbers('16809 4944 5407-5408 18116-18117 18184-18197'):
        note='The number, collecting area, Viosca credit and April 1926 event agree with the 1966 catalogue.' if c==16809 else 'The CM catalogue lists this paratype number in Springer’s Mississippi series.'
        kind='Holotype evidence' if c==16809 else 'Paratype evidence'
        if c in [18116,18117]:
            kind='Transfer to check'
            note='CM 9.3 retains a paratype claim. The 1966 list omits this number. The export records an exchange to '+('USNM in 1940' if c==18116 else 'MCZ in 1942')+'. Check the receiving register and original description.'
        if c==18197:
            kind='Date conflict'
            note+=' The catalogue assigns October 1930. The export gives December, which the remarks associate with preservation. Verify the collecting date.'
        item(c,kind,note,refs('cm p. 249','sevos','ipt'),'Rana sevosa Goin & Netting, 1940','' if c==16809 else 16809)
    item(26607,'Custody conflict','Harper used CM 26607 for the holotype. McCoy and Richmond report that the number was issued in advance and the frog never arrived. The CM remark agrees and the individual count is zero. Neither a catalogue entry nor a map card demonstrates custody. Trace the original correspondence and any subsequent designation.',refs('cm pp. 244–245','acris'),'Acris gryllus blanchardi Harper, 1947')
    for c in numbers('33917 38053-38058'):
        note='The 1966 catalogue and CM entry agree on the number and collecting series.'
        if c==38058:note+=' Both record a lot of 15 under this one number.'
        item(c,'Holotype evidence' if c==33917 else 'Paratype evidence',note,refs('cm p. 248','kalmi'),'Pseudacris nigrita kalmi Harper, 1955','' if c==33917 else 33917)
    for c in numbers('9651-9663 21946-21947 21950-21959'):
        note='McCoy and Richmond include this number in the '+('1935 Clanton series' if c<10000 else '1929 San Marcos series')+'. The original subspecies is now treated at species rank.'
        item(c,'Holotype evidence' if c==9652 else 'Paratype evidence',note,refs('cm p. 241','alb'),'Plethodon glutinosus albagula Grobman, 1944','' if c==9652 else 9652)
    item(14189,'Holotype evidence','The 1966 catalogue gives this number, Richmond and Green, the same locality and 15 October 1938. The species name is anchored by this record even where other members of the historical series need review.',refs('cm p. 242','rich'),'Plethodon richmondi Netting & Mittleman, 1938')
    for c in numbers('10279 11809-11814 11900-11901'):
        missing={11809:'reported missing in 1984',11812:'given to MCZ in 1939',11901:'given to Sherman Bishop in 1939'}.get(c)
        note='The 1966 catalogue lists the number and collecting event under nettingi. It also records a historical placement under richmondi.'
        if missing: note='Absent from the 1966 paratype list. The record was '+missing+'. Check the original series and later custody.'
        item(c,'Custody conflict' if missing else 'Holotype evidence' if c==10279 else 'Paratype evidence',note,refs('cm p. 241','net'),'Plethodon nettingi Green, 1938','' if c==10279 else 10279)
    for c in numbers('7580-7581 19078-19081 20142-20155'):
        note='The 1966 catalogue lists this number in the '+('Arkansas series from May 1928' if c<10000 else 'Illinois series from 1939' if c<20000 else 'Louisiana series from 1941')+'.'
        if c==20143:note='The 1966 list skips this number. CM records a transfer to the University of Colorado Museum in 1965. Check the receiving catalogue.'
        item(c,'Transfer to check' if c==20143 else 'Holotype evidence' if c==7580 else 'Paratype evidence',note,refs('cm p. 244','siren'),'Siren intermedia nettingi Goin, 1942','' if c==7580 else 7580)
    for c in range(122403,122412):
        note='The Reptile Database lists this number in the Escambia type series. Check the original Lovich and McCoy account for measurements and event details.'
        if c==122408:note='TTWG and the Reptile Database identify this exact Conecuh number as holotype. Compare SRELFN 6 against the original 1992 description.'
        item(c,'Holotype evidence' if c==122408 else 'Paratype evidence',note,refs('ern','tt pp. 163–164'),'Graptemys ernsti Lovich & McCoy, 1992','' if c==122408 else 122408)
    series=[
        ('pearlensis','62162-62163 67473-67482 94903-94906 94909 94916-94917 94919-94920 94935-94936 94938-94941 94946 95050 95055-95059 95553 95634 95645-95647 95650 95632 95015 94883 95663-95664 95674 95688',62162),
        ('gibbonsi','95879 67455-67462 94966-94967 94970-94973 94976-94981 94983 95361-95362 95559 95561 95577 95563 95570-95572 95875 67438-67444 94948-94949',94979)]
    for species,series_numbers,holo in series:
        for c in numbers(series_numbers):
            kind='Published voucher'
            note='Ennen et al. list this CM number as G. '+species+' in Appendix 1. The museum entry is consistent with the published drainage. Inclusion in that list alone establishes neither type status nor a DNA sample.'
            source=refs('ennen')
            orig=''
            if c==62162:
                kind='Holotype evidence'
                note='The diagnosis and figure 5 identify the male holotype. Number, collector, 23 September 1967 event, site and DEH 3400 agree with the entry.'
                orig='Graptemys pearlensis Ennen et al., 2010'
            if c in (67474,67480,94904,94909,94916,94940,95050,95055,95059,95632,95663,95674):
                kind='Paratype evidence'
                orig='Graptemys pearlensis Ennen et al., 2010'
                stage='juvenile male' if c==94916 else 'juvenile' if c==67474 else 'female' if c in [95050,95055,95632] else 'male'
                note='The type list records this number as a '+stage+'. Appendix 1 also lists the number among the specimens examined.'
                if c in (95632,95663):
                    kind='Locality conflict'
                    note+=' The sites for CM 95632 and 95663 are reversed between p. 104 and Appendix 1. The CM record agrees with the appendix. Compare both field tags before correcting the printed association or assigning sex.'
            if c==94979:
                kind='Holotype evidence'
                orig='Graptemys gibbonsi Lovich & McCoy, 1992'
                note='The holotype number and locality agree with TTWG. The Reptile Database also agrees on the three collectors and 21 July 1978 date. Appendix 1 includes the number under the restricted species.'
            if species=='gibbonsi':source.update(refs('gib','tt p. 165'))
            item(c,kind,note,source,orig,(95663 if c==95632 else 95632 if c==95663 else '' if c==holo else holo))
    second.cases(item,refs,opinion,PRO,out,numbers)
    third.cases(item,refs,opinion,PRO,out,numbers)
    catalogues.cases(catalogues.entries('H004'),item,refs)
    fourth.cases(item,refs,opinion,PRO,out,numbers)
    catalogues.cases(catalogues.entries('H005'),item,refs)
    fifth.cases(item,refs,out,numbers)
    sixth.cases(item,refs,out,numbers)
    seventh.cases(item,refs,out,numbers)
    eighth.cases(item,refs,out,numbers)
    ninth.cases(item,refs,out,numbers)
    tenth.cases(item,refs,out,numbers)
    eleventh.cases(item,refs,out,numbers)
    twelfth.cases(item,refs,out,numbers)
    thirteenth.cases(item,refs,numbers,out)
    fourteenth.cases(item,refs,numbers,out)
    fifteenth.cases(item,refs,numbers,out)
    sixteenth.cases(item,refs,numbers,out)
    seventeenth.cases(item,refs,numbers,out)
    eighteenth.cases(item,refs,numbers,out)
    nineteenth.cases(refs,out)
    twentieth.cases(item,refs,opinion,HOLD)
    twentyfirst.cases(item,refs)
    types22.cases(item,refs,out)
    names22.cases(item,refs,opinion,HOLD)
    types23.cases(item,refs,out)
    names23.cases(item,refs,opinion,HOLD,PRO,out)
    hellbenders23.cases(item,refs)
    types24.cases(refs,out)
    names24.cases(item,opinion,refs,HOLD)
    names25.cases(item,opinion,refs,HOLD)
    types25.cases(item,opinion,refs,HOLD,out)
    names26.cases(item,opinion,refs,HOLD)
    types26.cases(refs,out)
    types27.cases(item,refs,opinion,out)
    types28.cases(item,refs,opinion)
    types29.cases(item,refs,opinion,out)
    for e in editions:e.cases(item,refs,opinion,out)
    return out
