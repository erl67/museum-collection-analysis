# Carnegie Museum fossil mammal research handoff

**Start with [CM_Mammal_Identifications.csv](CM_Mammal_Identifications.csv).** The 4,128 original identifications cover 66,463 catalogue records and 3,448 distinct nonblank names. A record can describe a lot, cast or trace. Preserve original determinations and return findings separately for approval. All 15 research fields are blank.

## Reading the data

- `verbatimScientificName`, `higherClassification` and `identificationQualifier` preserve the original name, four museum classification slots and qualifier. The group key also includes `verbatimIdentification` and `verbatimTaxonRank`, both empty here. The 471 names with multiple group IDs need separate treatment.
- `museum_order`, `museum_family` and `museum_label` repeat the final three slots. `name_form`, `name_genus`, `name_epithet` and `third_epithet` describe wording. GBIF's `scientificName`, rank, classification, epithets and keys can differ. CM 181 gives *Merycoidodon culbertsoni* verbatim but only a genus match in GBIF.
- `specimen_count` counts occurrences. `type_count` counts type records, all 336 labeled Holotype. Preserve type status. Check original descriptions for type cases. Wikipedia searches provide orientation only.
- Join by `identification_id` to `specimen_context.csv` in the small transfer or `CM_Mammal_Specimens.csv` in the full archive. Use `specimen_id` for exceptions. Catalogue numbers repeat. A blank `atlas_layer` marks one of 18 GBIF fallback links.

## Scope

The museum class is MAMMALIA for all included records. GBIF agrees for 65,860 and leaves class blank for 603. CM 45501, 80455 and 88497 lack verbatim names. Preserve their different labels. Look at `scope_note` for possible mixed material, traces, coprolites and missing data.

[CM_Mammal_Ambiguous.csv](CM_Mammal_Ambiguous.csv) holds 126 separate cases, including 23 class conflicts, 23 questioned Mammalia, 29 INDET rows with the same Pteropodidae label, 10 possible mixed lots and 41 broad or missing class labels. Read `reason` and `detail`. Keep any membership suggestions separate by `specimen_id` with evidence. A `candidate_id` can group cases for investigation.

## Returning findings

Use the UTF-8 CSV headers in [return_templates](return_templates/). Return any completed subset. Preserve `CMI-` identification IDs and `CMVP-` specimen IDs exactly. Give new opinions, publications, names and conflicts stable, batch-prefixed IDs. Reuse a publication ID for the same work. Use ISO dates, quote fields containing commas or newlines and leave unknowns empty.

| CSV | One row describes |
| --- | --- |
| `opinions.csv` | One proposed treatment of one identification. Supply the supported name and classification, status, change, authority, evidence, confidence and review status. Include researcher, date and scope. |
| `publications.csv` | One full citation with a bare DOI and source URL when available. |
| `opinion_references.csv` | One opinion and reference pair. Use a role such as primary, additional or opposing. Put pages or figures in `locator`. |
| `historical_names.csv` and `name_references.csv` | One historical usage or synonym linked to an opinion, with separate links to supporting references. |
| `conflicts.csv` | Two different opinions on the same identification and a short account of their disagreement. |
| `opinion_specimens.csv` | One specimen within the opinion's group. List the affected specimens for partial findings. Without these links the opinion covers the whole group. |

Return `opinions.csv` and any related tables with data. This optional check verifies keys and relationships entirely in memory.

```text
python scripts/check_return.py path/to/returned_csv_folder
```

Source  [Carnegie Museums CM Vertebrate Paleontology Collection](https://doi.org/10.15468/hw4khc), 12 December 2026 export. The source checksum and extraction totals are in [summary.json](summary.json).
