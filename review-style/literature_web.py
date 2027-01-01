"""Build one website reader from its project's validated in-memory release."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import zlib

from review_layout import read
from review_matches import ROUTES, PREFIX, declaration, component

# Initial migration must use the verified prepared page, including local edits.
# Later builds use the inventory and compare the previous preview before writing.
ORIGINAL = {
    "birds": "aa590b471aaa4bd345aaedb3355409acc970c7aa8be6a97f55f7a24ab9e03cd9",
    "herps_literature": "1c358c7c73b9a3572bbd6cf21aeffcfd84967d57fb2fa1aa3557596c861b48b6",
    "paleo": "694bd9ecf7581b0e4cb2b251794bc21bccc988915ce4a84894b36b9da2817619",
}
WORK = Path(__file__).resolve().parents[1] / ".work/literature"


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Review the literature template near " + old[:65])
    return text.replace(old, new)


def partition(data, project, target, head, counts):
    """Keep row order, exact membership, and every field, including empty values."""
    evidence_count, occurrence_count = counts
    birds = project == "birds"
    works = dict(data, ix=[])
    lookup = {"target": target}
    records = {"rows": []}
    evidence = [[] for _ in range(evidence_count)]
    other = [{"rows": []} for _ in range(occurrence_count)]
    if birds:
        # The 19-column occurrence export is only needed in the fourth tab.
        works.update(links=[], birds={})
        evidence[0] = data["links"]
        records["birds"] = data["birds"]
        lookup["links"] = [[e["output"], e["catalog"], e["confidence"]] for e in data["links"]]
        lookup["birds"] = {k: v["layer"] for k, v in data["birds"].items()}
        cat, layer = (data["fields"].index(k) for k in ("catalog", "layer"))
        lookup["rows"] = [[row[cat], row[layer]] for row in data["ix"]]
        linked = set()
    else:
        works.update(papers=[], detail={}, aliases={})
        records.update(detail=data["detail"], aliases=data["aliases"])
        lookup.update(parts=[], evidence=[], rows=[])
        linked = set(re.findall(r'data-catalogue="([^"]+)"', head))
        for i, paper in enumerate(data["papers"]):
            # Stable study buckets keep a correction local even if the sort order changes.
            bucket = zlib.crc32(paper["id"].encode()) % evidence_count
            fields = {k: v for k, v in paper.items() if k in ("sources", "evidence")}
            works["papers"].append({k: None if k in fields else v for k, v in paper.items()})
            evidence[bucket].append([i, fields])
            lookup["parts"].append(bucket + 1)
            lookup["evidence"].append([[e[k] for k in ("id", "record", "status", "use", "section", "cat")]
                                       for e in paper["evidence"]])
            linked.update(e["record"] for e in paper["evidence"])
        # Include all collisions so a full catalogue number can never silently select
        # the wrong row. Outside VP records can share the same catalogue number.
        numbers = {r[1] for r in data["ix"] if r[0] in linked} | {r[1] for r in data["outside"].values()}
        linked.update(r[0] for r in data["ix"] if r[1] in numbers)
    for i, row in enumerate(data["ix"]):
        if row[0] in linked:
            records["rows"].append([i, row])
            lookup["rows"].append([i, row[0], row[1], row[6]])
        else:
            other[i * occurrence_count // len(data["ix"])]["rows"].append([i, row])
    return {"works": works, "lookup": lookup, "records": records,
            **{f"evidence-{i}": part for i, part in enumerate(evidence, 1)},
            **{f"occurrences-{i}": part for i, part in enumerate(other, 1)}}


def application(script, project):
    """Adapt only the shared, checked reader entry points. Leave archived scripts intact."""
    script = once(script, declaration(script), "const reviewTarget = Literature.target;")
    script = once(script, "JSON.parse($('data').textContent)", "Literature.data")
    script = once(script, "n(slice[i].length)", "n(i===3&&showAll?Literature.count:slice[i].length)")
    script = once(script, "function render(reset=true){", """function render(reset=true){
 if (Literature.waitForSearch()) return;""")
    if project == "birds":
        # The original reader built every full-text field even without a search.
        start = script.index("for(const v of E){const q=P[v.output];searchText.set")
        end = script.index("function render(reset=true)", start)
        script = (script[:start] + "function indexBirdSearch(){\n" + script[start:end] + "}\n"
                  + script[end:])
        script = once(script, "for(const x of X)searchText.set", "}\nfunction indexBirdOccurrences(){\nfor(const x of X)searchText.set")
        script = once(script, "const X=D.ix.map(row=>{", "const birdRow=row=>{")
        script = once(script, "return r});\nconst O=", "return r};\nconst X=D.ix.map(birdRow);\nconst O=")
    else:
        # Give the controller the extra identities when the full catalogue opens.
        script = once(script, "const repeated = new Set();", """const repeated = new Set();
  Literature.addOccurrences = entries => {
    const numbers = new Set(keys.map(key=>number(key)));
    for (const [pos,row] of entries) {
      const [key,cat] = row;
      keys.push(key);
      O[key] = row;
      if (numbers.has(cat)) {
        repeated.add(cat);
        if (typeof duplicate !== 'undefined') duplicate.add(cat);
      }
      numbers.add(cat);
      if (Literature.related(pos)) relatedKeys.add(key+'/'+cat);
    }
  };""")
    return script.strip() + "\n"


def compile_reader(project, site, dist):
    import literature_files as files
    name = ROUTES[project] + "index.html"
    head, raw = site.replace("\r\n", "\n").split(files.EMBEDDED)
    payload, tail = raw.split("</script>", 1)
    script = re.fullmatch(r"\s*<script>(.*)</script>\s*</body>\s*</html>\s*", tail, re.S)[1]
    data = json.loads(payload)
    links = declaration(script)
    if links != component(project, data, dist):
        raise ValueError("Refresh this reader's companion links first")
    target = json.loads(links[len(PREFIX):-1])
    parts = partition(data, project, target, head, files.LAYOUTS[name])
    css, = re.findall(r"<style>(.*?)</style>", head, re.S)
    source = {"review.css": (css.strip() + "\n" + read("literature-web.css") + "\n").encode(),
              "load.js": (read("literature-load.js") + "\n").encode(),
              "app.js": application(script, project).encode()}
    source.update({k + ".json.gz": files.canonical(v) for k, v in parts.items()})
    hashes = {k: files.digest(source[k]) for k in files.names(name)}
    spec = dict(format=1, page=name, count=len(data["ix"]), register=files.digest(files.canonical(data)), files=hashes)
    assets = {k: gzip.compress(v, compresslevel=6, mtime=0) if k.endswith(".gz") else v for k,v in source.items()}
    def url(file):
        revision = hashes[file]
        integrity = base64.b64encode(bytes.fromhex(revision)).decode()
        return f'"reader/{file}?v={revision[:16]}" integrity="sha256-{integrity}"'
    head = once(head, "<style>" + css + "</style>",
                f'<link rel="stylesheet" href={url("review.css")}>\n'
                f'<link rel="preload" as="script" href={url("app.js")}>')
    # The old Birds fallback duplicated millions of bytes of catalogue links.
    # Keep the complete shared no-script bibliography, including bylines and sources.
    fallback, = re.findall(r'<div id="static">.*?</div>', head, re.S)
    head = once(head, fallback, '<div id="static"><noscript>Enable JavaScript for filters, specimen '
                'details and downloads.</noscript></div>')
    head = once(head, 'document.addEventListener("DOMContentLoaded", () => {',
                'document.addEventListener("literature-ready", () => {')
    head = once(head, '<button id="guide-open"', '<button id="guide-open" disabled')
    status = ('<div id="reader-status" role="status" hidden><span></span> '
              '<button type="button" hidden>Retry</button></div>')
    html = (head + "\n" + status + "\n" + files.MARK + files.canonical(spec).decode() + "</script>\n"
            + f'<script src={url("load.js")}></script>\n</body></html>\n')
    if files.register(name, html, assets=assets) != data:
        raise ValueError("Register did not survive partitioning")
    return html, assets


def prepare(project, render, website):
    """Preview into ignored local storage. Install only an unchanged, reviewed preview."""
    if not __debug__:
        raise ValueError("Run with validation enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", "--local", action="store_true")
    modes.add_argument("--check", action="store_true")
    args = parser.parse_args()
    website = website.resolve()
    sys.path.insert(0, str(website))
    import discovery
    import reader_files as rf
    import literature_files as files
    dist = website / "dist"
    name = ROUTES[project] + "index.html"
    prefix = ROUTES[project] + "reader/"
    staging = WORK / project
    def current(key):
        file = dist / key
        if file.resolve() != file:
            raise ValueError("Check local website path " + key)
        return file.read_bytes() if file.exists() else None
    before = {k: current(k) for k in [name, "sitemap.xml", *(prefix+f for f in files.names(name))]}
    site = render()
    html, assets = compile_reader(project, site, dist)
    if files.MARK.encode() not in before[name]:
        if (files.digest(before[name]) != ORIGINAL[project]
                or before[name].decode().replace("\r\n","\n") != site.replace("\r\n","\n")):
            raise ValueError("The previous website edition changed. Reconcile before migrating.")
    maps = discovery.study_files(name, html, before["sitemap.xml"], assets=assets)
    plan = {**{prefix + k: v for k, v in assets.items()}, name: html.encode(), **maps}
    for k in maps:
        if k not in before:
            before[k] = current(k)
    if not all(rf.HOMEPAGE_EXTRAS.index(prefix+f) < rf.HOMEPAGE_EXTRAS.index(name) for f in assets):
        raise ValueError("Review dependencies must be selected before their page")
    changed = [k for k,v in plan.items() if before[k] != v]
    print(project, len(assets), "assets,", len(plan[name]), "HTML bytes,",
          sum(map(len,assets.values())), "asset bytes,", len(changed), "changes")
    if args.check:
        if changed:
            raise ValueError(f"Website preparation differs: {changed}")
        return
    if not args.apply:
        for k, v in plan.items():
            rf.write_changed(staging / "dist" / k, v)
        versions = {k: files.digest(v) if v is not None else None for k,v in before.items()}
        rf.write_changed(staging/"before.json", files.canonical(versions))
        print("Local preview:", staging / "dist" / name)
        return
    if not changed:
        return
    versions = json.loads((staging/"before.json").read_bytes())
    for k,v in plan.items():
        old = before[k]
        if (versions[k] != (files.digest(old) if old is not None else None)
                or (staging/"dist"/k).read_bytes() != v or current(k) != old):
            raise ValueError("Concurrent change. Preview again before applying: " + k)
    written = []
    try:
        for k in changed:
            if current(k) != before[k]:
                raise ValueError("Concurrent edit to " + k)
            rf.write_changed(dist/k, plan[k])
            written.append(k)
        if not all(current(k)==v for k,v in plan.items()):
            raise ValueError("Prepared files differ")
        discovery.study_paths(name, html, dist)
    except BaseException:
        for k in reversed(written):
            if current(k) == plan[k]:
                if before[k] is None:
                    (dist/k).unlink()
                else:
                    rf.write_changed(dist/k,before[k])
        raise
    print("Verified", dist / name)
