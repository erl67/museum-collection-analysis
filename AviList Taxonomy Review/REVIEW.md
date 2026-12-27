# Bird specimen review

[Open the review](review/index.html) · [Follow-up results](research/README.md) · [Validation totals and file hashes](validation.json) · [Earlier worksheets](README.md#earlier-reviews)

Only `review/index.html` is needed for distribution. It contains its own styles, scripts, catalogue data, sources, contact link and Bird Projects footer. The museum disclaimer follows the sources. A current browser with gzip decompression support can open the file directly. Following an external link requires internet access. The page has no publishing or write-back function.

## What was compared

Each row represents a catalogue number in the [ORNIS Bird Catalogue](https://cmbirds.org/ornis/) snapshot of 20 August 2026. An egg set can include more than one egg. The 207,377 records have 12,952 distinct recorded name strings, including incomplete identifications and placeholders. All nine [Museum Atlas](https://cmbirds.org/atlas/) preparation groups are available, with the verbatim preparation shown in the expanded record. The type status filter independently checks the ORNIS type field.

The sole checklist for accepted names is the [extended AviList v2026 release](https://www.avilist.org/checklist/v2026/) of 20 October 2026. Row numbers and sequence numbers refer to this edition. The taxon and species identifiers come from that same file. The reader retains the original scientific name, structured fields, classification, previous identifications and type wording. Its proposals are independent of the museum.

| Finding | Records | Interpretation |
| --- | ---: | --- |
| Match | 174,485 | The recorded name, separate name fields, family and order agree. |
| Update | 30,016 | A proposed change has support in the comparison. Check the evidence before applying it. |
| Review | 2,158 | Inspect the original identification, locality, species limits, mixed formula, type history or conflicting fields. |
| Unresolved | 485 | Evidence is insufficient to place the record. |
| Outside scope | 1 | The elephant bird has no AviList entry. |
| No specimen | 232 | Retained ORNIS placeholders. |

The Skins group contains 169,811 records. These include 26,247 proposed updates, 1,699 for review and 27 unresolved. The date filter uses the recorded collecting year. The sole 1560 value, S2067, is preserved at a separate position before the 1840–2022 scale. All time includes 7,765 undated records.

## Follow-up on flagged records

The first pass left 7,676 records in Review and 561 Unresolved. The [follow-up](research/README.md) has resolved 5,594 of those 8,237 comparisons, including 4,793 skins. The [skin review](research/skins.csv) checked 465 additional records. Its first pass placed 324. [Rechecking the 141 holds](research/revisit.csv) yielded 57 more proposed updates and five matches, leaving 79 open. Of these 62 placements, 34 draw on series or geographic evidence and 28 map the recorded determination without independently establishing the specimen’s identity. The [review of those 79](research/deep.csv) adds 18 proposed updates, including 11 supported by populations or series and seven mappings of recorded names. The 61 remaining holds identify the next evidence needed. The earlier [subspecies review](research/subspecies.csv) revisited all 698 skins previously placed to species alone and 18 related records. It proposes subspecies for 389 of the 698. Of the other 309, 281 need further evidence to distinguish populations and 28 are placed in a species with no AviList subspecies. All 309 remain in Review. The [record ledger](research/records.csv) preserves all original outcomes and comparisons, including cases awaiting further research. In the page, use **Evidence & links** to see each group.

## How to use the findings

- Selecting **Types** under Preparation narrows the review outcomes to 304 matches, 169 updates, 60 Review and one Unresolved. Selecting **Syntype** first shows 13 under Types out of 40 syntypes. Each dropdown counts each record once for each applicable option using all other selections, dates and search criteria. The first option removes just that filter. A selected option with no matches remains available to clear.
- Under **Evidence & links**, choose **Skin follow-up**, **Skin placements** or **Skins held for evidence**. These select all 465, the 404 with a proposed placement or match, and the 61 still open. The [first pass](scripts/skins.tsv) and [recheck](scripts/revisit.tsv) apply only to the listed catalogue numbers. The build checks that each round covers precisely the preceding holds, including the [final 79](scripts/deep.tsv).
- Choose **Review of 141 skins** for the first recheck. **Placements from 141** preserves the 62 placements from that round. Expand **Earlier skin review** for the original hold. These records also show the ORNIS continent, accession and other catalogue numbers where recorded. The continent, accession and other number columns cover only these 141.
- Choose **Review of 79 skins** for the latest group. **Placements from 79** includes the 11 series or locality placements and seven recorded name mappings. The three **Held** filters group the rest by the main evidence needed. The CSV preserves the previous hold, latest basis, evidence needed and available elevation, field notes, age comments, reproductive condition, disposition, T number and remarks. These additional columns cover only the 79. A blank outside this set says nothing about the underlying ORNIS data.
- Under **Evidence & links**, choose **Subspecies review** for the 698 skins. **Subspecies proposed**, **Subspecies still open** and **No subspecies in AviList** partition that set. **Related records checked** shows the other 18. Expand **Previous comparison** to see the earlier reasoning. CSV exports include both the earlier comparison and the original description links for alternative taxa where available.
- Search **P1933** for a conflict between the scientific name and the genus, epithet, family and order fields. Search **E85** for the Warbling Vireo split, its [public discussion](https://github.com/aviantaxonomy/Proposals-Public/blob/main/v2026/taxonomic/issues/21.md) and the [Carpenter et al. study](https://doi.org/10.1038/s41437-022-00529-x).
- Under **Change or issue**, choose **Family** for all proposed family differences or **Source disagreement** for 85 egg records whose earlier scientific names differ from ORNIS. A discrepancy can reflect a revision between exports.
- Under **Evidence & links**, choose **Reassessed outcomes** for the 663 records with a different result in at least one earlier audit. The page compares 10,174 egg, 6,836 fluid and 534 type worksheet entries to 17,543 distinct catalogue numbers. E841 belongs to both the egg and type reviews. It is associated with holotype P57348 and has no type designation of its own.
- The saved workbooks supplied 2,196 earlier affected rows. The review checks their catalogue numbers, names, structured fields, counts, proposed taxa and identifiers. It preserves earlier proposals alongside the new findings. The comparisons use the saved copies. Changes made only in Google Sheets after those copies were saved are outside this audit.
- **Source index** searches decision text, reference titles and all 520 holotype accounts. The linked record counts can include a decision about the genus, parent species or other candidate in a comparison. Each record shows the scope. **Download CSV** exports every selected record across all pages, including source URLs, earlier outcomes and type entries.

## Evidence and limits

The review compares the full ORNIS name with its separate fields, rank, order and family. It checks historical combinations against the names under which AviList taxa were originally described. Earlier workbooks and the Atlas name index provide candidate combinations. Every proposed taxon is checked against the AviList row. Shared epithets, spelling similarities and range clues can suggest comparisons. They cannot by themselves establish a specimen's identity. The [individual comparisons](scripts/candidates.tsv) and [range checks](scripts/ranges.tsv) record targeted exceptions. A leading question mark in the comparisons column leaves the choice open. A question mark in a location column indicates missing or unknown provenance.

The review gives extra scrutiny to cases where an older name remains accepted with narrower limits. P29784 illustrates the western and eastern Marsh Wren comparison. Some uncertain records show several possible taxa. All hybrids and intergrades retain their original wording without a single assigned taxon ID. The range checks are selective. Morphology, specimen labels, expedition chronology and every collecting locality have not been independently verified.

The source index contains 881 AviList decision summaries, 885 distinct [public GitHub discussion paths](https://github.com/aviantaxonomy/Proposals-Public) and 1,254 bibliography entries. Decision codes, cross-references and subitems were checked against the public proposal indexes. The checklist's correction entry links to [AviList errata](https://www.avilist.org/checklist/errata/). The bibliography includes research, proposals and other cited material. There are 828 entries with direct URLs. A labelled literature search is available for the rest. The review connects 28,334 proposed updates to a bibliography entry. Some accepted combinations and field corrections have no separate study attached. The links are research leads. The checks do not establish that every paper is accessible or independently supports each identification.

### Types and holotypes

**Holotypes** selects the 520 ORNIS records explicitly designated as such. **Preparation → Types** selects all 534 Atlas entries, which are the same set as the original Types workbook. These include 13 syntypes and the associated egg set [E841](https://cmbirds.org/ornis/?E841) alongside the holotypes. E841 also belongs to Eggs. It counts once in the collection and once in each preparation filter. ORNIS designates the parent [P57348](https://cmbirds.org/ornis/?P57348) as the holotype.

**ORNIS Types** selects 755 catalogue records across the nine preparation groups. These comprise 520 holotypes, 132 paratypes, 40 syntypes, 36 paratopotypes, 25 paralectotypes and 2 lectotypes. Topotypes are available separately.

For every holotype the reader gives the ORNIS name, citation and a link for the publication in which the name was described. This can differ from the description of the current comparison taxon. Links use the original name and authority, the named publication, or a second description in the same paper identified by author, year and title.

| Destination | Holotypes |
| --- | ---: |
| Original description link in AviList | 329 |
| Separately identified publication | 45 |
| Another entry in the same paper | 131 |
| Journal volume or issue | 8 |
| Library lookup for the correct book volume by ISBN | 7 |

**Type citation** flags 18 records with differing spellings, page citations or publication years. These differences require inspection of the printed source. The page reporting the name and the page designating the type can differ. Of 22 skin records with discordant original type names, **Type series reviewed** identifies 15 proposals supported by the original name and locality or a published specimen list. **Type conflict** retains the seven open cases. See P16981 for the 1890/1891 date and pages 307/308. S16532 remains an unidentified bone, separate from S16531.

### Collection links

Both the ORNIS and Atlas destinations were checked for all 207,377 catalogue numbers against the local site release indexes. Additional links cover 10,294 egg-slip records, 1,900 taxidermy records and 2,911 records with field-note number matches. The field-note index excludes its documented conflicts. Confirm an expedition and date before relying on a number match. A catalogue link does not establish a particular mounted specimen's identity in a group photograph. The website routes follow the canonical Bird Projects domain, `cmbirds.org`.

## Rebuilding and testing

Run from this directory. The checked-in page works independently of the build inputs. A local rebuild needs Python 3.11 or later, Node with `@oai/artifact-tool` for read-only workbook imports, Playwright with Chromium or Edge for the browser test, and the matching local release files.

1. Keep the three saved review workbooks in this folder. Put copies of `AviList-v2026-20Oct2026-extended-version.xlsx` and `EggSlipReorganizationProject_FULL.xlsx - Full List.csv` in the ignored `.work` directory as `AviList.xlsx` and `eggs-source.csv`.
2. The sibling `ericlaslo-website` checkout supplies the public ORNIS manifest and data, local sitemaps, Research directory footer and shared assets in `dist`, plus `local/egg-site/egg-reader/catalogue.json`. The sibling `museum-atlas` checkout supplies `reference/avilist-aliases.json`. The pinned [discussion index](scripts/proposals.json) contains the numeric filenames from the v2025 taxonomic and nomenclature and v2026 taxonomic directories. Recheck those manifests when changing editions.
3. With Node modules available under `.work/node_modules`, the following commands keep working extracts and browser downloads out of version control.

```powershell
Copy-Item -LiteralPath scripts/read-inputs.mjs -Destination .work/read-inputs.mjs -Force
node .work/read-inputs.mjs
python scripts/build.py
Copy-Item -LiteralPath scripts/check-review.mjs -Destination .work/check-review.mjs -Force
node .work/check-review.mjs --all
python scripts/verify.py --csv
```

For an interface-only edit, `python scripts/build.py --cached` reuses the last full comparison. Run the full build after any data or reconciliation change. The verifier decodes the actual HTML, checks the file digest, compares the embedded data to ORNIS and AviList, and checks browser CSV downloads of all 465 skins in the follow-up, 404 placements, 61 holds, all 79 recent reviews, the 18 new placements and each evidence group, all 141 earlier rechecks, 62 placements from that round and their 34 and 28 evidence groups, all 698 targeted skins, 520 holotypes, 534 Atlas Types and all 207,377 records. Adding `--baseline` also compares five local snapshots. `.work/first.json` holds the initial release, `.work/second.json` precedes the subspecies work, `.work/third.json` precedes the 465-skin review, `.work/fourth.json` precedes the 141-skin recheck and `.work/fifth.json` precedes the 79-skin review. The browser test blocks network requests and exercises search, linked records, filters, navigation, the source index and screen widths from 320 to 1,340 pixels.

AviList Core Team. 2026. [*AviList, The Global Avian Checklist*, v2026](https://doi.org/10.2173/avilist.v2026). Checklist material and decision summaries used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
