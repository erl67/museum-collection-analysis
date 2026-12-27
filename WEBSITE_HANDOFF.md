# Prepare the bird and mammal reviews for publication

Please work in `ericlaslo-website` and prepare both updated pages locally for me to publish. Preserve other work. Leave changes unstaged and uncommitted. No upload, SFTP dry run, credentials or live analytics.

## Import both standalone files

Read the latest HTML from the sibling `../museum-collection-analysis/` checkout. Both destinations already belong to `RESEARCH_PAGES`. Keep their existing paths on both the domain root and the secondary `/birds/` host layout.

| Source under the analysis checkout | Website destination | Source bytes at reference release |
| --- | --- | ---: |
| [AviList Taxonomy Review/review/index.html](AviList%20Taxonomy%20Review/review/index.html) | `dist/avilist/index.html` | 8,011,987 |
| [mammal-taxonomy-review/review/index.html](mammal-taxonomy-review/review/index.html) | `dist/research/vp/mammals/index.html` | 4,441,376 (B018 baseline) |

The site now has importers for both pages. Run `python publish_webpage.py prepare --avilist` and `python publish_webpage.py prepare --mammals`. The bird source has changed since the previous import. Mammal work is continuing separately. Check the latest completed `validation_B*.json` and matching HTML before using the B018 baseline below. Recheck both sources before each full `prepare --web-only`. Refresh changed copies, flag missing or stale inputs, and skip byte-identical writes. Keep imports local. Only the two HTML files and required site assets belong in the release. Keep workbooks, databases, evidence files and research scripts in the analysis checkout.

- Verify the bird source against `AviList Taxonomy Review/validation.json` using `htmlSHA256` and `htmlBytes`. Both pages have a `cm-review` meta tag and a compressed `#payload` script. Expect `all-birds` or `all-mammals` and accept either script attribute order.
- Keep payloads byte-identical. Preserve both embedded icons, contact behavior and the complete three-sentence disclaimer in `footer#about` exactly as on the homepage. In hosted copies only, make the home and licensing links relative using `../` for birds and `../../../` for mammals. Inject the shared versioned `assets/analytics.js` once per page at the same relative depth. Retain the existing canonical AviList URL.
- Verify that the homepage, Research directory, `dist/llms.txt` and analytics descriptions cover the whole ORNIS collection. Use [flamingo.svg](AviList%20Taxonomy%20Review/flamingo.svg) on the two bird review cards. Replace only the old review Drive or Sheets links. Point Eggs, Fluids and Types to `/avilist/` with `#prep=eggs`, `#prep=fluids` and `#prep=types` using relative links.
- Verify the existing bird callbacks `avilist-guide-open`, `avilist-sources-open`, `avilist-holotypes-open` and `avilist-csv-download`. Keep mammal events working, update the shared cache version, and use intercepted analytics tests. Exclude query text, fragments, filters and record identifiers.

## Check before returning the upload list

Run `python publish_webpage.py prepare --web-only` last. Preview with `python preview.py`. Check navigation, mobile layout, keyboard focus, sliders, sources, CSV exports where offered and a second unchanged preparation.

- **Birds** — 207,377 records, 30,016 updates, 2,158 in Review and 485 Unresolved. Check `#research=skins465` for 465 skins, `#research=skinsplaced` for 404, `#research=skinsheld` for 61 and `#research=pendingreview` for 413 across other preparations. Verify `#research=subskins` shows 698, `#research=subresolved` 389, `#research=subopen` 281 and `#research=submono` 28. Check 534 Atlas Types, 520 holotypes, 755 ORNIS types and both Atlas links on `#record=E841`.
- **Bird recheck** — Verify `#research=skins141` shows 141 records. Under that filter choose Review for 61. Check `#research=skinnew` for 62, `#research=skinrecords` for 34 and `#research=skinnames` for 28. On P80156 check the link to P80155 and expand the earlier hold. Confirm P167002 says “Recorded name only”. The CSV now has 73 columns, including both hold reasons.
- **Latest bird review** — Check `#research=skins79` for 79 rows, `#research=skinlatest` for 18 proposed changes, `#research=deeprecords` for 11 and `#research=deepnames` for seven. Within the 18, Philippines should yield five and Columbiformes should narrow that to four. The three held filters `deeporigin`, `deepcheck` and `deeplimits` should show 27, 26 and eight. Verify the link from P171378 to S15204, both previous hold reasons on P35930 and the downloadable evidence fields. The standalone source passed the local importer in memory. Rebuild from source before preparing an upload.
- **Bird filters** — Choose Types and verify 304 Match, 169 Update, 60 Review and one Unresolved. Reset, choose Syntype first and confirm Types shows 13 of 40. Check counts after searching and adjusting the year slider. E841 belongs to both Eggs and Types and counts once in the results.
- **Mammals B018** — 66,463 records in 4,128 groups. Verify the new views because the previous copy has the same overall record count. Check `#reexamined` 71, `#openaccounts` 2, `#verdigre` 130, `#quarryjaws` 2 and `#quarrynames` 43. These are research proposals.

Return both preview URLs, source and prepared SHA-256 hashes, test results, and the exact proposed upload list. Identify unrelated pending files separately. Stop before publication.

### Source SHA-256 at handoff

Use these to identify this snapshot. Recheck current source bytes for later updates.

- Birds `593ca40921172969eb405d90a6f077fa946e9c6e96ba3d36b1aebb79686bc7cd`
- Mammals B018 `a7487501531b31d47841ec9c3957d8efd78dcafc3591a357af4796030c720dc8`
