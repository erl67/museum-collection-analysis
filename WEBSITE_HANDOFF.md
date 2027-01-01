# Webpage handoff for Collection Analysis

## Message for the Webpage project

Collection Analysis now handles local website preparation in the chat that
creates or updates each public HTML page. This covers bird and mammal taxonomy,
Birds, Herpetology and Paleo literature, and future projects. Each chat is responsible for
its own validated copy in `ericlaslo-website/dist/`, its icon, links, web-only
registration and local checks. Each new project gets its own Dippy-style icon.

The working VP literature project is `museum-collection-analysis/Carnegie-Paleo-Audit/`.
Run its commands from that local directory. Its public reader, URLs, sitemap
and publisher selection are independent of the research folder's location.
Use `python -B scripts/website.py --check` to compare without writing. For
a new reader preview without flags, validate, then use `--local` and `--check`. Keep the
private project files out of the website checkout.

Use the [shared layout](review-style/README.md) and [literature workflow](review-style/LITERATURE.md).
Each literature page ships with its own `reader/` folder. Webpage selects the
fixed public files from `literature_files.py` before the page. Keep bird
literature at `/research/literature/` and Paleo literature at `/research/vp/literature/`.
Both now cover 2005–2026. The passenger pigeon belongs to bird literature,
the Triceratops to Paleo, the dodo to AviList and the mammoth to mammal taxonomy.
The homepage Research heading links to `./research/`. Keep one primary link per
review on the homepage. Show the AviList Eggs, Fluids and Types shortcuts only
on the Research directory page. The bird taxonomy reader lives at
`research/avilist/` and mammal taxonomy at `research/vp/mammals/` on both sites.

