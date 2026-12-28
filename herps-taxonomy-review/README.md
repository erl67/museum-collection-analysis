# Herpetology taxonomy review

[Open the standalone reader](review/index.html) · [Source inventory](baseline.json) · [Reconciliation](validation.json)

This is an independent review of CM Herps. It covers nomenclature and the evidence for applying a name to particular catalogue records. All recommendations await owner approval. No specimen was examined physically. No museum, GBIF or Atlas entry has been edited. The companion literature audit has its own owner, dates and publication criteria. There is no date restriction on this review.

## Cumulative research

Dates below are UTC. Both editions retain all 170,040 records, including 9,726 without a year and 3,849 without a mapped point. A catalogue record may be a lot, a derivative, a transferred animal or a number with no extant material. The 4,607 multi-individual and 2,162 zero-count records deserve particular care.

| Edition | Date | Assessed groups | Records in these groups | Individual documentary checks | Of which flagged types |
| --- | --- | ---: | ---: | ---: | ---: |
| H001 | 2026-12-28 | 71 | 46,954 | 248 | 181 |
| H002 | 2026-12-28 | 123 | 61,025 | 446 | 243 |

| H002 assessment | Identification groups | Records before individual exceptions | Records after exceptions |
| --- | ---: | ---: | ---: |
| Proposed change | 19 | 13,646 | 13,655 |
| No change | 49 | 10,216 | 10,216 |
| Needs review | 47 | 37,086 | 37,077 |
| Unresolved | 8 | 77 | 77 |
| Unreviewed | 5,329 | 109,015 | 109,015 |
| Total | 5,452 | 170,040 | 170,040 |

Nine decisions apply only to CM 21462, 116128 and 9511–9517. Rank counts overlap. Five records have a proposed family change, 4,094 a genus change, 1,838 a specific epithet change and 10,915 a subspecific change. Of these, 1,836 have more than one change. See `validation.json` for the counts by group, designation, evidence and priority. The 9,562 consolidated comparisons reflect the exact evidence links present at validation. The companion can grow without changing a scientific finding.

## Provenance and identity

