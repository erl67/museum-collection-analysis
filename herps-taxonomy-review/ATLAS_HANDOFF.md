# Herps Atlas card links · H022

The local Atlas now emits catalogue-only **Taxonomy Review** links for Herps. The H021 change request has been implemented in Atlas. H022 verifies the result with the prepared review. No Atlas files were changed by the taxonomy project. Publication remains with the owner.

## Address and identity

In `site/app.js`, `reviewLinks` checks the exact occurrence and catalogue pair internally. The public address contains the full catalogue string only. Retain prefixes, zeros, the collection guard and the negative identity checks. Do not change the handling of repeated numbers in other collections.

- [CM 1727 under the site prefix](https://ericlaslo.com/birds/research/herps/taxonomy/?record=1727)
- [CM P1772 at the domain root](https://cmbirds.org/research/herps/taxonomy/?record=P1772)

The review’s globe returns to the Herps layer and the same record. For example, `atlas/herps?layer=herps-syntypes-paratypes&record=P1772` preserves the syntype context. The shared layer contains 22 syntypes and 1,822 paratypes. The 152 holotypes use `herps-types`. The assigned review icon remains the turtle. The globe uses the Atlas artwork.

## Local verification

The prepared reader is `ericlaslo-website/dist/research/herps/taxonomy/index.html`. It still has 170,040 unique catalogue strings. All pairs match the local Atlas data. H022 changes assessments without adding or removing records.

Run `node scripts/check_atlas.cjs --hosted` from the taxonomy project after preparing the page. The local, intercepted check covers all 12 Herps layers, 18 specimens on each of two host layouts. Inspect the **raw card link** because the reader also accepts matching older bookmarks and cleans the address. The test follows the card link for CM 1727, P1772 and the unmapped skeleton 157098 on each layout, then verifies the reopened occurrence and the globe destination.

The Atlas owner maintains the separate Atlas editions and lookup generation. Keep the Herps lookup in `importer/reviews.py` tied to the prepared reader when future record coverage changes. Taxonomy and literature matching also uses exact occurrence and catalogue pairs internally.
