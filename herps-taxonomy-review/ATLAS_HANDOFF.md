# Herps Atlas card links · H036

The local Atlas now emits catalogue-only **Taxonomy Review** links for Herps. The H021 change request has been implemented in Atlas. H022 verified the first round trip. H028 and H029 expand the regression cases using both local readers. No Atlas files were changed by the taxonomy project. Publication remains with the owner.

## Address and identity

In `site/app.js`, `reviewLinks` checks the exact occurrence and catalogue pair internally. The public address contains the full catalogue string only. Retain prefixes, zeros, the collection guard and the negative identity checks. Do not change the handling of repeated numbers in other collections.

- [CM 1727 under the site prefix](https://ericlaslo.com/birds/research/herps/taxonomy/?record=1727)
- [CM P1772 at the domain root](https://cmbirds.org/research/herps/taxonomy/?record=P1772)

The review’s globe returns to the Herps layer and the same record. For example, `atlas/herps?layer=herps-syntypes-paratypes&record=P1772` preserves the syntype context. The shared layer contains 22 syntypes and 1,822 paratypes. The 152 holotypes use `herps-types`. The assigned review icon remains the turtle. The globe uses the Atlas artwork.

## Local verification

The prepared reader is `ericlaslo-website/dist/research/herps/taxonomy/index.html`. It still has 170,040 unique catalogue strings. All pairs match the local Atlas data. The 1,996 original type flags continue to control the type layers. The documentary finding for CM 11607 records a historical holotype. Both Carnegie exports leave the flag blank and the original material category remains `herps-other`.

Run `node scripts/check_atlas.cjs` from the taxonomy project before preparing the page and `node scripts/check_atlas.cjs --hosted` afterwards. Each local, intercepted check covers all 12 Herps layers, 27 specimens on each of two host layouts. H028 added the P2039 exchange, the skull CM 39664 and CM 11607. H029 added CM 9510, S7454, 7822, 145770, 92651 and S7865. CM 9510 retains the original other layer despite evidence of its later paratype status as FMNH 25007. Inspect the **raw card link** because the reader also accepts matching older bookmarks and cleans the address. The hosted check verifies 54 return addresses and follows the card links for CM 1727, P1772, the unmapped skeleton 157098, CM 11607, CM 9510 and CM S7454 on each layout. It verifies the reopened occurrence and the globe destination. The CM 11607 check also requires both the original unflagged status and the historical holotype finding. The CM 9510 check compares the original blank flag with the Chicago paratype evidence. The S7454 check verifies the Smithsonian number and the link to CM 7822.

H030–H036 retained the exact set of 170,040 occurrence and catalogue pairs and passed the same checks. The H036 receipts are in `private/H036/atlas-offline.json` and `private/H036/atlas-links.json`. The turtle and globe artwork remain unchanged. CM 36155 has a published paratype designation with blank original flags. The MCZ ledger and recipient type records also document S7986 and S7987 as paratypes under the Harvard numbers R-39735 and R-39736. Both CM type flags were blank. Preserve the source layer. No new Atlas build is required for the documentary finding.

The Atlas owner maintains the separate Atlas editions and lookup generation. Keep the Herps lookup in `importer/reviews.py` tied to the prepared reader when future record coverage changes. Taxonomy and literature matching also uses exact occurrence and catalogue pairs internally.
