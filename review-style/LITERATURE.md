# Preparing a literature review for the website

[Birds handoff](handoffs/Birds.md) · [Herpetology handoff](handoffs/Herps.md) · [Paleo handoff](handoffs/Paleo.md)

Each review has an independent website folder. The normal owner command remains
`python publish_webpage.py publish --web-only` from Webpage. The originating
research chat finishes the local preparation before handing off. Preserve the
current private register, checkpoints, previous editions and research files.
Taxonomy keeps its existing packaging.

## One department at a time

Read [AGENTS.md](../AGENTS.md), the [indexing rules](README.md#study-indexing),
the project's current README and CHECKPOINT and the sibling website guidance.
Verify both working trees and the private file exclusions. Keep data decisions
in the department's research source. Keep UI edits in templates and the
shared [layout](review_layout.py). Pass only approved public fields to the
builder. Do not print generated pages, large payloads or unrestricted diffs.

| Project directory | Key | Preview command in that directory | Directory under `ericlaslo-website/dist/` |
| --- | --- | --- | --- |
| Carnegie-Birds-Audit | `birds` | `python -B scripts/prepare_birds.py` | `research/literature/` |
| Carnegie-Herps-Audit | `herps_literature` | `python -B scripts/website.py` | `research/herps/literature/` |
| Carnegie-Paleo-Audit | `paleo` | `python -B scripts/website.py` | `research/vp/literature/` |

1. Validate the research first. Update the project's edition, cutoff and
   independent checks with any new research. The website entry point runs
   the project's source renderer in memory. Earlier single-file readers and
   reproduction scripts remain historical materials. No standalone build
   is required to prepare the website.
2. Run the preview command without flags. The ignored preview is in
   `.work/literature/<key>/dist/` under the analysis checkout. From that
   checkout, set `$env:REVIEW_PREVIEW` to the key, run
   `node review-style/check-split.cjs` and then
   `Remove-Item Env:REVIEW_PREVIEW`. The test intercepts both host layouts.
   It checks initial requests, retry, filters, responsive layout, switching
   tabs, and downloads. Browser tests need Playwright available to Node and
   Microsoft Edge. Use the installation already on this machine.
3. Return to that department's directory. Repeat the preview command with
   `--apply` (`--local` also works for Paleo), then `--check`. Preview again
   if research, templates, sitemap references or prepared files changed.
   Review unexpected changes first. A second pass should report zero changes.
   The importer writes only changed assets, HTML and any necessary study
   maps. It verifies the earlier bytes before replacement and rolls back
   its own writes if a check fails.
4. From the analysis root run `python -B review-style/check_review.py <key>`,
   `node review-style/check-split.cjs`, `node review-style/check-years.cjs`,
   `node review-style/check-contributions.cjs` and
   `node review-style/check-links.cjs unused <key>`. Test the specific
   research change too. Use `python -B review-style/review_matches.py` to
   identify a stale companion. Tell its owner which review needs refreshing.
5. In Webpage run `python -B -m unittest qa.test_studies`,
   `node qa/study-browser.cjs` and `node qa/analytics-browser.cjs`.
   These tests intercept all external requests or simulate publication.
   For Birds run `python -B ornis_literature.py --check`. If coverage
   changed, reconcile both prepared reviews, run `python -B ornis_literature.py`
   and repeat the check. Inspect the exact web-only selection, including all
   assets before the page, all study parts and the master. Leave publication
   and commits to the owner.

## Files and loading

The [website compiler](literature_web.py) shares its source across the three
projects. The project-specific converters retain local links, analytics,
licensing, contact and the selected artwork. Each route includes these files.

| File | Contents and use |
| --- | --- |
| `index.html` | Header, guide, examples, footer, script-free bibliography and early study metadata. A small inventory gives the expected revisions and data digest. |
| `reader/review.css` | Shared layout, collection styling and loading indicators. |
| `reader/load.js` and `reader/app.js` | [Loading and retry logic](literature-load.js), shared controls and the department's own reader code. |
| `reader/works.json.gz` and `reader/lookup.json.gz` | Opening list, filters, year counts, evidence summaries and exact links. |
| `reader/evidence-*.json.gz` | Original evidence. Herpetology and VP load the group for a selected study. Birds has the study information at startup. |
| `reader/records.json.gz` | Specimen details for searches, comparisons and evidence. |
| `reader/occurrences-*.json.gz` | Remaining catalogue rows for the full index and uncited specimen lookups. |

Record positions preserve original order. Repeated numbers include every
collision even if only one occurrence has evidence. Search loads the data
needed by the selected tab before filtering and exporting. A failed fetch
can be retried. Modern browsers use `DecompressionStream` for compressed data.
The reader also handles a host that already decoded gzip. Keep compressed
files binary and preserve the byte counts and line endings of generated
scripts and CSS. Neither hosting changes nor a server-side application are
needed. Preview over HTTP or use the intercepted tests.

Webpage's `literature_files.py` names every public dependency. Its
`register` function validates the complete set and recreates the original
data, including fields absent from the opening display. The fixed inventory
is shared by the publisher and the compiler. Extend it explicitly for any
new file. Keep files below the review folder, private inputs outside `dist`,
and all drafts in ignored storage. Never publish by enumerating a directory.
The Atlas importer uses the verified evidence lookup. ORNIS and the specimen
review link builder use the reconstructed data. If the format changes,
update these consumers and verify the same link targets and selections.

## Release evidence

Preserve the validated website folder, the department's study parts, the
relevant master references, the shared and department source inputs and the
website format reader with new private checkpoints. Retain frozen partner
membership for reproducibility. Historical packages keep their original
files and validation rules. A changed interface alone does not advance a
research edition. The optional argument to `check-split.cjs` is a directory
containing pre-split website pages called `birds.html`, `herps_literature.html`
and `paleo.html` for comparison of the **same** research release. This compares
the four exports, example study, totals, searches and tab counts per department.
