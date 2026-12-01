# Read-only helper commands

Run commands from the extracted skill directory. Use `py -3` on Windows or `python3` on another host with explicit accessible input paths.

```powershell
py -3 scripts\allplan_report_tools.py paths
py -3 scripts\allplan_report_tools.py attributes 507
py -3 scripts\allplan_report_tools.py attributes "finish"
py -3 scripts\allplan_report_tools.py templates --match reinforcement
py -3 scripts\allplan_report_tools.py inspect "C:\Work\report.rdlc"
py -3 scripts\allplan_report_tools.py validate "C:\Work\report.rdlc"
```

Global path overrides must appear before the subcommand:

```powershell
py -3 scripts\allplan_report_tools.py --xml-root "D:\Allplan\Etc\Xml" --reports-root "D:\Allplan\Etc\Reports" paths
```

For a specific language or definition file:

```powershell
py -3 scripts\allplan_report_tools.py attributes 507 --file "C:\Work\AttributeDefinitionCollectionAllplan_en.xml"
```

## Outputs and limits

- `paths`: JSON indicating configured locations and availability; exit 1 if either directory is missing.
- `attributes`: Exact numeric-ID matching or case-insensitive label search. Returns all matching records from both preferred English files when available. Reports missing preferred files and scans matching definition files if neither preferred file exists; `--file` makes selection explicit. Exit 1 for no matches.
- `templates`: Recursive `.rdl`/`.rdlc` filenames with an optional case-insensitive relative-path filter; exit 1 for no matches.
- `inspect`: Namespace, providers, dataset queries and fields, parameters, layout types, page settings, referenced subreports and assemblies, embedded images, and code presence. It does not execute expressions.
- `validate`: XML parse/root checks, duplicate report-item names, duplicate dataset/field names, missing dataset references, and warning-level checks for aggregate detail sorts and non-ALLPLAN providers. Sort checks cover legacy `Details` using `Value` or `SortExpression`, and direct modern detail-member `SortExpressions`. Exit 1 for errors; warnings do not change the exit code.

Missing files, inaccessible Windows paths on non-Windows hosts, and malformed XML produce a structured error and exit 2. Static validation is intentionally limited: it does not perform XSD validation, evaluate VB, verify Allplan attribute semantics, calculate quantities, or render a page.

## Helper regression tests

Run `py -3 scripts\test_report_tools.py` from the extracted folder after modifying the helper. These standard-library tests use synthetic XML and temporary files to exercise parsing, duplicate names, dataset bindings, legacy/modern detail-sort warnings, attribute lookup, template discovery, and error handling; they do not run Allplan or require installed XML libraries.
