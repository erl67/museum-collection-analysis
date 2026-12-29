"""Build CMVP-B009's documentary supplement. Never write into the museum or B008 database."""
import collections
import csv
import hashlib
import html
import json
from pathlib import Path
import re
import sqlite3
import tempfile
import zipfile
from urllib.parse import urlsplit

from check_return import TABLES, setup, validate

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "B009"
BASE = json.loads((ROOT / "validation_B008.json").read_text("utf-8"))
SUMMARY = json.loads((ROOT / "summary.json").read_text("utf-8"))
# B009 through B026 are bound to the original B008 pre-decision snapshot.
from research_b027 import historical_db
from research_b028 import previous_db
from research_b029 import previous_db as before_montana
from research_b030 import previous_db as before_wolves
from research_b032 import previous_db as before_families
DB = historical_db(previous_db(before_montana(before_wolves(before_families(ROOT / BASE["database"])))))
BOOK, = (ROOT / "outputs").rglob(BASE["workbook"])
OLD_ZIP = ROOT / "transfer" / "CMVP-B008-results.zip"
ARCHIVE = ROOT / "transfer" / "CMVP-B009-results.zip"
RESEARCH_DATE = "2026-12-26"  # UTC
STAGES = {"Confirm": "Agreement", "Qualify": "Partial match", "Conflict": "Discrepancy",
          "Unresolved": "Needs review"}
BAR = " · "


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(name):
    return json.loads((HERE / (name + ".json")).read_text("utf-8"))


