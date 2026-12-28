# Collection Analysis

## Finish the website work in the chat that makes the page

Every chat creating or updating a public-facing HTML deliverable owns its local
website preparation, including on the first release. Complete it alongside the
research and tests, without a separate request. The owner's only publishing step
is `python publish_webpage.py publish --web-only` in the Webpage project.
This applies equally to future projects. A chat doing unrelated work has no
batch preparation duty.

Use [the shared review layout](review-style/README.md) when creating or
updating a review. Edit the source builder and its inputs. Embed the shared
styles, masthead, guide, contact and footer when building the standalone HTML.
Keep project-specific controls, evidence and data in that HTML too. Test both
the offline copy and the prepared website version after every change.
Preserve [shareable specimen URLs](review-style/README.md#linking-to-a-specimen),
including occurrence choices for repeated catalogue numbers. Keep the address
bar in sync with the record and test reopening links on both hosts.
Keep the small [links between reviews](review-style/README.md#links-between-reviews)
on individual specimen details. Build from the latest prepared companion page.
After staging your own review, run `review-style/check_review.py` for that
page. If it reports stale links in the companion, tell the owner which chat
needs to refresh. Leave the companion's preparation to that chat.

1. Finish and validate the standalone page first. Identify the current completed
   version from its own source and validation results. Preserve offline use and
   the original research. Leave private HTML, drafts, downloaded papers,
   databases, workbooks, logs, intermediate builds and archives out of the
   website. Keep the previous good website copy if validation fails.
2. Prepare **only your own page** in the local sibling `ericlaslo-website`
   checkout. Read its `AGENTS.md`, relevant README and QA guidance and check
   both working trees first. Use its single-page importer when available.
   Recheck shared files before editing them and preserve concurrent changes.
   For a sandbox boundary, request narrowly scoped access for local preparation.
3. Verify the actual hosted copy under `dist/`, links and required assets. Check
   the full web-only file selection locally against the publisher's explicit
   lists. Ordinary `publish --web-only` uses the prepared files. A standalone
   export or a path in a handoff alone leaves that step unfinished.
4. Report the page, version, local route, icon and checks in the originating
   chat. State whether the owner's command will include the update. If blocked,
   name the exact remaining integration and provide a focused Webpage handoff.
   Never describe an unverified page as ready.

Use local previews and intercepted analytics tests. Leave edits unstaged and
uncommitted. The owner runs publication. Do not use hosting credentials, start
an SFTP dry run, transfer files, deploy, or change live configuration.

## Routes and preparation

Check current paths and site code before use. The two taxonomy import commands run in the
website checkout. Run each literature conversion in its own project after
that project's validation. The full web-only command reads the prepared
pages in `dist/` and does not run any of these conversions.

| Project | Standalone output | Local website preparation |
| --- | --- | --- |
| AviList bird taxonomy | `AviList Taxonomy Review/review/index.html` | Check `validation.json` size and SHA-256. Run `python publish_webpage.py prepare --avilist` for `dist/research/avilist/index.html`. |
| Mammal taxonomy | `mammal-taxonomy-review/review/index.html` | Verify the latest completed batch against `cm-inputs`. Run `python publish_webpage.py prepare --mammals` for `dist/research/vp/mammals/index.html`. |
| Bird literature | `Carnegie-Birds-Audit/deliverables/Carnegie_Birds_Audit_2005-2026.html` | Use `scripts/prepare_birds.py` with the checked release, preview and `--apply`, then `--check` for `dist/research/literature/index.html`. Preserve study permalinks, year filters, ORNIS and Atlas links and study sitemap entries. |
| Paleo literature | `Carnegie-Paleo-Audit/deliverables/Carnegie_Paleo_Audit_2005-2026.html` in the Collection Analysis workspace | Keep the edition and validation checks in `scripts/website.py` current. Run it with `--local`, then `--check` for `dist/research/vp/literature/index.html`. Keep the mammal `#literature` view separate. |

Use the current output from the owning project. A copy supplied as another
project's reference is not the source of future updates. Preserve hosted
features when refreshing either literature review. Where no importer exists,
make the conversion repeatable in the owning project. Keep website-only
analytics, canonical and Open Graph metadata, relative navigation, contact,
licensing and the site's independence notice in the hosted copy. Verify the
embedded data and representative records against the standalone version.

## First release and icons

Choose a stable route. Register the page and required public assets in the
website's explicit web-only selection (`reader_files.py`, including
`RESEARCH_PAGES`), navigation, discovery, `dist/llms.txt`, analytics registry,
documentation and tests as applicable. Check links from the homepage, Research
directory and relevant collection overview. Verify the selected files include
the destination before its referring pages. Never publish by scanning a folder.

Invent a distinct subject for each new project. Use the correspondence
`museum-correspondence/website/correspondence/favicon.svg` as the Dippy
style reference. Draw a 32 × 32 SVG with a rounded rust tile (`#873b23`),
warm ivory (`#fff0d6`) linework and a recognizable, simple silhouette.
Keep the mammoth for mammal taxonomy and the selected dodo for AviList.
The literature reviews use a passenger pigeon for birds and a Triceratops for Paleo.
The AviList importer's legacy `flamingo.svg` filename currently contains the
dodo. Check the artwork before assigning or replacing an icon. Reuse the
project's icon for the standalone favicon, page header where present, hosted
favicon and directory cards. Embed it in the offline page. Verify at 16 and
32 pixels and refresh any changed cached reference.

Check both the domain-root and `/birds/` layouts on desktop and narrow mobile.
Test keyboard access, key filters, deep links and exports where present.
Confirm a repeat preparation preserves identical files and that unrelated
pages and private data stay out of the change. See [the Webpage handoff](WEBSITE_HANDOFF.md)
for the division of responsibilities and historical regression checks.
