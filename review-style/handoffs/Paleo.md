# Paleontology literature review handoff

Continue the Paleontology literature review only within the owner's requested
scope. This handoff describes website preparation and does not start a new
research round. Work in `museum-collection-analysis/Carnegie-Paleo-Audit/`.
Read the applicable `AGENTS.md` files, the project's `README.md` and
`CHECKPOINT.md`, `../review-style/README.md` and `../review-style/LITERATURE.md`.
Check both the analysis and `ericlaslo-website` working trees and Git exclusions.
Preserve other chats' changes and back up private inputs and ignored scripts.
Use the most recent validated research if this handoff has aged.

## Research and reader

The active credit revision is 0.19.3. It uses `private/current.sqlite` and
`private/page.json`. Keep the 17 decisions in `research/updates/attribution-0193.json` and
`private/contributor-review-2026-12-31/`. Retain `research/updates/attribution-0192.json`, the verified revision in
`private/attribution-supplements-2026-12-31/` and `research/updates/attribution-0191.json` with
the original 0.19 archive and the revision in `private/attribution-2026-12-31/`.

Use only the GitHub checkout for this project. Read the directive under
`reference/` and the newest sealed manifest. At the split, edition 0.19 had
1,098 reviewed works, 9,660 confirmed links to 7,839 records, seven leads
and 84,309 catalogue rows. Check these figures against the latest edition
before relying on them. Preserve the private database, evidence, exports,
source cache and all prior checkpoints. Keep locality and coordinate details
out of public output.

Use `scripts/page.py`, `scripts/app.js` and `scripts/contributors.js`.
The converter uses `private/page.json` and checks the edition, public data
digest, counts and UI results. Regenerate these from verified research and
update the corresponding expectations for a new edition. Keep the Triceratops
artwork, historical mentions, mixed identifiers and separate occurrences for
repeated catalogue numbers. Check both entries for CM 1159, the mammal
taxonomy return links, contributor filters and full and restricted year
counts. Run `python -B -m unittest qa.test_paleo_literature` in Webpage.

## Prepare the website locally

1. Keep research edits in the source register. Follow the shared website-only
   workflow for releases. Check the edition, cutoff, expected totals and
   evidence before updating any release checks. Edit shared templates or
   project source. Avoid dumping HTML, large data files or unrestricted diffs.
   Leave historical editions intact. No new standalone reader is required.
2. From the project directory run `python -B scripts/website.py` to preview. From the
   analysis root set `$env:REVIEW_PREVIEW="paleo"` and run
   `node review-style/check-split.cjs`. Clear the setting with
   `Remove-Item Env:REVIEW_PREVIEW`. Resolve any discrepancies first.
3. From the project directory run `python -B scripts/website.py --local` and then
   `python -B scripts/website.py --check`. Expect zero further changes. Verify
   `ericlaslo-website/dist/research/vp/literature/index.html` and its adjacent
   `reader/` folder together. The compiler verifies all reconstructed
   public data. Keep drafts and private data outside the website.
4. From the analysis root run `python -B review-style/check_review.py paleo`
   and `python -B review-style/review_matches.py`. Run the split, year,
   contributor and link checks listed in `review-style/LITERATURE.md` on
   the prepared website. Preserve original study IDs, the inline bibliography,
   metadata, sharing, links and CSV exports. Flag stale companion pages for
   their owners. Leave taxonomy to its own project.
5. In Webpage run `python -B -m unittest qa.test_studies`,
   `node qa/study-browser.cjs` and `node qa/analytics-browser.cjs`.
   Verify both intercepted host layouts, `sitemap-vp_studies-*.xml`, the master
   sitemap references and the web-only selection including every reader asset.
   Retain the validated release inputs and website folder in the new private
   checkpoint when advancing the research.

Report the edition, changed files, evidence totals, validation results and
outstanding issues. Leave everything local, unstaged and uncommitted. The
owner runs `python publish_webpage.py publish --web-only` from Webpage.
Do not upload, use hosting credentials or run a remote dry run.
