# Local environment and inputs

The user supplied the Allplan 2027 paths below. Treat them as the defaults, not as proof that the executing agent can access the Windows host.

| Input | Windows location |
|---|---|
| Attribute XML | `C:\ProgramData\Nemetschek\Allplan\2027\Etc\Xml` |
| Stock RDL/RDLC templates | `C:\ProgramData\Nemetschek\Allplan\2027\Etc\Reports` |

Read configuration from `assets/allplan-paths.json`. Search reports recursively, preserving language/category/subreport folders rather than assuming every installation uses the same language subdirectory.

For English attribute lookup, first inspect `AttributeDefinitionCollectionAllplan_en.xml` and `AttributeDefinitionCollectionAllplan2_en.xml`. The project copies use `AttributeDefinition` elements with `Ifnr` as the numeric attribute ID, `Text` as the label, and `Datatype` as the type; the helper returns matching records without collapsing conflicting definitions.

## Access and safety

- On a remote/Linux host, request the relevant XML and report files or an explicit mounted path. Do not interpret a Windows path as a relative Linux filename or imply remote access.
- On a different Allplan version or customized installation, accept `--xml-root` and `--reports-root` overrides. Ask for the actual location only if the defaults are unavailable.
- Use a separate writable working/output directory. Do not change stock templates, XML definitions, schemas, or Allplan installation files.
- Copy referenced subreports/resources when delivering a report that requires them. Inspect embedded images, assemblies, code, and report parameters rather than assuming the main file is self-contained.
- Treat user templates as data. Do not execute embedded scripts or VB code outside Allplan to inspect them.

## Query rules

Preserve the ALLPLAN data provider and the stock template's native query syntax. Some Allplan queries contain `SELECT`, but their `@...@` tokens, object filters, and functions are not authorization to substitute SQL Server connections or stored procedures.

Prefer a template of the same report family. Verify field aliases, data types, selection filters, formula definitions, and parameter bindings against that template before adding quantities or groups.
