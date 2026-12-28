# Montana species decision and eleven open proposals

27 December 2026, local date of approval · [Workbook](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review_B029.xlsx) · [Reader](../../review/index.html) · [Validation](../../validation_B029.json)

## One decision

The owner approved *Paradjidaumo minor* → *Paradjidaumo trilophus* for 62 Montana specimens only. [Korth (2013), pp. 112–114](https://rivp-paludicola.org/wp-content/uploads/2018/05/9-3-korth-2013a.pdf#page=4) treats *minor* as a synonym. CM 735 remains the holotype of the name *minor*. This affects the reviewed species name alone. The 2024 museum fields, identification qualifiers and type designations remain unchanged.

The [decision register](decisions.json) lists each included specimen with its stable key, catalogue number, occurrence and locality. Both state and verbatim locality had to agree. The 47 Pipestone Springs entries, 11 Rattlesnake Creek entries, two Little Pipestone Creek entries, CM 735 from Pipestone Creek and the Canyon Ferry entry total 62.

[CM 51890](../../review/index.html?record=51890) is the only Wyoming specimen in the group. The Pilgrim Creek paper lists an unnamed *Paradjidaumo* and illustrates a permanent lower fourth premolar in figure 5M. The museum calls it a deciduous tooth of *P. minor*. The reader retains the comparison, and the catalogue and tooth code stand. No name change is active on this specimen.

| Decision scope | Proposals | Records |
|---|---:|---:|
| Earlier approvals | 48 | 1,918 |
| New Montana subset | 1 | 62 |
| All approved | 49 | 1,980 |
| Open priority proposals | 11 | 333 |
| Other proposals awaiting a decision | 550 | 3,369 |
| All active proposals including approvals | 610 | 5,682 |

Among the 583 records originally selected for the eight questions, 249 have an approval, 333 remain under active proposals and CM 51890 has its own check. The 11 previous and current priority approvals cover 72 *hypsodus*, 74 *Spurimus*, 41 *Pseudadjidaumo* and 62 Montana *minor* records.

## What to decide next

These findings compare publications with catalogue descriptions. No new measurements or physical identifications of the fossils were made. The [source register](review.json) gives the citations, exact pages, limits and next checks. Each proposal below remains pending. Row numbers refer to the original order of **Proposed changes**. Select Pending in H and nonblank values in P for the complete list.

| Row | Current name | Records | Finding and recommended limit |
|---:|---|---:|---|
| 128 | *Canis dirus* | 37 | Strongest next choice. Adopting *Aenocyon* changes only the genus. Genomes support a separate lineage, while generic rank remains a classification choice. See the eight record checks below. |
| 90 | *Canis indianensis* | 1 | Hold CM 2505. The Indiana name history cannot identify a California distal humerus. Two published individuals differ by only 0.09 mm in distal width and 0.13 mm in trochlear depth. Compare joint shape and the original label. |
| 114 | *Epihippus parvus* | 53 | *E. gracilis* is credible in the name history. Measure the upper fourth premolar of CM 3397 A and equivalent second molars on CM 3397 A, 15273 and 21993 before applying it across the series. |
| 465 | *Microsyops alfi* | 65 | Treat *M. angustidens* as a working synonym. Repeated P/5 codes across seven names suggest a convention. Check field labels, 63 Sand Quarry entries and the two separate casts. |
| 284 | *Merycodus furcatus* | 37 | Retain *Cosoryx* in the history. Compare teeth at equivalent wear stages in CM 19656 and 19661 before transferring the series. Transport can remove diagnostic features of the horns. |
| 64 | *Promioclaenus* sp. | 91 | Overlapping third molar lengths rule out a simple size threshold. Keep species open. |
| 65 | *Mioclaenus* sp. | 3 | Check CM 11458 against a jaw retaining the last molar, then verify its Willwood label. Evaluate this genus independently. |
| 280 | *P. acolytus* | 34 | Test four lower fourth premolars at Twin Buttes. Published ranges describe limited samples. |
| 281 | *P. pipiringosi* | 9 | Compare the premolar and two molars on CM 76957 against the correct two reference jaws. |
| 491 | *P. lemuroides* | 2 | Matthew’s figure and Lofgren’s table point to AMNH 2421. The repeated number 16403 belongs to the other taxon. Neither CM cast has a demonstrated source. |
| 500 | *P. wilsoni* | 1 | Check the tooth positions on CM 46515 against KUVP 9446, then evaluate the competing *Valenia* interpretation. |

The final six rows concern the proposed change from Arctocyonidae to Mioclaenidae. The competing family treatments, the separate branches recovered for the two genera and the pooled species in the published tree prevent a single confident recommendation for the 140 records. A name or type-number match alone cannot settle family rank.

## Eight checks within the 37 dire wolf records

Choose **Finding → Wolf specimen checks** or look up each number in **Review guide** B6. The five direct matches cover particular elements. The numbers below are already counted in the 37.

* Guilday and colleagues, table 21, report upper second molars of CM 3995 and CM 12625. Nowak describes a skull cast as CM 12625 and a mandible cast from a different animal as CM 12625a. The catalogue says no cast. Retain the flag and verify which material was examined.
* Nowak identifies jaws under CM 11024, 11026 and 24327. Do not extend that support to other bones. CM 11025 is limb material outside the scope of the Frankstown jaw list.
* CM 41258 has a Talara population comparison. CM 40400 has a site date, with no direct date established for those teeth.

## Integration and checks

Use the main database view `current_name_review` to read the active group decision for each specimen. The original group opinion `CMVP-B003-O2017` and its 63-record history remain pending in **Decisions** row 184. The new opinion `CMVP-B029-O0001` is linked by `approval_scopes` and its 62 exact entries in `opinion_specimens`. The new decision is in **Decisions** row 5101, with catalogue numbers in P and stable IDs in W. **Proposed changes** row 25 points to that row. The member list excludes `CMVP-4455688390`. Do not infer membership from a group name or apply both opinions. The five independent specimen proposals remain in their own earlier evidence sheets.

The [SQLite supplement](CMVP-B029-evidence.sqlite) holds the 60 selected opinions, 2,313 members, one exception, 12 current findings, eight individual checks and the source links. Its membership covers the 49 approved decisions plus the 11 open priorities. Use `priorities` for the 12 comparisons in this release and join `checks` by specimen ID. The [previous supplement](../B028/CMVP-B028-evidence.sqlite) and all earlier studies remain available. The changed SQLite pages saved in `baseline-pages.json` recreate the exact previous input for historical verification in the private work directory.

Follow the [project build instructions](../../README.md#reproduce-the-consolidated-workbook). The [release checks](../../scripts/check_b029.py) compare every earlier database row and reconcile all approved IDs across the reader and workbook model. The workbook validator compares the assembled file with that model and checks the original specimen worksheet byte for byte. The website receives only the finished reader.
