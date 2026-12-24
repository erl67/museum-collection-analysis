# Carnegie Museum vertebrate paleontology mammal review

**Phase 1 covers dataset preparation.** [Open the Excel workbook](outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review.xlsx) or [read the handoff](RESEARCH_HANDOFF.md). All original determinations are intact. No accepted names, synonymies, confidence judgments or other research outcomes have been entered.

The two local ZIP files in `transfer/` serve different purposes. Send `CM_Mammal_Research_Handoff.zip` to the research conversation for the identification list, compact specimen context, ambiguous records and return templates. `CM_Mammal_Phase_1.zip` also carries the full specimen CSV, workbook, database and reproducible build. Both include hashes of their contents. The original input file stays outside both packages.

## Coverage

The input is `G:\My Drive\ornis\GBIF\CM_Vertebrate_Paleontology.csv`, the 12 December 2026 export for the [Carnegie Museums CM Vertebrate Paleontology Collection](https://doi.org/10.15468/hw4khc), GBIF dataset `6720aee6-2aad-446d-bb97-ba009d1b5666`. The source file is read-only. Its SHA-256 matched before and after preparation.

```text
52be1e7e1165890e38e111f60f99b38293c3471049ba850cf1adefcf24f2da29
```

| Disposition | Catalogue records | Basis |
| --- | ---: | --- |
| Included | 66,463 | 65,860 agreements plus 603 explicit museum Mammalia with a blank GBIF class |
| Ambiguous | 126 | Separate queue for possible mammals, conflicts and uncertain lots |
| Excluded | 17,720 | 17,718 other classifications and two contextual mentions |
| **Source** | **84,309** | **84,309 unique GBIF IDs and occurrence IDs, 84,296 catalogue numbers** |

One row is one source occurrence. Lots, casts, traces, extinct and extant names, historical classifications and indeterminate mammal identifications stay in scope. No age, name-resolution, geography or preservation filter was applied. The included records have 66,456 distinct catalogue numbers and include 336 labeled holotypes. No counts estimate the number of individuals.

### How the screen works

The script parses all 231 columns as UTF-8 text. It compares the first pipe-delimited slot of `higherClassification` against GBIF `class` and checks `classKey`. The screening comparison trims whitespace and folds case. The stored source values retain spelling, punctuation, spacing and empty fields. Inclusion requires an unqualified museum class of MAMMALIA plus a GBIF class of Mammalia or blank. A qualifier below class does not disqualify a mammal.

The full-file inspection also checked the classification slots, original and GBIF names, flags, preparation text, remarks, and associated taxa for mammal terms and other signals. A general mention alone cannot establish that the object is a mammal. CM 1471 describes a plate found among mammal fragments and CM 8702 records tooth marks on a reptile bone. Both exclusions have distinct reasons in [screening.csv](screening.csv).

| Ambiguous reason | Rows | What needs checking |
| --- | ---: | --- |
| `indet` | 29 | INDET in the museum hierarchy with the same Pteropodidae label across different preparations |
| `questioned` | 23 | The museum class is MAMMALIA? |
| `tetrapod` | 21 | A broad TETROPODA label paired with Amphibia |
| `broad` | 20 | Broad, missing or unresolved class, including Vertebrata and Chordata |
| `class_conflict` | 14 | Museum Mammalia with 12 Aves and two Teleostei interpretations |
| `mixed` | 10 | Possible mammal material alongside other taxa, including horse teeth in CM 337 |
| `reverse_conflict` | 9 | GBIF Mammalia under a different explicit museum class |

All 65,921 GBIF Mammalia records are accounted for, with 65,860 included and 61 ambiguous. All 66,477 exact museum Mammalia records are accounted for, with 66,463 included and 14 ambiguous. These two cross-checks overlap. The ambiguous records are excluded from all main review counts. An included occurrence with an explicit mammal identification may describe more material. Filter `scope_note` for possible mixed lots, rodent traces, coprolites and missing values. Those notes do not split or reidentify a lot.

## Files and fields

| File | Contents |
| --- | --- |
| [Workbook](outputs/01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98/CM_Mammal_Taxonomy_Review.xlsx) | Specimens, Taxonomy Review, Ambiguous Records and Summary. The first three sheets have filters, a frozen header and two frozen columns. |
| [Specimens](CM_Mammal_Specimens.csv) and [ambiguous records](CM_Mammal_Ambiguous.csv) | Every original field in original order, followed by keys, source row, scope or reason, layer and link. Read identifiers as text. |
| [Identifications](CM_Mammal_Identifications.csv) | One row per original identification with counts, source classification, GBIF context, search terms and 15 empty research columns. |
| [Research database](CM_Mammal_Research.sqlite) | Source data, screening ledger, relationships and empty evidence tables. |
| [Source column inventory](source_columns.csv) | All 231 headers in source order with missing counts for both sets and distinct nonblank counts for the included records. A literal question mark counts as present. |
| [Workbook column map](workbook_columns.json) | Left-to-right field keys for all three data worksheets. The workbook moves the most useful columns forward. |
| [Screening ledger](screening.csv) | One disposition and reason for every source occurrence. |
| [Atlas exceptions](atlas_exceptions.csv) | The 18 included occurrences without a matching Atlas card. |
| [Summary](summary.json) and [validation](validation.json) | Counts, missingness, checksums, relationship tests and link checks. |
| [Research handoff](RESEARCH_HANDOFF.md) and [templates](return_templates/) | Transfer instructions, evidence fields and normalized CSV headers. |

### Reading the workbook

The [AviList Types workbook](../AviList%20Taxonomy%20Review/AviList_Types_taxonomic_review.xlsx) supplied the Arial typography, navy headers, two frozen columns, catalogue links and source-row convention. The new workbook keeps the requested four sheets. In **Specimens**, column A is clickable and the original text `catalogNumber` is also present. Column B is the verbatim scientific name. The following fields split uncomplicated name strings and reproduce museum family and order slots. The unmodified GBIF `genus`, `specificEpithet`, `infraspecificEpithet`, `family`, `order`, `class`, `taxonRank`, `scientificName` and `acceptedScientificName` remain source fields. They do not represent review decisions.

**Taxonomy Review** uses columns A–F for the name, count, original classification, qualifier, Wikipedia search and ID. G–U are blank research fields. V onward supplies name form, type count, museum components and GBIF fields. **Ambiguous Records** puts the reason beside each link. **Summary** gives two different breakdowns. GBIF rank comes from `taxonRank`. The form describes the text as supplied. For example, 27,051 occurrences have binomial or trinomial forms but no GBIF species or subspecies rank. The name-form rules preserve qualified and alternative strings in full. Simple third epithets appear separately. Punctuation, alternatives, descriptive terms and uncertain combinations can lead to a broader search. No parsed field establishes rank or validity.

### Keys and joins

- `source_row` is the logical CSV record number with header 1. Use it for tracing within this export.
- `specimen_id` is `CMVP-` plus the exact GBIF occurrence number. The original `gbifID`, `occurrenceID` and `catalogNumber` remain available. Never join by catalogue number alone.
- `identification_id` is `CMI-` plus the first 20 lowercase hex characters of SHA-256 over the UTF-8, compact, unescaped-Unicode JSON array `["CM-VP-v1", verbatimScientificName, higherClassification, identificationQualifier, verbatimIdentification, verbatimTaxonRank]`. Each field is its exact source string, including blanks. The two final fields are empty throughout this subset. File order, specimen counts, GBIF interpretations and research results are outside the key. The build rejects collisions and inconsistent group context.
- `candidate_id` uses the same recipe for the 29 ambiguous identification groups. The 126 occurrences remain separate. Each group requires a membership decision before inclusion.

There are 4,128 original identification groups, 3,448 distinct nonblank verbatim names and three unnamed groups. Of the nonblank names, 471 occur in multiple groups. Treat them independently. The difference between a name and an identification matters when the catalogue uses different qualifiers or historical family assignments.

### Links

The Atlas reader builds `layer` and `record` parameters in [site/app.js](https://github.com/erl67/museum-atlas/blob/main/site/app.js). [site/chunks.js](https://github.com/erl67/museum-atlas/blob/main/site/chunks.js) constructs each layer from the collection and preparation group. The build reads the local Atlas manifests and compressed chunks, checks their hashes and joins by GBIF ID with an exact catalogue-number check. Both local editions agreed on 84,284 cards. An example is [CM 181](https://cmbirds.org/atlas/paleo?layer=paleontology-skull&record=181). All 126 ambiguous records and 66,445 included records have card links.

The Atlas importer omits 25 occurrences across 13 duplicate numbers. Of the included records, 18 use the exact [GBIF occurrence](https://www.gbif.org/occurrence/1271929670) pattern instead. The Atlas retains only the [holotype under CM 1159](https://cmbirds.org/atlas/paleo?layer=paleontology-types&record=1159). A blank `atlas_layer` and the label **GBIF fallback** distinguish these cases. The workbook uses `HYPERLINK` formulas to accommodate more records than the [Excel worksheet hyperlink limit](https://support.microsoft.com/en-us/excel/excel-specifications-and-limits).

Following the AviList convention, [Wikipedia searches](https://en.wikipedia.org/wiki/Help:Searching) use 2,717 species-level queries, 1,064 genus queries, 339 higher-name queries and five full-name queries. The three unnamed groups have no link. These are encoded searches. They do not imply a particular article exists or supply taxonomic evidence.

## Database

The [schema](scripts/schema.sql) defines `screening`, `identifications`, `specimens`, `ambiguous_records` and the seven research tables. Read the `source_records` view for every retained original field. Its generated definition restores invariant fields, including blank columns, alongside `source_values`. The `identification_counts` view aggregates the specimen links. Use `PRAGMA foreign_keys=ON` with each writable SQLite connection. This read-only example returns one row per included occurrence.

```sql
SELECT s.specimen_id, s.identification_id, e.source_row, e.catalogNumber,
       r.verbatimScientificName, r.higherClassification, r.identificationQualifier
FROM specimens AS s
JOIN screening AS e USING (specimen_id)
JOIN source_records AS r ON r.source_row = e.source_row
ORDER BY e.source_row
```

The `opinion_specimens` and `conflicts` tables use composite foreign keys to keep their links within the correct identification. The [handoff](RESEARCH_HANDOFF.md) describes how to link multiple opinions, references, synonyms and specimen-specific exceptions. The return checker reads CSVs into an in-memory database. It cannot apply a taxonomic change.

## Reproduce and validate

Run in a fresh copy of this folder with the original CSV and the sibling `museum-atlas` checkout. Python 3.11 or newer uses only its standard library for the data build. Workbook generation needs Node with `@oai/artifact-tool` available under `node_modules`. This build used the bundled Codex runtime 26.1218.11356. The optional Atlas browser test uses Playwright and Edge on Windows. The optional independent reader test uses LibreOffice's bundled Python.

On a Windows machine with the bundled runtime, set up the Node dependency folder once if it is missing. The junction points to the runtime's packages. Keep the runtime itself outside the project and archives.

```powershell
$runtime = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies'
$packages = Join-Path $runtime 'node\node_modules'
if (-not (Test-Path -LiteralPath 'node_modules')) {
    New-Item -ItemType Junction -Path 'node_modules' -Target $packages
}
```

Then run the following from the review directory.

```powershell
python scripts/prepare.py
python scripts/build.py --jobs 2 --size 1700 --resume
node scripts/check_atlas.mjs
& 'C:\Program Files\LibreOffice\program\python.exe' -B scripts/check_office.py
python scripts/verify.py
python scripts/check_return.py return_templates --self-test
python scripts/package.py
```

Use `--source` and `--atlas` on the preparation and verification commands to override the defaults. The optional browser test accepts the Python executable and Atlas root as positional arguments. The build accepts `--node` for a specific executable. The source checksum is pinned because exclusions and mixed lots were reviewed against this export. Work in a separate folder for a different release or for any post-research rebuild.

The workbook builder exports bounded row blocks with the same styles and literal catalogue links, then streams their rows into a new Excel package. Resume checks use both input and output hashes. Validation checks each original value against the CSV, SQLite view and saved worksheet, tests the entire link and grouping relationship, inspects formula results and reconciles counts. The browser test opens actual cards on loopback with outside requests blocked. No live deployment is assumed.

The collection export declares CC0 1.0. The [project license](../LICENSE) covers project work. Third-party sites and references retain their own terms.