def write_json(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def outcsv(p, rows):
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with p.open(newline="", encoding="utf-8") as f:
        check = csv.DictReader(f, strict=True)
        require(all(a == {k: str(v if v is not None else "") for k, v in b.items()}
                    for a, b in zip(check, rows, strict=True)), f"CSV mismatch {p}")


def original_state():
    for p, key in [(DB, "database_sha256"), (BOOK, "workbook_sha256"), (OLD_ZIP, "archive_sha256")]:
        require(digest(p) == BASE[key], f"B008 baseline differs at {p}. Reconcile separately.")
    require(BASE["source_sha256"] == SUMMARY["source_sha256"], "Source release mismatch")


def get_baseline(b):
    # Derive the target set from actual specimen flags and research states before using the priority order.
    expected = {(x[0], x[1]) for x in b.execute("""
        SELECT s.specimen_id,s.identification_id FROM specimens s JOIN screening c USING(specimen_id)
        JOIN source_records src USING(source_row) JOIN group_review g USING(identification_id)
        WHERE lower(trim(src.typeStatus))='holotype' AND g.research_status IN ('Needs review','Unresolved')""")}
    groups = [dict(x) for x in b.execute("""
       SELECT queue_position,identification_id,opinion_id AS baseline_opinion_id,
         verbatimScientificName,higherClassification,identificationQualifier,museum_family,museum_order,
         specimen_count,research_status,proposed_scientific_name,curator_decision AS baseline_decision,
         evidence_summary AS baseline_summary,scope_note AS baseline_scope
       FROM group_review WHERE queue_position BETWEEN 1 AND 175 ORDER BY queue_position""")]
    people = {x["specimen_id"]: dict(x) for x in b.execute("""
       SELECT t.specimen_id,t.identification_id,t.opinion_id AS baseline_opinion_id,
        c.catalogNumber,s.catalogue_url,c.source_row,src.typeStatus,src.fieldNumber,src.preparations,
        src.verbatimLocality,src.formation,src.member,src.earliestEpochOrLowestSeries,
        src.latestEpochOrHighestSeries,src.recordedBy,src.eventDate,src.identifiedBy,
        src.identificationRemarks,src.occurrenceRemarks,t.comparison AS baseline_comparison,
        t.reference_locators AS baseline_references
       FROM type_checks t JOIN specimens s USING(specimen_id,identification_id)
       JOIN screening c USING(specimen_id) JOIN source_records src USING(source_row)
       JOIN group_review g ON g.identification_id=t.identification_id AND g.opinion_id=t.opinion_id
       WHERE g.queue_position BETWEEN 1 AND 175 AND t.kind='Flagged holotype'
       ORDER BY g.queue_position,t.specimen_id""")}
    require([x["queue_position"] for x in groups] == list(range(1, 176)), "Incomplete queue")
    require({(s, r["identification_id"]) for s, r in people.items()} == expected and len(people) == 179,
            "Queue does not match the selected holotype records")
    require(sum(x["specimen_count"] for x in groups) == 4626 and
            {r["identification_id"] for r in people.values()} == {g["identification_id"] for g in groups},
            "Identification coverage")
    require(all(g["baseline_decision"] == "Pending" for g in groups), "Check B008 decisions")
    require(b.execute("SELECT count(*) FROM curator_decisions").fetchone()[0] == 0, "Decision baseline changed")
    return groups, people


def reference_list(b):
    refs = {}
    for rid, spec in sorted(load("sources").items()):
        pub = b.execute("SELECT * FROM publications WHERE reference_id=?", (rid,)).fetchone()
        ia = spec.get("archive_item", "")
        if pub:
            require(not spec.get("citation"), "Redefinition " + rid)
            data = dict(pub)
        else:
            require(rid.startswith("CMVP-B009-R") and spec.get("citation"), "Missing " + rid)
            data = dict(reference_id=rid, **{k: spec[k] for k in ("citation", "doi", "url")})
            if data["doi"]:
                require(not b.execute("SELECT 1 FROM publications WHERE lower(doi)=lower(?)",
                                      (data["doi"],)).fetchone(), "Existing publication " + rid)
        url = spec.get("consulted_url") or "https://archive.org/details/" + ia
        require(url.startswith("https://") and (ia or spec.get("consulted_url")), "Source link " + rid)
        refs[rid] = dict(**data, consulted_url=url, archive_item=ia, access_note=spec["note"],
                         consulted_utc=RESEARCH_DATE)
    return refs


def reconcile(b):
    groups, people = get_baseline(b)
    lots = {(a, c): n for a, c, n in b.execute("""SELECT fieldNumber,trim(verbatimLocality),count(*)
        FROM source_records WHERE fieldNumber IN ('12/62','13/62') AND verbatimLocality LIKE '%BADWATER%'
        GROUP BY 1,2""")}
    require(sum(n for (field,_),n in lots.items() if field=="13/62")==21
            and lots["13/62","USA | WYOMING | BADWATER  6"]==1
            and lots["13/62","USA | WYOMING | BADWATER  7"]==20
            and lots["12/62","USA | WYOMING | BADWATER  6"]==42, "Badwater comparison changed")
    refs = reference_list(b)
    findings, citations, used = {}, [], set()
    for f in load("findings"):
        s, tid = f["specimen_id"], f["finding_id"]
        src = people[s]
        require(s not in findings and re.fullmatch(r"CMVP-B009-T\d{4}", tid), tid)
        require(all(f[k] == src[k] for k in ("identification_id", "baseline_opinion_id"))
                and f["catalogue_check"] == src["catalogNumber"], "Stale specimen or opinion " + tid)
        require(f["result"] in STAGES and all(f[k].strip() for k in ("locator","finding","follow_up")), tid)
        for col, role in [("reference_id", "Main"), ("additional_reference_id", "Comparison")]:
            rid = f[col]
            if not rid and role == "Comparison":
                continue
            used.add(rid)
            ref = refs[rid]
            u = (f["page_url"] if role == "Main" else "") or ref["consulted_url"]
            require(urlsplit(u).scheme == "https" and urlsplit(u).netloc, "Missing citation URL")
            citations.append(dict(finding_id=tid, reference_id=rid, role=role, locator=f["locator"], url=u))
        findings[s] = dict(finding_id=tid, specimen_id=s, identification_id=f["identification_id"],
            baseline_opinion_id=f["baseline_opinion_id"], documented_match=STAGES[f["result"]],
            finding=f["finding"], proposed_follow_up=f["follow_up"], method=f["method"],
            as_of=RESEARCH_DATE, researcher="Codex", curator_decision="Pending")
    require(used == set(refs), "Unlinked references")
    require(set(findings) == set(people), "Incomplete holotype comparison")
    require({f["finding_id"] for f in findings.values()} ==
            {f"CMVP-B009-T{i:04}" for i in range(1,180)}, "Missing B009 key")
    require(all(findings[s]["finding_id"]==f"CMVP-B009-T{i:04}" for i,s in enumerate(people,1)),
            "A finding no longer matches its reserved specimen")
    require(len({f["finding_id"] for f in findings.values()}) == len(findings), "Duplicate finding ID")
    by_id = {f["finding_id"]: f for f in findings.values()}
    comparisons = []
    for tid, sid, gid, cat in load("comparisons"):
        rec = b.execute("""SELECT s.specimen_id,s.identification_id,c.catalogNumber,
              v.verbatimScientificName,v.typeStatus,v.fieldNumber,v.preparations,v.verbatimLocality,
              v.formation,v.member,v.eventDate,s.catalogue_url FROM specimens s
              JOIN screening c USING(specimen_id) JOIN source_records v USING(source_row)
              WHERE s.specimen_id=? AND s.identification_id=?""", (sid, gid)).fetchone()
        require(rec and rec["catalogNumber"] == cat and by_id[tid]["specimen_id"] != sid, "Companion " + tid)
        comparisons.append(dict(finding_id=tid, **dict(rec)))
    by_group = collections.defaultdict(list)
    for s, row in people.items():
        by_group[row["identification_id"]].append(s)
    for g in groups:
        members = by_group[g["identification_id"]]
        g.update(flags=len(members), compared=len(members),
                 discrepancies=sum(findings[s]["documented_match"] == "Discrepancy" for s in members),
                 b009_progress="Compared")
    return groups, people, findings, refs, citations, comparisons


def sidecar(path, groups, people, findings, refs, citations, comparisons):
    tables = {
        "b009_groups": (groups, """PRIMARY KEY(identification_id), UNIQUE(queue_position),
                UNIQUE(identification_id,baseline_opinion_id), CHECK(baseline_decision='Pending')"""),
        "b009_flags": (list(people.values()), """PRIMARY KEY(specimen_id),
                UNIQUE(specimen_id,identification_id,baseline_opinion_id),
                FOREIGN KEY(identification_id,baseline_opinion_id)
                  REFERENCES b009_groups(identification_id,baseline_opinion_id)"""),
        "b009_findings": (list(findings.values()), """PRIMARY KEY(finding_id), UNIQUE(specimen_id),
                CHECK(curator_decision='Pending'),
                FOREIGN KEY(specimen_id,identification_id,baseline_opinion_id)
                  REFERENCES b009_flags(specimen_id,identification_id,baseline_opinion_id)"""),
        "b009_sources": (list(refs.values()), "PRIMARY KEY(reference_id)"),
        "b009_citations": (citations, """PRIMARY KEY(finding_id,reference_id),
                FOREIGN KEY(finding_id) REFERENCES b009_findings,
                FOREIGN KEY(reference_id) REFERENCES b009_sources"""),
        "b009_related_records": (comparisons, """PRIMARY KEY(finding_id,specimen_id),
                FOREIGN KEY(finding_id) REFERENCES b009_findings""")
    }
    con = sqlite3.connect(path)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        for name, (rows, constraints) in tables.items():
            cols = list(rows[0])
            defs = ",".join(k + (" INTEGER" if isinstance(rows[0][k],int) else " TEXT") for k in cols)
            con.execute(f'CREATE TABLE {name} ({defs}, {constraints})')
            con.executemany(f'INSERT INTO {name} VALUES (' + ','.join(':'+k for k in cols) + ')',rows)
            require(con.execute(f'SELECT count(*) FROM {name}').fetchone()[0] == len(rows), name)
            outcsv(path.parent / (name + ".csv"), rows)
        con.execute("""CREATE VIEW b009_review AS SELECT g.queue_position, g.verbatimScientificName,
           g.research_status,g.specimen_count, f.specimen_id, f.identification_id, f.baseline_opinion_id,
           f.catalogNumber,f.typeStatus,f.catalogue_url,f.fieldNumber,f.preparations,f.verbatimLocality,
           f.formation,f.member,f.baseline_comparison,d.finding_id,
           coalesce(d.documented_match,'Queued') AS comparison,d.finding,d.proposed_follow_up,
           d.curator_decision,c.reference_id,c.locator,c.url
           FROM b009_flags f JOIN b009_groups g USING(identification_id,baseline_opinion_id)
           LEFT JOIN b009_findings d USING(specimen_id,identification_id,baseline_opinion_id)
           LEFT JOIN b009_citations c ON c.finding_id=d.finding_id AND c.role='Main'
           ORDER BY g.queue_position,f.specimen_id""")
        con.commit()
        require(con.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and
                not list(con.execute("PRAGMA foreign_key_check")), "SQLite consistency")
        con.row_factory = sqlite3.Row
        review = [dict(x) for x in con.execute("SELECT * FROM b009_review")]
        require(len(review)==len(people) and sum(x["reference_id"] is not None for x in review)==len(findings),
                "Evidence view duplication or missing primary citation")
        outcsv(path.parent / "B009_review.csv", review)
        return {k:len(v[0]) for k,v in tables.items()}
    finally:
        con.close()


def stats(groups, people, findings, refs, citations, comparisons):
    def sub(rows):
        return dict(groups=len(rows), flags=sum(g["flags"] for g in rows),
                    occurrences_in_groups=sum(g["specimen_count"] for g in rows),
                    b008_status=dict(collections.Counter(g["research_status"] for g in rows)))
    done = [g for g in groups if g["compared"]]
    todo = [g for g in groups if not g["compared"]]
    return dict(batch="CMVP-B009", base=BASE["snapshot"], version=SUMMARY["version"],
        research_date_utc=RESEARCH_DATE, source_sha256=SUMMARY["source_sha256"],
        b008_sha256={k:BASE[k] for k in ("archive_sha256","database_sha256","workbook_sha256")},
        scope="Documentary rechecks of previously assessed groups, limited to the listed flagged records.",
        queue=sub(groups), compared=sub(done), remaining=sub(todo),
        leads_in_remaining=sub([g for g in todo if g["b009_progress"]=="Lead only"]),
        untouched=sub([g for g in todo if g["b009_progress"]=="Queued"]),
        next_queue_positions=[x["queue_position"] for x in todo],
        documentary_results=dict(collections.Counter(f["documented_match"] for f in findings.values())),
        groups_with_discrepancies=sum(g["discrepancies"]>0 for g in done),
        methods=dict(collections.Counter(f["method"] for f in findings.values())),
        works=len(refs), new_works=sum(x.startswith("CMVP-B009-") for x in refs),
        distinct_context_records=len({x["specimen_id"] for x in comparisons}),
        context_outside_queue=len({x["specimen_id"] for x in comparisons}-people.keys()),
        pending_findings=len(findings), approvals=0, museum_edits=0, physical_examinations=0,
        new_whole_group_assessments=0, cumulative_whole_group_assessments=sum(BASE["group_assessments"].values()),
        group_assessments=BASE["group_assessments"],b008_individual_checks=BASE["individual_checks"],
        changes="Only supplemental findings, documentary comparisons and sources. No B008 field replaced.",
        open_questions="See proposed_follow_up by finding ID. Needs review marks insufficient evidence.")


def prior_tables(stage, groups):
    # Preserve exactly the existing exchange contract. No selected proposal is promoted into it.
    paths = [f"sqlite/{t}.csv" for t in TABLES] + ["excel/Taxonomy_Review.csv"]
    with zipfile.ZipFile(OLD_ZIP) as z:
        for p in paths:
            target = stage / p
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(z.read(p))
    baseline = setup()
    try:
        validate(baseline, stage / "sqlite")
    finally:
        baseline.close()
    with (stage / paths[-1]).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    index = {r["identification_id"]:r for r in rows}
    require(len(index)==len(rows)==4128, "Excel ID coverage")
    for g in groups:
        r = index[g["identification_id"]]
        require(r["review_status"] == g["research_status"] and r["evidence_summary"] == g["baseline_summary"],
                "Excel group mismatch " + g["identification_id"])
    return paths


def run():
    original_state()
    base = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
    base.row_factory = sqlite3.Row
    try:
        data = reconcile(base)
    finally:
        base.close()
    tally = stats(*data)
    (ROOT / ".work").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / ".work",prefix="stage-B009-") as work:
        stage = Path(work)
        paths = prior_tables(stage, data[0])
        folder = stage / "b009"
        folder.mkdir()
        tally["supplement_tables"] = sidecar(folder / "CMVP-B009-evidence.sqlite",*data)
        tally["checks"] = ["Read-only B008 database and SHA-256 verification before and after",
            "Full type flag and research state set agrees with positions 1 to 175",
            "Unique specimen, group, opinion and reference joins, complete coverage of multi-flag groups",
            "SQLite integrity and foreign keys, CSV round trips and one primary work per finding",
            "B008 seven table checker, exact B008 exchange bytes and Excel status and summary agreement for 175 groups",
            "No B009 approvals, no catalogue, B008 workbook or accepted-name writes"]
        for p in ("sources.json","findings.json","comparisons.json"):
            (folder / p).write_bytes((HERE / p).read_bytes())
        (stage / "README.md").write_bytes((HERE / "README.md").read_bytes())
        (stage / "B009_review.html").write_text(report(tally,*data), encoding="utf-8", newline="\n")
        for p in [Path(__file__), HERE / "review.html", ROOT/"scripts"/"workbook_b009.py",
                  ROOT/"scripts"/"workbook.mjs", ROOT/"scripts"/"verify_b008.py",
                  ROOT/"scripts"/"verify.py", ROOT/"scripts"/"check_office.py",
                  ROOT/"scripts"/"specimen_review.py", ROOT/"scripts"/"specimen_review.html"]:
            (stage / "rebuild").mkdir(exist_ok=True)
            (stage / "rebuild" / p.name).write_bytes(p.read_bytes())
        original_state()
        tally["cumulative_files_carried_verbatim"] = paths
        tally["file_count_including_manifest_and_checksums"] = 2 + len([p for p in stage.rglob("*") if p.is_file()])
        write_json(stage / "manifest.json",tally)
        files = sorted(p for p in stage.rglob("*") if p.is_file())
        checks = {p.relative_to(stage).as_posix():digest(p) for p in files}
        checksums = stage / "SHA256SUMS.txt"
        checksums.write_text("".join(f"{h}  {k}\n" for k,h in checks.items()),encoding="utf-8",newline="\n")
        package = stage / ARCHIVE.name
        with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in files + [checksums]:
                stamp=tuple(map(int,RESEARCH_DATE.split('-')))+(0,0,0)
                info=zipfile.ZipInfo(p.relative_to(stage).as_posix(),stamp)
                z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(package) as z, zipfile.ZipFile(OLD_ZIP) as prev:
            require(z.testzip() is None and len(z.namelist())==tally["file_count_including_manifest_and_checksums"], "ZIP")
            for name, h in checks.items():
                require(hashlib.sha256(z.read(name)).hexdigest() == h,name)
            require(all(z.read(p) == prev.read(p) for p in paths), "B008 changes")
        # The archive retains its original report. The independent reader is built separately.
        for p in [folder / "CMVP-B009-evidence.sqlite", folder / "B009_review.csv",
                  stage / "manifest.json"]:
            p.replace(HERE / p.name)
        package.replace(ARCHIVE)
        print(json.dumps({k:tally[k] for k in ("compared","remaining","documentary_results",
            "groups_with_discrepancies","supplement_tables","methods","new_works")},indent=2))
        print("Verified",ARCHIVE.name,digest(ARCHIVE))


