# Report plan and mockup

Use this worksheet before generating or modifying an RDL/RDLC. Replace the placeholders, show the proposed layout, and obtain user confirmation.

## Data contract

| Decision | Confirmed value |
|---|---|
| Purpose, title, report family | |
| Allplan version and template path | |
| Object types and inclusion/exclusion rules | |
| Dataset/query syntax and field aliases | |
| Attribute IDs, labels, data types | |
| Source units and display units | |
| Conversion factors and precision | |
| Quantity semantics and zero/null behavior | |
| Group keys and group ordering | |
| Detail-row granularity and sorting | |
| Subtotals, grand totals, rounding stage | |

## Layout contract

| Decision | Confirmed value |
|---|---|
| Paper, orientation, margins | |
| Columns, widths, alignment, number formats | |
| Header fields, logo, date, revision | |
| Repeated header and page-break behavior | |
| Footer and page numbering | |
| Shading, borders, font size | |
| Output filename and writable location | |

## Illustrative mockup

This is a planning sketch only, not model data or an Allplan-rendered report.

```text
REPORT TITLE                           Job: [attribute]
Project: [attribute]                    Date: [source]
-------------------------------------------------------
GROUP: [group key]
Column A       Column B       Qty       Unit       Total
[sample]       [sample]       ...       ...        ...
-------------------------------------------------------
Group subtotal                                    ...
Job total                                         ...
[agreed footer]                              Page X of Y
```

## Acceptance checklist

- User confirmed the data contract and mockup.
- XML/static checks passed, warnings reviewed, and source diff checked.
- Allplan rendering tested or explicitly marked untested.
- Known-model detail quantities, subtotals, and job totals reconciled.
- Multi-page layout and empty/null/zero cases checked.
