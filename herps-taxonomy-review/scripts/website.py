"""Prepare only the validated Herps taxonomy reader. No publishing, discovery rebuild or network."""
from validate import *
import argparse
sys.path.insert(0,str(SITE))
import reader_files as rf
import discovery
import check_review

DIST=SITE/'dist'
ROUTE=review_matches.ROUTES[PROJECT]
NAME=ROUTE+'index.html'
FILE=DIST/NAME
URL=discovery.HOME+ROUTE
TITLE='Amphibian and reptile specimen review'
SUMMARY='Search 170,040 Carnegie Museum herpetology records, compare original and proposed names, and examine the evidence for type specimens.'
def single(text,old,new):
    check(text.count(old)==1,'Expected one '+old[:80])
    return text.replace(old,new)
def candidate():
    v=json.loads(VALID.read_bytes())
    test=json.loads((WORK/'offline.json').read_bytes())
    check(v['version']==ev.VERSION and v['size']==OUT.stat().st_size and v['sha256']==digest(OUT)==test['sha256']==test['tested'],'Validate and test the current portable file first')
    check(v['atlas_manifest']==digest(ATLAS/'dist/data/records.json'),'Revalidate current Atlas')
    check(v['icon']==digest(TURTLE),'Turtle changed')
    check(v['atlas_icon']==digest(ATLAS/'dist/art/atlas-icon.svg'),'Atlas artwork changed')
    raw=OUT.read_text(encoding='utf8')
    check(v['payload']==sha256(base64.b64decode(payload(raw),validate=True)).hexdigest(),'unvalidated payload')
    check(raw.count(review_matches.component(PROJECT))==1,'Refresh the companion index')
    for script in ('specimen-links.js','taxonomy-links.js'):
        check(raw.count(review_layout.link_script(PROJECT,script))==1,script)
    check(review_layout.styles('taxonomy',review_layout.read(PROJECT+'.css')) in raw,'Stale CSS')
    check(review_layout.read('footer.html') in raw,'Stale footer')
    tags=f"""<meta name="description" content="{SUMMARY}">
<meta property="og:title" content="{TITLE} · Carnegie Museum">
<meta property="og:type" content="website">
<meta property="og:description" content="{SUMMARY}">
<meta property="og:url" content="{URL}">
<link rel="canonical" href="{URL}">
<script src="../../../assets/analytics.js?v=14" defer></script>"""
    html=single(raw,'</head>',tags+'\n</head>')
    html=single(html,'href="https://cmbirds.org/"','href="../../../"')
    html=single(html,'href="https://cmbirds.org/licensing/"','href="../../../licensing/"')
    html=single(html,'<a id="licensing-link"','<a href="../../" data-analytics="navigation-research">Research</a>\n          <a href="../../../atlas/herps">Herpetology in Museum Atlas</a>\n          <a id="licensing-link"')
    html=single(html,'<button id="guide-open"','<button id="guide-open" data-analytics="herps-taxonomy-guide-open"')
    content=rf.contact_fallback(html.encode())
    check(payload(content.decode())==payload(raw),'Data changed during conversion')
    check(html.count('assets/analytics.js?')==1 and html.count(review_layout.favicon(raw))==2,'metadata')
    return content

def selection():
    # Mirror the full --web-only branch with the publisher's actual explicit lists.
    # Read the local sitemap index rather than running catalogue discovery.
    import publish_webpage as pub
    import discovery_publish as dp
    files=dict.fromkeys((*pub.SHARED_ASSETS,'assets/catalogue.js',*pub.EGG_ASSETS,*pub.FIELD_NOTES_ASSETS,*pub.taxidermy.ASSETS,*pub.ornis.ASSETS))
    files=[p for p in (*files,*pub.HOMEPAGE_EXTRAS) if not pub.protected_correspondence_path(p)]
    assets=[p for p in files if not p.endswith('.html')]+[*discovery.LOOKUPS,'assets/atlas-text.js']
    pages=[p for p in files if p.endswith('.html')]+['index.html']
    maps=[x.text.removeprefix(discovery.HOME) for x in ET.parse(DIST/'sitemap.xml').findall('.//{*}loc')]
    check(maps.count('sitemap-pages-1.xml')==1,'page sitemap')
    check((DIST/'sitemap-pages-1.xml').read_bytes()==discovery.xml(discovery.PAGES),'outdated discovery')
    check('assets/turtle.svg' in assets and pages.count(NAME)==1 and pages.index(NAME)<pages.index('research/index.html')<pages.index('index.html'),'ordering')
    check(rf.RESEARCH_PAGES.count(NAME)==1 and discovery.PAGES.count(ROUTE)==1,'registration')
    check([p for p in files if p.startswith(ROUTE)]==[NAME],'extra files')
    check(all((DIST/p).is_file() for p in assets+pages+maps),'missing web-only file')
    check(all((DIST / k).is_file() for k in ['licensing/index.html','assets/analytics.js','assets/contact.js']),'required asset')
    for page,prefix in [('index.html','./research/'),('research/index.html','./')]:
        html=(DIST/page).read_text(encoding='utf8')
        check(html.count('href="'+prefix+'herps/taxonomy/" data-analytics="report-view-herps-taxonomy"')==1,page)
        check(html.count('assets/turtle.svg?v='+digest(TURTLE)[:8])==1,'cached icon')
    check(URL in (DIST/'llms.txt').read_text(encoding='utf8'),'llms.txt')
    registry=(DIST/'assets/analytics.js').read_text(encoding='utf8')
    for a in ['/birds/'+ROUTE,'report-view-herps-taxonomy','herps-taxonomy-guide-open']:
        check('"'+a+'":' in registry,a)
    full=dict(assets=assets,pages=pages,discovery_metadata=dp.PAGES,sitemaps=maps+['sitemap.xml'])
    print('Full web-only selection', {k:len(v) for k,v in full.items()})
    return full
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    flag=ap.add_mutually_exclusive_group()
    flag.add_argument('--apply',action='store_true')
    flag.add_argument('--check',action='store_true')
    args=ap.parse_args()
    before=FILE.read_bytes() if FILE.exists() else None
    content=candidate()
    print('No change' if before==content else 'Change',NAME,len(content),sha256(content).hexdigest())
    if not (args.apply or args.check):return
    check(before is None or b'<meta name="cm-review" content="all-herps">' in before,'Unexpected page at route')
    # For later editions all publication prerequisites must already be present.
    if before is not None:selection()
    if args.apply:
        check((FILE.read_bytes() if FILE.exists() else None)==before,'Concurrent preparation')
        rf.write_changed(FILE,content)
    try:
        check(FILE.read_bytes()==content,'Prepared page out of date')
        full=selection()
        check_review.check(PROJECT,OUT,SITE)
    except Exception:
        if args.apply and before is not None and FILE.read_bytes()==content:rf.write_changed(FILE,before)
        raise
    save(WORK/'selection.json',full)
    print('Verified',NAME)
if __name__=='__main__':run()
