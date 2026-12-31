# Shared review layout

Each project builds one complete HTML file. The CSS, icons, contact behavior,
review controls and catalogue or study register travel inside that file. The
Webpage project serves a prepared copy with site navigation, analytics and
search metadata. It has no runtime dependency on this folder.

## Where to edit

| Source | Purpose |
| --- | --- |
| [base.css](base.css) | Shared colors, type, widths, margins, masthead, buttons, keyboard focus, summary and footer |
| [header.html](header.html) and [footer.html](footer.html) | Collection, title, project icon, guide button, summary, contact, licensing and independence notice |
| [review_layout.py](review_layout.py) | Header text, embedded components and the two builder functions |
| [review_matches.py](review_matches.py) | Match the partner's prepared records and flag pages needing a refresh |
| [specimen-links.js](specimen-links.js) | Catalogue number lookup, shared numbers, browser history and shareable URLs |
| [taxonomy-links.js](taxonomy-links.js) and [literature-links.js](literature-links.js) | Expanded records and specimen evidence dialogs |
| [taxonomy.css](taxonomy.css) | Review tabs, date controls, catalogue filters, expandable records and dialogs |
| [literature-years.js](literature-years.js) | Reviewed works by publication year, article totals, attribution scope and filtered result counts |
| [literature.css](literature.css) | Publication years, attribution, study lists, evidence tables and dialogs |
| [avilist.css](avilist.css), [mammals.css](mammals.css), [birds.css](birds.css) and [paleo.css](paleo.css) | Details particular to one collection, such as the source index and geologic time controls |

The taxonomy builders call `taxonomy(template, project)` after inserting the
embedded favicon. Keep the original tab markup between `%HEADER%` and
`%ENDHEADER%` in each template. The builder fills `%STYLE%` and `%FOOTER%`.
The old AviList `scripts/review.css` retains only the historical footer excerpt
used by the archived bird literature builder.

The literature builders call `literature(html, project, as_of=..., edition=...)`
with the research cutoff in ISO format and the checkpoint or edition number.
Only a data update changes the muted date in the subtitle. The shared site footer
is the only footer. Keep source citations in the guide or study details.
The builder moves the live counters to the header and opens the reader's
methods from **Review guide**. The register stays in `script#data`.

The bars and **Reviewed works** tab count the same publications. Preserve
the separate GBIF tab and use each project's article classification for
the subset with confirmed specimen use. In Birds use `scope === 'Exact'`.
Its numeric `exact` field also covers other formats. In the other two
readers `exact` is the article flag. Table filters narrow the result count
and exports while keeping the year totals visible. VP's guide includes
a breakdown of the selected specimen records. Run `node check-years.cjs`
from this folder to check each bar, the unfiltered works, and attribution
on all three standalone readers and both intercepted website layouts.

The Paleo builder embeds [triceratops.svg](triceratops.svg) in the favicon and
header. Include the SVG in build archives. The website check compares the
same artwork on the homepage, Research directory and vertebrate paleontology overview.

## Study indexing

Use the existing directory URL plus one percent-encoded `?study=ID`. Keep each ID
unchanged through corrections and sorting. Never recycle a retired ID. Both host
layouts use the same ID. Only https://cmbirds.org/ supplies the canonical address.

1. Register a new department in `review_matches.ROUTES`, the layout, and the shared
   link and partner helpers. Supply the department's own stable IDs. Keep the reviewed
   public register in `script#data`. Exclude private and rejected items at the source.
   The directory uses `papers`, never the queue or the confidence of a specimen match.
   Birds skips `scope == "Queue"`, including GBIF-only entries. A reviewed bird work
   with candidate evidence stays eligible. Herpetology keeps its leads separately.
   VP uses reviewed papers, including works that also have a GBIF trail.