def display(x):
    # The historical B008 exchange and database retain their exact wording.
    if not isinstance(x,str):
        return x
    for a,b in [(" with the curator before", " before"),("curatorial convention","a decision on rank"),
                ("curatorial continuity","continuity of custody"),("curatorial retreat","return"),
                ("curator type audit","type review")]:
        x=x.replace(a,b)
    return re.sub(r'\bcurator(?:ial)? (?=review|approval|verification|confirmation|reconciliation|decision)', '', x, flags=re.I)


def esc(x):
    return html.escape(display(str(x if x is not None else "")),quote=True)


def link(url, label):
    require(urlsplit(url).scheme in ("https", "http") and urlsplit(url).netloc, f"Bad link {url}")
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'


def report(tally, groups, people, findings, refs, citations, comparisons):
    look = {g["identification_id"]:g for g in groups}
    cards = []
    for sid, r in people.items():
        g = look[r["identification_id"]]
        f = findings.get(sid, {})
        rid = f.get("finding_id")
        outcome = f.get("documented_match","Queued")
        css = {"Discrepancy":"red","Partial match":"amber","Agreement":"green",
               "Needs review":"blue"}[outcome]
        pos = g["queue_position"]
        cat = "CM "+r["catalogNumber"]
        urls = []
        for c in citations:
            if c["finding_id"] != rid:
                continue
            ref = refs[c["reference_id"]]
            title = ref["citation"]
            doi = link("https://doi.org/"+ref["doi"],"DOI") if ref["doi"] else ""
            urls.append('<li>'+link(c["url"],ref["reference_id"])+" "+doi+" "+esc(title)+"</li>")
        related = [x for x in comparisons if x["finding_id"]==rid]
        evidence = ""
        if rid:
            loc = next(c["locator"] for c in citations if c["finding_id"]==rid)
            evidence = f"""<div class="note"><h3>B009 finding</h3><p>{esc(f['finding'])}</p>
            <h3>Proposed follow-up · Pending</h3><p>{esc(f['proposed_follow_up'])}</p>
            <p class="meta">{esc(f['method'])} · {esc(loc)}</p><ul>{''.join(urls)}</ul></div>"""
        else:
            evidence = '<div class="note"><h3>Awaiting documentary comparison</h3><p>No B009 finding yet. The earlier evidence below is from B008.</p></div>'
        elements = [("Preparation",r["preparations"]),("Locality",r["verbatimLocality"]),
                    ("Formation and member",BAR.join(str(v) for v in (r["formation"],r["member"]) if v)),
                    ("Epoch",BAR.join(dict.fromkeys(str(v) for v in
                            (r["earliestEpochOrLowestSeries"],r["latestEpochOrHighestSeries"]) if v))),
                    ("Field number",r["fieldNumber"]),("Collection",BAR.join(
                        str(v) for v in (r["recordedBy"],r["eventDate"]) if v)),
                    ("Original classification",g["higherClassification"]),
                    ("Qualifier",g["identificationQualifier"]),("Type flag",r["typeStatus"])]
        source = "".join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k,v in elements if v)
        other = "".join(f'<li>{link(x["catalogue_url"], "CM "+x["catalogNumber"])} · '
                        f'{esc(x["verbatimScientificName"])} · {esc(x["preparations"])} · '
                        f'{esc(x["verbatimLocality"])} <small>{esc(x["specimen_id"])}</small></li>' for x in related)
        if other:
            other = '<h3>Related records · context only</h3><ul>'+other+'</ul>'
        keys = BAR.join(v for v in [rid,sid,g["identification_id"],g["baseline_opinion_id"]] if v)
        cards.append(f"""<details class="record {css}" id="{esc(rid or sid)}" data-state="{css}"
             data-specimen="{esc(sid)}" data-status="{esc(g['research_status'])}" data-group="{pos}">
          <summary><span class="rank">{pos:03}</span><b>{esc(cat)}</b>
            <span class="tax">{esc(g['verbatimScientificName'])}</span>
            <span class="prior">{esc(g['research_status'])}</span><strong>{esc(outcome)}</strong>
          </summary>
          <section><div class="grid">
            <div><h3>Museum entry · {link(r['catalogue_url'],'Paleo Atlas ↗')}</h3>
            <dl>{source}</dl><p class="meta">Group of {g["specimen_count"]:,} records · {g["flags"]} holotype flag(s)</p></div>
            {evidence}</div>
            <h3>B008 · earlier evidence</h3><p>{esc(r["baseline_comparison"])}</p>
            <p class="meta">{esc(r["baseline_references"])}</p>{other}
            <small>{esc(keys)}</small></section>
          </details>""")
    template = (HERE / "review.html").read_text(encoding="utf-8")
    swaps = {"%CARDS%":"\n".join(cards),"%COUNT%":tally["compared"]["flags"],"%COMPARED%":tally["compared"]["groups"],
             "%NEEDS%":tally["documentary_results"].get("Needs review",0),
             "%WORKS%":len(refs),"%DATE%":RESEARCH_DATE,
             "%DISCREPANCIES%":tally["documentary_results"].get("Discrepancy",0)}
    for k,v in swaps.items():
        template = template.replace(k,str(v))
    require(template.count('<details class="record ')==179 and template.count('B009 finding</h3>')==len(findings),
            "HTML coverage")
    return template


if __name__ == "__main__":
    run()
