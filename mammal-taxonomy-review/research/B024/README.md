# Family review · 27 December 2026 UTC

[Open the 784 records](../../review/index.html#familyreview) · [Excel workbook](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review_B024.xlsx) · [SQLite evidence](CMVP-B024-evidence.sqlite) · [Workbook checks](../../validation_B024.json) · [Atlas checks](../../review_links_validation.json)

## What was reviewed

The earlier proposed scientific name repeated the family already recorded for 66 identification groups. The selection requires a nonempty recorded family, the same name ignoring case and an earlier status of Needs review (58 groups, 772 records) or Unresolved (8 groups, 12 records). All 784 original records are retained. A record can contain a lot of bones. The totals count records.

Each group has an explanation, evidence limits and a next check. Thirteen groups involve name history, 22 need a label check, 25 need an anatomical comparison and six have published catalogue numbers. **No group has a new proposed name.** The new findings concern individual records only.

| Finding in the reader | Records | What the evidence supports |
| --- | ---: | --- |
| Name proposal | 3 | A published identification of this particular heel bone |
| Numbered evidence | 33 | A printed number or range, with no new name proposed |
| Conflicting evidence | 8 | The number occurs in print but some details disagree |
| Cast lead | 2 | A possible model to compare with the cast |
| Follow-up | 25 | A specific question about this entry |
| Group evidence | 713 | A comparison for the shared identification only |
| **Total** | **784** | **All decisions pending** |

The first three rows include 27 individually cited numbers and 17 records in a published range. The other 740 records have no secure numbered citation in this review. We used catalogues and publications. No fossil or physical label was examined. Some sources provide only an abstract, index, name history or regional comparison. These cannot establish the identity of an individual specimen.

## Three rhinoceros records

CM 26 is an isolated lower molar and CM 30 an isolated upper molar. Both labels give the South Dakota Badlands, late Eocene and a questioned Chadronian age. Nothing in the entries links the teeth to one animal. CM 12017 is a separate Oligocene White River skull from the Bayet collection, missing the snout.

All three already give Rhinocerotidae. The original spelling *Aceratherium occidentalis* is preserved. [Schultz (2009), PDF pp. 4 and 37](https://rhinoresourcecenter.com/wp-content/uploads/2011/03/1299745873.pdf#page=37) traces the historical use of *Rhinoceros occidentalis*, *Aceratherium occidentale* and *Subhyracodon occidentalis*. The front teeth help distinguish *Subhyracodon* from *Trigonias*. These descriptions lack that evidence. Check each molar's position, wear and crown features against dated material. Compare the surviving skull independently. **No replacement is proposed for these three.**

## Three proposals awaiting decisions

| CM | Proposed identification | Evidence and limit |
| --- | --- | --- |
| 34803 | *Omomys* sp. | [Tornow (2005), Appendix A](https://www.academia.edu/33076255/PHYLOGENETIC_SYSTEMATICS_OF_THE_EOCENE_PRIMATE_SUPERFAMILY_OMOMYOIDEA_AN_INVESTIGATION_USING_DENTAL_AND_POSTCRANIAL_DATA) lists the distal part of a right heel bone. Verify the side and extent. The account gives no species. |
| 34804 | *Hemiacodon gracilis* | [Gebo et al. (2012), fossil sample appendix](https://doi.org/10.1016/j.jhevol.2012.03.010) lists this calcaneus. The catalogue places it at Divide. |
| 34805 | *Hemiacodon gracilis* | [The same appendix](https://doi.org/10.1016/j.jhevol.2012.03.010) separately lists this calcaneus. The catalogue places it at Sage Creek. |

The family stays Omomyidae. Verify each label and bone before adoption. The literature documents use of these names, without a new examination here. No inference extends to the other 31 records in the group. CM 34806 shares a site with CM 34805 but lacks its own match. Earlier opinions on six Badwater teeth remain separate.

## Other findings worth checking

- **Conflicts.** CM 15799 and 9580 have tooth-position differences. CM 29005 needs an institution check. CM 38682 and 91654 have different published assignments. Compare CM 38674 with CM 38647 for a possible number transposition. For CM 91674 and 91677 the catalogue says upper teeth and [Korth (2017), p. 63](https://rivp-paludicola.org/wp-content/uploads/2019/11/11-2-korth-2017.pdf#page=13) lists lower teeth. Keep the identifications open until the specimens can be checked.
- **Cast sources.** Compare CM 3001 with AMNH 12933 and CM 3000 with AMNH 7333. [Peterson (1920), figs. 8 and 12 and plate LIX](https://www.biodiversitylibrary.org/part/234838) describes the potential originals. Look for mould numbers, transfer entries and matching damage. Neither is confirmed. These are additional to the [six earlier comparisons](../B023/README.md).
- **Robinson Cave.** [Guilday et al. (1969), p. 48](https://palaeovertebrata.com/articles/send-file-article/31/published_article#page=24) covers CM 8355–8371 under *Plecotus*. The catalogue accounts for nine left and eleven right upper jaws, 131 left and 124 right lower jaws. Count 41 additional fragments separately. The publication did not distinguish the species.
- **Trout Cave.** The 129 vole entries comprise 18 first, 68 second and 43 third upper molars. [Pfaff (1990)](https://doi.org/10.5962/p.330562) used first lower molars. The site list alone cannot identify these teeth.
- **Anceney.** [Sutton and Korth (1995)](https://zenodo.org/records/13677849) use more than one museum prefix. A KU specimen with the same digits cannot establish a CM match.

## Decisions and keys

In **Family Review**, D decides only the group evidence note and E holds comments. G–I give the finding, limits and next check. Q–S and W–Y give sources and locations. T–V retain the identification, group check and earlier group opinion IDs.

In **Family Specimens**, filter C to Name proposal for the three name decisions in rows 272–274. D and E work independently of the group. F identifies the decision scope. G–H give the rank and name. I–M explain the evidence and source. T–Y hold identifiers and any earlier individual opinion. Catalogue numbers open the Atlas. **Summary** rows 346–369 distinguish the 66 group notes, 781 specimen notes and three name proposals. No decision in this review changes any of the 11 earlier individual opinions or writes to the original catalogue.

The [group export](group_checks.csv) and [specimen export](specimen_checks.csv) reproduce the SQLite tables and review view. Join by `CMI-…` (gid) and `CMVP-…` (sid). Use `FG-…` and `FS-…` as separate decision keys. Keep `op` and `prior` as links to earlier opinions. Preserve the original occurrence ID separately from the catalogue number. The database links the [66 checks](groups.json) through group_sources to [source citations and page references](references.json). [Specimen details](specimen_checks.json) contains 71 individual entries. The other 713 inherit their group explanation. Use Pending, Approved, Declined or Deferred in D. Reconcile any edited decision copies before a future rebuild.

## Reproducing the checks

From the mammal review directory, use the existing project Python and Node environments. The reader also reads the sibling Atlas and the prepared literature review at build time. It needs neither checkout when opened offline.

~~~powershell
python scripts/research_b024.py --verify
python scripts/workbook_b024.py verify
python scripts/specimen_review.py --verify
python scripts/workbook_b024.py crosscheck
node scripts/check_specimen_review.mjs
~~~

For a fresh build without an existing decision workbook, run `python scripts/research_b024.py`, `python scripts/workbook_b024.py prepare`, `node --max-old-space-size=8192 scripts/workbook.mjs b024 --current-previews`, `python scripts/workbook_b024.py assemble` and `python scripts/specimen_review.py` in that order. The verified prior workbook and evidence inputs must be present. The original Specimens worksheet and its historical links are preserved byte for byte. All other prior data and decision sheets retain their values and formulas. Summary labels distinguish historical links from current ones.

For a reader update only, rebuild and verify the page, then run `python publish_webpage.py prepare --mammals` in the sibling website checkout. In the mammal project, run the following checks. The first command updates only the local presentation report.

~~~powershell
python scripts/check_mammal_links.py --report
python -B ../review-style/check_review.py mammals review/index.html
node scripts/check_atlas_roundtrip.mjs
~~~

**Atlas Links** contains the 19 updated destinations across 12 shared catalogue numbers. Eighteen replace former GBIF fallbacks. The other link specifies the CM 1159 holotype. The importer keeps the catalogue embedded, with relative links on either website and absolute Atlas links when opened locally. Review URLs use `?record=` and a GBIF ID where needed. All tests use local files. The owner controls publication.

## Local release checks

Both pages embed identical data. Against the previous reader, all original values agree except the 18 restored layers and URLs and the additional CM 1159 holotype URL. The family findings are stored separately. All 66,463 destinations agree with the local 84,309-card Paleo Atlas by catalogue number and GBIF ID, including all 352 entries with letter suffixes. The museum occurrence ID is an independent field. For example, the CM 1159 holotype has a museum ID ending in 41159. The check reads that ID directly from the source database.

All 84 round trips passed using actual local Atlas cards. Each of the 18 restored records, the other CM 1159, CM 136 A and CM 37 opened its own review and returned to the correct card on desktop and phone layouts for both hosts. The literature link for CM 1159 appeared only on occurrence 1271968507. The guide, time slider, filters, sort controls, share links, historical links, mammoth artwork, directory entries and offline analytics safeguards passed. A second local preparation kept the same timestamp and checksum. The normal web-only list includes only the prepared mammal HTML from this project. No upload or live test was performed.

| File | SHA-256 |
| --- | --- |
| Standalone | `1bb68be64bf40092ce2e17522a479fc343ec85e35fbc4d80974c992cdaaf884d` |
| Website | `b23dccb2040f041f10913050b3dd941d0e6dae405c26895a2adc7a3aeda73c73` |
| Embedded base64 data | `5184c898bb5001176e6cf730535b5b45d0139f97652c2648f4a7dc6543cdddf3` |
