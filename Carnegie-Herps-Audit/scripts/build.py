"""Build only this portable reader from its private, cumulative, local register."""
import base64,sys,html,json,re,sqlite3,hashlib,collections
from baseline import HOME, PRIVATE, ATLAS, DB, KEY, atlas, read, sha
STYLE=HOME.parent/'review-style'
sys.path.insert(0,str(STYLE))
from review_layout import literature
from review_matches import component
VERSION='0.2'
DATE='27 December 2026'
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
    staff=sorted({r['name'] for p in papers for r in p['roles'] if r['cm']})
    people=get('select public from appointments order by name,period')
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
    return dict(papers=papers,queue=queue,staff=staff,people=people,annual=annual,ix=ix,detail=detail,outside={},notes={},aliases=aliases,totals=totals)
def findings(d):
    cases=[
    ('A missing type flag','A paratype under another name','68241','A 2008 description names this salamander as a paratype of Oedipina quadra. The catalogue gives Oedipina cyclocauda and leaves the type field blank.','29 28'),
    ('A changing lot','Where did two animals go?','26263','The type series listed 29 salamanders in this lot. A later catalogue reports 27. Carnegie’s record documents an exchange of two animals.','28'),
    ('A first record','A date in a species count','69071','A snake collected in 1972 supplied the earliest record for its species in a checklist. The researchers used first-record years to chart how the list grew.','27'),
    ('Skull anatomy','One holotype, two studies','49012','A CT scan reveals the bones of an alligator lizard. Two teams used the same type in studies of skull variation and evolutionary relationships.','11 12'),
    ('A distribution record','What does CMNH mean here?','59651','A Mexican checklist spells out the museum’s name in a supplement. The collection date and collector connect the lizard to a record under a different name.','23'),
    ('A shed skin','How long was the snake?','157696','A donated skin helped researchers estimate a Montpellier snake’s length. Their list of museum specimens appears on the page where the next article begins.','06'),
    ('Sequences','Two accessions, one paratype','156870','The description of a palm-pitviper links two sequences to one type. Both GenBank entries carry the same voucher number.','03'),
    ('Anatomical comparisons','An anaconda returns','145331','A regression used measurements from this snake in 2018. Seven years later a different paper cited the shape of its vertebrae.','08 15'),
    ('Historical collections','Sixty records from one collector','150796','A supplementary table credits Ellen J. Censky for six groups of amphibians. The museum gives only the month for six dates in the table.','22')]
    by={p['id']:p for p in d['papers']}
    panels=[]
    for label,title,cat,text,ids in cases:
        works=[by['R'+i] for i in ids.split()]
        g=next(e['record'] for e in works[0]['evidence'] if e['cat']==cat)
        assert all(any(e['record']==g and e['status']=='Confirmed' for e in p['evidence']) for p in works)
        dates='–'.join(dict.fromkeys(str(p['year']) for p in works))
        links=[]
        for p in works:
            hint=html.escape(f'{p["id"]} · {p["year"]} · {p["title"]}',quote=True)
            links.append(f'<a data-do="p:{p["id"]}" href="?study={p["id"]}" title="{hint}" aria-label="{hint}">{p["id"]} ↗</a>')
        panels.append(f'<article><div class="over">{label} &nbsp; / &nbsp; {dates}</div><h3>{title}</h3><p>{text}</p><div class="detail"><span data-catalogue="{g}">CM {cat}</span>{"".join(links)}</div></article>')
    return '<section id="examples" class="highlights">'+'\n'.join(panels)+'</section>'
def build():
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
    static=''.join(f'<p><a href="?study={p["id"]}">{p["id"]}</a> · {p["year"]} · {html.escape(p["title"])}</p>' for p in d['papers'])
    shell+=inp('shell.html').replace('%LIST%',static).replace('%HIGHLIGHTS%',findings(d)).replace('%GUIDE%',inp('guide.html'))
    shell+=f'''<footer>Working edition {VERSION} · {DATE} · Research in progress<br>
Marques M (2026). <a href="https://doi.org/10.15468/lxe6h4">CM Herps Collection</a>. Carnegie Museums. CC0 1.0.
<a href="https://doi.org/10.15468/dl.rdcpx2">GBIF occurrence download, 7 December 2026</a>.</footer>'''
    page=literature(shell+MARK+jd(d)+'</script>\n<script>\n'+inp('app.js')+'\n</script></body></html>',PROJECT)
    validate(page,c)
    tmp=PRIVATE/'portable.tmp'
    tmp.write_text(page,encoding='utf8',newline='\n')
    tmp.replace(SOURCE)
    print(SOURCE.name,SOURCE.stat().st_size,sha(SOURCE),d['totals'])
def validate(page,c):
    payload=page.split(MARK)[1].split('</script>',1)[0]
    data=json.loads(payload)
    assert component(PROJECT,data) in page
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
    assert uses==set(c.execute('select work,g from confirmed'))
    assert data['totals']==[len({g for _,g in uses}),len(uses),len(data['papers']),len(data['queue'])]
if __name__=='__main__':build()

