# Ten open mammal proposals · 28 December 2026

All ten are pending. This review of the 2024 catalogue, published comparisons and public collection records changes no museum fields or project decisions. No original fossil, cast, accession label or mold was examined. Measurements below are published comparisons. Catalogue counts refer to records, which may contain several bones or individuals.

In the [reader](../../review/index.html), select **Finding → Open priority proposals**. In the [workbook](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review_B031.xlsx), filter **Proposed changes** H to Pending and P to nonblank. Read K–L and Q–R, then use the comparison key in **Finding details** and **References**. Column I leads to the decision control. The rows below refer to the initial sort.

| Proposed changes | Recorded identification | Records | Recommendation | Decisions |
|---:|---|---:|---|---|
| 64 | *Promioclaenus* sp. | 91 | Consider family only | D2125 |
| 280 | *P. acolytus* | 34 | Consider family only | D2128 |
| 281 | *P. pipiringosi* | 9 | Consider family only | D2138 |
| 491 | *P. lemuroides* | 2 | Consider family only | D2170 |
| 114 | *Epihippus parvus* | 53 | Search synonym only | D2253 |
| 65 | *Mioclaenus* sp. | 3 | Hold for identification and context | D2155 |
| 500 | *Promioclaenus wilsoni* | 1 | Hold for conflicting family treatments | D2121 |
| 90 | *Canis indianensis* | 1 | Hold both genus and species | D2195 |
| 284 | *Merycodus furcatus* | 37 | Hold the genus transfer | D2264 |
| 465 | *Microsyops alfi* | 65 | Hold the synonym | D2249 |

## Four family decisions covering 136 records

I recommend considering **Arctocyonidae → Mioclaenidae** for these four groups if the project uses the narrower family. [Williamson and Lucas, table 2][nm] explicitly separate Arctocyonidae, Mioclaenidae and Hyopsodontidae and list both *acolytus* and *lemuroides* in Mioclaenidae. [Williamson and Weil, figure 6][ww] use a broader Hyopsodontidae with weak support for that family branch. [Püschel and colleagues][mi] combined two species in their sample. None of these classifications independently verifies a Carnegie specimen.

* The 91 *sp.* records must keep their qualifier. An upper fourth premolar such as CM 42864 can be compared with figure 14I without assigning it a species. The 32 Twin Buttes *acolytus* records have their own proposal. Figure 14K–L illustrates lower teeth of NMMNH P-19390.
* [Gazin, page 36][gazin] described *pipiringosi* under Hyopsodontidae. The Smithsonian currently lists its [primary type V20571][usnm] in Mioclaenidae. The [Bison Basin catalogue][other] separates V21022 from the tentative V21020. Compare CM 76958 and CM 82362 with the type on the same side of the jaw. A catalogue placement documents usage, not a new phylogenetic analysis.
* The five casts are CM 46514, 43896, 46599, 43895 and 43897. Three share the BUNM-77-199A locality. Both recorded species there fall under the same family in table 2. The family decision would leave all cast sources and species identifications open to independent checks.

## One search synonym covering 53 records

[Published reviews][ep2] place *Epihippus parvus* under *E. gracilis*. Retain the distinction in the original catalogue and use the synonym for retrieval. **Leave the species decision open even if the search synonym is useful.** CM 14427, outside this proposal, and CM 14429 share the same right lower third molar description, locality, collector credit and year. The different names make this pair especially informative. [Kelly and Murphey, table 6][epRange] give lengths of 9.6–11.5 mm and 10.8–12.9 mm for *gracilis* and *uintensis* respectively. A value in the overlap cannot distinguish them. [Gazin’s Badwater P2][bad] is a direct tooth-position comparison for CM 14582. Only 51 entries explicitly mention Badwater. CM 18260 says Dry Creek. The Utah record CM 3397 A requires a separate [plate comparison][horses].

## Five holds covering 107 records

