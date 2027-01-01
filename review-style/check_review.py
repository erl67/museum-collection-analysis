"""Compare one finished review with its prepared website page. Local reads only."""
import argparse
from pathlib import Path
import re
import sys

from review_layout import HERE, favicon, paleo_icon, read, styles, link_script
from review_matches import PARTNER, ROUTES, component, has_component
import json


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

    if project in ("birds", "herps_literature", "paleo"):
        import literature_files
        if (dist / name).read_text("utf8").count(literature_files.MARK):
            return check_split(project, source, dist, name, files, literature_files, reader_files, discovery)
    require(source is not None,"Provide the existing taxonomy or archived reader")
    offline = source.read_text(encoding="utf-8")
    hosted = (dist / name).read_text(encoding="utf-8")
    expected = payload(offline)
    if project == "birds":
        for reader in ("ornis", "atlas"):
            expected = expected.replace(f"https://ericlaslo.com/birds/{reader}/", f"https://cmbirds.org/{reader}/")
    require(expected == payload(hosted), "Prepared data differs from the local release")

    family = "literature" if project in ("birds", "paleo", "herps_literature") else "taxonomy"
    css = styles(family, read(project + ".css"))
    icon = favicon(offline)
    if project == "paleo":
        require(icon == paleo_icon(), "Expected the Triceratops icon for vertebrate paleontology")
        for directory in ("index.html", "research/index.html", "research/vp/index.html"):
            card = (dist / directory).read_text(encoding="utf-8")
            require(card.count(icon) == 1, f"Check the Triceratops icon in {directory}")
    if project == "herps_taxonomy":
        from base64 import b64decode
        from hashlib import sha256
        asset = "assets/turtle.svg"
        turtle = (dist / asset).read_bytes()
        require(files.count(asset) == 1 and files.index(asset) < files.index(name), "Check turtle asset order")
        require(b64decode(icon.split(",", 1)[1], validate=True) == turtle, "Unexpected Herps taxonomy icon")
        for directory in ("index.html", "research/index.html"):
            card = (dist / directory).read_text(encoding="utf8")
            require(card.count(asset + "?v=" + sha256(turtle).hexdigest()[:8]) == 1, f"Check turtle in {directory}")
    lookup = component(project, dist=dist)
    for label, page in (("standalone", offline), ("website", hosted)):
        require(page.count(lookup) == 1, f"Rebuild {label} {project} links from prepared {PARTNER[project]}")
        for script in ("specimen-links.js", family + "-links.js"):
            require(page.count(link_script(project, script)) == 1, f"Missing or stale {label} routing script {script}")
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
                   f'src="{relative}assets/analytics.js?',):
        require(hosted.count(marker) == 1, f"Check website markup around {marker}")
    require(reader_files.contact_fallback(hosted.encode()) == hosted.encode(), "Stale contact fallback")

    if family == "literature":
        for page in (offline, hosted):
            require(page.count(read("study-index.js")) == 1, "Stale study metadata script")
            require(page.count(read("literature-years.js")) == 1, "Stale publication year filters")
            require(page.count('class="data-date"') == 1 and 'class="citationBar"' not in page,
                    "Check the research date and footer")
            discovery.study_paths(name, page)
        master = (dist / "sitemap.xml").read_bytes()
        for part, content in discovery.study_files(name, hosted, master).items():
            require((dist / part).read_bytes() == content, f"Missing or stale {part}")
        print(f"{len(discovery.study_paths(name, hosted))} study links checked")
        if project == "herps_literature":
            require(files.index("assets/snake.svg") < files.index(name), "Missing or out-of-order Herps icon")
    else:
        require(hosted.count(f'rel="canonical" href="{discovery.HOME}{route}"') == 1, "Check canonical")
    print(f"{project} matches dist/{name} and is selected by web-only")
    other = PARTNER[project]
    if other.startswith("herps_") and not (dist / ROUTES[other] / "index.html").is_file():
        print(f"{other} not yet prepared. No companion links expected.")
        return
    partner = (dist / ROUTES[other] / "index.html").read_text(encoding="utf-8")
    if not has_component(dist, partner, component(other, dist=dist)):
        print(f"Follow-up for {other} chat: refresh its links to {project} and prepare its own page.")


