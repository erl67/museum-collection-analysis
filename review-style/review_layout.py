"""Build-time components only. All resources used on load stay inside the HTML."""
from base64 import b64encode
from pathlib import Path
import json
import re
from string import Template
from review_matches import embedded


HERE = Path(__file__).resolve().parent
PAGES = {
    "avilist": (
        "Birds", "Bird specimen review",
        'ORNIS and <a href="https://www.avilist.org/checklist/v2026/">AviList v2026</a>'
        ' · <button id="openIndex" aria-haspopup="dialog" aria-controls="library" disabled>Source index</button>'),
    "herps_taxonomy": (
        "Herpetology", "Amphibian and reptile specimen review",
        "Catalogue identifications, type specimens and proposed name changes"),
    "herps_literature": (
        "Herpetology", "Amphibian and reptile specimens in published research",
        "2005–2026 · Specimen evidence from the herpetology collection"),
    "mammals": (
        "Vertebrate Paleontology", "Mammal specimen review",
        "Fossil mammal identifications, type specimens and geologic ages"),
    "birds": (
        "Birds", "Bird specimens in published research",
        "2005–2026 · How researchers used and credited Carnegie’s bird collection"),
    "paleo": (
        "Vertebrate Paleontology", "Vertebrate paleontology specimens in published research",
        "2005–2026 · How researchers used and credited Carnegie’s paleontology collections"),
}


def read(name):
    return (HERE / name).read_text(encoding="utf-8").strip()


def link_script(project, name):
    if project.startswith("herps_"):
        import herps
        return herps.script(name, read(name), catalogue_only=project == "herps_taxonomy")
    return read(name)


def styles(family, extra=""):
    return "\n".join([read("base.css"), read(family + ".css"), extra.strip()]).strip()


def mast(project, icon, summary):
    collection, title, subtitle = PAGES[project]
    return Template(read("header.html")).substitute(
        collection=collection, title=title, subtitle=subtitle, icon=icon, summary=summary,
        icon_class=" dodo" if project == "avilist" else "",
        dialog="info" if project in ("birds", "paleo", "herps_literature") else "guide")


def favicon(page):
    tag = re.search(r'<link rel="icon"[^>]*href="(data:image/svg\+xml;base64,[^"]+)"', page)
    if not tag:
        raise ValueError("Missing inline review icon")
    return tag[1]


def paleo_icon():
    svg = (read("triceratops.svg") + "\n").encode("utf-8")
    return "data:image/svg+xml;base64," + b64encode(svg).decode("ascii")


def taxonomy(template, project):
    """Keep the page's own working tab bar, including its original control IDs."""
    start, rest = template.split("%HEADER%")
    tabs, end = rest.split("%ENDHEADER%")
    routes = ('<script id="specimen-links">\n' + embedded(project) + "\n" + link_script(project, "specimen-links.js")
              + "\n" + read("taxonomy-links.js") + "\n</script>")
    return (start.replace("%STYLE%", styles("taxonomy", read(project + ".css")))
            + mast(project, favicon(start), tabs.strip())
            + end.replace("%FOOTER%", read("footer.html") + "\n" + routes))


# Both literature readers use the same dialog helper. Reuse live methods text
# so a change in the description of the evidence reaches both access points.
GUIDE = """
document.getElementById('guide-open').addEventListener('click', () => {
  const guide = document.getElementById('methodsGuide');
  const content = Array.from(guide.children).filter(node => node.tagName !== 'SUMMARY');
  modal('Review guide', '<h2>' + guide.querySelector('summary').innerHTML + '</h2>'
        + content.map(node => node.outerHTML).join(''));
});
"""


def literature(html, project):
    """Unify the two audit shells without rewriting any register or study links."""
    if project not in ("birds", "paleo", "herps_literature"):
        raise ValueError(project)
    # Manipulate only the shell. In particular never search/replace in the JSON.
    marker = '<script type="application/json" id="data">'
    head, payload = html.split(marker)
    data, script = payload.split("</script>", 1)
    if script.count("function modal(k,v){") != 1:
        raise ValueError("Missing literature dialog helper")
    before, rest = head.split("<style>")
    _, rest = rest.split("</style>")
    if project == "paleo":
        # Older reader shells still carry the ammonite and the former collection label.
        before = before.replace(favicon(before), paleo_icon())
        before = before.replace("Carnegie fossil specimens", "Carnegie vertebrate paleontology specimens")
    before = re.sub(r'<script id="embedded-contact">.*?</script>\s*', '', before, flags=re.S)
    lead, body = rest.split("<header>")
    lead = re.sub(r'<script id="embedded-contact">.*?</script>\s*', '', lead, flags=re.S)
    _, body = body.split("</header>")
    metrics = re.search(r'<section class="metrics"[^>]*>.*?</section>', body, re.S)
    if not metrics or 'id="methodsGuide"' not in body:
        raise ValueError("Incomplete literature review")
    totals = (metrics[0].replace("Distinct specimens confirmed", "Confirmed specimens")
              .replace("Confirmed specimen links", "Confirmed links")
              .replace("Reviewed works and resources", "Reviewed works")
              .replace("GBIF-linked studies", "GBIF research leads"))
    heading = mast(project, favicon(before), totals)
    body = body[:metrics.start()] + body[metrics.end():]
    if project in ("paleo", "herps_literature"):
        body = body.replace("<footer>", '<div class="citationBar">').replace("</footer>", "</div>")
    else:
        body = re.sub(r'<footer id="about">.*?</footer>', '', body, flags=re.S)
    if 'class="citationBar"' not in body or '<footer' in body:
        raise ValueError("Expected one audit citation section")
    layout = before + "<style>\n" + styles("literature", read(project + ".css")) + "\n</style>"
    return (layout + lead + heading + body.rstrip() + "\n" + read("footer.html")
            + "\n" + marker + data + "</script>"
            + script.replace("function modal(k,v){", "\n" + embedded(project, json.loads(data)) + "\n"
                             + link_script(project, "specimen-links.js") + "\n"
                             + link_script(project, "literature-links.js") + "\n" + GUIDE + "function modal(k,v){", 1))
