# Herpetology literature review handoff

Continue the Herpetology literature review only within the owner's requested
scope. This handoff describes website preparation and does not start a new
research round. Work in `museum-collection-analysis/Carnegie-Herps-Audit/`.
Read the applicable `AGENTS.md` files, the project's `README.md` and
`CHECKPOINT.md`, `../review-style/README.md` and `../review-style/LITERATURE.md`.
Check both the analysis and `ericlaslo-website` working trees and Git exclusions.
Preserve other chats' changes and back up private inputs and ignored scripts.
Use the most recent validated research if this handoff has aged.

## Research and reader

The current revision is 0.13.2 with 17,362 confirmed uses of 14,744 records.
Use `python -B scripts/check_seal.py 0.13.2 --current` to check
the working register, both hosted QA reports and the prepared reader.

At the split, edition 0.13 had 219 reviewed works and 17,347 confirmed uses
of 14,731 distinct records in the 170,040-row catalogue. Verify the latest
seal first. For the earlier seal use `python -B scripts/check_seal.py 0.13`.
Preserve `private/audit.sqlite`, the immutable source tables, private evidence
and every checkpoint. If still current, R220 is the next work and G03 is
available for a qualifying download lead. Keep R149's attribution evidence
distinct. Keep the 70 later uses of 63 anoles and four salamanders outside the original
catalogue metrics, Atlas and taxonomy links.

Use `scripts/build.py`, `scripts/shell.html`, `scripts/guide.html` and
`scripts/app.js`. Keep the snake artwork. Test the Herpetology taxonomy
return links, CMNH and Everyone filters and both later-use CSV fields.
Run `python -B -m unittest qa.test_herps_literature` in Webpage.
For a new research release, refresh the two hosted QA reports and exact
publisher selection before sealing the new website folder. Keep the old
single-file checks with the corresponding historical editions.

## Prepare the website locally

1. Keep research edits in the source register. Follow the shared website-only
   workflow for releases. Check the edition, cutoff, expected totals and
   evidence before updating any release checks. Edit shared templates or
   project source. Avoid dumping HTML, large data files or unrestricted diffs.
   Leave historical editions intact. No new standalone reader is required.
2. From the project directory run `python -B scripts/website.py` to preview. From the
   analysis root set `$env:REVIEW_PREVIEW="herps_literature"` and run
   `node review-style/check-split.cjs`. Clear the setting with
   `Remove-Item Env:REVIEW_PREVIEW`. Resolve any discrepancies first.
3. From the project directory run `python -B scripts/website.py --apply` and then
   `python -B scripts/website.py --check`. Expect zero further changes. Verify
   `ericlaslo-website/dist/research/herps/literature/index.html` and its adjacent
   `reader/` folder together. The compiler verifies all reconstructed
   public data. Keep drafts and private data outside the website.
4. From the analysis root run `python -B review-style/check_review.py herps_literature`
   and `python -B review-style/review_matches.py`. Run the split, year,
   contributor and link checks listed in `review-style/LITERATURE.md` on
   the prepared website. Preserve original study IDs, the inline bibliography,
   metadata, sharing, links and CSV exports. Flag stale companion pages for
   their owners. Leave taxonomy to its own project.
5. In Webpage run `python -B -m unittest qa.test_studies`,
   `node qa/study-browser.cjs` and `node qa/analytics-browser.cjs`.
   Verify both intercepted host layouts, `sitemap-herps_studies-*.xml`, the master
   sitemap references and the web-only selection including every reader asset.
   Retain the validated release inputs and website folder in the new private
   checkpoint when advancing the research.

Report the edition, changed files, evidence totals, validation results and
outstanding issues. Leave everything local, unstaged and uncommitted. The
owner runs `python publish_webpage.py publish --web-only` from Webpage.
Do not upload, use hosting credentials or run a remote dry run.
