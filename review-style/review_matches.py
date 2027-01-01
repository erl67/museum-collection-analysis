"""Build exact specimen cross-links from the partner's last prepared public HTML."""
import argparse
import base64
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from functools import lru_cache

HERE = Path(__file__).resolve().parent
DIST = HERE.parent.parent / "ericlaslo-website/dist"
ROUTES = {"avilist": "research/avilist/", "birds": "research/literature/",
          "mammals": "research/vp/mammals/", "paleo": "research/vp/literature/"}
PARTNER = {"avilist": "birds", "birds": "avilist", "mammals": "paleo", "paleo": "mammals"}
ROUTES.update(herps_taxonomy="research/herps/taxonomy/", herps_literature="research/herps/literature/")
PARTNER.update(herps_taxonomy="herps_literature", herps_literature="herps_taxonomy")
PREFIX = "const reviewTarget = "


def page(project, dist=DIST):
    return dist / ROUTES[project] / "index.html"


def payload(project, dist=DIST):
    source = page(project, dist)
    if project in ("birds","paleo","herps_literature") and b'id="literature-files"' in source.read_bytes():
        # The format reader lives with the publisher. Archived single-file inputs
        # (including frozen partner declarations) remain independently usable.
        import sys
        if str(DIST.parent) not in sys.path:
            sys.path.insert(0, str(DIST.parent))
        import literature_files
        return literature_files.register(ROUTES[project]+"index.html", source.read_text("utf8"), dist)
    blocks = re.findall(rb'<script\b[^>]*\bid="(data|payload)"[^>]*>(.*?)</script>', source.read_bytes(), re.S)
    if len(blocks) != 1:
        raise ValueError(f"Expected one embedded register in {source}")
    kind, data = blocks[0]
    if kind == b"payload":
        data = gzip.decompress(base64.b64decode(data.strip(), validate=True))
    return json.loads(data)


def vp(number):
    cat = re.sub(r"^0+(?=\d)", "", "".join(number.upper().split()))
    if not re.fullmatch(r"[0-9]+[A-Z]*", cat):
        raise ValueError(f"Unexpected VP catalogue number {number!r}")
    return cat


def bird(code):
    if not re.fullmatch(r"[A-Z]+[0-9]+[A-Z]*", code):
        raise ValueError(f"Unexpected bird catalogue number {code!r}")
    return code


def occurrence(gbif, cat):
    if not re.fullmatch(r"[0-9]+", gbif):
        raise ValueError(f"Unexpected occurrence {gbif!r}")
    return gbif + "/" + vp(cat)


@lru_cache(maxsize=4)
def _targets(project, dist, stamp):
    data = payload(project, dist)
    if project.startswith("herps_"):
        import herps
        return herps.targets(project, data)
    if project == "avilist":
        return {bird(r[0]) for r in data["rows"]}
    if project == "mammals":
        sid, cat = (data["keys"].index(k) for k in ("sid", "cat"))
        return {occurrence(r[sid].removeprefix("CMVP-"), r[cat]) for r in data["rows"]}
    if project == "birds":
        keys = {bird(e["catalog"]) for e in data["links"]}
        col = data["fields"].index("catalog")
        if keys - data["birds"].keys() - {r[col] for r in data["ix"]}:
            raise ValueError("Unknown bird in specimen evidence")
        return keys
    evidence = {e["record"] for p in data["papers"] for e in p["evidence"]}
    if evidence - data["outside"].keys() - {r[0] for r in data["ix"]}:
        raise ValueError("Unknown occurrence in Paleo specimen evidence")
    # Outside collections do not share the CMVP occurrence namespace.
    return {occurrence(r[0], r[1]) for r in data["ix"] if r[0] in evidence}


def targets(project, dist=DIST):
    if project.startswith("herps_") and not page(project, dist).is_file():
        return set()
    stat = page(project, dist).stat()
    return _targets(project, dist, (stat.st_mtime_ns, stat.st_size))


def component(project, data=None, dist=DIST):
    """Use direct keys for evidence, and one flag per row of the local occurrence index."""
    partner = PARTNER[project]
    allowed = targets(partner, dist)
    target = {"path": ROUTES[partner], "label": "Literature review", "matches": [], "index": ""}
    if project in ("avilist", "mammals", "herps_taxonomy"):
        target["matches"] = sorted(allowed)
    else:
        target["label"] = "Taxonomy review"
        if data is None:
            data = payload(project, dist)
        if project == "herps_literature":
            import herps
            keys = (herps.identity(r[0], r[1]) for r in data["ix"])
        elif project == "birds":
            target["matches"] = sorted(data["birds"].keys() & allowed)
            column = data["fields"].index("catalog")
            target["column"] = column
            keys = (bird(r[column]) for r in data["ix"])
        else:
            keys = (occurrence(r[0], r[1]) for r in data["ix"])
        target["index"] = "".join("1" if key in allowed else "0" for key in keys)
    return PREFIX + json.dumps(target, separators=(",", ":")) + ";"


def embedded(project, data=None):
    # An archived build may bundle the exact generated declaration instead
    # of depending on the current state of a different project.
    frozen = HERE / (project + "-partner.js")
    if frozen.is_file():
        return frozen.read_text(encoding="utf8").strip()
    return component(project, data)


def declaration(html, dist=DIST):
    """Resolve either a traditional inline declaration or a verified split companion."""
    mark = '<script type="application/json" id="literature-files">'
    if mark in html:
        spec = json.loads(html.split(mark)[1].split("</script>",1)[0])
        allowed = {ROUTES[key]+"index.html" for key in ("birds","paleo","herps_literature")}
        if spec["page"] not in allowed or spec["format"] != 1:
            raise ValueError("Unregistered split companion")
        path = (dist/spec["page"]).parent / "reader/lookup.json.gz"
        raw = gzip.decompress(path.read_bytes())
        if sha256(raw).hexdigest() != spec["files"]["lookup.json.gz"]:
            raise ValueError("Changed partner lookup")
        return PREFIX + json.dumps(json.loads(raw)["target"],separators=(",",":")) + ";"
    lines = [line for line in html.splitlines() if line.startswith(PREFIX)]
    if len(lines) != 1:
        raise ValueError("Expected exactly one embedded partner lookup")
    return lines[0]


def has_component(dist, html, expected):
    if 'id="literature-files"' not in html:
        return html.count(expected) == 1
    return declaration(html,dist) == expected


def main():
    parser = argparse.ArgumentParser(description="Report which review chats need to rebuild their own links. Read only.")
    parser.add_argument("--website", type=Path, default=DIST.parent)
    args = parser.parse_args()
    dist = args.website / "dist"
    stale = []
    for key in ROUTES:
        if key.startswith("herps_") and not page(key, dist).is_file():
            print(key, "not prepared")
            continue
        source = page(key, dist).read_text(encoding="utf8")
        fresh = component(key, dist=dist)
        if not has_component(dist, source, fresh):
            stale.append(key)
        print(key, "refresh in its own chat" if key in stale else "current", ROUTES[key])
    if stale:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
