# Mammal taxonomy decisions and eight research questions

The owner authorized the 38 entries marked **First set** in the [assessment](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Proposal_Assessment.xlsx) on 27 December 2026 local time. The decision applies to the indicated rank in this review. The original catalogue, specimen links, qualifiers, type labels, ages, individual determinations and alternative opinions are unchanged.

[Decision register](mandate.json) · [Research and source locations](review.json) · [SQLite supplement](CMVP-B027-evidence.sqlite) · [Checks](../../validation_B027.json)

## Decisions

| Accepted in the review | Proposals | Records |
| --- | ---: | ---: |
| Apheliscidae | 12 | 559 |
| Herpetotheriidae | 10 | 482 |
| Diacodexeidae spelling | 10 | 227 |
| Heliscomyidae | 5 | 159 |
| *Prosciurus relictus* → *Altasciurus relictus* | 1 | 304 |
| Total | 38 | 1,731 |

There are 572 open name proposals affecting 3,952 records. Of these, 567 apply to groups and five to individual specimens. The larger decision ledger also tracks other research questions, including opinions of no change. Of its 9,288 entries, 38 are approved and 9,250 are pending. No proposed change was written back to the museum.

## Priority questions

All 22 rows below remain open. Row numbers refer to the saved assessment’s **Source row**. The decision identifiers and group identifiers are authoritative for integration. The eight questions account for 583 distinct specimens. Each proposed treatment assumes the museum identification for the purpose of comparing names. It supplies no new determination of the fossil.

| Question | Rows | Records | Recommendation |
| --- | --- | ---: | --- |
| *Spurimus* | 244, 245, 537, 564 | 74 | The molar comparison and three types support Ischyromyidae. Keep open species open. [Samuels & Korth](https://palaeo-electronica.org/content/2017/1874-eocene-rodents-from-oregon) and [Korth & Tabrum, fig. 1](https://www.researchgate.net/publication/321279438_Rodents_Mammalia_from_Diamond_O_Ranch_Local_Fauna_Southwestern_Montana) |
| *Pseudadjidaumo* | 69, 319, 391, 460, 580 | 41 | The [genus discussion](https://www.academia.edu/145430632/FOSSIL_MAMMALS_FROM_ANT_MOUNDS_ON_THE_ORELLA_MEMBER_BRULE_FORMATION_IN_SIOUX_COUNTY_NEBRASKA) includes *douglassi*, *quartzi* and the type species *stirtoni*. Retain **cf.** for CM 76296. Continuing use of *Leptodontomys* and earlier combinations belongs in the history. |
| *Paradjidaumo* | 25, 273 | 135 | [Korth, tables 2–3](https://rivp-paludicola.org/wp-content/uploads/2018/05/9-3-korth-2013a.pdf#page=4) supports combining both names under *trilophus*. Row 273 covers 72 specimens. Hold row 25 as written and consider its 62 Montana members separately. [Figure 5M](https://rivp-paludicola.org/wp-content/uploads/2019/11/11-2-korth-2017.pdf#page=12) identifies the remaining specimen, CM 51890, only to genus and shows a permanent premolar. Verify its label and the tooth before assigning a species. |
| *Microsyops* | 465 | 65 | [Gunnell’s discussion accompanying fig. 33](https://deepblue.lib.umich.edu/bitstream/handle/2027.42/48627/ID491.pdf#page=106) supports a working synonym under *angustidens*. The indexed passage allows a distinct older lineage. The sample of 22 is independent of the catalogue count. Verify the two cast models. |
| *Epihippus* | 114 | 53 | [Murphey & Kelly](https://www.palaeo-electronica.org/content/2017/1844-bridger-turtle-bluff-member-mammals) include *parvus* in *gracilis*. Tooth wear, isolated referrals and the unrelated rabbit record for CM 18190 need separate consideration. |
| Dire wolves | 90, 128 | 38 | [Prevosti](https://doi.org/10.5710/PEAPA.28.10.2022.417) supports *Aenocyon* at Talara. The [genomic analysis](https://pubmed.ncbi.nlm.nih.gov/42508403/) leaves genus rank a classification choice. Use the genus for the 37 *dirus* records if this convention is chosen. Separate both decisions on CM 2505. Check the 15 Talara postcranial records and the age of CM 40400 independently. |
| Verdigre pronghorns | 284 | 37 | The [type entry](https://archive.org/download/bulletinunitedst5321907unit/page/n44_w1100.jpg) links *Cosoryx furcatus* to the recorded combination. Use this only for name cross-referencing. [Horn variation](https://www.researchgate.net/publication/362680559_Variability_of_the_horns_of_pronghorns_Mammalia_Artiodactyla_Antilocapridae_Implications_for_pronghorn_systematics) warrants checking teeth and isolated limb referrals independently. |
| Mioclaenidae | 64, 65, 280, 281, 491, 500 | 140 | Keep open. [Püschel et al., pp. 25 and 28](https://www.pure.ed.ac.uk/ws/portalfiles/portal/476104305/zlae095.pdf#page=28) separate the two genera. The broader family and subfamily conventions cannot settle the six placements in one step. |

The most direct next set is ten proposals covering 187 records, the four *Spurimus* groups, five *Pseudadjidaumo* groups and *P. hypsodus*. Four more proposals covering 192 records depend on a working synonym or a chosen generic convention. The six family rows and the two combined or mixed decisions cover 204 records. No recommendation changes a decision.

## Reproduction and custody

[research_b027.py](../../scripts/research_b027.py) matches the assessment by its SHA-256 and reads the proposal ID, identification ID, scope, original control address and rank. It accepts only the designated rows. The active database stores the authorized decisions separately in `curator_decisions`. Earlier modules still read the verified B008 database image. Four original SQLite pages in `baseline-pages.json` restore that exact input in a private temporary directory. The previous checksum must match before historical readers can use it. This procedure never restores over the active database.

The supplement indexes the 60 opinions in `scope` and maps each of the 2,314 affected records through `members`. Its `priorities` view joins the 22 open assessments to the original decisions. Use `citations` and `sources` for ordered evidence. The physical member list is the assessed scope, including the exception. CM 51890 retains its original identification ID and is displayed separately. The published comparison is independent of a later decision to split that group.

The prior assessment and workbooks remain snapshots. Rebuilding this exact release uses the [documented commands](../../README.md#reproduce-the-consolidated-workbook). Keep new owner edits separately for reconciliation by opinion ID. The page and Excel are local outputs. No website upload is part of this process.
