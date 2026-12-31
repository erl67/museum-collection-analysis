# Carnegie Museum bird collection research use and attribution

This project maintains the independent literature and associated data review for 2005–2026. The current public route is `/research/literature/`. The passenger pigeon artwork comes from [the original SVG](../AviList%20Taxonomy%20Review/favicon-options/pigeon-mount.svg). The [shared layout](../review-style/README.md) is embedded at build time.

## Study links

Follow the [shared indexing standard](../review-style/README.md#study-indexing).
Keep R identifiers and all reviewed works, even when the specimen evidence is
uncertain. Preserve historical G links for readers without listing leads as
studies. The local importer checks the public bibliography and refreshes
`sitemap-studies-*.xml`. Keep the active scripts and private build inputs backed up.

## Working locally

The cumulative register lives in `research/current.sqlite`. Stable study IDs remain independent of sorting and publication year. The local `CHECKPOINT.md` records the latest evidence, limitations and continuation procedure. Completed private packages and the standalone reader are in `deliverables/`. Only the prepared reader and its public site references belong in the website checkout.

Preserve `checkpoints/035/`, all subsequent snapshots and `private/original/`. The database, build tools, reports, supporting documents and research logs stay outside public Git history. A backup of this working directory must include ignored files. Cloning the repository alone cannot restore the audit.

The originating chat prepares and tests each finished release. The website owner handles publication from the separate Webpage project.
