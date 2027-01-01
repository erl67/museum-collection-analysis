# Collection Analysis

## Finish the website work in the chat that makes the page

Every chat creating or updating a public-facing HTML deliverable owns its local
website preparation, including on the first release. Complete it alongside the
research and tests, without a separate request. The owner's only publishing step
is `python publish_webpage.py publish --web-only` in the Webpage project.
This applies equally to future projects. A chat doing unrelated work has no
batch preparation duty.

Use [the shared review layout](review-style/README.md) when creating or
updating a review. Edit the source builder and its inputs. Literature reviews
are website-only. Follow the [split reader workflow](review-style/LITERATURE.md).
Keep each page and its own `reader/` assets together in its department route.
For taxonomy, continue to embed the shared styles, masthead, guide, contact,
footer, controls and register and test the standalone and website copies.
Preserve [shareable specimen URLs](review-style/README.md#linking-to-a-specimen),
including occurrence choices for repeated catalogue numbers. Keep the address
bar in sync with the record and test reopening links on both hosts.
Keep the small [links between reviews](review-style/README.md#links-between-reviews)
on individual specimen details. Build from the latest prepared companion page.
After staging your own review, run `review-style/check_review.py` for that
page. If it reports stale links in the companion, tell the owner which chat
needs to refresh. Leave the companion's preparation to that chat.

1. Finish and validate the local preview first. Identify the current completed
   version from its own source and validation results. Preserve taxonomy offline use and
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

## Large generated files

Avoid reading or printing entire generated HTML files, embedded datasets or
unbounded Git diffs. Inspect targeted sections and edit shared source templates
where possible. Verify data preservation programmatically. Compare the complete
reassembled public register with the approved release when changing the interface.

## Routes and preparation

Check current paths and site code before use. The two taxonomy import commands run in the
website checkout. Run each literature conversion in its own project after
that project's validation. The full web-only command reads the prepared
pages in `dist/` and does not run any of these conversions.

| Project | Local source or output | Local website preparation |
| --- | --- | --- |
| AviList bird taxonomy | `AviList Taxonomy Review/review/index.html` | Check `validation.json` size and SHA-256. Run `python publish_webpage.py prepare --avilist` for `dist/research/avilist/index.html`. |
| Mammal taxonomy | `mammal-taxonomy-review/review/index.html` | Verify the latest completed batch against `cm-inputs`. Run `python publish_webpage.py prepare --mammals` for `dist/research/vp/mammals/index.html`. |
| Bird literature | Carnegie-Birds-Audit | Preview with `python -B scripts/prepare_birds.py`, then use `--apply` and `--check` for `dist/research/literature/`. Verify ORNIS coverage. |
| Herpetology literature | Carnegie-Herps-Audit | Preview with `python -B scripts/website.py`, then use `--apply` and `--check` for `dist/research/herps/literature/`. |
| Paleo literature | Carnegie-Paleo-Audit | Keep edition and validation checks current. Preview with `python -B scripts/website.py`, then use `--local` and `--check` for `dist/research/vp/literature/`. Keep mammal `#literature` separate. |

Use the current output from the owning project. A copy supplied as another
project's reference is not the source of future updates. Preserve hosted
features when refreshing any literature review. Where no importer exists,
make the conversion repeatable in the owning project. Keep website-only
analytics, canonical and Open Graph metadata, relative navigation, contact,
licensing and the site's independence notice in the hosted copy. Verify the
public data and representative records against the approved source.

## Review storage and Git

The three literature projects live side by side in this checkout. Use
`Carnegie-Paleo-Audit/` here for VP. Read its local README and CHECKPOINT
before research. The former Collection Analysis folder has no working copy.
Run each project's commands from its own folder. A fresh checkout lacks the
private archives and cannot reproduce a complete research release on its own.

### Git checks for every new project and release

The originating chat owns these checks from project setup through every
reader update. Apply them without waiting for a separate request.

1. Before collecting data, check the root and project `.gitignore` files.
   Put private inputs, downloaded papers, drafts, databases, working
   spreadsheets, logs, caches, exports and checkpoints in ignored folders
   such as `private/` or `.work/`. Add exclusions before writing new material.
   For mixed projects, ignore the project contents by default and allow only
   reviewed public files by name. Keep private data out of embedded HTML,
   public scripts and the website too.
2. At each build, check the size of each generated HTML reader intended for
   Git. At **1 MiB (1,048,576 bytes) or larger**, add its exact repository-relative
   path with `-diff` to the root `.gitattributes` in each repository that tracks
   it. Check any standalone reader here and the prepared `dist/` copy in
   `ericlaslo-website` separately. Cover first releases, renamed files and
   readers that grow past the threshold. Quote paths containing spaces.
   Preserve existing text and line-ending settings. Keep normal diffs for
   templates, handwritten pages and code. Never use a blanket HTML rule.
   Leave local-only readers ignored. `-diff` provides no privacy protection.
3. Verify each large public path with `git check-attr diff text eol -- "<path>"`
   and expect `diff: unset`. Check private paths with
   `git check-ignore -v -- "<path>"` and confirm `git ls-files -- "<path>"`
   lists no private files. Review `git status --short --untracked-files=all`
   and `git diff --cached --name-status` in each affected repository. Report
   unexpected tracked private files to the owner. Ignore rules cannot untrack
   them. Preserve existing work and leave changes unstaged and uncommitted.

Keep the AviList review workbooks visible to Git, including future public
workbooks. Keep mammal workbooks and database snapshots local and preserve
the tracked mammal specimen CSV. The Paleo allowlist covers its ignore file,
[public note](Carnegie-Paleo-Audit/PUBLIC.md) and two public reader scripts
only. Preserve both Paleo ignore rules and historical checkpoints. Never
force-add research material or clean ignored files from this checkout.

## Literature studies

For every current and future department follow the [study indexing standard](review-style/README.md#study-indexing).
Keep existing IDs and ?study= links. Build the shared inline bibliography and metadata.
Make the bibliography readable without JavaScript. Register the route and sitemap
group in Webpage and have the
single-page importer verify the complete partition set and master references.
Never promote a queue, lead, draft or rejected item for search. Run the shared check,
the website study tests and the intercepted browser suite before reporting readiness.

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
The literature reviews use a passenger pigeon for Birds, a snake for Herpetology
and a Triceratops for Paleo.
The AviList importer's legacy `flamingo.svg` filename currently contains the
dodo. Check the artwork before assigning or replacing an icon. Reuse the
project's icon for the standalone favicon, page header where present, hosted
favicon and directory cards. Embed it in any offline page. Verify at 16 and
32 pixels and refresh any changed cached reference.

Check both the domain-root and `/birds/` layouts on desktop and narrow mobile.
Test keyboard access, key filters, deep links and exports where present.
Confirm a repeat preparation preserves identical files and that unrelated
pages and private data stay out of the change. See [the Webpage handoff](WEBSITE_HANDOFF.md)
for the division of responsibilities and historical regression checks.