2. Build with `literature()` and archive `study-index.js` and `literature-years.js` with the other layout inputs.
   Map title, authors, year, source URL, optional DOI and published review summary
   in `study_index()`. It emits a keyboard-accessible bibliography and ordinary
   links before the large register. Keep one `main`, one title and description,
   the `active` body class, and `#info #details h2[data-study-id]` for an open work.
   Use the shared directory click handler and the reader's history and sharing
   methods. Retain existing record, comparison and legacy hash routes.
3. Use `hosted_graph()` in the converter. Leave the canonical and Open Graph URL
   to the embedded script. It reads the selected public row before the detailed
   register loads, then follows the dialog, including history changes. It resets
   landing metadata on close, an unknown ID, a lead or a specimen. JSON-LD describes
   a review page about a separate CreativeWork. Preserve the verbatim byline instead
   of inferring authors or claiming the museum published the work.
4. In the website register the page in `reader_files.RESEARCH_PAGES` and a unique
   group in `discovery.STUDY_PAGES`. Match the eligibility, ID validation and release
   count in `study_paths()`. Plan the local files with
   `discovery.study_files(name, prepared_html, master_bytes)`. Check for concurrent
   edits and write only the changed page, study parts and necessary master update.
   Keep private files out of dist. The full owner command regenerates maps from dist.
5. Compare data and IDs with the approved release. Run `check_review.py`, then
   `python -B -m unittest qa.test_studies` and `node qa/study-browser.cjs` in
   Webpage. Add representative cases for a new department. Verify both hosts, mobile,
   keyboard, refresh, history, invalid IDs, exports, partner links and repeat builds.
   Do not use a networked website preparation or transfer command for these checks.

Static hosting serves identical initial bytes for all queries. The bibliography
remains accessible without scripting. Selecting one work, its canonical, structured
data and individual social preview require JavaScript. A client that skips JavaScript
can show the review title instead. Search engines control crawling and indexing.

## Linking to a specimen

Append `?record=` and the catalogue number to the reader path on either
`https://cmbirds.org/` or `https://ericlaslo.com/birds/`. Keep the bird
catalogue letter. Opening a row or a **Review** link updates the address bar.
Copy that address to share the selection.

| Reader | Example after publication |
| --- | --- |
| Mammal taxonomy | `research/vp/mammals/?record=37` |
| Bird taxonomy | `research/avilist/?record=S11606` |
| Bird literature | `research/literature/?record=S11606` |
| Paleo literature | `research/vp/literature/?record=37` |
| Herpetology taxonomy | `research/herps/taxonomy/?record=P1772` |
| Herpetology literature | `research/herps/literature/?record=49012&gbif=786165927&work=R12` |

Short forms such as `?37`, `?CM37`, `?CM%2037` and `?S11606` work too.
When several records share a number, the reader asks which one to open.
For links from the Atlas, use the full bird catalogue number or supply the
matching VP occurrence key, e.g. `?record=1159&gbif=1271968507`. A conflicting
number and occurrence key must never select a different specimen.
An outside record from the Paleo literature review can carry its own `id`.
In each literature review, **Compare** adds the work identifier so the
link reopens the same evidence. Existing study and section links still work.

In the literature readers, use `specimenNav.link(key, atlasURL)` for the
catalogue number and its small ↗. The number opens the specimen review.
The arrow opens Atlas and is omitted when there is no matching record.
Place the external collection links on the specimen itself. Use
`specimenNav.share('study', query)` at the end of a study and the equivalent
with `'comparison'` for paired evidence. The specimen dialog already includes
its own copy button. Shared URLs retain record disambiguation and work IDs.
The offline copy targets cmbirds.org. Test both the clipboard and the
manual selection shown when browser clipboard access is unavailable.

Keep the two required JavaScript sources in each project's archived build
inputs. The finished reader embeds them, so they stay out of the website
file list. The browser test uses local copies, intercepts both public paths
and blocks analytics. From this directory, with Playwright and Edge available,
run `node check-links.cjs` for all readers. The default VP file is
`Carnegie-Paleo-Audit/deliverables/Carnegie_Paleo_Audit_2005-2026.html`
under the analysis checkout. The first argument can still supply a different
absolute VP filename. To select just VP at its usual path, run
`node check-links.cjs unused paleo`.