* **CM 11458, 1688 and 1694 A.** Contrast the [New Mexico *Mioclaenus* reference][turg] with the Wyoming age and Montana tooth descriptions. A shared locality cannot join the nonoverlapping teeth of CM 11456 A and CM 11458. CM 11456 is an ankle bone. Both qualified neighbors are outside the decision.
* **CM 46515.** [Williamson and Weil, page 253][ww] explicitly sampled *Valenia wilsoni*. The family branch placing it in Hyopsodontidae has Bremer support of one. Two supporting characters involve ankle bones unknown for *wilsoni*. This competes with [de Muizon and Cifelli][val]. Checking the jaws against KUVP 9446 could clarify the mold without resolving the family.
* **CM 2505.** [Nowak’s locality entry][nowSite] connects two historical names at this site. [La Brea lists both wolves][la]. CM 3994 and CM 10194 are potential anatomical comparisons, subject to confirming what survives in the skeletons. The approved 37 dire wolves remain separate.
* **Verdigre.** CM 19649 and CM 19651–19653 add four entries explicitly mentioning teeth beyond the four jaw records. None of the five horn entries expressly records teeth. Check for associations, wear and tooth position before applying [genus criteria][pra]. CM 19511 is recorded as “NUMEROUS MAX FRAGS” and was excluded from the count of explicit tooth mentions. Its contents merit inspection too.
* **Four Mile.** [Harvard’s register][mcz] identifies the type of *Cynodontomys alfi* as UCMP 44777 and a copy as MCZ VPM-21004. It establishes neither Carnegie cast as a replica. Compare the lower teeth of CM 46617 separately from the upper molars of CM 55759. Verify the 16 P/5 labels before using the [lower premolar test][chew]. Keep [Gunnell’s synonymy][gun] visible as a hypothesis.

## Evidence and checks

The [SQLite supplement](CMVP-B031-evidence.sqlite) links the ten original opinion and identification IDs through 296 unique specimen IDs. The priorities view includes a recommendation tier distinct from the unchanged decision. [Catalogue checks](catalogue-checks.json) separates the 296 target records from 12 comparison records. [Research notes](review.json) link each conclusion to sources and page or specimen locators. Some registry links open collection lists, so use the supplied catalogue number to locate the record. Older papers and source limitations remain in previous assessments.

Run the [project workflow](../../README.md) to reproduce the release. The [scope check](../../scripts/check_b031.py) verifies each conclusion, decision cell, membership and archived assessment. With the prior local export present it also checks the original links, unchanged lookup and decision controls, and that exactly 49 displayed comparisons changed. The [release report](../../validation_B031.json) records workbook and input hashes. The primary SQLite database, B030 register and earlier workbooks are inputs only.

[bad]: <https://repository.si.edu/server/api/core/bitstreams/38087d43-d9bc-4909-bcee-97d673bfa576/content#page=15>
[chew]: <https://onlinelibrary.wiley.com/doi/full/10.1111/pala.12544>
[ep2]: <https://www.palaeo-electronica.org/content/2017/1844-bridger-turtle-bluff-member-mammals>
[epRange]: <https://rivp-paludicola.org/wp-content/uploads/2019/11/11-1-kelly-and-murphey-2016.pdf#page=11>
[gazin]: <https://repository.si.edu/bitstream/handle/10088/22925/SMC_131_Gazin_1956_6_1-57.pdf#page=41>
[gun]: <https://deepblue.lib.umich.edu/bitstream/handle/2027.42/48627/ID491.pdf#page=106>
[horses]: <https://upload.wikimedia.org/wikipedia/commons/8/88/Annals_of_the_Carnegie_Museum_%28IA_annalsofcarnegie12carn%29.pdf#page=257>
[la]: <https://tarpits.org/research-collections/tar-pits-collections/mammal-collections>
[mcz]: <https://mczbase.mcz.harvard.edu/publications/showPublication.cfm?publication_id=36135>
[mi]: <https://www.pure.ed.ac.uk/ws/portalfiles/portal/476104305/zlae095.pdf#page=28>
[nm]: <https://nmgs.nmt.edu/publications/guidebooks/downloads/43/43_p0265_p0296.pdf#page=19>
[nowSite]: <https://www.researchgate.net/publication/34483341_North_American_Quaternary_Canis>
[other]: <https://collections.si.edu/search/results.htm?q=set_name%3A%22Mammalia+Paleocene+Tiffanian+Bison+Basin%22>
[pra]: <https://wafwa.org/wp-content/uploads/2020/09/20th-Biennial-Pronghorn-Workshop-2002.pdf#page=106>
[turg]: <https://collections.si.edu/search/results.htm?fq=geo_age-series%3A%22Paleocene%22&fq=tax_family%3A%22Mioclaenidae%22&fq=topic%3A&fq=topic%3A%22Animals%22>
[usnm]: <https://collections.si.edu/search/results.htm?fq=geo_age-series%3A%22Paleocene%22&fq=name%3A%22Christner%22&fq=topic%3A&fq=topic%3A%22Animals%22>
[val]: <https://www.researchgate.net/publication/258998033_The_condylarths_archaic_Ungulata_Mammalia_from_the_early_Palaeocene_of_Tiupampa_Bolivia_Implications_on_the_origin_of_the_South_American_ungulates>
[ww]: <https://www.app.pan.pl/archive/published/app56/app20090147.pdf#page=7>
