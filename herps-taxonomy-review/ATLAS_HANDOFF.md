# Atlas handoff · Herps specimen cards

Add **Taxonomy review** to the existing Specimen reviews line at the bottom of each matching Herps info card, in the same position and style as Birds and Paleontology. Open the exact specimen in the prepared Herpetology taxonomy review. This is a request for the Atlas project. No Atlas source or build was changed here.

## Source and matching

- Read the sibling website’s `dist/research/herps/taxonomy/index.html` with `importer/reviews.py::embedded_data`. This is the prepared page. The public route is `research/herps/taxonomy`. Use the current prepared edition each time.
- Add a `herpsTaxonomy` entry to `REVIEWS`. Map the embedded `keys` entries `gbif` and `cat` to their positions in `rows`. Include every row, including unreviewed, transferred, undated and unmapped specimens. The current register has 170,040 rows and 170,040 distinct pairs. Do not index just `notes`, proposals or type specimens.
- Use the existing occurrence runs or equivalent exact matching. Keep each complete catalogue string as supplied, including letters, case and zeros. The VP normalization and validation rules would damage or reject Herps identifiers. Match only within `collection === 'Herps'` and require BOTH the occurrence ID from `record.gbif` and literal `record.id` to agree on one row. Suppress the link for a missing, malformed or mismatched pair. Store only the lookup and path in the catalogue bundle. Keep the other four indexes intact.
- In `site/app.js::reviewLinks`, extend the current Birds/Paleontology guard and route selection. Use the existing `nav.review-links`, keyboard handling and analytics event with no specimen identifiers or queries in analytics. The `member` chosen on the card determines the link. No extra card button or new artwork is needed. The Herps literature audit is separately owned.

## What was tested

On 28 December 2026 the Atlas loader read the H021 hosted payload. Every pair matched the current chunk for its layer. The 166,191 mapped and 3,849 unmapped records are all eligible. There are 11,878 catalogue values containing non-digits. The VP-style consecutive occurrence representation would produce 163,488 runs. The example branch below was tested in memory with Atlas’s own `reviewRun` function. It produced 170,040 exact destinations and rejected all 170,040 altered catalogue strings plus the mismatched and missing-ID examples. The standalone test lookup was 856,690 bytes with gzip. Check load time on both editions if reusing that representation. This test did not install the branch in Atlas. These totals are a test baseline, not a permanent inclusion list.

## Suggested change for the Atlas chat

Use the same run representation and `reviewRun` search if convenient. Factor the existing run construction out of `paleo_index` after its VP-specific normalization and validation. The Herps adapter can supply a checked mapping of integer occurrence to literal catalogue string. Fail the build on a duplicate occurrence, an empty key or a non-string catalogue. Keep the review route in the existing registry.

```python
'herpsTaxonomy': ('research/herps/taxonomy', herps_taxonomy),
```

The Herps branch can return early in `reviewLinks`, before the Birds/VP-only guard. This also prevents either existing literature lookup from falling through to Herps. This example assumes the same runs format.

```js
if (collection === 'Herps') {
  const review = reviews.herpsTaxonomy;
  const id = record.id;
  const gbif = String(record.gbif ?? '');
  if (!review || typeof id !== 'string' || !id || !/^[1-9][0-9]{0,14}$/.test(gbif)) return links;
  const key = Number(gbif);
  const run = reviewRun(review.runs, key);
  if (run && run[1 + key - run[0]] === id) {
    const query = new URLSearchParams({record: id, gbif});
    links.push(['Taxonomy review', '../' + review.path + '/?' + query]);
  }
  return links;
}
```

## Direction and acceptance checks

The specimen review accepts `?record=<literal catalogue>&gbif=<matching occurrence>`. Build it with URLSearchParams in the same relative site layout as the other review links. **Only the destination review uses that pair.** Returning from the reader via the globe uses `/atlas/herps?layer=...&record=...` without a GBIF parameter. Preserve the site prefix in both directions.

| Starting Atlas layer | Expected review URL under the site root |
| --- | --- |
| herps-types | `research/herps/taxonomy/?record=3312&gbif=785967935` |
| herps-syntypes-paratypes | `research/herps/taxonomy/?record=P1772&gbif=786176907` |
| herps-syntypes-paratypes | `research/herps/taxonomy/?record=3283&gbif=785967623` |
| herps-alcohol | `research/herps/taxonomy/?record=157606&gbif=1143471717` |
| herps-skeleton, unmapped | `research/herps/taxonomy/?record=157098&gbif=1143472177` |
| herps-types, disputed role | `research/herps/taxonomy/?record=R198&gbif=786178940` |

For example, test `https://cmbirds.org/research/herps/taxonomy/?record=P1772&gbif=786176907` and `https://ericlaslo.com/birds/research/herps/taxonomy/?record=P1772&gbif=786176907` with local interception. Reopen and follow the globe back to P1772 on the correct layer. Reject 1772 with the same ID, P1772 with the ID for 3283, and a matching number from another collection. A documented disagreement about type status never changes the source layer.

## Local QA

Check the current Atlas instructions. The existing `atlas.py::stage_reader_catalogues` builds the compressed reader catalogue through `stage_reviews`. Refresh the Atlas interface and the packaged lookup together for each maintained edition. Preserve occurrence chunks, geographical data and layer assignments. Do not edit a hashed cache file by hand. Extend `tests/analytics.cjs` and the card checks. Verify the active manifest and all 12 layers against the prepared payload, with the 17 samples in `herps-taxonomy-review/scripts/check_atlas.cjs` as round-trip cases. Check both host layouts on desktop and mobile with external traffic blocked and regress Birds and Paleo. Keep all work local for owner review. No upload or publication requested.
