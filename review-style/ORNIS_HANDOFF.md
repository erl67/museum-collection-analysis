# ORNIS handoff for bird taxonomy and literature reviews

This replaces the earlier ORNIS handoff. Please finish the two review links in `ericlaslo-website`. The local ORNIS reader already has the literature lookup and link. Reuse that work and add the missing AviList taxonomy link. Leave all unrelated links and their behavior alone.

## Specimen card

At the bottom of the open ORNIS specimen card, show a small, underlined group in the Atlas style. The only two entries in the review group are **Taxonomy review · Literature review**, in that order. Show just the applicable link if only one matches. Omit the group if neither matches. Keep separators between visible links only. Preserve the existing card layout, keyboard focus and safe new-tab behavior.

Use the full `row.catalogNumber` and the existing query helper in `dist/ornis/reader.js`. Match each review independently. Keep prefixes, suffixes and any leading zeros. A shared name or numeric portion cannot establish a match.

* **Taxonomy review** opens `../research/avilist/?record=<encoded catalogue number>`. Match the first field of each row in the prepared `dist/research/avilist/index.html` register. Decode `script#payload` from base64 and gzip, then read `rows[][0]` from the JSON. See `embedded_data`, `bird_taxonomy` and `bird_index` in the sibling `museum-atlas/importer/reviews.py` for the exact matching and compact range logic. Preserve gaps and exceptions.
* **Literature review** opens `../research/literature/?record=<encoded catalogue number>`. Retain the existing evidence rule based on distinct `links[].catalog` values in the prepared `dist/research/literature/` register. Read it with `literature_files.read_page`. A general occurrence or a download lead alone does not qualify.

Keep the order stable regardless of which lookup finishes first. A missing lookup must leave the other link usable. Prevent duplicates and stale results when the user switches records.

## Refresh and verify locally

Extend the existing local refresh workflow in `ornis_literature.py` to cover both prepared review pages. Keep the existing command and `--check` working. Document one command to refresh both sets of matches after the ongoing reviews change. Run the refresh and check now. Use compact local indexes so opening an ORNIS record never downloads either full review. Keep the review pages and ORNIS catalogue data unchanged.

Register any new web asset in `ornis_release.py` under `ASSETS`. Check cache versions and web-only file selection. Keep preparation out of `publish --web-only`.

Test both `cmbirds.org/` and `ericlaslo.com/birds/` layouts locally on desktop and mobile. Verify the links open the exact specimen. The current prepared pages have both matches for S11606 and only taxonomy for A1. Use fixtures for a literature-only match, neither match, differing prefixes, and slow or missing lookups.

Leave edits local, unstaged and uncommitted. Report test results and the refresh command. I will publish.
