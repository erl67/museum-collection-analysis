"""Preview, --apply or --check only the Herps literature folder and study maps."""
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
    page=build(write=False)
    head,body=page.split(MARK)
    payload,js=body.split('</script>',1)
    assert payload==jd(build_data(database())), 'The register or current Atlas changed. Preview again.'
    assert styles('literature', (STYLE/'herps_literature.css').read_text('utf8').strip()) in head
    for name in ['specimen-links.js','literature-links.js']:assert js.count(link_script(PROJECT,name))==1
    assert js.count(link_script(PROJECT,'literature-years.js'))==1
    head,n=re.subn(r'<script id="embedded-contact">.*?</script>\s*','',head,flags=re.S)
    assert n==1
    for suffix in ['','licensing/']:
        head=only(head,f'href="https://cmbirds.org/{suffix}"',f'href="../../../{suffix}"')
    meta=f'''<meta name="referrer" content="no-referrer">
<script src="../../../assets/analytics.js?v=14" defer></script>
<script src="../../../assets/contact.js" defer></script>
</head>'''
    head=only(hosted_graph(head),'</head>',meta)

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
if __name__=='__main__':
    from literature_web import prepare
    verify_site()
    prepare(PROJECT, lambda: render()[0].decode(), SITE)
