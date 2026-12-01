# Bundled report catalog

This package contains 26 RDLC files: one final schedule, seven verified series-5 test files, 15 legacy diagnostics, and three supplied fixture reports. Original recovered/uploaded bytes are preserved; the final schedule is a copy of test 5g under its final filename, as explicitly described in the prior handoff.

The user confirmed series 5a through 5g worked in the prior Allplan session. This package has received static checks only; no new Allplan 2027 runtime test was performed during packaging.

## Final report

Use `assets/reports/Reinforcement schedule - Release (Imperial).rdlc` as the reinforcement baseline. It has one row per placement, release groups, imperial formatting, subtotals, a job total, and a Letter portrait header/footer.

## Verified incremental tests

Read these only when isolating a rendering failure or comparing incremental features. Paths are relative to `assets/reports/verified-tests/`.

| File | Purpose |
|---|---|
| `Rebar test 5a - release sort.rdlc` | Ascending release ordering |
| `Rebar test 5b - row sort by size.rdlc` | Direct-field diameter sort |
| `Rebar test 5c - row sort by size and length.rdlc` | Diameter then descending length |
| `Rebar test 5d - plus release subtotal.rdlc` | Add release subtotal |
| `Rebar test 5e - plus job total.rdlc` | Add job total |
| `Rebar test 5f - plus Job ID row.rdlc` | Add Job ID row |
| `Rebar test 5g - full report with header and footer.rdlc` | Full accepted report |

## Legacy diagnostics

These preserve prior work, including superseded approaches. They are not production alternatives to the final report.

### Fixed-set archive

Folder: `assets/reports/legacy-diagnostics/fixed-set/`.

- `Rebar test 3 - numeric fields and imperial (fixed).rdlc`
- `Rebar test 4 - release grouping and totals (fixed).rdlc`
- `Reinforcement schedule - Release (Imperial).rdlc`

The final-named file in this folder is an older, superseded version. Its bytes differ from the accepted report at the top level.

### Series 3

Folder: `assets/reports/legacy-diagnostics/series-3/`.

- `Rebar test 3a - new attributes as text.rdlc`
- `Rebar test 3b - typed number fields.rdlc`
- `Rebar test 3c - simple math.rdlc`
- `Rebar test 3d - ft-in formula.rdlc`
- `Rebar test 3e - cell styling.rdlc`

These are historical numeric-field and formatting experiments. Prefer the later verified series when diagnosing a new report.

### Series 4

Folder: `assets/reports/legacy-diagnostics/series-4/`.

- `Rebar test 4a - release group only.rdlc`: corrected version; user reported it worked.
- `Rebar test 4b - plus combined item rows.rdlc`: combined placements, contrary to the user's final requirement.
- `Rebar test 4c - plus sorting.rdlc`: user reported blank output.
- `Rebar test 4d - plus length grouping and sort.rdlc`: superseded experiment.
- `Rebar test 4e - plus release subtotal.rdlc`: superseded experiment.
- `Rebar test 4f - plus job total.rdlc`: superseded experiment.
- `Rebar test 4g - plus Job ID row.rdlc`: superseded experiment.

The latest available series-4 archive was used, not the earlier archive with the incorrectly generated 4a.

## Supplied fixture examples

Folder: `assets/reports/fixtures/`. Use these as the available source examples, not as proof of a runtime-tested or byte-identical historical revision.

| File | Source-inspected behavior |
|---|---|
| `Cast-In-MTO.rdlc` | Unbanded MTO; excludes `@618@ = "Yes"`; ordinary fixture object types 135/136/137/972 |
| `Ship-Loose-MTO.rdlc` | Unbanded MTO; includes `@618@ = "Yes"`; same ordinary fixture types |
| `Trench-takeoff.rdlc` | Element-grouped takeoff; combined element/fixture dataset, fixture-only display filter, dataset-scoped job concrete line |

All three retain linear detection by object type 136 OR unit LF/FT/M/LM. The Cast In file has no `BackgroundColor` elements or row-banding expressions; the trench takeoff file uses fixed group/quantity shading rather than that ordinary MTO layout.

These files were supplied by the user. Cast In and Ship Loose are bundled unchanged; the trench takeoff differs from its upload only in filename and a generic title, for customer confidentiality. The original banded Cast In and no-job-line trench takeoff variants were not available; do not reconstruct unavailable versions silently.

## Provenance and checksums

The reports were recovered from the prior reinforcement session's four downloadable archives: `Rebar test 5a-5g.zip`, the latest `Rebar test 4a-4g.zip`, `Rebar test 3a-3e.zip`, and `Rebar fixed set.zip`. The final schedule was restored from the exact 5g payload, not from the older final-named file.

`assets/report-manifest.json` lists every report's source archive/member or uploaded filename, SHA-256, byte count, runtime status, and current static-check result. A checksum establishes file identity, not Allplan compatibility.
