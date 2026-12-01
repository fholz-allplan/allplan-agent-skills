# Optional rdl-mcp integration

The prior project session used version 0.1.0 for report inspection and XML validation. Its documented tools cover report structure, datasets, parameters, columns, and simple column edits; its documented limits include table-focused support and manual handling of complex layouts ([rdl-mcp on PyPI](https://pypi.org/project/rdl-mcp/)).

## Setup

Install only into the agent's chosen Python environment when permitted:

```powershell
py -3 -m pip install rdl-mcp==0.1.0
```

The dependency is not bundled. Configure the MCP host according to the installed package's instructions, verifying its actual server entry point rather than copying placeholder repository URLs from examples.

## Bounded use

- Before editing, use `describe_rdl_report`, `get_rdl_datasets`, `get_rdl_parameters`, and `get_rdl_columns` where the source dialect is supported.
- For supported tables, use column header, width, or number-format tools on a working copy, then review the XML diff.
- After edits, use `validate_rdl` as one static check, not proof of Allplan runtime compatibility.
- Do not use stored-procedure tools to rewrite Allplan queries. Preserve native attribute expressions and dataset structure.
- Edit Allplan grouping, sorting, parameters, headers/footers, and complex layouts directly when the helper does not handle them.
- If a legacy `Table` report cannot be inspected or edited safely by a Tablix-focused operation, use the bundled read-only script and direct XML editing instead. Do not modernize the namespace merely to satisfy the tool.

The tool names and package installation command above are documented by the [package maintainer](https://pypi.org/project/rdl-mcp/). Verify success and inspect diffs after every mutating call; never report a helper failure as a successful edit.
