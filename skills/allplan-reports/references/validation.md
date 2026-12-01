# Validation, acceptance, and failure diagnosis

Use this checklist after each edit and when a report is blank or quantities are wrong. Keep source observations, static tests, and actual Allplan results separate.

## Acceptance gates

1. **Approved contract:** the query/selection, fields, grouping, detail granularity, sorting, units, totals, page, header/footer, and illustrative mockup are confirmed. Unresolved mappings are blockers, not permission to guess.
2. **Source integrity:** work on a copy; preserve namespace, ALLPLAN provider, query syntax, parameters, external dependencies, and unchanged behavior. Review the complete diff; identify deliberate filter, alias, and conversion changes.
3. **Static structure:** parse XML; check report-item, dataset, and field names; validate dataset bindings and inspect sort expressions. Run the bundled validator, then manually check expression scope, field/parameter references, table cell spans, group structure, and printable width.
4. **Runtime rendering:** run in Allplan Report Viewer with a representative model. Check non-empty and empty selections, long text, repeated headers, page breaks, group splits, footer numbering, logos, and referenced resources.
5. **Quantity reconciliation:** trace at least one row per quantity type from model input to displayed value; sum rows independently and compare group/job totals. Include repeated placements, multiple element pieces, null/zero values, and mixed units.
6. **Handoff:** report which gates passed, evidence/model version used, outstanding warnings, and tests not performed. Do not label the output production-accepted until runtime and quantity gates are satisfied or the user explicitly accepts the limitations.

For width, verify body width plus horizontal margins does not exceed page width, and data-region column widths/spans agree with the body. Arithmetic checks cannot establish that text fits or that the rendered page has no clipping.

## Failure branches

| Symptom | Inspect first | Controlled next step |
|---|---|---|
| Valid XML but blank report | Duplicate item names; detail aggregate sort; query filter | Use a known-working same-family baseline, unique names, and direct-field sort; add features one at a time |
| Blank after sorting | `First(...)`/other aggregate in detail sort; numeric values formatted as strings | Sort on the typed field; test group ordering separately |
| Placements merged unexpectedly | Item grouping rather than placement identity | Restore one detail row per placement; retain release grouping only |
| Linear fixtures appear EA | Object identifier and all unit aliases | Inspect both; preserve 136 OR LF/FT/M/LM if adapting these examples |
| Length/weight off by a constant | Source storage units versus display units | Reconcile one known item before changing a conversion factor |
| Cast In + Ship Loose omit/double count fixtures | Pick-list text/numeric encoding, nulls, object scope | Test Yes, No, and unset values against a common source selection |
| Zero job concrete totals | Empty secondary dataset, object ranges, table-filter scope | Test element rows in the main dataset with explicit discriminator and dataset-scoped totals |
| Job totals multiplied too high | Per-piece versus aggregate volume/weight | Confirm quantity semantics before multiplying by element count |
| Qty / Elem plausible despite missing count | Denominator fallback to 1 | Flag invalid counts; agree on skip/error/display policy |
| Only header/footer variant fails | Parameter/resource dependency or layout structure | Compare with incremental working report; do not alter dataset and page logic simultaneously |

Keep any failing variant clearly labeled for diagnosis. Do not promote a legacy file because its filename resembles a final report.

## Helper limitations

The bundled script is a read-only, partial static check, not an Allplan engine or XSD validator. It does not compile expressions, verify attributes against the model, prove aggregate scope, resolve all resources, or render pages.

Its sort warning covers legacy `Details` sort blocks and direct sort blocks on detail `TablixMember` elements. Other valid or invalid RDL constructs may require manual inspection; no-warning output is not a guarantee of correctness.

## Expected delivery note

```text
Source and output: [filenames and versions]
Approved change: [scope]
Performed: [commands/checks and results]
Allplan model/runtime: [version, model, result OR not performed]
Quantity reconciliation: [sample/totals checked OR pending]
Known limitations: [specific unresolved items]
Next action: [one concrete test or decision]
```