Follow the [study indexing standard](review-style/README.md#study-indexing).
The Herpetology reader uses `/research/herps/literature/` and the snake.
Preserve every existing study link, including VP's mixed identifiers. Each
department owns its bibliography, prepared HTML and local study map checks.
The owner’s ordinary full web-only publication refreshes all partitions.

Keep the query string when linking to reviews. They accept
[`?record=` specimen links](review-style/README.md#linking-to-a-specimen)
on both hosts. Use the full bird prefix, or the VP number and the GBIF
occurrence key for a repeated number. The readers handle lookup locally.
Use the existing page and study sitemaps. No per-specimen files are required.

Please keep `python publish_webpage.py publish --web-only` working directly
from those prepared files. I run that command myself. No routine source search,
batch reimport, extra command or per-update handoff is needed from Webpage.
Keep the single-page preparation commands available to Collection Analysis.
Preserve the existing public routes and unrelated work. Leave changes local,
unstaged and uncommitted. No upload, SFTP dry run or use of hosting credentials.

## Reference for Collection Analysis chats

Follow [the project instructions](AGENTS.md) for current routes, preparation
and checks. These instructions assign responsibility. They do not certify that
any particular release has been prepared. Record readiness in the originating
chat. Use the historical examples below only for the versions they describe.

### Taxonomy review examples

| Source under the analysis checkout | Website destination | Source bytes at reference release |
| --- | --- | ---: |
| [AviList Taxonomy Review/review/index.html](AviList%20Taxonomy%20Review/review/index.html) | `dist/research/avilist/index.html` | 8,280,600 |
| [mammal-taxonomy-review/review/index.html](mammal-taxonomy-review/review/index.html) | `dist/research/vp/mammals/index.html` | 4,441,376 (B018 baseline) |

Use the current validation for your own page. The mammal B018 example is a
historical baseline. Later batches can have identical record counts.

- Verify the bird source against `AviList Taxonomy Review/validation.json` using `htmlSHA256` and `htmlBytes`. Both pages have a `cm-review` meta tag and a compressed `#payload` script. Expect `all-birds` or `all-mammals` and accept either script attribute order.
- Keep payloads byte-identical. Preserve both embedded icons, contact behavior and the complete three-sentence disclaimer in `footer#about` exactly as on the homepage. In hosted copies only, make the home and licensing links relative using `../` for birds and `../../../` for mammals. Inject the shared versioned `assets/analytics.js` once per page at the same relative depth. Retain the existing canonical AviList URL.
- Verify that the homepage, Research directory, `dist/llms.txt` and analytics descriptions cover the whole ORNIS collection. Use the [full dodo skeleton](AviList%20Taxonomy%20Review/favicon-options/dodo-mount.svg) on both bird review cards. The existing importer still reads `flamingo.svg`. That compatibility file contains the selected dodo, identical to the two embedded images. Include the updated `assets/flamingo.svg` in the upload and refresh any cached card icons. Keep the [passenger pigeon](AviList%20Taxonomy%20Review/favicon-options/pigeon-mount.svg) on the bird literature review. Replace only the old review Drive or Sheets links. Point Eggs, Fluids and Types to `/research/avilist/` with `#prep=eggs`, `#prep=fluids` and `#prep=types` using relative links.
- Verify the existing bird callbacks `avilist-guide-open`, `avilist-sources-open`, `avilist-holotypes-open` and `avilist-csv-download`. Keep mammal events working, update the shared cache version, and use intercepted analytics tests. Exclude query text, fragments, filters and record identifiers.

### Regression checks by version

Preview with `python preview.py`. Check navigation, mobile layout, keyboard
focus, sliders, sources, CSV exports where offered and a second unchanged
preparation of your own page.

- **Birds** — 206,753 named entries by default, 30,614 updates, 1,548 in Review and 93 Unresolved. Include all entries for 207,377 and 485 Unresolved. Check `#research=skins465` for 465 skins, `#research=skinsplaced` for 438, `#research=skinsheld` for 27 and `#research=pendingreview` for 114 across other preparations. Verify `#research=subskins` shows 698, `#research=subresolved` 534, `#research=subopen` 136 and `#research=submono` 28. Check 534 Atlas Types, 520 holotypes, 755 ORNIS types and both Atlas links on `#record=E841`.
- **Bird recheck** — Verify `#research=skins141` shows 141 records. Under that filter choose Review for 27. Check `#research=skinnew` for 62, `#research=skinrecords` for 34 and `#research=skinnames` for 28. On P80156 check the link to P80155 and expand the earlier hold. Confirm P167002 says “Recorded name only”. The CSV now has 121 columns, including earlier hold reasons, the date note and all proposed change levels.
- **Previous bird review** — Check `#research=skins79` for 79 rows, `#research=skinlatest` for 18 proposed changes, `#research=deeprecords` for 11 and `#research=deepnames` for seven. Within the 18, Philippines should yield five and Columbiformes should narrow that to four. Check `deeporigin` for 21 and `deepcheck` for six. The empty population limits option is hidden. Verify the link from P171378 to S15204, both previous hold reasons on P35930 and the downloadable evidence fields.
- **Review of 61 birds** — Check `#research=skins61` for 61, `#research=placed61` for 12, `#research=records61` for ten and `#research=names61` for two. P138382 should cite Parkes’s Leyte study. P104391 should propose *andersoni* and link to P104390.
- **Review of 49 birds** — Check `#research=skins49` for 49, `#research=placed49` for ten, `#research=records49` for six and `#research=names49` for four. Of the ten proposals, five are from Mexico, including three based on population evidence. Verify P81967 shows Genus and Subspecies, P140392 retains its paratopotype entry and P166997 links to A4506. Check the cached dodo version `v=d26f07f1` on both cards.
- **Review of 39 birds** — Check `#research=skins39` for 39, `#research=placed39` for four, `#research=records39` and `#research=names39` for two each. `#research=partial39` selects two plovers still in Review. In **More filters → Catalogue entries**, check 392 Unknown and 232 No specimen. Reset and verify the first three selectable years are 1842, 1845 and 1859. S2067 is undated with the ORNIS year in its note.
- **Review of 35 birds** — Check `#research=skins35` for 35, `#research=placed35` for six, `#research=records35` for four and `#research=names35` for two. Subspecies plus Mexico should leave P122881. P127212 should link to AviList 1099. P108113 should retain the cerritus topotype annotation.
- **Consolidated bird records** — Check 206,753 visible records in 13,764 comparisons. Updates has 30,614 records in 3,002 comparisons. Review has 1,548 records in 413 comparisons. On P25907 choose **All records under this ORNIS name**. The group has 50 catalogue numbers, a single family change and 50 CSV rows. Open one number and verify its own record link. Turning off **Consolidate records** should show 50 rows with the same filter. P127402 and P127404 keep separate explanations.
- **Latest bird review** — `#research=nonmixed` selects 481 records in 203 comparisons. `#research=ranked` shows 339 rechecks and `#research=rankedplaced` shows 79 proposals in 42 comparisons. Check `#research=rankedheld` for 260, `#research=rankedslips` for 22, P117452 for the Texas series, P39489 for the Cuban cormorants and E708 for the field number discrepancy. `#research=followup` selects 401 rechecks. `#research=followplaced` shows 123 proposals in 73 comparisons and `#research=followheld` 278 held in that round, 259 still open. Check P14993, P86213, P131864, S6603, P19403 and S15390. The earlier `#research=priority` shows all 554 checks, `#research=priorityplaced` the 199 proposals in 49 comparisons and `#research=priorityheld` the other 355. Check `#research=prioritydirect` for 25, `#research=prioritynames` for 34, `#research=priorityseries` for 13 and `#research=prioritypop` for 127. Verify P166242, E2864, P123187 and the shared T-12297 on P168450 and S12186.
- **Earlier large bird groups** — `#research=largest` selects 605 records across 29 starting groups. `#research=largeten` shows 479. `#research=largeplaced` shows 175, including 163 updates and 12 matches. `#research=largepop` shows 90 conditional placements, `#research=largecards` 41 based on egg slips, `#research=largenames` 16 recorded-name mappings and `#research=largemono` 28 monotypic placements. `#research=largeheld` selects the original 430 holds, including 62 now placed. Verify E7957 and N046, P71504 and 0729, Peterson’s series for P162463 and the two cross-referenced preparations of the Eighty Four bird (P154589 and S9770).
- **Previous bird review** — `#research=skins27` selects 27 held skins. `#research=partial27` selects four with subspecies open and `#research=species27` selects 23 with species open. `#research=transfer27`, `#research=missing27` and `#research=blank27` select 15, six and six. Check P130721 for the Aldrich comparison, P10149 for Buffalo O10145 and P1806 for Santa Cruz Island.
- **Previous bird review** — `#research=skins29` selects 29, `#research=placed29` selects P127402 and P127404, and `#research=lakejays` selects seven. Check Pitelka p. 397 and AviList 1099. P127286 and P127376 show the earlier Woodhouse’s proposal when expanded. P94931 links to Field Museum 402001.
- **Change levels** — Check common names and changed values on P165502, A39 and P4708, then the rightmost column, click to sort both ways and verify the Proposed change dropdown. In the full collection expect Order 978, Family 8,406, Genus 11,042, Species 8,568 and Subspecies 5,815. Within Types expect 0, 59, 37, 38 and 69 respectively. Count each rank separately. P171378 should show both Species and Subspecies. Verify the dodo at tab size, in the page header and on both cards.
- **Bird filters** — Choose Types and verify 304 Match, 169 Update, 60 Review and one Unresolved. Reset, choose Syntype first and confirm Types shows 13 of 40. Check counts after searching and adjusting the year slider. E841 belongs to both Eggs and Types and counts once in the results.
- **Mammals B018** — 66,463 records in 4,128 groups. Verify the new views because the previous copy has the same overall record count. Check `#reexamined` 71, `#openaccounts` 2, `#verdigre` 130, `#quarryjaws` 2 and `#quarrynames` 43. These are research proposals.

### Source SHA-256 at the reference releases

Use these to identify this snapshot. Recheck current source bytes for later updates.

- Birds `c42b20aef465ba6f153131b582258f45222604bb60988879107e227c86655fd6`
- Mammals B018 `a7487501531b31d47841ec9c3957d8efd78dcafc3591a357af4796030c720dc8`
