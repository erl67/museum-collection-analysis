# Shared review layout

Literature reviews use [one website folder per department](LITERATURE.md).
Start there for previews, preparation, publication checks and research handoffs.
Taxonomy readers continue to embed their CSS, icons, controls and catalogues
in one HTML file. The website serves local copies of all required files.

## Where to edit

| Source | Purpose |
| --- | --- |
| [base.css](base.css) | Shared colors, type, widths, margins, masthead, buttons, keyboard focus, summary and footer |
| [header.html](header.html) and [footer.html](footer.html) | Collection, title, project icon, guide button, summary, contact, licensing and independence notice |
| [review_layout.py](review_layout.py) | Header text, embedded components and the two builder functions |
| [literature_web.py](literature_web.py) | Build the website folder, check the complete register and prepare one department |
| [literature-load.js](literature-load.js) and [literature-web.css](literature-web.css) | Load versioned local data as needed and handle retries |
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
methods from **Review guide**. The website compiler consumes the in-memory
register and emits the bibliography, asset inventory and its local `reader/` folder.

The bars and **Reviewed works** tab count the same publications. Preserve
the separate GBIF tab and use each project's article classification for
the subset with confirmed specimen use. In Birds use `scope === 'Exact'`.
Its numeric `exact` field also covers other formats. In the other two
readers `exact` is the article flag. On each tab, every dropdown lists the
choices that match the selected publication years and all other dropdowns.
Ignore its own selection so the reader can switch directly between choices.
The count beside a choice shows how many rows selecting it would return.
The “All” count shows how many rows clearing that menu would return.
Match a contributor, their affiliation and their role on the same credit.
Count a name or role once per work on Reviewed works and once per matching
evidence row on Specimen evidence. A row can belong to several categories.
When the years change, retain compatible choices in menu order, starting
with the study where available. Free text and sorting leave the menus alone.
Only the year controls change the histogram selection and year totals.
The result count and CSV export follow the filtered list. VP's guide includes
a breakdown of the selected specimen records.

Every reviewed work has one evidence level. It describes the connection to
Carnegie, independently of the attribution grade, publication format and
release history. Articles with confirmed specimen use match the year chart.
Other formats with confirmed links go under Other specimen works. Birds
keeps publication formats in a separate work type menu. In Herpetology
and VP, display verified mentions without specimen use as Mention in the
evidence table, details and CSV. Preserve the original register values.
Use only the opening lookup for these decisions so a later fetch cannot
change the results. The split reader tests check all levels before and
after loading details, including the Sarah Davis example in Paleo.

Default order preserves the register. Oldest first and Newest first use the
review's publication year, then the issue date or online date in that year.
Birds uses explicit dates from the journal citation. Within a year, works
without a month follow dated works. Titles break ties in the selected direction.
Evidence rows for the same work stay in their original order.

Set `REVIEW_PREVIEW` to the project key and run `node check-years.cjs` for preview QA.
Clear that environment variable to test the actual prepared files.
After preparation run `node check-years.cjs` to check the bars, menus, sorting,
reset and attribution on all three readers and both intercepted website layouts.

The Paleo builder embeds [triceratops.svg](triceratops.svg) in the favicon and
header. Include the SVG in build archives. The website check compares the
same artwork on the homepage, Research directory and vertebrate paleontology overview.

### Literature contributor filters

**CMNH only** shows documented Carnegie credits. **Everyone** includes
external and unverified credits. Switching the scope changes the available
names, roles, career names, credit search, study credits and works CSV.
It preserves the register and published bylines. Pick a person or category
to filter the rows. The button inside a single study applies only to that
dialog. A reset returns to CMNH only.

Keep affiliation on each credit. Match only `cm` credits without an uncertain
identity in the default view. Keep unidentified spellings out of the name
picker. Career sources explain individual appointments and do not assign
institutional credit. An external credit can share a name with a CMNH one.

The [role index](role-categories.json) maps exact source labels to broad
search categories. Assign every new label before building the reader. A
combined or ambiguous credit can appear under more than one heading. Read
the original role and source in the study before interpreting it. Category
membership alone cannot establish who performed a particular activity.
Each build embeds only the mappings used in that register. Preserve
`role-categories.json`, `contribution-filters.js` and `contribution-filters.css`
in future build archives alongside the other shared layout inputs.

Birds uses the same controls on Reviewed works and Specimen evidence.
Its local `scripts/bird_credits.py` pairs names and roles with specific
study IDs, using bylines, the contributor register and the reviewed study
notes. Preserve this file with the Birds builder and [credit display](bird-credits.js).
The filter index is included in the reader script, outside the sealed
research data. A specimen's use and its collectors do not automatically
establish a contribution to a paper. Keep institutional bylines intact.

Run `node check-contributions.cjs` and `node check-years.cjs`
on both intercepted website layouts. The legacy `--offline` flag selects
archived single-file readers only.

## Study indexing

Use the existing directory URL plus one percent-encoded `?study=ID`. Keep each ID
unchanged through corrections and sorting. Never recycle a retired ID. Both host
layouts use the same ID. Only https://cmbirds.org/ supplies the canonical address.

1. Register a new department in `review_matches.ROUTES`, the layout, and the shared
   link and partner helpers. Supply the department's own stable IDs. Keep the reviewed
   public register in the department's versioned files. Exclude private and rejected items at the source.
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
   `discovery.study_files(name, prepared_html, master_bytes, assets=assets)`. Check for concurrent
   edits and write only changed dependencies, page, study parts and necessary master update.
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
Test both the clipboard and the
manual selection shown when browser clipboard access is unavailable.

Preserve the JavaScript sources in each project's archived build inputs.
The website compiler combines the link controllers in `reader/app.js`.
Run `node check-links.cjs unused birds,paleo,herps_literature` to check the
literature readers on both intercepted hosts. Use `node check-links.cjs`
for all readers, including taxonomy. No external requests are required.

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
snake from `dist/assets/snake.svg`. The website reader embeds this artwork.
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

The ordinary build reads its partner's last prepared data from the sibling
`ericlaslo-website/dist` tree and includes matching information in the new
reader. The reader makes no background request for another register. Keep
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
reassembled register against the last completed release. Preserve the page's
record links, coordinates policy, citations, attribution and review controls.

Test the literature preview or the standalone taxonomy file. Check keyboard navigation, the guide, date
range, filters, detail views and downloads. Check the website copy under both
the domain root and `/birds/`, including narrow screens. For a new project,
draw a distinct icon in the style of Dippy and use it on all of its cards too.

After preparing an individual page, the following read-only check compares it
with its local website copy. Supply the project key. Taxonomy checks also
need the completed standalone HTML. For example, from the analysis
checkout, the bird literature chat can run

```powershell
python -B review-style/check_review.py birds
```

The check reads the styles, icon, data, links and web-only selection.
For all literature reviews it checks the directory, metadata script and study maps.
For Birds it allows the documented
website host change for ORNIS and Atlas links. Keep the individual project's
own validation and browser checks. For a shared design change, coordinate with
each affected chat so it rebuilds, verifies and stages its own version.
The owner runs the publication command from Webpage.
