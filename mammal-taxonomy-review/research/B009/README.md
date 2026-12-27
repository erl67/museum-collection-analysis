# CMVP-B009 · Mammal holotypes

**Documentary comparisons complete · 26 December 2026 UTC.** [Open the holotype review](B009_review.html#review) in the full specimen viewer. Choose **More filters → Original holotype finding** to see discrepancies or records needing evidence within the first 179. **Type follow-up → Discrepancies** combines both batches with the new [B011 evidence](../B011/README.md). [B010](../B010/README.md) covers the other 157 holotypes and the age investigation. The original ZIP contains the earlier holotype-only report. The 87 groups remaining after the first pass added 88 specimen comparisons, including the two preliminary leads. All 179 findings await approval. No specimen was physically examined. No museum name, identification, type flag, locality or B008 assessment has changed.

| B009 finding | Flagged records | Interpretation |
|---|---:|---|
| Agreement | 71 | Evidence supports the cited specimen details |
| Partial match | 47 | Some details align but a specific question remains |
| Discrepancy | 33 | Accounts, figures or records conflict |
| Needs review | 28 | Available evidence cannot establish the type |
| **Total** | **179** | **175 original identification groups** |

The selected B008 groups comprised 155 assessed as *Needs review* and 20 as *Unresolved*. Positions 1, 21, 22 and 23 each have two flags. The 4,626 records in those groups include other occurrences. This pass addresses only the 179 flagged records in that selection. It does not apply a type designation to other records. The full mammal dataset has 336 holotype flags.

In the project workbook **CM_Mammal_Taxonomy_Review_B009.xlsx**, filter **Holotype Review** column C by finding. D and E are the decision and notes for that specimen. Columns H–J give references and locations in the sources. W–Z carry the stable IDs. Summary rows 70–77 count findings separately from the 5,099 existing opinions on **Decisions**. Excel does not write decisions back to SQLite.

## What to review first

- **CM 9561 and CM 722** both record DO 62 at Toston in 1898. Douglass describes a type under 62. [Tabrum’s abstract](https://vertpaleo.org/wp-content/uploads/2021/04/SVP-Abstract-Book_12_web.pdf#page=183) instead connects CM 9561 to *Colodon kayi*, field 18/39, Sage Creek in 1939. CM 9559 and CM 12088 corroborate the field context. Inspect Hough’s designation, labels, contacts between teeth and the accession ledger before any reassignment.
- **CM 843 and CM 2938** each match the anatomy in a paper with conflicting printed numbers. [Douglass, p. 189](https://archive.org/download/annalsofcarnegie02carn/page/n202_w970.jpg) gives 842 in the heading and 843 in fig. 27. [Peterson, p. 66](https://archive.org/download/annalsofcarnegie12carn/page/n147_w970.jpg) gives 2938 in the type paragraph and 2930 in fig. 7. The other numbers are recorded as different animals. Retain both readings for each paper.
- **CM 11879 A, 11879 and 11881** need joint inventory review across two groups. [Peterson, p. 352](https://archive.org/download/annalsofcarnegi221934carn/page/n449_w970.jpg) distinguishes skull and jaws, associated postcrania and paratype skull. Check the July 1981 preparation note.
- **CM 725 A and CM 37448** have later references to a lectotype and a neotype respectively. Trace each act of selection before considering a different flag. Keep the catalogue suffix on 725 A.
- **CM 705 and CM 755** have explicit numeric links in [Douglass’s 1909 inventory](https://doi.org/10.5962/p.331031), pp. 472–473. The two lower jaws are distinct from upper material he referred tentatively. The paper gives competing referrals for 2146.

- **CM 29120** matches the figure and descriptive text in [Black, p. 255](https://archive.org/download/annalsofcarnegi471978carn/page/255.jpg). The printed type line gives 29102. The catalogue puts CM 29102 in Egypt. Check the register before treating this as a transposition.
- **CM 11658** is called a neotype by [Simpson, p. 111](https://archive.org/download/annalsofcar1919291930carn/page/111.jpg) and [Davis](https://www.app.pan.pl/archive/published/app52/app52-217.pdf). Retain the original holotype flag pending a decision on the designation.
- **CM 1159** appears on two museum records. The K-5 dentary matches the anatomy and station described for CM 41159. See [Krishtalka and Stucky, p. 221](https://archive.org/download/annalsofcarnegi521983carn/page/221.jpg). Keep both occurrence IDs distinct.
- **CM 84662** is flagged, while [Korth](https://www.academia.edu/14556662/Paludicola_vol_8_issue_1_September_2010) identifies 84658 as type. Check the dimensions and degree of wear on both teeth.

## Outstanding evidence

1. **Position 5 · CM 11847.** Kelly et al. leave the stratigraphic member and classification open. Check [Scott 1945](https://doi.org/10.2307/1005542), particularly the reported pp. 218–219, and Kay’s 1931 field material for the West Fork of Halfway Hollow. No direct type-number confirmation was obtained.
2. **Position 15 · CM 14399.** The Badwater locality 6 row is unique among 21 records with field 13/62. The other 20 record locality 7. The field identifier may have been used by different teams. Check field logs, then Dawson’s 2019 specimen list. The paper’s abstract alone cannot tie *Natrona* to these upper molars.
3. **Position 21 · CM 9911 and CM 78391.** Retrieve the type paragraphs from Korth and Tabrum (2011), B008 reference CMVP-B003-R3028. Compare the 1937 Dry Hollow jaw with the Matador Ranch No. 1 jaw collected in 2000 separately.
4. Review unresolved follow-ups on compared entries independently. B008 decisions remain pending. Continue here without repeating the extraction or moving work to another conversation.

## Evidence and integration

The standalone **CMVP-B009-evidence.sqlite** and **B009_review.csv** sit alongside this file in the project and under `b009/` in the ZIP. The database is a research supplement. The ZIP retains the seven B008 exchange CSVs under `sqlite/` and its `excel/Taxonomy_Review.csv` byte for byte. The 4,128 group assessments and 5,099 existing opinions remain unchanged. New B009 evidence is stored separately under `b009/`. It has no implied opinion, approval or automatic writeback. Use the supplement for B009, leaving the earlier exchange files as the baseline.

| Object | Unit and linkage |
|---|---|
| b009_groups | One original CMI group, B008 group opinion, original classification, prior assessment and one queue position |
| b009_flags | One original CMVP specimen with type flag, locality, date, preparation, existing Atlas URL and B008 comparison |
| b009_findings | One finding ID for one specimen. The assessment, scope of follow-up, reading method, date and pending state stay separate from B008 |
| b009_sources | One reference ID per work. 112 existing citations and nine additional works. Access notes distinguish supporting material from leads |
| b009_citations | Main and comparison works by finding ID with a combined locator for the comparison. “Main” denotes the principal work consulted, which can be a later account |
| b009_related_records | Other specimens linked for comparison only. A relationship does not identify a synonym or extend a type series |
| b009_review | Read-only view of every flag including the queue, available in flat CSV form. Group totals repeat across multiple flags |

For integration, use the finding ID and exact tuple of `specimen_id`, `identification_id` and `baseline_opinion_id`. Do not regenerate keys from names, catalogue strings or row positions. Record any later decision against the specific evidence and affected opinion. Never promote the finding to a whole-group change by default. The B008 comparison and its citations are context, not newly verified conclusions.

The reading method tells whether the key observation came from a page scan, digitized text, a PDF, indexed extracts or an abstract. Scan checks of particular lines do not constitute image verification of every cited page. Searchable historical texts can corrupt letters, numbers and superscripts. Verify those against the original pages or objects where material. Consulted sources are linked, not bundled. Bibliographic details reused from B008 retain their existing date qualifications.

## Rebuild and verification

These instructions concern the historical B009 batch. For the current viewer and workbook, follow the [B011 instructions](../B011/README.md) with the saved B009 and B010 inputs in place.

In the existing project run `python scripts/research_b009.py` with Python 3.11 or newer. It reads the pinned B008 database in read-only mode and checks the original integrated workbook and return archive by SHA-256. The source inputs for B009 are `findings.json`, `sources.json` and `comparisons.json`. Each comparison contains finding ID, related specimen ID, original identification ID and a catalogue check string in that order. The archive report uses `research/B009/review.html`. The project viewer uses `scripts/specimen_review.html`. Run `python scripts/specimen_review.py` to refresh the viewer without rebuilding the batch. The copies under `rebuild/` in the ZIP are for use with this repository and its existing baseline. Each build regenerates the review outputs, so preserve edited notes separately.

The build checks queue membership independently from the source flags, all stable keys and scopes, the Badwater frequency check, foreign keys, source and locator coverage, CSV round trips, unchanged B008 exchange files, the repository’s return checker and archive checksums. The manifest reports counts. Structural validation cannot establish the current taxonomy. The B008 workbook, museum records and GBIF data remain outside the write path.

The evidence ZIP retains the historical CSVs. The current workbook is a separate project output. The first-pass ZIP was preserved locally as `transfer/CMVP-B009-pass1.zip`. The earlier B008 wording and machine column names remain in historical sources to preserve compatibility.

### Workbook checks

Run `python scripts/workbook_b009.py verify` to compare the saved workbook with both databases. For a fresh build with the project dependencies, run these commands in order in the project folder after building the evidence. Assembly refuses to overwrite an existing B009 workbook.

```text
python scripts/workbook_b009.py prepare
node --max-old-space-size=7400 scripts/workbook.mjs b009
python scripts/workbook_b009.py assemble
python scripts/workbook_b009.py verify
```

The existing block assembly reuses the unchanged Phase 1 specimen sheet. The workbook check verifies all original keys, filters, frozen headers, links, decision lists and summary counts. An optional independent check runs `scripts/check_office.py --b009` with the LibreOffice Python interpreter in an isolated profile.
