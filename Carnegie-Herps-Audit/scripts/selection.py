"""Read only. Check the complete local web-only selection, using existing public sitemap groups offline."""
from website import *
import io,contextlib
from unittest.mock import patch
import publish_webpage as publisher,discovery_publish
from urllib.parse import urlparse
def inspect():
    assert __debug__
    catalogues=discovery.Catalogues(DIST,None)
    sitemap_names=[node.text.removeprefix(discovery.HOME) for node in
        ET.parse(DIST/'sitemap.xml').iter('{'+discovery.NS+'}loc')]
    assert sitemap_names.count(MAP)==1
    assert discovery.xml(discovery.PAGES)==(DIST/'sitemap-pages-1.xml').read_bytes()
    assert discovery.xml(list(catalogues.herps_studies()))==(DIST/MAP).read_bytes()
    assert discovery.xml(list(catalogues.studies()))==(DIST/'sitemap-studies-1.xml').read_bytes(), 'Bird study sitemap needs a refresh by its owning chat'
    assert all((DIST/f).is_file() for f in sitemap_names)
    def unchanged(path,data):
        if path.read_bytes()!=data:
            assert path!=TARGET,'Stale contact'
            print('Other page contact fallback differs',path.relative_to(DIST),file=sys.stderr)
    output=io.StringIO()
    with patch.object(sys,'argv',['publish_webpage.py','prepare','--web-only']), \
         patch.object(publisher,'workstation_lock',contextlib.nullcontext), \
         patch.object(publisher,'write_changed',unchanged), \
         patch.object(discovery,'fetch',side_effect=AssertionError('Offline only')), \
         patch.object(discovery,'build',return_value=sitemap_names+['sitemap.xml']) as maps, \
         contextlib.redirect_stdout(output):
        publisher.main()
        maps.assert_called_once()
    lines=output.getvalue().splitlines()
    meta=[discovery_publish.description(p) for p in discovery_publish.PAGES]
    names=[n for n in lines if n not in meta]
    assert all(n in lines for n in meta)
    assert len(set(names))==len(names)
    assert not [n for n in names if not (DIST/n).is_file()], [n for n in names if not (DIST/n).is_file()]
    assert not any(re.search(r'(?i)private|\.xlsx?$|\.sqlite|\.zip$|^\.|\\|\.\./',n) for n in names)
    assert set(rf.HOMEPAGE_EXTRAS+rf.SHARED_ASSETS+discovery.LOOKUPS)<=set(names)
    assert names.index('assets/snake.svg')<names.index(NAME)<names.index('research/index.html')<names.index('index.html')<names.index(MAP)<names.index('sitemap.xml')
    (PRIVATE/'selection.txt').write_text(output.getvalue(),encoding='utf8')
    print(len(names),'explicit local files including',len(sitemap_names)+1,'sitemaps and index, plus',len(meta),'metadata targets')
    print('Reader and cards',[(x,names.index(x)+1) for x in ['assets/snake.svg',NAME,'research/index.html','index.html',MAP,'sitemap.xml']])
if __name__=='__main__':inspect()