## Links between reviews

Place one small text link at the bottom of an expanded taxonomy record or
a literature specimen or comparison dialog. Open the other reader on the
same specimen in a new tab. Omit the whole row when there is no match.

For Herpetology, match the literal catalogue value and GBIF occurrence
together internally. The taxonomy reader generates links using the complete
catalogue number alone. It checks older paired URLs before shortening them.
The taxonomy project uses `herps_taxonomy` and the assigned
`dist/assets/turtle.svg`. Generate the embedded index from the partner at
build time. Test taxonomy with `python -B review-style/check_review.py herps_taxonomy herps-taxonomy-review/review/index.html` from the analysis checkout.
The literature project uses `herps_literature` and the winding
snake from `dist/assets/snake.svg`. Its standalone reader embeds this artwork.
Only individual evidence in `papers[].evidence` qualifies for a return link
from `herps_taxonomy`. Neither project needs a prepared partner for its first
build. Include `herps.py` in the private build inputs for these projects.

* A **Literature review** link requires specimen evidence. Use the full bird
  number in `links[].catalog` or the VP occurrence in `papers[].evidence`
  with its catalogue number from the VP register. A download, a lead or a
  taxon name alone never qualifies. Of the two CM 1159s, only the occurrence
  documented in the literature gets a link.
* A **Taxonomy review** link requires an exact record in the taxonomy reader.
  Keep bird prefixes and suffixes. Require both GBIF occurrence and catalogue
  number for a fossil. Exclude outside specimens and fossils missing from
  the mammal reader.

The ordinary build reads the partner's last prepared HTML in the sibling
`ericlaslo-website/dist` tree and embeds the matching information in the new
page. The reader makes no background request for another register. Keep
`review_matches.py` beside `review_layout.py` in build archives. For a
reproducible archive, save `review_matches.declaration(html)` from that
completed page as `<project>-partner.js` beside those modules **inside the
archive only**. Active builders must always read the current prepared data.

After substantial changes, the following optional check from the analysis
checkout shows which pages need fresh links. It only reads local files.

```powershell
python -B review-style/review_matches.py
```

For each flagged page, ask its own chat to “Refresh the specimen links from
the latest prepared companion and stage your own reader.” A change that
leaves membership unchanged needs no companion rebuild. The individual
page check below also reports a stale companion after preparation. Keep
this work out of the Webpage publish command.

## Checks for the originating chat

Follow [the project instructions](../AGENTS.md) for the individual preparation
command and route. Work on the current approved source. Leave archived releases
and private research untouched. When changing the design alone, compare the
embedded register against the last completed release. Preserve the page's
record links, coordinates policy, citations, attribution and review controls.

Test the standalone file offline. Check keyboard navigation, the guide, date
range, filters, detail views and downloads. Check the website copy under both
the domain root and `/birds/`, including narrow screens. For a new project,
draw a distinct icon in the style of Dippy and use it on all of its cards too.

After preparing an individual page, the following read-only check compares it
with its local website copy. Supply one of `avilist`, `mammals`, `birds`,
`paleo`, `herps_literature` or `herps_taxonomy` and the completed standalone HTML. For example, from the analysis
checkout, the bird literature chat can run

```powershell
python -B review-style/check_review.py birds "Carnegie-Birds-Audit/deliverables/Carnegie_Birds_Audit_2005-2026.html"
```

The check reads the embedded styles, icon, data, links and web-only selection.
For all literature reviews it checks the directory, metadata script and study maps.
For Birds it allows the documented
website host change for ORNIS and Atlas links. Keep the individual project's
own validation and browser checks. For a shared design change, coordinate with
each affected chat so it rebuilds, verifies and stages its own version.
The owner runs the publication command from Webpage.
