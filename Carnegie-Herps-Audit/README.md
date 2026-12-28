# Carnegie Herpetology literature review

Read the [current checkpoint](CHECKPOINT.md) before resuming. The [standalone page](deliverables/Carnegie_Herps_Audit_2005-2026.html) contains the complete public register. The hosted route is `research/herps/literature/`. The Herps taxonomy project owns its companion and the Atlas project owns its maps.

## Local research

The project uses Python, SQLite, the shared `../review-style` components, and Node with Playwright and Edge for browser checks. The original Darwin Core Archive, the Atlas and the website's assigned snake icon are read-only inputs. The website also supplies the last prepared taxonomy reader when present. All raw texts, spreadsheets, source rows, research scripts with private details, browser outputs, logs and checkpoint inputs stay under the ignored `private/` directory. Preserve that directory locally. The public repository alone cannot reconstruct the private register.

- `private/audit.sqlite` is cumulative. The immutable input tables are `snapshot`, `headers`, `occurrence`, `verbatim`, `records` and the original `atlas` comparison. The current builder reads the live local Atlas manifest again. Never overwrite the database with a fresh import. `scripts/baseline.py` documents the initial load and refuses to replace an existing database.
- Local source retrieval and evidence extraction are in `private/collect.py`, `private/extract.py` and the named URL lists. The original sources, query outcomes and access log stay private. The dated roster is in `appointments` and individual credits are in `roles`. Search terms and failures live in `searches`, `sources` and `exclusions`.
- Append adjudications in `private/works.py`, `private/decisions.py` and their source-specific modules. Retain the printed number and all contradictions. Use `python -B private/register.py` to merge after review. Run `python -B scripts/coverage.py` to refresh the local screening tables. The year, class, family, taxon, person and source summaries are stored in `coverage`. Candidate strings, field numbers and surname hits are discovery aids. They cannot create a confirmed link.
- `works`, `evidence`, `confirmed`, `leads` and `yearly` drive the reader. The download queue and exact matched input rows stay in `gbif_raw` and `download_rows`. Use `outside_records` for traceable additions beyond this snapshot. There are no accepted outside additions in edition 0.2. Review the public field selection before exposing any such addition.

## Validate and prepare one edition

Read the analysis and website instructions and check both working trees before each preparation. Update the edition and date together with the coverage statement and tests. Run from this project with the private register available. Keep Python assertions enabled.

```powershell
python -B scripts/build.py
python -B scripts/verify.py
node scripts/check.cjs
node scripts/atlas.cjs
python -B scripts/website.py
python -B scripts/website.py --apply
python -B scripts/website.py --check
node scripts/check.cjs --hosted
python -B scripts/directory.py
python -B scripts/selection.py
python -B ../review-style/check_review.py herps_literature deliverables/Carnegie_Herps_Audit_2005-2026.html
node ../review-style/check-links.cjs unused herps_literature
```

The converter requires a successful portable browser check for the exact file digest. Preview is read-only. Apply validates the current data and shared scripts before replacing the reader and updating its own study sitemap, page list and index. It preserves prior local copies under `private/website-backup/`. A second application must report no changes. The first site's registration is already implemented in Webpage. Do not repeat the initial registration script. The portable and hosted HTML differ in navigation, metadata and website scripts. Their embedded JSON must be identical.

The browser checks block outside requests. The directory test uses only the site's loopback preview handler. The selection check exercises the publisher's local preparation branch with the prebuilt local sitemap inventory in place of network discovery, suppressing writes to other readers. It checks every selected file and separately compares the bird and Herps study URLs with their prepared registers. Use the website's intercepted analytics suite and `python -B -m unittest qa.test_herps_literature qa.test_discovery` there. Review existing readers with the shared browser checks, passing an absolute Paleo path. Report stale companion links to the owner.

When the prepared taxonomy partner also has current literature links, run `node scripts/return_links.cjs` to check both directions on each host. A page can be prepared before its partner exists. Only run this extra check when both are available.

After validation run `python -B scripts/checkpoint.py` once for the new edition. Private, versioned folders contain exact HTML copies, inputs, mutable register rows, proof of both browser layouts and file hashes. Retain earlier versions. The canonical website command belongs to the owner. Nothing here runs publication.