The local archive matches the [GBIF download metadata for 0007113-261203113834103](https://api.gbif.org/v1/occurrence/download/0007113-261203113834103) and [download DOI](https://doi.org/10.15468/dl.rdcpx2), dated 7 December 2026. The [CM dataset](https://doi.org/10.15468/lxe6h4) has key `76dd8f0d-2daa-4a69-9fcd-55e04230334a`. The older EML describes the source. The [12 December download](https://doi.org/10.15468/dl.bm2yek), key `0016268-261203113834103`, has 1,333,579 records and a broader scope. Keep that Atlas citation separate.

The configured Darwin Core archive, metadata, dataset XML, rights, citation and file digests are recorded in `baseline.json`. The two UTF-8 TSV inputs match the expected SHA-256 values and have 231 and 194 columns. The private register holds every field, with separate ordered headers and raw records. The unique GBIF join also checked occurrenceID, unaltered catalogue string, designation and collection. No raw or normalized number collision occurred. Normalization is a diagnostic only. Letters and suffixes remain part of the identity.

* `private/herps.sqlite` freezes the paired rows, verbatim determinations, headers and later comparison with triggers. A stable CMH key uses the GBIF occurrence number within the checked dataset. A CMHI key uses the first 24 hex digits of SHA-256 of the versioned UTF-8 determination defined in `scripts/intake.py`. The 30 ordered fields in `baseline.json` preserve rank, qualifiers, authorship, classification, remarks and stated sources. They distinguish 5,452 groups from 5,408 name strings. There are 1,932 qualifiers and 691 records with previous identifications.
* [CM IPT 9.3](https://ipt.carnegiemnh.org/ipt/resource?r=cm_herps&v=9.3) of 18 December 2026 is a separate comparison. All 170,040 occurrence and catalogue pairs have a unique match. The other 14,665 rows remain outside the baseline. There are 58,373 name differences and 2,077 differences in type wording after trimming and case folding. Expanded designations are common. Among records previously without a flag, 70 topotypes and 11 other status leads require separate interpretation.
* `private/H002/assessment.sqlite` links the crosswalk, records, individual findings, sources, locators, revision and queue. The paired record keys in `research/H002-bindings.json` guard against attaching findings to a different occurrence. The earlier H001 evidence and output are preserved in `private/H001/`. Research inputs and earlier reasoning belong in the private workspace. Keep downloads, database contents, logs, screenshots and release snapshots out of public Git and the site.

## Authority and evidence

As checked 28 December 2026, no current section-wide checklist could be established. The [section](https://carnegiemnh.org/research/herpetology/) and [September archive](https://web.archive.org/web/20260917131740/https://carnegiemnh.org/research/herpetology/) address reporting taxonomic changes on loan. [McCoy and Richmond, 1966, pp. 233–235](https://archive.org/details/biostor-238057) describe contemporary practice for a historical type catalogue. The staff publications, [VertNet guidance](https://www.vertnet.org/vnnorms/) and IPT versions examined gave no warrant for extending one treatment across all periods and taxa. The export has 404 identifiers in identifiedBy and 75 supplied authorships. No record supplies nameAccordingTo, identificationReferences or dateIdentified.

The guide separates the original determination, GBIF interpretation, later CM evidence, working treatment and zoological authorship. The independent working choices are [Frost, ASW 6.2](https://amphibiansoftheworld.amnh.org/) for amphibian name histories, [The Reptile Database, October 2026](https://www.reptile-database.org/data/index.html) for reptile comparisons, [SSAR 9th edition](https://ssarherps.org/publications/north-american-checklist/) for North America north of Mexico and [TTWG 10th edition](https://doi.org/10.3854/crm.10.checklist.atlas.v10.2025) for turtles. Use original descriptions, revisions and the Code for disputed cases. The 2,620 groups with a binomial screening match have no automatic decision. [AmphibiaWeb data access](https://amphibiaweb.org/data/access.html) returned a human verification page for the download. Its [terms](https://amphibiaweb.org/data/datause.html) and [ASW conditions](https://amphibiansoftheworld.amnh.org/Copyright-and-terms-of-use) were checked. The reptile checklist terms page was unavailable. Do not redistribute source databases or article files. The reviewed accounts and page locators are in `research/evidence.py` and `research/second.py`. A secondary report remains a secondary report even when its citation is precise.

## Where to resume

The 448 type-bearing groups include 35 assessed groups with 325 type flags. Individual checks cover 15 of 152 holotypes, all 22 syntypes, 206 of 1,822 paratypes and 203 records without an original flag. The remaining 137 holotypes and 1,616 paratypes need individual searches. Keep all types open for original series, later designations and disposition checks as needed. No status is reassigned by the reader.

1. Trace the six outstanding priority-zero unflagged leads, starting with CM R2625, 130371 and 8679. The next holotype groups by size include CM 32205, 54657 and R2728. Check original series, locality, event, number and subsequent treatment together.
2. Resolve CM 10937 against the 1930 description, [Walker and Weller, 1932](https://doi.org/10.2307/1435890) and Cincinnati 449 versus 499. The later lectotype report in [Tighe, 2022, p. 55](https://doi.org/10.5479/si.21699749) leaves original series membership open. The primary designation still needs inspection.
3. Retain the seven individual siren findings for CM 9511–9517. [Netting and Goin, 1942, p. 183](https://archive.org/details/annalsofcar2919421943carn/page/183/mode/1up) and Tighe p. 68 support this range omitted from [the 1966 list, pp. 242–243](https://archive.org/details/biostor-238057/page/242/mode/1up). Check the separate lot counts for CM 20130 (45, 44, 39) and 9399 (17, 18). An osteological citation of 20130V applies to that individual only.
4. Follow the disposition of CM 26607 and the exchanged Philippine material. Recheck the competing number assignments of CM 95632 and 95663, the later determinations of CM 135531 and 135532, and parent documentation for captive snapping turtles. Continue through related non-type series by diagnosis, uncertainty, evidence, family and group size. Avoid projecting a finding to a whole locality or field series.

The `continuation` view retains 5,410 identification tasks including reassessments, 2,545 flagged unchecked records and 254 checked follow-ups. These overlap the scientific counts. `scripts/worklist.py` also returns the complete remainder of 169,594 individually unchecked records, even in assessed groups. It reads both databases in read-only mode and checks unfiltered totals. Use the stable group or specimen key to resume.

```powershell
python -B scripts/worklist.py groups
python -B scripts/worklist.py missing --type holotype
python -B scripts/worklist.py flagged
python -B scripts/worklist.py revisit
python -B scripts/worklist.py missing --group CMHI-480c2e1d103017b39e40f5d7 --limit 20 --offset 0
```

## Reproduce the local edition

Run from this directory with Python, openpyxl, Node, Playwright and headless Edge. The local Node installation used here is the one linked by the mammal review. Keep the sibling analysis, Atlas and website checkouts in place. Check both working trees, the shared instructions and the current companion before preparing. The original one-time `scripts/intake.py` expects the configured download and the pinned private CM 9.3 ZIP. It refuses to replace a frozen register. Do not rerun intake for new research.

For a new scientific edition, preserve the previous evidence and bindings. Set the new version and UTC review date in `research/evidence.py`, extend the cumulative evidence with exact source locators, verify the previous bindings in `scripts/review.py` and update the expected exceptions and regression assertions only for evidenced differences. Preserve earlier access dates for sources that have not been rechecked. Recheck the independent counts before preparing. A change solely to companion links still requires a full reader rebuild and both browser tests because matched records remain separate comparisons.

```powershell
python -B scripts/review.py
python -B scripts/build.py
python -B scripts/validate.py
$env:NODE_PATH = (Get-Item -LiteralPath '../mammal-taxonomy-review/node_modules').Target
node scripts/test.cjs offline
python -B scripts/website.py
python -B scripts/website.py --apply
python -B scripts/website.py --check
node scripts/test.cjs hosted
python -B ../review-style/check_review.py herps_taxonomy review/index.html
python -B ../review-style/review_matches.py
python -B scripts/checkpoint.py
```

Stop on a failed project check. If the shared matcher flags a different project, report the affected owner and leave its files untouched. The page-specific preparation verifies the portable hash, offline test, component freshness, turtle, manifest and unchanged payload. It writes only `dist/research/herps/taxonomy/index.html` in the sibling website. Repeat the preparation and compare hashes. Save the verified source and receipts privately under the portable SHA-256. Never upload from this project.

The builder checks the active Atlas groups and content-addressed chunks for the catalogue and GBIF pair, including unmapped records. Historical redirects do not define current destinations. The four regression cases are CM 3312 (holotype), P1772 (syntype), 3283 (paratype) and 157606 (alcohol). The 1,844 syntypes and paratypes share one Atlas layer and retain separate reader filters. The 152 holotypes have their own layer. The assigned `assets/turtle.svg` remains unchanged, with the same art embedded in the portable and hosted favicon and masthead and referenced by both website cards.

The shared link tests exercise the file and both intercepted public URL layouts. The page tests also cover mismatched identifiers, repeated-number choice with synthetic data, history, counts, keyboard, narrow screens and blocked external requests. Run the website's Herps, discovery and navigation tests locally. Public data excludes coordinates, precise site fields, raw remarks, the private crosswalk and the research queue. Companion links use exact evidence in the prepared literature reader. Do not edit or prepare that reader here. Only the owner runs the website publisher.

