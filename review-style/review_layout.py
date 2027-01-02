"""Shared layout for embedded taxonomy readers and the literature website compiler."""
from base64 import b64encode
from pathlib import Path
from datetime import date
import json
import re
from string import Template
from html import escape
from urllib.parse import quote, urlsplit
from review_matches import embedded, ROUTES


HERE = Path(__file__).resolve().parent
PAGES = {
    "avilist": (
        "Specimen review", "Birds",
        'ORNIS and <a href="https://www.avilist.org/checklist/v2026/">AviList v2026</a>'
        ' · <button id="openIndex" aria-haspopup="dialog" aria-controls="library" disabled>Source index</button>'),
    "herps_taxonomy": (
        "Specimen review", "Herpetology",
        "Catalogue identifications, type specimens and proposed name changes"),
    "herps_literature": (
        "Herpetology", "Herpetology in published research",
        "2005–2026 · How researchers used and credited Carnegie’s herpetology collection"),
    "mammals": (
        "Vertebrate Paleontology", "VP Mammals",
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
    if "/* contribution-filters */" in extra:
        extra = extra.replace("/* contribution-filters */", read("contribution-filters.css"))
    return "\n".join([read("base.css"), read(family + ".css"), extra.strip()]).strip()


def contribution_controls(body, credits):
    """Use the reviewed labels as keys. Never copy credits from one register to another."""
    categories = json.loads(read("role-categories.json"))
    labels = sorted({r["role"] for rows in credits for r in rows})
    missing = [label for label in labels if not categories.get(label)]
    if missing:
        raise ValueError(f"Assign new credits in role-categories.json: {missing}")
    mapping = json.dumps({k: categories[k] for k in labels}, ensure_ascii=False).replace("<", r"\u003c")
    script = read("contribution-filters.js").replace("/*ROLE_CATEGORIES*/{}", mapping)
    controls = []
    for key in ("staff", "who", "role"):
        select, = re.findall(fr'<select id="{key}"[^>]*></select>', body)
        body = body.replace(select, "")
        controls.append(select)
    strip = """<div id="contributionFilters" hidden>
<div class="credit-scope" role="group" aria-label="Contributors">
<span>Contributors</span>
<button type="button" id="cmnhOnly" aria-pressed="true">CMNH only</button>
<button type="button" id="allContributors" aria-pressed="false">Everyone</button>
</div>""" + "".join(controls) + "</div>"
    help_text = """<p><b>Contributors.</b> CMNH only shows credits documented for the Carnegie Museum of Natural History. Everyone includes outside contributors and credits with uncertain affiliations. A person can have both kinds of credit. Select a name or role to narrow the list of studies. The same credit must match both choices. A credit may fit several categories, but each matching row counts once. The study shows the original role and source. The works CSV follows the contributor setting. Published bylines always remain visible.</p>"""
    marker = '<div class="options">'
    if body.count(marker) != 1:
        raise ValueError("Expected one register toolbar")
    body = body.replace(marker, strip + "\n" + marker)
    body = body.replace('<div id="roster"', help_text + '<div id="roster"', 1)
    body, count = re.subn(r'(<details [^>]*id="methodsGuide"[^>]*>.*?</summary>)',
                          lambda m: m[1] + help_text, body, count=1, flags=re.S)
    if count != 1:
        raise ValueError("Missing review guide")
    return body, script + "\n"


def data_stamp(as_of, edition):
    """Use the research release date supplied by the project, never the build date."""
    day = date.fromisoformat(as_of)
    label = f"{day.day} {day:%b %Y}"
    return (f'<small class="data-date">(as of <time datetime="{day.isoformat()}" '
            f'data-edition="{escape(str(edition))}">{label}</time>)</small>')


def mast(project, icon, summary, stamp=""):
    collection, title, subtitle = PAGES[project]
    if project == "herps_literature":
        collection = "Literature review"
    return Template(read("header.html")).substitute(
        collection=collection, title=title, subtitle=subtitle + (" " + stamp if stamp else ""), icon=icon, summary=summary,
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
    return (start.replace("%TITLE%", PAGES[project][1])
            .replace("%STYLE%", styles("taxonomy", read(project + ".css")))
            + mast(project, favicon(start), tabs.strip())
            + end.replace("%FOOTER%", read("footer.html") + "\n" + routes))


# Literature readers share the dialog helper. Reuse live methods text
# so a change in the description of the evidence reaches both access points.
GUIDE = """
document.getElementById('guide-open').addEventListener('click', () => {
  const guide = document.getElementById('methodsGuide');
  const content = Array.from(guide.children).filter(node => node.tagName !== 'SUMMARY');
  modal('Review guide', '<h2>' + guide.querySelector('summary').innerHTML + '</h2>'
        + content.map(node => node.outerHTML).join(''));
});
"""


def hosted_graph(head):
    """Give non-scripting previews the review title without implying a landing URL."""
    title = re.search(r"<title>([^<]+)</title>", head)[1]
    description = re.search(r'<meta name="description" content="([^"]+)">', head)[1]
    if head.count("</head>") != 1 or 'property="og:' in head.split("</head>")[0]:
        raise ValueError("Expected a single standalone head")
    return head.replace("</head>", f'<meta property="og:title" content="{title}">\n'
                        f'<meta property="og:description" content="{description}">\n</head>')


def study_index(project, register):
    """Public reviewed works only. A GBIF lead can also have a separate reviewed entry."""
    seen = set()
    rows = []
    for paper in register["papers"]:
        key = paper["id"]
        if not isinstance(key, str) or not key or key in seen or re.search(r"[\s\x00-\x1f\x7f]", key):
            raise ValueError(f"Invalid or duplicate study ID {key!r}")
        seen.add(key)
        if paper.get("scope") == "Queue" or paper.get("reviewed") is False:
            continue
        title, authors, year = paper["title"], paper["authors"], str(paper["year"])
        summary = paper["how"] if project == "birds" else paper["summary"]
        source = paper["publication"] if project == "birds" else paper["url"]
        if (not all(s.strip() for s in (title, authors, summary)) or not re.fullmatch("[0-9]{4}", year)
                or urlsplit(source).scheme not in ("https", "http") or not urlsplit(source).hostname):
            raise ValueError(f"Incomplete study {key}")
        doi = escape(paper.get("doi") or "")
        rows.append(f'<p data-doi="{doi}"><a href="?study={quote(key, safe="")}">{escape(title)}</a> '
                    f'(<time>{year}</time>) <small>{escape(authors)}</small>'
                    f'<span>{escape(summary)}</span> <a href="{escape(source)}">Source</a></p>')
    if not rows:
        raise ValueError("Empty public study list")
    return (f'<details class="guide" id="study-index" data-home="https://cmbirds.org/{ROUTES[project]}" '
            f'data-department="{escape(PAGES[project][0])}"><summary>All reviewed works ({len(rows):,})</summary>\n'
            + "\n".join(rows) + '\n</details>\n<script id="study-metadata">\n' + read("study-index.js") + '\n</script>')


def literature(html, project, *, as_of, edition, bird_credits=None):
    """Unify the audit shells without rewriting any register or study links."""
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
    heading = mast(project, favicon(before), totals, data_stamp(as_of, edition))
    body = body[:metrics.start()] + body[metrics.end():]
    if 'class="citationBar"' in body or '<footer' in body:
        raise ValueError("The shared site footer is added by the layout")
    body = (body.replace("Number of works by publication year.", "Reviewed works by publication year.")
            .replace('aria-label="Works by year"', 'aria-label="Reviewed works by publication year"')
            .replace('<select id="order"', '<select id="order" aria-describedby="sortNote"')
            .replace('<div class="bar"><span id="summary"',
                     '<small id="sortNote" role="status" hidden></small>\n<div class="bar"><span id="summary"')
            .replace('>All reviewed works</button>', '>All graded works</button>'))
    register = json.loads(data)
    contributions = ""
    if project in ("herps_literature", "paleo"):
        body, contributions = contribution_controls(body, (p["roles"] for p in register["papers"]))
    elif project == "birds" and bird_credits is not None:
        # The historical register has no roles field. Keep the display index
        # separate to preserve the approved data and all study links.
        if set(bird_credits) != {p["id"] for p in register["papers"] if p["scope"] != "Queue"}:
            raise ValueError("Birds credit index must cover only the reviewed works")
        body, contributions = contribution_controls(body, bird_credits.values())
        index = json.dumps(bird_credits, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
        contributions += read("bird-credits.js").replace("/*BIRD_CREDITS*/{}", index) + "\n"
    if body.count("<main>") != 1 or 'rel="canonical"' in before:
        raise ValueError("Expected one literature main and no competing canonical")
    body = body.replace("<main>", "<main>\n" + study_index(project, register), 1)
    layout = before + "<style>\n" + styles("literature", read(project + ".css")) + "\n</style>"
    return (layout + lead + heading + body.rstrip() + "\n" + read("footer.html")
            + "\n" + marker + data + "</script>"
            + script.replace("function modal(k,v){", "\n" + embedded(project, register) + "\n"
                             + link_script(project, "specimen-links.js") + "\n"
                             + link_script(project, "literature-links.js") + "\n"
                             + read("literature-years.js") + "\n" + contributions + GUIDE + "function modal(k,v){", 1))
