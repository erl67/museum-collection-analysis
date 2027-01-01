"""Build only this portable reader from its private, cumulative, local register."""
import base64,sys,html,json,re,sqlite3,hashlib,collections
from baseline import HOME, PRIVATE, ATLAS, DB, KEY, atlas, read, sha
STYLE=HOME.parent/'review-style'
sys.path.insert(0,str(STYLE))
from review_layout import literature, data_stamp
from review_matches import component
from people import people_index
VERSION='0.13.2'
DATE='2026-12-31'
SEARCH_CUTOFF='2026-12-31T10:57:27-05:00'
SOURCE=HOME/'deliverables/Carnegie_Herps_Audit_2005-2026.html'
SITE=ATLAS.parent/'ericlaslo-website'
ICON=SITE/'dist/assets/snake.svg'
ROUTE='research/herps/literature/'
MARK='<script type="application/json" id="data">'
PROJECT='herps_literature'
TEST={'3312':('785967935','types','Holotype'),'P1772':('786176907','syntypes-paratypes','Syntype'),
      '3283':('785967623','syntypes-paratypes','Paratype'),'157606':('1143471717','alcohol','')}
def inp(name):return (HOME/'scripts'/name).read_text('utf8').strip()
def jd(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def database():return sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
def build_data(c):
    def get(sql,*params):return [json.loads(r[0]) for r in c.execute(sql,params)]
    papers=get('select public from works order by year desc,id')
    for p in papers:
        p['evidence']=get("select public from evidence where work=? order by grade!='Confirmed',length(printed),printed",p['id'])
    queue=get('select public from leads order by year desc,id')
    appointments=get('select public from appointments order by name,period')
    staff,names,people=people_index(papers,appointments,PRIVATE/'sources')
    # Re-read only chunks referenced by the current manifest. Never use formerGroups or glob stale chunks.
    routes={}
    for g,cat,layer,mapped in atlas():
        assert (g,cat) not in routes
        routes[g,cat]=layer,mapped
    ix=[]
    for g,cat,urn,taxon,accepted,kind,cl,family in c.execute("""select g,cat,urn,taxon,accepted,kind,r.cl,r.family
       from records r join occurrence using(g,cat,urn,kind) order by cast(cat as integer)=0,cast(cat as integer),cat"""):
        assert urn=='urn:catalog:CM:Herps:'+cat
        layer,mapped=routes[g,cat]
        assert (layer=='types')==(kind=='holotype') and (layer=='syntypes-paratypes')==(kind in ('syntype','paratype'))
        ix.append([g,cat,urn,taxon,accepted,kind.capitalize(),layer,cl,family,mapped])
    # Keep private text fields out of the payload. Provide material labels on evidence records only.
    detail={}
    for g,prep,qty in c.execute('select g,prep,qty from records where g in (select g from evidence)'):
        primary=re.split(r'[|;]',prep)[0].strip().lower()
        allowed=('whole animal in alcohol','specimen in alcohol','cleared and stained','skeleton','skull','dried skin','partial skeleton','shell','skin','dry skeleton')
        detail[g]=[primary if primary in allowed else 'See collection record',qty if qty.isdigit() else '']
    for cat,(g,layer,kind) in TEST.items():assert any(x[0]==g and x[1]==cat and x[5:7]==[kind,layer] for x in ix)
    assert len(ix)==len(routes)==len(set(r[0] for r in ix))==170040 and len(set(r[6] for r in ix))==12
    annual=[]
    for y,w,r,l,q in c.execute('select * from yearly'):
        both=sum(1 for p in papers if p['year']==y and any(a['doi'].lower()==p['doi'].lower() for a in queue))
        annual.append(dict(year=y,works=w,records=r,links=l,gbif_leads=q,combined=w+q-both))
    totals=[*c.execute('select count(distinct g),count(*) from confirmed').fetchone(),len(papers),len(queue)]
    aliases=dict(c.execute('select g,value from public_aliases order by g'))
    # Public destination numbers only. Preserve each member of a divided lot.
    for g,ident in c.execute("select g,field_museum from island_transfers order by field_museum"):
        aliases[g]=', '.join(filter(None,(aliases.get(g),'FMNH '+ident)))
    (former,)=c.execute("select g from records join confirmed using(g) where cat='S7412' and work='R215' and instr(remarks,'121185')>0").fetchone()
    assert former not in aliases
    aliases[former]='USNM 121185'
    return dict(papers=papers,queue=queue,staff=staff,names=names,people=people,annual=annual,ix=ix,detail=detail,outside={},notes={},aliases=aliases,totals=totals)
def findings(d):
    cases=[
    ('A shed skin','How long was the snake?','157696','The shed skin measured two metres. By comparing a seam between its head scales with those of preserved snakes, researchers estimated that the living Montpellier snake was 1.28 to 1.79 metres long.','06'),
    ('A missing number','The fifteenth salamander','72360','The first workbook lists 14 salamanders. A later specimen table names CM 72360, the missing fifteenth animal. All 15 are needed to reproduce four averages. A later elevation study used the species means.','18 95 103'),
    ('Skull anatomy','Inside an alligator lizard’s skull','49012','A CT scan revealed the bones of the specimen that defines the species. Two teams used this same lizard to compare skulls and trace evolutionary relationships.','11 12'),
    ('Museum exchanges','Eighteen anoles and a misplaced digit','27601','The book prints 26701 for 18 anoles from Oak Ridge. That number belongs to a salamander. Carnegie recorded 22 anoles under 27601 and sent four to Chicago. All four Field Museum records give 27601 as their field number.','210'),
    ('A former number','An Indian lizard at the Smithsonian','152066','A study comparing lizards from India and Myanmar lists two Carnegie numbers under USNM. Carnegie recorded both exchanges in 2005. The former numbers still identify the animals even though the catalogue shows zero remaining.','203'),
    ('A photographed type','Which lizard was in the photograph?','P988','An illustration helped a researcher question an earlier identification of this Bolivian type. The article prints 988. The sex, collector, province and original type designation all point to P988. The plain number belongs to a Pennsylvania salamander.','204'),
    ('A catalogue gap','One lot, 21 anoles','57505','A revision cites two series from La Unión, Guatemala. Between them is a different species. The first number after the gap represents 21 animals, but the article gives no count for that lot.','213'),
    ('A missing dash','Three skinks in one printed number','27453','An account of Florida skinks prints 2745227454 and describes three animals. The catalogue lists three consecutive skinks, 27452 to 27454, all with the same collector and the same approximate locality between two towns. The county assignment remains uncertain.','137'),
    ('A diet record','Which salamander went to the museum?','157697','A hellbender regurgitated its meal. Researchers preserved the contents and cited one Carnegie number. It belongs to a northern two-lined salamander that the hellbender had eaten.','163'),
    ('A cork shipment','A gecko reaches Pennsylvania','31440','A gecko arrived in a shipment of cork in 1952. Three studies used this record to discuss transport or distribution. The arrival of one animal leaves open whether geckos ever bred there.','175 177 182'),
    ('A collector’s name','A date that cannot fit','48368','An online project linked this specimen to a collector who died in 1922, before the collecting event. The project flagged the mismatch. The published link documents how the catalogue was used, while the identity of the collector remains in doubt.','149'),
    ('An exchange','Which snake went to Harvard?','R313','Harvard’s ledger transcription says 373. A 1916 table lists 313 from Bolivia and 373 from Peru. The 2005 revision and both sides of Carnegie’s exchange record support 313. The original tags could help explain the discrepancy.','199'),
    ('A repeated number','A lizard on a road, a snake in a tree','157706','A field report gives CM 157704 for both animals. The lizard was on a road in April. The snake’s November date, three collectors, village and movement along branches identify CM 157706.','201'),
    ('One lot','How many salamanders count?','57715','A museum file lists 34 salamanders under one number. Carnegie records 35 collected and one exchanged. This lot contributes one record to the study. The file does not say which individuals affected the estimates.','198'),
    ('Two sources','One rattlesnake appears twice','158286','The authors list the same New Mexico specimen through GBIF and BISON. Both rows survive in the cleaned file. The shared catalogue number and occurrence identifier make this one use.','200'),
    ('Japanese newts','Ten numbers under a different name','135757','Researchers listed ten newts as Cynops pyrrhogaster. Carnegie now files all ten as C. ensicauda. They come from a group of 33, exactly the difference between the old and new counts for each species. The counts alone cannot tell us when any label changed.','02 99'),
    ('A mud salamander','What a ratio can tell us','38809','Ten salamanders averaged 74.95 mm in length and 7.84 mm in width. Dividing those averages gives the 9.56 reported nine years later. Eight catalogue numbers are secure. A single ratio cannot identify the other two animals.','02 51 99'),
    ('A 1929 exchange','Three salamanders went to Michigan','4181','Carnegie recorded an exchange of Q, R and S. Michigan kept 4181 as the field number for all three. Researchers later listed C, G and M from the same lot. The published averages cannot tell us how long each animal was.','02 51 98 99'),
    ('Following a measurement','When ten became nine','34314','A study of ten long-tailed salamanders reported a mean body length of 59.06 mm. A later paper rounded it to 59.1 mm. A separate analysis left this number off its list and reported 58.24 mm for nine animals.','02 97'),
    ('A letter on a label','Which hellbender was W?','37480','A study names just one hellbender from a lot of 25. An earlier thesis lists the animals from A through Y. W was a male measuring 47.4 cm from snout to tail tip.','02 96'),
    ('A number in dispute','An extra seven','127720','Two specimen lists print 1277720. The loan tracker and individual measurements both give 127720. The later Carnegie entry also agrees with the authors on the species.','18 95'),
    ('A loan used twice','Five animals, one record','52753','The first study measured five animals in one Carnegie lot. Three of them entered a later calculation of surface area relative to volume. Each study counts once for the lot.','18 95'),
    ('A historical name','Five salamanders from one volcano','135732','All five Carnegie numbers in the appendix trace to a 1959 series from Volcán San Martín. The study uses the older species name. The catalogue uses the name once given to the local subspecies.','02'),
    ('A 2009 supplement','Four numbers, two museums','45224','The appendix lists four numbers after CM for Bolitoglossa yucatana. Carnegie holds a matching salamander under the first. The other three match salamanders at the Field Museum and reptiles at Carnegie. Only the first counts here.','51'),
    ('A paratype citation','One salamander, two places','14136','The 1938 description and the Smithsonian catalogue both list this number. Carnegie names the same original type series under a later species name. The collecting places disagree. The later citation adds no new use.','28'),
    ('A lizard paratype','Which digit changed?','53198','The authors described the scales of CM 53198 and 53199 together. A later type catalogue starts the pair with 63198, a frog. The original description confirms the lizard’s use. The later reading remains open.','32'),
    ('A lettered paratype','Where did 5985b go?','5985','The 1938 description lists two salamanders as 5985a and b. Berkeley’s record for MVZ 31842 gives the former number 5985b. That accounts for one animal. The label on the remaining animal still needs checking.','28'),
    ('A field number','One lizard, two sequences','147859','A paper and a dissertation give the field number REE 150 for two sequences. The original voucher list ties both to this lizard. A second research group used the 12S sequence to estimate evolutionary rates. Its alignment matches all 324 bases.','91 92 93 101 102'),
    ('Diagnostic data','A cobra outside the type series','92607','Steve Rogers supplied diagnostic data for a Nigerian cobra. The authors list it after the paratypes of Naja senegalensis. The catalogue still calls it Naja haje haje.','88'),
    ('A paratype lot','Four frogs, two sets of letters','53884','The description labels the four frogs a–d. A later paper lists a, b, e and g. Both refer to the same lot. The records of three exchanges help explain the different labels, but the identity of frog C remains uncertain.','01 94'),
    ('A type without a number','Which snake had 152 ventrals?','R117','A 2010 paper gives counts for the holotype of Atractus taeniatus without its museum number. Griffin’s original description and the catalogue agree on 152 ventral and 24 subcaudal scales.','82'),
    ('An exchange','Two numbers for one whiptail','S7268','A 2009 appendix includes this lizard in both the Carnegie and Smithsonian lists. A 1945 exchange connects S7268 to USNM 121191. The two entries count as one use.','87'),
    ('A paratype traced','Where did CM 14276 go?','14276','The Smithsonian catalogue traced this salamander to a gift in 1938. Florida’s catalogue lists UF Herp 167776 and gives CM 14276 as its former number. The date and collector agree.','28'),
    ('A photographic comparison','Two lizards in one photograph','65052','A 2009 description compares this lizard with CM 55381. The caption credits S. Rogers and T. Beauvais. The museum entry for CM 65052 cites the paper in turn.','49'),
    ('Repeat use','One rattlesnake, two questions','71989','A study of body form lists this timber rattlesnake among the animals examined. Eleven years later it supplied a point of comparison for a new observation.','34 58'),
    ('An omitted letter','Skink or salamander?','S6565','The skink description prints 6565. Netting collected both animals, but only the skink with the S prefix matches the date and place in the paratype list.','37'),
    ('A turtle holotype','What did the authors photograph?','62162','The 2010 description illustrates the new species and lists the same turtle in its morphological comparison. A later review cites that photograph. Only the first paper counts as a use.','36 39'),
    ('A lettered lot','The two lizards called c and d','53045','The appendix distinguishes two lizards within a lot of eight. The museum remarks preserve both letters and cite the authors and year. The pair counts as one catalogue record.','32'),
    ('A missing type flag','A paratype under another name','68241','Two measurement lists call this salamander Oedipina cyclocauda. A 2008 description designates it a paratype of Oedipina quadra. The Smithsonian catalogue repeats that designation. The Carnegie type field is blank.','02 29 51 28'),
    ('A changing lot','Where did two animals go?','26263','The type series listed 29 salamanders in this lot. A later catalogue reports 27. Carnegie’s record documents an exchange of two animals.','28'),
    ('A first record','A date in a species count','69071','A snake collected in 1972 supplied the earliest record for its species in a checklist. The researchers used first-record years to chart how the list grew.','27'),
    ('A distribution record','One lizard, three names','59651','The checklist and two Carnegie exports give three different names. The museum key, collector, date and locality tie the checklist to a single record. The species identification still needs review.','23'),
    ('Sequences','Two accessions, one paratype','156870','The description of a palm-pitviper links two sequences to one type. Both GenBank entries carry the same voucher number.','03'),
    ('Anatomical comparisons','An anaconda returns','145331','A regression used measurements from this snake in 2018. Seven years later a different paper cited the shape of its vertebrae.','08 15'),
    ('A name change','Two flatwoods salamanders','29138','A study grouped two salamanders under Ambystoma cingulatum. Both belong to the original type series of A. bishopi. Their published mean length divided by mean width gives 9.14, the value that appears under the newer name.','02 99'),
    ('A missing prefix','A turtle or a spadefoot?','R3198','A map turtle paper gives the number 3198. The catalogue places a spadefoot there. The 1898 date, locality and collector lead to the turtle in the older R series.','126'),
    ('One number in two lists','Where is the red salamander?','144563','A county checklist prints this number for both a salamander and a ring-necked snake. The field numbers identify a pair of snakes. The red salamander has a neighboring number, but the original list is needed to check the proposed correction.','120'),
    ('Historical collections','Sixty records from one collector','150796','A supplementary table credits Ellen J. Censky for six groups of amphibians. The museum gives only the month for six dates in the table.','22')]
    by={p['id']:p for p in d['papers']}
    panels=[]
    for label,title,cat,text,ids in cases:
        works=[by['R'+i] for i in ids.split()]
        g=next(e['record'] for e in works[0]['evidence'] if e['cat']==cat)
        assert all(any(e['record']==g and e['status']=='Confirmed' for e in p['evidence']) for p in works)
        dates=', '.join(sorted({str(p['year']) for p in works}))
        links=[]
        for p in works:
            hint=html.escape(f'{p["id"]} · {p["year"]} · {p["title"]}',quote=True)
            links.append(f'<a data-do="p:{p["id"]}" href="?study={p["id"]}" title="{hint}" aria-label="{hint}">{p["id"]} ↗</a>')
        panels.append(f'<article><div class="over">{label} &nbsp; / &nbsp; {dates}</div><h3>{title}</h3><p>{text}</p><div class="detail"><span data-catalogue="{g}">CM {cat}</span>{"".join(links)}</div></article>')
    def grid(items):
        return '<section class="highlights">'+'\n'.join(items)+'</section>'
    featured,more=panels[:3],panels[3:]
    extra=(f'<details class="guide" id="moreExamples"><summary>Explore {len(more)} more examples from the collections</summary>'
           +grid(more)+'</details>') if more else ''
    return '<div id="examples">'+grid(featured)+extra+'</div>'
def build(*, write=True):
    c=database()
    d=build_data(c)
    icon=base64.b64encode(ICON.read_bytes()).decode()
    title='Amphibian and reptile specimens in published research'
    shell=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 2005–2026</title>
<meta name="description" content="Trace how researchers used and credited Carnegie Museum of Natural History amphibian and reptile records. Search publications, specimen comparisons and the CM Herps catalogue.">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{icon}">
<style></style></head><body><header></header>
<section class="metrics" aria-label="Totals for the selected years">'''
    shell+=''.join(f'<div><strong id="{k}">{v:,}</strong><span>{label}</span></div>' for k,v,label in zip(('mb','me','ma','mq'),d['totals'],('Confirmed records','Confirmed links','Reviewed works','GBIF research leads')) )+'</section>'
    shell+=inp('shell.html').replace('%HIGHLIGHTS%',findings(d)).replace('%GUIDE%',inp('guide.html'))
    page=literature(shell+MARK+jd(d)+'</script>\n<script>\n'+inp('app.js')+'\n</script></body></html>',PROJECT,as_of=DATE,edition=VERSION)
    validate(page,c)
    if not write:return page
    tmp=PRIVATE/'portable.tmp'
    tmp.write_text(page,encoding='utf8',newline='\n')
    tmp.replace(SOURCE)
    print(SOURCE.name,SOURCE.stat().st_size,sha(SOURCE),d['totals'])
def validate(page,c):
    payload=page.split(MARK)[1].split('</script>',1)[0]
    data=json.loads(payload)
    head=page.split(MARK)[0]
    assert data_stamp(DATE,VERSION) in head and 'class="citationBar"' not in head
    assert not re.search(r'(?i)\b(?:work|research) in progress\b',head)
    guide=head.split('id="methodsGuide"',1)[1].split('</details>',1)[0]
    assert all(f'https://doi.org/10.15468/{code}' in guide for code in ['lxe6h4','dl.rdcpx2'])
    assert component(PROJECT,data) in page
    assert 'Valerie Warhol' not in page
    assert len(data['people'])==len({r['name'] for r in data['people']})
    assert set(data['staff'])<={r['name'] for r in data['people']}<=set(data['names'])
    assert set(data['staff'])=={r['name'] for p in data['papers'] for r in p['roles'] if r['cm'] and not r.get('uncertain')}
    assert not re.search(r'(?i)/ornis/|vertpaleo|research/vp/|atlas/paleo|paleontology-|research/avilist/|decimalLatitude|decimalLongitude|verbatimLocality|[A-Z]:\\\\Users\\\\|\\Users\\x5769',page.split(MARK)[0]+page.split(MARK)[1].split('</script>',1)[1])
    assert not re.search(r'(?i)"(?:locality|verbatimLocality|decimalLatitude|decimalLongitude|collector|remarks|fieldNumber|coordinates|recordedBy)"\s*:',payload)
    assert len(data['ix'])==170040 and len(data['annual'])==22 and len(set(p['id'] for p in data['papers']))==len(data['papers'])
    assert not re.search(r'<(?:script|img|iframe)\b[^>]*\bsrc="(?!data:)|<link rel="stylesheet"',page.split(MARK)[0],re.I)
    assert 'analytics.js' not in page and 'sftp' not in page.lower()
    assert page.count('data:image/svg+xml;base64,'+base64.b64encode(ICON.read_bytes()).decode())==2
    index={x[0]:x for x in data['ix']}
    assert len(index)==170040 and sum(not x[9] for x in index.values())==3849
    assert collections.Counter(x[5] for x in index.values())=={'':168044,'Holotype':152,'Paratype':1822,'Syntype':22}
    uses=set()
    for p in data['papers']:
        for e in p['evidence']:
            assert e['cat']==index[e['record']][1]
            if e['status']=='Confirmed' and e['use']!='Mention only':uses.add((p['id'],e['record']))
    later={(p['id'],row['gbif'],row['cat']) for p in data['papers'] for row in p.get('later',[])}
    assert later==set(c.execute('select work,g,cat from later_uses'))
    assert all(g not in index for _,g,_ in later)
    assert uses==set(c.execute('select work,g from confirmed'))
    assert data['totals']==[len({g for _,g in uses}),len(uses),len(data['papers']),len(data['queue'])]
if __name__=='__main__':build()

