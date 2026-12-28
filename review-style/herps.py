"""Build-time specialisation of the common links, preserving older readers byte for byte."""
import re


def identity(gbif, cat):
    if not re.fullmatch(r"[0-9]+", str(gbif)) or not isinstance(cat, str) or not cat.strip():
        raise ValueError(f"Invalid Herps identity {gbif!r}, {cat!r}")
    return str(gbif) + "/" + cat


def targets(project, data):
    if project == "herps_taxonomy":
        i, j = (data["keys"].index(k) for k in ("gbif", "cat"))
        return {identity(r[i], r[j]) for r in data["rows"]}
    index = {str(row[0]): row[1] for row in data["ix"]}
    if len(index) != len(data["ix"]):
        raise ValueError("Duplicate Herps occurrence")
    keys = set()
    for paper in data["papers"]:
        for e in paper["evidence"]:
            gbif = str(e["record"])
            if gbif not in index:
                if gbif in data.get("outside", {}):
                    continue
                raise ValueError("Unknown Herps evidence record " + gbif)
            cat = index[gbif]
            if e.get("catalog", cat) != cat or e.get("cat", cat) != cat:
                raise ValueError("Conflicting Herps catalogue number")
            keys.add(identity(gbif, cat))
    return keys


def script(name, source):
    # Keep the shared controller and event handling, including work IDs and chooser.
    # Generated addresses retain the literal catalogue string and the occurrence.
    swaps = {
        "specimen-links.js": [
            (r"(?:(?:vp|vertpaleo)[\s:-]*)?", r"(?:herps?[\s:-]*)?"),
            ("compact(row[1])", "String(row[1])"),
            ("birds ? String(number(key)) : compact(number(key))", "String(number(key))"),
            ("const cat = compact(number(key));", "const cat = String(number(key));"),
            ("if (identity && repeated.has(cat))", "if (identity)"),
            (r"if (identity && /^CMVP-\d{8,}$/i.test(raw)) {", "if (false) {"),
            (r"const cat=compact(raw.replace(/^CM(?:NH)?[\s:-]*/i,'').replace(/^(VP|VERTPALEO)[\s:-]*/i,''));",
             r"""const cat=raw.replace(/^CM(?:NH)?[\s:-]*(?:Herps?[\s:-]*)?/i,'').toUpperCase();
    const conflicting = new Set(['gbif','id'].flatMap(k=>p.getAll(k))).size>1 ||
      new Set(fields.flatMap(k=>p.getAll(k))).size>1;"""),
            ("if ((cat || id) && cat.length<=32)", "if (!conflicting && (cat || id) && cat.length<=96)"),
            ("const actual=compact(number(key));", "const actual=String(number(key)).toUpperCase();")
        ],
        "literature-links.js": [
            ("'<h2>CM '+h(number(key))+'</h2>'+overview(key,evidence)",
             "'<h2>'+catalogue(key)+'</h2>'+overview(key,evidence)"),
            ("(birds?'research/literature/':'research/vp/literature/')", "'research/herps/literature/'")
        ]
    }
    for original, new in swaps.get(name, []):
        if original not in source:
            raise ValueError("Check shared routing change in " + name)
        source = source.replace(original, new)
    if name == "specimen-links.js":
        source = re.sub(r"    if \(false\) \{.*?\n    \}\n", "", source, flags=re.S)
    return source
