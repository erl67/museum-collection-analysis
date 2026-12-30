# B033 · Which part of the identification can change?

29 December 2026 · [Review](../../review/index.html) · [Workbook](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review_B033.xlsx) · [Rank assessments](rank-review.csv) · [Research supplement](CMVP-B033-ranks.sqlite) · [Checks](../../validation_B033.json)

## Start with CM 69

[CM 69](../../review/index.html?record=69) is a skull cast catalogued as *Mammuthus ganesa*. Propose **genus only**, *Mammuthus* → *Stegodon*. [Turvey and colleagues, manuscript p. 13](https://discovery.ucl.ac.uk/id/eprint/10116065/17/Turvey_India_megafauna_paper_Nov2020_revised.pdf#page=13) discuss disagreement over the species and the reassignment of some original material. The alternatives they discuss all belong to *Stegodon*. This supports a change to the genus on the label. Keep *ganesa* provisional. The name alone cannot establish which skull was copied or where the original was found.

Keep Proboscidea. Leave the family open. [The Proboscidea](https://doi.org/10.1093/oso/9780198546528.003.0018) recognizes Stegodontidae. [An alternative classification discussed on p. 91](https://www.rcin.org.pl/Content/12829/BI002_2613_Cz-40-2_Acta-T42-Supp5-89-122_o.pdf#page=3) includes the group in Elephantidae. No new locality, species, family or type designation is proposed for this cast.

In Excel enter 69 in **Review guide** B6. In the original sort, **Consolidated findings** row 22 gives the separate questions. **Proposed changes** row 613 links to **Decisions** D267. Any decision on that row applies to the genus alone.

## Scope

| Earlier name status | Groups | Records | Groups with a proposal | Records covered |
|---|---:|---:|---:|---:|
| Unresolved | 388 | 1,073 | 13 | 58 |
| Needs review | 1,636 | 22,635 | 79 | 1,944 |
| Total | 2,024 | 23,708 | 92 | 2,002 |

The page also shows [CM 51890](../../review/index.html?record=51890) under **All open names**. That single Wyoming tooth has its own species and material questions. Its group has a restricted approval covering only 62 Montana records. This is why the filter shows 23,709 records in 2,025 groups. The earlier **Unresolved names** selection is a historical research subset.

| New proposal | Groups | Records |
|---|---:|---:|
| Order | 50 | 299 |
| Family | 33 | 559 |
| Genus | 9 | 1,144 |
| Species or subspecies | 0 | 0 |

All 92 await the project owner's decision. No new change is recommended for the other 1,932 groups. The earlier 610 decisions and proposals retain their scope and order. The combined register has 54 approvals covering 2,153 specimens and 648 pending proposals covering 5,531. The 2024 catalogue, specimen assignments and original opinions remain intact.

## Reading the evidence

Use **Change level → New rank proposals** to see the 92 suggestions. **Check · Species**, **Check · Locality** and the other topics include questions where no replacement value is supported. Several checks can apply at once. A question about an identification group need not be a defect in every specimen. A specimen-specific result, such as a problem matching an accession number, is attached separately by occurrence. Selecting a previous name status and a new proposal together finds cases where a label can be improved while another question stays open.

Excel **Consolidated findings** O shows open questions, P–T give order, family, genus, species and subspecies, and U keeps the earlier name status. **Proposed changes** C can be filtered to **Rank only**. E–G give the scope and values. H reads the existing decision row. **Finding details** retains earlier work. **References** numbers are local to each comparison.

* **Propose** names the one value supported for a decision. Confidence applies only to that value. A qualified comparison such as *cf.* stays qualified even if the comparison genus changes.
* **Check** calls for more evidence. A comparison name there remains an alternative.
* **Same in review** indicates agreement with the previous assessment at that rank. **Recorded only** retains a value without independent confirmation. **Not recorded** leaves a gap in the source.
* No inference at one rank authorizes a change at another. For example, the family of [CM 1918](../../review/index.html?record=1918) can be assessed from [Hunt's study](https://doi.org/10.1206/593.1) while the wording of the species name still needs attention.

## Method and reproducibility

This is a structured reassessment of the saved evidence with targeted literature checks. It does not represent 2,024 fresh literature searches or a physical examination. The [script](../../scripts/research_b033.py) compares recorded and previously assessed values separately, using the name form, qualifiers and earlier evidence text to flag likely questions. Topic labels support filtering and can be broader than the specific issue. [Case notes](findings.json) contain 512 targeted entries including explicit corrections to the flags, limits and individually scoped proposals. Only explicit proposals with a recorded value, replacement, reason and linked evidence can appear as changes. [Additional references](sources.json) include locators and distinguish summaries and abstracts from full texts.

The SQLite supplement keeps five rank rows per group (10,120 total), 23,708 occurrence memberships and 4,215 links to earlier evidence. Join assessments.gid to identifications.identification_id, assessments.opinion_id to opinions.opinion_id and members.specimen_id to current_name_review.specimen_id in the original database. The pending_ranks view gives one row per proposal. Use the opinion ID, identification ID, rank, old and proposed values and exact membership for future decisions. Preserve the restricted approval for Montana. The supplement is a snapshot. Record later decisions in a new release.

See the [build instructions](../../README.md#reproduce-the-consolidated-workbook) and [cross-checks](../../scripts/check_b033.py). The checks compare the earlier embedded records, original approvals, links and memberships, then reconcile the new reader, workbook export and SQLite scope. Keep all private evidence and exports outside the website.
