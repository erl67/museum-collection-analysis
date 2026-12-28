"""Compare one finished review with its prepared website page. Local reads only."""
import argparse
from pathlib import Path
import re
import sys
from types import SimpleNamespace

from review_layout import HERE, favicon, read, styles
from review_matches import PARTNER, ROUTES, component


def require(condition, message):
    if not condition:
        raise ValueError(message)


def payload(page):
    blocks = re.findall(r'<script [^>]*id="(?:data|payload)"[^>]*>(.*?)</script>', page, re.S)
    require(len(blocks) == 1 and blocks[0], "Expected a single embedded register")
    return blocks[0]


def check(project, source, website):
    sys.path.insert(0, str(website.resolve()))
    import discovery
    import reader_files

    dist = website / "dist"
    route = ROUTES[project]
    name = route + "index.html"
    files = reader_files.HOMEPAGE_EXTRAS
    require(files.count(name) == 1 and route in discovery.PAGES, "Page missing or duplicated in web-only or discovery")
    for directory in ("research/index.html", "research/vp/index.html"):
        if directory.startswith("research/vp/") and not route.startswith("research/vp/"):
            continue
        require(files.index(name) < files.index(directory), f"Page must precede {directory}")

    offline = source.read_text(encoding="utf-8")
    hosted = (dist / name).read_text(encoding="utf-8")
    expected = payload(offline)
    if project == "birds":
        for reader in ("ornis", "atlas"):
            expected = expected.replace(f"https://ericlaslo.com/birds/{reader}/", f"https://cmbirds.org/{reader}/")
    require(expected == payload(hosted), "Prepared data differs from the local release")

    family = "literature" if project in ("birds", "paleo") else "taxonomy"
    css = styles(family, read(project + ".css"))
    icon = favicon(offline)
    lookup = component(project, dist=dist)
    for label, page in (("standalone", offline), ("website", hosted)):
        require(page.count(lookup) == 1, f"Rebuild {label} {project} links from prepared {PARTNER[project]}")
        for script in ("specimen-links.js", family + "-links.js"):
            require(page.count(read(script)) == 1, f"Missing or stale {label} routing script {script}")
        require([v.strip() for v in re.findall(r"<style>(.*?)</style>", page, re.S)] == [css],
                f"Stale {label} styles")
        require(page.count(icon) == 2 and favicon(page) == icon, f"Check the {label} icons")
        for marker in ('class="review-heading"', 'id="guide-open"', '<footer id="about">', '<bird-contact>'):
            require(page.count(marker) == 1, f"Check {label} markup around {marker}")
    require(read("footer.html") in offline, "Stale standalone footer")
    markup = re.sub(r'(<script\b[^>]*>).*?</script>', r'\1</script>', offline, flags=re.I | re.S)
    require(not re.search(r'<(?:script|img|iframe)\b[^>]*\bsrc="(?!data:)|<link rel="stylesheet"', markup, re.I),
            "Standalone reader has external dependencies")
    relative = "../" * route.count("/")
    for marker in (f'href="{relative}licensing/"', f'href="{relative}"',
                   f'src="{relative}assets/analytics.js?', f'rel="canonical" href="{discovery.HOME}{route}"'):
        require(hosted.count(marker) == 1, f"Check website markup around {marker}")
    require(reader_files.contact_fallback(hosted.encode()) == hosted.encode(), "Stale contact fallback")

    if project == "birds":
        studies = list(discovery.Catalogues.studies(SimpleNamespace(dist=dist)))
        require(studies and len(studies) == len(set(studies)), "Missing or repeated bird study URLs")
        require(discovery.xml(studies) == (dist / "sitemap-studies-1.xml").read_bytes(), "Bird study sitemap is stale")
        print(f"{len(studies)} study links checked")
    print(f"{project} matches dist/{name} and is selected by web-only")
    other = PARTNER[project]
    partner = (dist / ROUTES[other] / "index.html").read_text(encoding="utf-8")
    if partner.count(component(other, dist=dist)) != 1:
        print(f"Follow-up for {other} chat: refresh its links to {project} and prepare its own page.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=ROUTES)
    parser.add_argument("source", type=Path, help="Completed standalone HTML")
    parser.add_argument("--website", type=Path, default=HERE.parent.parent / "ericlaslo-website")
    args = parser.parse_args()
    check(args.project, args.source, args.website)
