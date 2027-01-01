# Birds literature review handoff

Continue the Birds literature review only within the owner's requested
scope. This handoff describes website preparation and does not start a new
research round. Work in `museum-collection-analysis/Carnegie-Birds-Audit/`.
Read the applicable `AGENTS.md` files, the project's `README.md` and
`CHECKPOINT.md`, `../review-style/README.md` and `../review-style/LITERATURE.md`.
Check both the analysis and `ericlaslo-website` working trees and Git exclusions.
Preserve other chats' changes and back up private inputs and ignored scripts.
Use the most recent validated research if this handoff has aged.

## Research and reader

Credit revision 51.2 is recorded in the current register. Its original readings
and verified site are in `private/attribution-supplements-2026-12-31/`.
Retain the 51.1 archive in `private/attribution-2026-12-31/`. Compare the working
database with that revision. The 51 seal describes the earlier, unamended database.
The research pause and next ID are unchanged.

Birds is paused at Checkpoint 51. Read `PAUSE-051.md`, `WEBPAGE.md` and
`HANDOFF-051.md`. Resume research only if the owner explicitly requests it.
Check the latest seal and the cumulative `research/current.sqlite` before
advancing. At the split, 310 reviewed works had 6,077 confirmed pairs covering
5,750 records. If that is still current, R311 is the next study. Preserve
the original readings, aliases, failed attempts, evidence grades and GBIF
lead history. Download membership alone cannot prove research use.

Use `scripts/reader.py` and `scripts/prepare_birds.py`. Preserve the passenger
pigeon artwork, ORNIS links and the AviList companion. Run
`python -B ornis_literature.py --check` from Webpage. If coverage changed,
follow the reconciliation instructions in the shared workflow and recheck it.
The 6,153 catalogue numbers in the opening ORNIS index include other evidence
categories and are a separate measure from the confirmed record count.

Keep `scripts/bird_credits.py` and `scripts/reader.template` with private
builder backups. Check the byline and named credits on each new work and
map its specific roles in the shared role index. Keep the CMNH connection
on the individual credit. R211 documents an outside consultation by a
contributor also credited for Powdermill work. R77 distinguishes the two
Rogers credits. See the [filter instructions](../README.md#literature-contributor-filters).

## Prepare the website locally

1. Keep research edits in the source register. Follow the shared website-only
   workflow for releases. Check the edition, cutoff, expected totals and
   evidence before updating any release checks. Edit shared templates or
   project source. Avoid dumping HTML, large data files or unrestricted diffs.
   Leave historical editions intact. No new standalone reader is required.
2. From the project directory run `python -B scripts/prepare_birds.py` to preview. From the
   analysis root set `$env:REVIEW_PREVIEW="birds"` and run
   `node review-style/check-split.cjs`. Clear the setting with
   `Remove-Item Env:REVIEW_PREVIEW`. Resolve any discrepancies first.
3. From the project directory run `python -B scripts/prepare_birds.py --apply` and then
   `python -B scripts/prepare_birds.py --check`. Expect zero further changes. Verify
   `ericlaslo-website/dist/research/literature/index.html` and its adjacent
   `reader/` folder together. The compiler verifies all reconstructed
   public data. Keep drafts and private data outside the website.
4. From the analysis root run `python -B review-style/check_review.py birds`
   and `python -B review-style/review_matches.py`. Run the split, year,
   contributor and link checks listed in `review-style/LITERATURE.md` on
   the prepared website. Preserve original study IDs, the inline bibliography,
   metadata, sharing, links and CSV exports. Flag stale companion pages for
   their owners. Leave taxonomy to its own project.
5. In Webpage run `python -B -m unittest qa.test_studies`,
   `node qa/study-browser.cjs` and `node qa/analytics-browser.cjs`.
   Verify both intercepted host layouts, `sitemap-studies-*.xml`, the master
   sitemap references and the web-only selection including every reader asset.
   Retain the validated release inputs and website folder in the new private
   checkpoint when advancing the research.

Report the edition, changed files, evidence totals, validation results and
outstanding issues. Leave everything local, unstaged and uncommitted. The
owner runs `python publish_webpage.py publish --web-only` from Webpage.
Do not upload, use hosting credentials or run a remote dry run.
