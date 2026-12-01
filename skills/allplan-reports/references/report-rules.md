# Reusable report patterns and constraints

Use these patterns when adapting a matching report family, not as a universal Allplan API reference. Attribute labels, object selection, and unit semantics must be confirmed for the target model; the mappings below describe concrete examples in this package.

## Rendering and quantity checks

- Duplicate report-item names previously produced blank output. Give every textbox and other report item a distinct name.
- A detail sort using `First(Diameter)` previously produced blank output. Direct sorting on `Fields!Diameter.Value` worked.
- Preserve the report-definition namespace and source layout structure. The confirmed release report uses the 2005 report-definition namespace and `Table` elements.
- Test a simple detail layout first when diagnosing blank results. Add grouping, sorting, subtotals, job totals, header, and footer incrementally.
- Guard division by zero and confirm null behavior. Do not rely on a conditional expression to avoid evaluating an unsafe denominator.
- Keep numeric source values separate from formatted strings. Sort by numeric length/diameter, not formatted ft-in text.
- Verify printable width, repeated headers, split groups, and total-row placement with multi-page model data.

## Reinforcement placement schedule

For a placement schedule, preserve detail-row identity while grouping by release. Use the final reinforcement example in the catalog to reuse this pattern rather than assuming any report with the same title has the same implementation.

- **Layout:** US Letter portrait, release groups ascending, one row per placement.
- **Sort:** bar size ascending, then length descending.
- **Totals:** release subtotals and job total.
- **Header/footer:** title, project, drawn by, date/time, note/logo, company details, and page numbering.

| Role in this report | Attribute/expression |
|---|---|
| Job ID | `@991@` |
| Release | `@18116@` |
| Bar size | `@785@` |
| Grade | `@495@` |
| Quantity | `@766@` |
| Total length | `@760@` |
| Per-placement length | `@760@ / @766@` |
| Unit weight | `@765@ / @766@` |
| Total weight | `@765@` |
| End preparation | `@1003@` |
| Item description | `@1448@` |

The example formats lengths as ft-in rounded to the nearest half-inch and weights in pounds. Positive coupler diameter displays `COUPLER`; otherwise the display is `STD`.

Do not substitute the older final-named file in `legacy-diagnostics/fixed-set/`; filenames alone do not establish version identity.

## Fixture MTO requirements

For fixture MTOs, inspect the supplied examples in `assets/reports/fixtures/`. Treat these mappings as the example contract; verify any new customer's choices before adapting it.

| Header | Example mapping |
|---|---|
| Job Number | `@936@` |
| Customer | `@460@` |
| Project Name | `@991@` |
| Scope | `@1093@` |
| Project Manager | `@478@` |
| Drawing date | `@401@` |
| Drawing revision | User prompt, default `00` |

The drawing-date mapping was used for a print-date value; confirm the intended semantics before promising a stored drawing date. The job/project meanings above differ from the reinforcement report's labels and must not be globally interchanged.

- Fixture description/name uses `@507@`, finish uses `@1394@`, unit uses `@202@`, pieces use `@215@`, and length uses `@220@`.
- The initial fixture selector used object types 135, 136, 137, and 972. By-element work also included 1645 based on its stock template.
- Combine ordinary MTO rows by name, unit, and finish; EA first, then LF, alphabetically within each.
- The supplied Cast In example excludes `@618@ = "Yes"`; Ship Loose selects it. Check the actual pick-list encoding and null handling so rows are neither lost nor counted twice.
- All three supplied fixture examples classify object type 136 OR a trimmed, uppercased unit in `LF`, `FT`, `M`, `LM` as linear. Preserve these aliases unless the user approves a change; do not narrow them to LF based on a prose summary.
- The ordinary MTO linear quantity is `Sum(Piece * Length) / 0.3048`; all other rows use `Sum(Piece)`. Confirm the source length is meters even when a unit label says FT/LF; a label alone does not establish the numeric storage unit.
- Keep banded and unbanded variants distinct. Do not silently change presentation or filters while claiming a copy is the original.

## Precast element fixture takeoff

- The bundled trench takeoff example demonstrates this pattern; its title is generic, so set the job-specific title through an approved layout change.
- Group on separate fields `PARENTPRECAST(@1073@)` and `PARENTPRECAST(@903@)`. Display their concatenation, sort text then numeric mark, and confirm any zero-padding.
- Show element piece count and length/volume/weight with fixture Name, Description `@1448@`, Finish, Unit, and Qty / Elem.
- Divide aggregate fixture quantity by the element piece count for the per-element value. Check repeated placements and denominator semantics.
- If a separate element dataset returns zero job totals, test a shared main dataset containing element and fixture rows. Keep an explicit discriminator, filter only the display table to fixture rows, and scope job concrete aggregates to the dataset so the display filter does not discard element totals.
- The supplied example uses `IsFixture` with a table filter of 1, while the job line includes `IsFixture = 0` rows and an explicit `AllplanReport` scope. Confirm selected object ranges against the relevant stock template rather than treating these ranges as exhaustive.
- Parent-element fields in the example use `PARENTPRECAST(@215@)` for pieces, `@198@` for length, `@223@` for volume, and `@721@` for weight. Job rows use `@215@`, `@223@`, and `@721@` directly.
- Quantity per element divides the MTO aggregate by `IIf(First(PrecastPiece)>0,First(PrecastPiece),1)`. This prevents a zero denominator but can hide invalid piece counts; flag zero/missing counts during model reconciliation.
- Meter, cubic-meter, and tonne conversions were assumptions requiring model validation. Confirm whether volume/weight are per-piece or already totals before multiplying by element count.

Do not label these patterns runtime-verified from source inspection or XML checks alone. Test positive, zero, missing, and repeated-placement cases using the acceptance criteria in `references/validation.md` from the skill root.
