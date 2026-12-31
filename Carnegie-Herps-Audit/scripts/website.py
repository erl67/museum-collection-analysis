"""Preview, --apply or --check just the verified Herps literature page and its study map."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET
from build import *
from review_layout import styles,link_script,hosted_graph
sys.path.insert(0,str(SITE))
import reader_files as rf,discovery
DIST=SITE/'dist'
NAME=ROUTE+'index.html'
TARGET=DIST/NAME
MAP='sitemap-herps_studies-1.xml'
URL='https://cmbirds.org/'+ROUTE
def only(s,old,new):
    if s.count(old)!=1:raise ValueError('Unexpected shell at '+old[:55])
    return s.replace(old,new)
def render():
    assert __debug__ and json.loads((PRIVATE/'portable-qa.json').read_text())['sha256']==sha(SOURCE)
    page=SOURCE.read_text('utf8')
    c=database()
    validate(page,c)
    head,body=page.split(MARK)
    payload,js=body.split('</script>',1)
    assert payload==jd(build_data(c)), 'The register or current Atlas changed. Revalidate the portable build.'
    assert styles('literature', (STYLE/'herps_literature.css').read_text('utf8').strip()) in head
    for name in ['specimen-links.js','literature-links.js']:assert js.count(link_script(PROJECT,name))==1
    assert f'<div class="citationBar">Edition {VERSION} · {DATE}</div>' in head
    head,n=re.subn(r'<script id="embedded-contact">.*?</script>\s*','',head,flags=re.S)
    assert n==1
    for suffix in ['','licensing/']:
        head=only(head,f'href="https://cmbirds.org/{suffix}"',f'href="../../../{suffix}"')
    meta=f'''<meta name="referrer" content="no-referrer">
<script src="../../../assets/analytics.js?v=14" defer></script>
<script src="../../../assets/contact.js" defer></script>
</head>'''
    head=only(hosted_graph(head),'</head>',meta)
    head=only(head,'<div class="citationBar">','<div class="citationBar"><a href="../../#studies">Literature Reviews</a> · <a href="../../../atlas/herps">Herpetology in the Collection Atlas</a><br>')
    js=only(js,'https://cmbirds.org/atlas/?layer=herps-','../../../atlas/?layer=herps-')
    result=rf.contact_fallback((head+MARK+payload+'</script>'+js).encode())
    assert result.split(MARK.encode())[1].split(b'</script>',1)[0]==payload.encode()
    for atom in ('assets/analytics.js?', 'assets/contact.js','id="study-index"', 'id="study-metadata"', 'class="independence"'):
        assert result.count(atom.encode())==1,atom
    return result,json.loads(payload)
def verify_site():
    files=rf.HOMEPAGE_EXTRAS
    assert files.index('assets/snake.svg')<files.index(NAME)<files.index('research/index.html')
    for sub,prefix,assets in [('','./research/','./'),('research/','./','../')]:
        root=(DIST/sub/'index.html').read_text('utf8')
        assert root.count('href="'+prefix+'herps/literature/" data-analytics="report-view-herps-research"')==1
        assert 'src="'+assets+'assets/snake.svg?v='+sha(ICON)[:8]+'"' in root
    assert URL in (DIST/'llms.txt').read_text('utf8')
    for f in ('assets/analytics.js','assets/contact.js','licensing/index.html'):assert (DIST/f).is_file()
    assert '"/birds/'+ROUTE+'"' in (DIST/'assets/analytics.js').read_text('utf8')
def prepare(apply,check):
    if not __debug__:raise RuntimeError('Run with validation enabled')
    old=TARGET.read_bytes() if TARGET.exists() else None
    data,_=render()
    verify_site()
    master=DIST/'sitemap.xml'
    previous=master.read_bytes()
    maps=discovery.study_files(NAME,data.decode(),previous)
    plan={TARGET:data,**{DIST/n:v for n,v in maps.items()}}
    before={f:f.read_bytes() if f.exists() else None for f in plan}
    before.update({TARGET:old,master:previous})
    changes=[f for f,body in plan.items() if before[f]!=body]
    for f,body in plan.items():
        print('changed' if f in changes else 'same',f.relative_to(DIST),len(body),hashlib.sha256(body).hexdigest()[:16])
    if check and changes:raise ValueError('Website preparation differs')
    if apply:
        for f in changes:
            if (f.read_bytes() if f.exists() else None)!=before[f]:raise ValueError('Concurrent edit to '+str(f))
        for f in changes:
            if before[f] is not None:
                backup=PRIVATE/'website-backup'/hashlib.sha256(before[f]).hexdigest()
                backup.parent.mkdir(exist_ok=True)
                if not backup.exists():backup.write_bytes(before[f])
            rf.write_changed(f,plan[f])
    if apply or check:
        assert all(f.read_bytes()==v for f,v in plan.items())
        assert discovery.study_files(NAME,TARGET.read_text('utf8'),master.read_bytes())==maps
    print('Herps',VERSION,'checked' if check else 'applied' if apply else 'preview',len(changes),'changes')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group()
    for arg in ('apply','check'):group.add_argument('--'+arg,action='store_true')
    args=p.parse_args()
    prepare(args.apply,args.check)
