# CMVP-B010 · Mammal ages and holotype checks

26 December 2026 UTC · [Review page](../B009/B009_review.html) · [Excel workbook](../../outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review_B010.xlsx) · [Validation](../../validation_B010.json)

[The B011 follow-up](../B011/README.md) compares additional evidence for the 56 discrepancies, 35 open holotype questions and four potential paratypes. The counts here describe the earlier comparisons. The current [review page](../B009/B009_review.html#followup) shows both.

All decisions are pending. The review compares catalogue records with publications and source data. No one examined the fossils for this review. The GBIF download, earlier research and existing workbooks remain unchanged.

## Why the 95 ages disagree

The [Carnegie Vertebrate Paleontology export](https://ipt.vertnet.org/resource?r=cm_vertpaleo) (VertNet v4.5, 25 September 2024) and the GBIF download use different wording. **Turonian** is a Cretaceous stage on the [international chart](https://stratigraphy.org/ICSchart/ChronostratChart2024-12.pdf). **Turolian** is a regional mammal age used for late Miocene faunas, including [Samos](https://archive.org/details/biostor-204544). Using one for the other changes the age by tens of millions of years.

- [90 records](../B009/B009_review.html#turolian) give Late Miocene and Turolian in the publisher file. The proposal restores those words, keeps the regional age separate and leaves the formal stage open. The records come from Samos S-3 (40), Samos S-2 (1), Veles (29), Pikermi (4), Los Mansuetos (13), Valdecebro 11 (2) and Concud (1).
- [Five teeth from Caravaca](../B009/B009_review.html#caravaca), CM 29317–29321, give Middle Pliocene alongside “Early Ruscinian or Late Turolian”. Hans de Bruijn of Utrecht gave all five to Carnegie. [Agustí, Garcés and Krijgsman (2006)](https://doi.org/10.1016/j.palaeo.2006.03.013) place the Caravaca locality cited by de Bruijn for gerbils in the Early Ruscinian. A [later review](https://onlinelibrary.wiley.com/doi/full/10.1111/jbi.12732) also lists this gerbil occurrence as Pliocene. The donated teeth are tentatively identified as two other rodents, Occitanomys and Paraethomys. The donor and place suggest a connection, but no field number or bed links these teeth to the gerbil sample. Keep both alternatives and check the Utrecht gift documentation and original sampling layer.

The comparison establishes the difference between exports. It cannot identify the exact processing step that introduced it or independently date each fossil. For Veles, the historical country wording also warrants a provenance check against the [regional literature](https://www.nhmbeo.rs/wp-content/pdfovi/Bulletin-2013-01.pdf#page=2). The Valdecebro comparison paper concerns another site. No locality changes are proposed.

## Additional checks

[235 further records](../B009/B009_review.html#moreages) were selected by checking rank warnings, age combinations and specific locality or identification conflicts. This is a targeted review of those cases. It does not establish that every other record is geologically correct.

| Records | Finding | What to do |
| ---: | --- | --- |
| 143 | Keep period | 138 repeat a period in the epoch field and five use an epoch in the period field with a compatible parent period supplied by GBIF. No redating is needed. |
| 44 | Keep alternatives | Cave records mention both Pleistocene and Holocene ages. Keep their shared Quaternary interval and verify the layer. |
| 47 | Check interval | 33 pair Burdigalian with wording including Middle Miocene, two pair Rupelian with Late Oligocene, and 12 Pikermi entries say Pliocene. Check historical boundaries and quarry or bed before narrowing. |
| 1 | Check identity | [CM 92180](../B009/B009_review.html#identity) is filed as an oreodont with a Permian age, Halgaito and Wolfcampian in the source. [Oreodonts](https://home.nps.gov/articles/000/oreodont.htm) are much younger. |

For **CM 92180**, keep the family proposal `CMVP-B006-O3136` on hold for this specimen even if the group of five (`CMI-6571c58cb0429f75445b`) is reviewed. The original catalogue has no field number for it. The other Lime Ridge East 1 record, CM 90265, is a fish from a separate collecting event. Check the specimen, label and lot together. Neither changing only the age nor borrowing the fish's locality details resolves this conflict.

## Were the other holotypes reviewed?

All 336 catalogue flags had B008 individual notes. [B009](../B009/README.md) focused on the 179 in groups with open name questions. The [other 157](../B009/B009_review.html#new) already had name recommendations (86 proposed changes and 71 recommendations to keep the name). Each now has a separate specimen comparison. A proposed name change does not decide a specimen's type status.

| Evidence for comparison | Agreement | Partial match | Discrepancy | Needs review | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| B009 earlier comparisons | 71 | 47 | 33 | 28 | 179 |
| B010 digitized publication text and catalogue | 68 | 14 | 18 | 0 | 100 |
| B010 reassessment of earlier cited evidence and catalogue | 34 | 11 | 5 | 7 | 57 |
| All | 173 | 72 | 56 | 35 | 336 |

The 57 reassessments rely on evidence already recorded in B008. They are not 57 new readings of original papers. Scanned text can misread numbers, letters and tooth positions. An agreement concerns only the details checked. The seven new cases needing designation evidence are CM 9353, 9657, 54080, 67868, 70442, 78898 and 81737.

- CM 12061 is described as right in the [type paragraph](https://archive.org/details/biostor-216723) and left in the figure 11 caption and catalogue. Check the jaw before choosing a side.
- CM 1122 has conflicting accounts of which teeth are present. CM 38762 and 38763 have conflicting collecting station numbers.
- [Ten additional catalogue records](../B009/B009_review.html#links) lack a type flag. Four are possible paratypes (CM 10178, 10179, 11801 and 2926). Keep CM 11801 separate from CM 11801 A. The six other findings concern three number conflicts, one site, one caption and historical “cotype” wording. None has been added to the 336.

## Decisions and data

Use column D for decisions and E for notes in **Holotype Review**, **Age Review** and **Related Records**. Each decision concerns one finding only. Keep **Decisions** for the separate B008 opinions. Excel does not write back automatically. Preserve an edited copy for reconciliation by finding ID and specimen ID. The Summary counts findings in each category separately. CM 11657, 11658, 36305 and 79037 have both age and type findings.

[CMVP-B010-evidence.sqlite](CMVP-B010-evidence.sqlite) supplements B008 and B009. Its `review` view joins `findings` with `publisher_ages` by `specimen_id`. There are 497 new findings on 496 distinct records because CM 36305 is in both B010 sets. Use `identification_id` and `opinion_id` for earlier research. Join `citations` by `finding_id` and `sources` by `reference_id` within the batch. Priority zero is the main source. The 1,245 citation entries use 138 source IDs. The `related` table links a finding to other specimen IDs. The `provenance` table records hashes. Catalogue numbers can repeat.

The [frozen extract](publisher_ages.tsv.gz) contains the matched occurrence IDs and four original age fields. All 66,463 mammal records matched by occurrence ID among 84,309 publisher rows. Extraction also checks catalogue number, name, classification, locality and type status. All four pairs of earliest and latest fields were identical in the matched records. Compound phrases can still express alternatives. The slider continues to use the original GBIF fields. The page shows the publisher's wording separately.

## Reproduce and verify

Run in `mammal-taxonomy-review` with the existing B008 and B009 files, Python 3.11 or newer and the project's Node dependencies. [types.json](types.json) contains the additional specimen findings. The [builder](../../scripts/research_b010.py) contains the age rules, related records and source keys. The first command builds a temporary database and verifies the existing copy. The page is self-contained and retains its existing path. Use `--verify` on the page builder to check without writing.

```text
python scripts/research_b010.py
python scripts/specimen_review.py
node scripts/check_specimen_review.mjs
python scripts/workbook_b010.py verify
```

The saved extract suffices for these steps. To reconstruct it in a fresh working copy, use the matching [publisher archive](https://ipt.vertnet.org/archive.do?r=cm_vertpaleo) at `.work/B010/vert.zip` and run `python scripts/research_b010.py --extract`. The builder checks the archive hash and version before extraction. Retain the frozen extract if the publisher updates its archive.

For a **fresh** workbook with no decisions entered, run the following commands in order. Assembly refuses to replace a B010 workbook. Validation compares the original specimen sheet, stable keys, findings, hyperlinks, decision lists, frozen headers, filters and summary totals. The verification command targets the delivered, unedited edition.

```text
python scripts/workbook_b010.py prepare
node --max-old-space-size=8192 scripts/workbook.mjs b010
python scripts/workbook_b010.py assemble
python scripts/workbook_b010.py verify
```