def check_split(project, source, dist, name, files, literature, rf, discovery):
    from review_layout import study_index
    path = dist / name
    html = path.read_text("utf8")
    data = literature.register(name, html, dist)
    if source:
        text = payload(source.read_text("utf8"))
        if project == "birds":
            for folder in ("ornis","atlas"):
                text = text.replace(f"https://ericlaslo.com/birds/{folder}/", f"https://cmbirds.org/{folder}/")
        require(literature.canonical(data) == literature.canonical(json.loads(text)), "Release mismatch")
    folder = path.parent / "reader"
    for file in literature.names(name):
        key = ROUTES[project] + "reader/" + file
        require(files.count(key) == 1 and files.index(key) < files.index(name), "Check web-only order " + key)
    require((folder/"review.css").read_text("utf8").strip() ==
            styles("literature",read(project+".css")) + "\n" + read("literature-web.css"), "Reader CSS")
    require((folder/"load.js").read_text("utf8").strip() == read("literature-load.js"), "Reader loader")
    code = (folder/"app.js").read_text("utf8")
    require(read("literature-years.js") in code and link_script(project,"literature-links.js") in code,
            "Check shared controls")
    expected = study_index(project,data).replace('document.addEventListener("DOMContentLoaded",',
                                                 'document.addEventListener("literature-ready",')
    require(html.count(expected)==1,"Incomplete bibliography or metadata")
    require(has_component(dist,html,component(project,data,dist)), "Stale taxonomy links")
    rel = "../"*ROUTES[project].count("/")
    for tag in ('id="guide-open"', 'class="review-heading"', 'class="data-date"', '<footer id="about">',
                '<bird-contact>', f'href="{rel}licensing/"', f'href="{rel}"', f'src="{rel}assets/analytics.js?',
                f'src="{rel}assets/contact.js'):
        require(html.count(tag)==1, "Missing or duplicate markup " + tag)
    require(rf.contact_fallback(html.encode())==html.encode(), "Contact fallback")
    icon = favicon(html)
    require(html.count(icon)==2, "Check favicon and masthead")
    if project == "paleo":
        require(icon==paleo_icon(), "Check Triceratops icon")
    if project == "herps_literature":
        import base64
        require(files.index("assets/snake.svg") < files.index(name), "Check snake icon order")
        require(base64.b64decode(icon.split(",")[1])==(dist/"assets/snake.svg").read_bytes(), "Snake icon")
    for parent in ["index.html","research/index.html"] + (["research/vp/index.html"] if project=="paleo" else []):
        card = (dist/parent).read_text("utf8")
        require(("assets/snake.svg" if project=="herps_literature" else icon) in card,"Check icon in "+parent)
    maps = discovery.study_files(name,html,(dist/"sitemap.xml").read_bytes(),dist)
    for key,value in maps.items():
        require((dist/key).read_bytes()==value,"Stale "+key)
    other = PARTNER[project]
    partner = dist / ROUTES[other] / "index.html"
    if partner.exists() and component(other,dist=dist) not in partner.read_text("utf8"):
        print(f"Follow-up for {other} chat: refresh its links to {project} and prepare its own page.")
    print(project,expected.count('href="?study='),"reviewed studies and",len(maps)-1,"study sitemap(s) selected by web-only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=ROUTES)
    parser.add_argument("source", type=Path, nargs="?", help="Taxonomy HTML or optional earlier literature reader")
    parser.add_argument("--website", type=Path, default=HERE.parent.parent / "ericlaslo-website")
    args = parser.parse_args()
    check(args.project, args.source, args.website)
