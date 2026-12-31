# Carnegie Herpetology literature review

Read the [current checkpoint](CHECKPOINT.md) before resuming. The [standalone page](deliverables/Carnegie_Herps_Audit_2005-2026.html) contains the complete public register. The hosted route is `research/herps/literature/`. The Herps taxonomy project owns its companion and the Atlas project owns its maps.

## Study links

Use the [shared study indexing standard](../review-style/README.md#study-indexing).
Retain the original R identifiers from reviewed papers and keep GBIF leads separate.
The converter verifies the HTML directory and all `sitemap-herps_studies-*.xml` parts.
Run the shared study tests in Webpage after local preparation. Keep the 0.9 seal intact.

## Local research

The project uses Python, SQLite, the shared `../review-style` components, and Node with Playwright and Edge for browser checks. The original Darwin Core Archive, the Atlas and the website's assigned snake icon are read-only inputs. The website also supplies the last prepared taxonomy reader when present. All raw texts, spreadsheets, source rows, research scripts with private details, browser outputs, logs and checkpoint inputs stay under the ignored `private/` directory. Preserve that directory locally. The public repository alone cannot reconstruct the private register.

- `private/audit.sqlite` is cumulative. The immutable input tables are `snapshot`, `headers`, `occurrence`, `verbatim`, `records` and the original `atlas` comparison. The current builder reads the live local Atlas manifest again. Never overwrite the database with a fresh import. `scripts/baseline.py` documents the initial load and refuses to replace an existing database.
- Local source retrieval and evidence extraction are in `private/collect.py`, `private/extract.py` and the named URL lists. The original sources, query outcomes and access log stay private. The dated roster is in `appointments` and individual credits are in `roles`. Search terms and failures live in `searches`, `sources` and `exclusions`.
- Append adjudications in `private/works.py`, `private/decisions.py` and their source-specific modules. Retain the printed number and all contradictions. Use `python -B private/register.py` to merge after review. Run `python -B scripts/coverage.py` to refresh the local screening tables. The year, class, family, taxon, person and source summaries are stored in `coverage`. Candidate strings, field numbers and surname hits are discovery aids. They cannot create a confirmed link.
- `works`, `evidence`, `confirmed`, `leads` and `yearly` drive the reader. The download queue and exact matched input rows stay in `gbif_raw` and `download_rows`. Use `outside_records` for traceable additions beyond this snapshot. There are no accepted outside additions in edition 0.9. Review the public field selection before exposing any such addition.

### Reproduce edition 0.9 from 0.8

Preserve the existing database and the full 0.8 seal. The next identifiers after this edition are R101 and G03. With the inputs already retained, run `python -B private/register.py`, then `python -B scripts/coverage.py` before the release checks below. The older register builders still run in order. The original 18 disputed-number tests and five catalogues of 61 decisions each are retained when grades change. The new tables below stay private.

1. `refs09-*.json`, `access.jsonl` and `queries09*.json` document public discovery, redirects, failures and specimen checks. Use the captured response URLs in the log for the dated pages. The archived directory, help and 11 genus tables produce 91 CM species totals in `historic_counts`. The update column is dated 14 February 2003. Compare specimen counts to the sum of quantities for the first two words of the museum name, separately from the number of catalogue entries. Do not group by GBIF’s accepted species. The files in `private/sources` are the preserved inputs. No network retrieval is required.
2. `trace09.py` checks the two runs of 50 and 35 entries against the printed lists. `versions09.py` independently reads all five older archives for those 85 entries, two Idaho salamanders and three Nototriton. Check 450 `intermediate_rows` by catalogue and occurrence ID and the 30 species totals in `intermediate_totals`. `determination_checks` separates remarks on the December baseline from identification history, georeferencing and modification in the later verbatim records. The 461 rows in `process_dates` use the attempt number as key. Two attempts have the same start time.
3. The 2017 and 2019 PDFs and supporting documents are separate files. `ingest09.py` records browser downloads once. Use `private/pdf03.py 09-manual` and `private/cells09.py` with the PDFium Python environment if regenerating the transcripts. Preserve the original bytes. Compare the regenerated `ratios09.tsv` to the sealed version. The table coordinates separate vertebral counts, adult body and trunk values. For example, Aneides hardii has 9.89 and 8 in adjacent columns, which plain text joins as 9.898.
4. `adult_ratios` retains all 516 rows of Table S9 in order. Test mean length divided by width to two decimal places and mean length less mean head length divided by width to one decimal place, including suppressed terminal zeros. Check the R02 list against N, accounting for three mixed-museum samples and one letter range. Preserve the original spelling, the matched table name and the specimen-list name. Exclude uncertain splits, short lists, discarded taxa and unconfirmed numbers. `reuse_links` gives the earlier evidence ID, row and method. The count of 704 is independently tested against the filtered export. R100 receives a work entry only.
5. `scripts/continuity.py 0.8` compares every original identity and decision with the 0.8 seal. `scripts/reuse.cjs` checks both attribution views and all 1,484 links from published averages by ID. The website contains no private tables or articles.

### Reproduce edition 0.8 from 0.7

Keep the prior register and checkpoints. Run `python -B private/register.py` and `python -B scripts/coverage.py` on the preserved inputs before the release checks. The only changed grades are the two for CM 4181. R97 and R98 add 780 rows tracing published averages to existing decisions. Next IDs are R99 and G03.

- `private/trace08.py` runs after the earlier modules. `queries08.json`, `refs08-*.json` and the access log preserve the search trail. Use the local copies when reproducing the edition. The initial numeric-prefix JSON filenames retained only download metadata. The full responses have distinct names beginning with `v08-`. The first files do not supply evidence.
- `private/ingest08.py` verifies the original two journal downloads by SHA-256 and can regenerate the DOCX table copies with LibreOffice. The original Word files came from the Supporting Information panels for [Kozak et al.](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1558-5646.2009.00680.x) and [Blankers et al.](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1420-9101.2012.02458.x). The script reads the journal files already in the private cache first. The researcher used the public publisher links in a browser. The local copies require no online lookup.
- `event_checks` retains 2,524 result rows from 40 nonempty queries. The other three searches returned no specimens. The 1932 comparison spans seven pages and 2,041 distinct entries. `exchange_checks` compares Michigan entries 66686 through 66689. CM 4181 is the only new confirmed record. Keep the separate quantity conflict for 4115 and the same-event comparisons for 135325 and 135531–135534 distinct from record linkage.
- `size_sources` records each of the 116 rows of Appendix S3. Split comma-delimited source codes before testing for 2. For a sole source, require a matched heading, compatible sample size, mean length within printed precision, and a complete R02 list. For combined estimates require explicit source 2, an unambiguous species name and the documented averaging rule. Do not equate the combined sample or value with R02. Retain confirmed record IDs only. The links document contributions to published means without assigning new measurements or every downstream analysis.
- `mean_comparison` retains all 190 R51 rows, the original OCR, normalized values and the 189 corresponding Table S1 rows. Verify the decimal points, the two N = 15 readings and the spellings on facsimile pages 33–37. Match each count and seven means with a tolerance of 0.055 mm for rounding to two places and one place. Use the earlier specimen appendix to identify contributing records. `reuse_links` joins each later decision to its confirmed source and its numbered data row. A repeated token or several letters never add another count for that work.
- The current register includes all earlier coverage. The temporary LibreOffice profile, downloads, private database and local copies of documents never go into the website. Regression tests compare the whole prior reader and its sealed evidence register against the new edition.

### Reproduce edition 0.7 from 0.6.1

Use the same private register. The release checks compare against the sealed 0.6.1 reader. The previous 3,540 decisions keep their work and occurrence IDs. Only the grades for R02 CM 37480 and R51 CM 143110 change. R96 adds 58 links. The next available identifiers are R97 and G03.

- `private/reconcile07.py` runs after the earlier decisions and after the 0.6 archive integration. The replay uses the preserved inputs. Do not refetch to reproduce a checkpoint. `queries07.json`, `refs07-*.json`, the source inventory and `access.jsonl` record searches, source locations, failures and the three browser retrievals. Wiley’s Supporting Information panel supplied both files. Marshall Digital Scholar supplied the thesis. Use `pdf03.py 07-c 07-d` with PDFium to regenerate local text if needed.
- `specimen_sheet` preserves each nonempty specimen cell, institution, original token, lot size and resolved Carnegie occurrence. `sheet_counts` compares all 257 species with archived analytical input counts. Retain the literal strings at F198 and M198 alongside their archive-based matches. Keep occurrences with calculated ratios distinct from final analytical membership.
- `hell07.tsv` records a separate transcription of the specimen identifiers, states, sex and lengths in the [second thesis copy](https://www.academia.edu/52817188/Natural_History_and_Sexual_Dimorphism_of_the_Eastern_Hellbender_Cryptobranchus_A_Alleganiensis). Compare to the primary PDF on file pages 71–74. `hellbenders` records the outcomes for all 109 rows. `hellbender_summary` compares the six primary measurements by sex, preserving the precision of both printed columns. The 2010 article reports cube root of mass. Its additional preservation comparison remains unassigned.
- `series_comparison` retains both sample sizes, page positions and seven means for 24 groups. The match tolerance allows rounding of the original results to three and two places. Four missing decimal points were checked visually on pages 34 and 36. `catalogue_history` stores five dated comparisons for the 61 focal records with matched full catalogue number, occurrence ID and quantity. `number_screen` records the separate cross-collection search. No replacement numbers were assigned in R02 or R51.
- Run `python -B private/decisions.py`, `python -B private/register.py` and `python -B scripts/coverage.py` before the build. The first command verifies the new results before the merge. Use the validation sequence below and preserve the earlier seals.

### Reader revision 0.6.1

This is a presentation update to the 0.6 research. To rebuild it, start with the intact 0.6 database and cached sources and use the validation sequence below. Do not merge research or regenerate coverage for this presentation change. The first three entries in `scripts/build.py` are the featured examples. The remaining entries go in the same expandable section as the Paleo review. Its count comes from the list.

`scripts/people.py` builds one entry per person from the dated sources and documented study roles. It also supplies the sort order for both person filters and the study dialogs. Keep the original bylines in citations. The R21 contributor entry depends on the affiliation and contribution statement in the existing article XML. Printed names with an unverified identity remain searchable within the study. The work counts open the full range with the All people filter selected. A person’s All people count can exceed their count as a Carnegie contributor when they published with other affiliations.

Both the 0.6 research register and the 0.6.1 reader remain sealed.

### Reproduce edition 0.6 from 0.5

Start with the current working database and the preserved source files. Keep the sealed 0.5 register intact. R18 and R23 retain their supporting files under the original study IDs. R95 is a separate study that reused measurements from R18. The next available IDs are R96 and G03.

- The private replay uses Python 3.14.2, openpyxl 3.1.5 and NumPy 2.4.2. The `refs06-*.json` lists, `fetch06.py`, `queries06.json` and `access.jsonl` record source discovery and HTTP outcomes. Use the saved copies for comparison. Repeating the network requests is unnecessary. `extract06.py` verifies the archive and extracts only the paper. `pdf03.py` handles text extraction. No code from the article deposit is run.
- `private/archive06.py` verifies both deposits and joins the printed voucher cells to all 190 individually identified Carnegie animals. The `loan_animals` rows retain suffixes, measurement and photo dates, row numbers, the input stage and the original number or range. A blank printed token for CM 72360 is intentional. Use `loan_species` for R18 worksheet cells, CSV rows, foot shape positions and complete trait checks. Rows include headers and start at one. Examine `bibliography` for the R23 supplement and `number_tests` for R02 and R51. The latter stores all one-edit alternatives within the printed species or historical genus before 2009, including undated records. No suggested alternate number is linked automatically.
- The R18 checks compare only traits with complete observations. Testing one omission at a time identifies the two non-Carnegie rows that account for the difference between the larger archive and the published total. There is no reverse calculation of unreported animal measurements. The R95 check calculates volumes and surface areas from all eleven input dimensions. It integrates the cone axis analytically and uses 48-point Gauss quadrature for the remaining angle, preserving the authors’ head formula. The ratio is calculated per animal before averaging. `ratio_check` holds 305 species results. Each must agree with the deposit within relative tolerance 10⁻⁹. Membership in the main analysis requires the deposited strict habitat, climate, region and tree intersection to agree exactly with the included species file.
- Run `python -B private/decisions.py`, `python -B private/register.py` and `python -B scripts/coverage.py` before the release checks below. These verify the older adjudications and the 213 additional December provider comparisons. The continuity test checks all 3,188 prior evidence IDs, the fourteen promotions, the 352 new rows and the distinction between calculated, retained and archived measurements. Preserve the original 7 December 2026 catalogue in every build.

### Earlier 0.5 evidence

The sealed 0.5 register added the 2009 supplement under R51. R02, R28, R32 and R38 retained their original IDs.

- `private/refs05-*.json`, `private/fetch05.py`, `private/queries05.json` and the access log identify the retrievals, searches and negative checks. Use the frozen source digests to distinguish this evidence from later versions at the same URLs. No network access is needed to replay the register.
- `private/esm05.py` indexes the 37 public page images with Tesseract and Pillow. The original images, OCR and spelling checks stay private. `private/adams05.tsv` records the visually checked CM groups in printed order. The page break within Eurycea junaluska follows the first two numbers. `python -B private/table05.py` verifies the 190 sample sizes from Appendix 4 against a second reading. Its total must be 1,262.
- `private/history05.py` reconciles the original lists, repeats, lots, other museums and two later spellings. It also checks the older descriptions and all 168 later provider records. Each later row must match dataset, GBIF ID, occurrence ID and full catalogue value. `provider_checks` keeps these rows distinct from the immutable input. `appendix_tokens` preserves all 571 entries in R51, including the three Field Museum alternatives without Carnegie evidence IDs.
- Run `python -B private/decisions.py` to check the research assertions. Then run `python -B private/register.py`, `python -B scripts/coverage.py` and the build and tests below. The continuity check verifies preserved IDs, grade changes, excluded tokens, the 471 confirmed records shared by R02 and R51, and the priority type histories. The sealed 0.4 reader is the comparison input.

### Earlier 0.4 evidence

Keep the sealed 0.3 folder read-only. The 0.4 additions are R69–R94 and the evidence refinements in R01, R02, R13, R28, R35 and R39. No new GBIF leads were promoted.

- The research files are local. The 0.4 URL batches are in `refs04-*.json`. `fetch04.py` records retrieval attempts in `access.jsonl`. Read `queries04.json`, `queries04b.json` and `queries04c.json` for search terms and outcomes. The cached PDFs and extracted text, the two original accessions, comparison catalogues and ledger images are under `private/sources/`. PDF page indices in the assertions use PDFium text separated by form feeds. `pdf03.py` also reads the later batches. An unavailable file may have been read through a public text or browser copy. R69 and R93 retain the identifiers and page references from those checks. Their full texts are not required to replay the decisions.
- `studies04.py` and `links04.py` retain bibliographic data, printed forms, local checks, exceptions and the exchange crosswalk. `teius04.py` checks the independent field number, accession and original specimen lists. `gibraltar04.py` groups the CM entries and sex symbols on printed pages 455–457 of R94. It reconciles two earlier lettered lots at record level. `history04.py` adds recipient catalogue evidence, including one change of confidence for a citation. The 32 histories in `type_trails` include uncertain recipient assignments. Only documented identifiers belong in `public_aliases`.
- Run `python -B private/decisions.py` to check the source assertions before merging. Run `python -B private/register.py` and `python -B scripts/coverage.py` before the build below. The screening tables include overlapping texts and out-of-period historical sources. Their row counts are independent of the number of reviewed outputs.
- `individual` means at least one confirmed use in any reviewed output. `exact` adds the article or museum serial condition for the first credit display. Search all outputs or select **Other specimen works** to find R74 and R92. R91 remains its own article even though the dissertation reproduces it.
- `continuity.py 0.3` compares the sealed files, catalogue triples, evidence and identifiers with the new page and register. Check the expected R01 and R28 changes, aliases, repeated records and focal-year counts before preparing the website.

### Earlier 0.3 evidence

The private `refs03-*.json` files identify the public sources. Use the cached files under `private/sources/` to reproduce the register offline. A failed request can have an independent successful source in another batch. The request history is in `access.jsonl`. The query batches are in `queries*.json`. The collection baseline remains the same.

- The frozen source inventory records SHA-256 for every private input. `pdf03.py` uses PDFium with form feeds between pages. The scan of Taylor’s article uses the library OCR text and a visual check of PDF page 425, printed p. 422. `folio03.py` reproduces page details. Rendered images stay private.
- `studies03.py`, `serial03.py` and `follow03.py` supply the new works and role credits. `series03.py`, `links03.py`, `rattlesnakes03.py`, `testudines03.py` and `notes03.py` retain the original series and per-record tests. `history03.py` applies the later evidence to R28 without modifying its earlier checkpoint. `trails03.py` keeps the Mindoro and Florida histories in `type_trails`. Only the Florida aliases are confirmed by reciprocal numbers.
- Run `python -B private/decisions.py` before merging to check the source text and catalogue assertions. After building, run `python -B scripts/continuity.py 0.2` to verify the previous private manifest, original evidence IDs, full catalogue triples, study identities, earlier uses and the specific R28 changes. For a later edition pass its predecessor as the argument. Keep prior manifests and their files unchanged.

## Validate and prepare one edition

Read the analysis and website instructions and check both working trees before each preparation. Update the edition and date together with the coverage statement and tests. Run from this project with the private register available. Keep Python assertions enabled.

```powershell
python -B scripts/build.py
python -B scripts/continuity.py 0.8
python -B scripts/verify.py
node scripts/check.cjs
node scripts/atlas.cjs
python -B scripts/website.py
python -B scripts/website.py --apply
python -B scripts/website.py --apply
python -B scripts/website.py --check
node scripts/check.cjs --hosted
node scripts/reuse.cjs
python -B scripts/directory.py
python -B scripts/selection.py
python -B ../review-style/check_review.py herps_literature deliverables/Carnegie_Herps_Audit_2005-2026.html
node ../review-style/check-links.cjs unused herps_literature
```

The converter requires a successful portable browser check for the exact file digest. Preview is read-only. Apply validates the current data and shared scripts before replacing the reader and updating its study sitemap parts and index references. It preserves prior local copies under `private/website-backup/`. A second application must report no changes. The first site's registration is already implemented in Webpage. Do not repeat the initial registration script. The portable and hosted HTML differ in navigation, metadata and website scripts. Their embedded JSON must be identical.

The browser checks block outside requests. The directory test uses only the site's loopback preview handler. The selection check exercises the publisher's local preparation branch with the prebuilt local sitemap inventory in place of network discovery, suppressing writes to other readers. It checks every selected file and separately compares the bird and Herps study URLs with their prepared registers. Use the website's intercepted analytics suite and `python -B -m unittest qa.test_herps_literature qa.test_discovery` there. Run `node ../review-style/check-links.cjs` for all local readers. It finds the sibling Paleo project automatically. Report stale companion links to the owner.

When the prepared taxonomy partner also has current literature links, run `node scripts/return_links.cjs` to check both directions on each host. A page can be prepared before its partner exists. Only run this extra check when both are available.

After validation run `python -B scripts/checkpoint.py` once for the new edition. Private, versioned folders contain exact HTML copies, inputs, mutable register rows, proof of both browser layouts and file hashes. From 0.4 onward the study sitemap also travels with the copies. Immediately run `python -B scripts/check_seal.py 0.9 --current` with the new version to compare the archive and the working tables in export order. Omit `--current` for an older edition once the database has moved on. Retain earlier versions. The canonical website command belongs to the owner. Nothing here runs publication.
