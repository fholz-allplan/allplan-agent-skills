---
name: allplan-reports
description: "Create, inspect, and troubleshoot Allplan Engineering RDL/RDLC reports using model attributes, local XML definitions, and stock templates. Use for reinforcement schedules, fixture MTOs, precast takeoffs, and report layout changes; not general SQL Server reporting or model geometry generation. Maintained by Frank Holz at Allplan."
compatibility: "Allplan 2027 on Windows for local libraries and Report Viewer testing. Python 3.8+ for bundled read-only tools. Optional rdl-mcp 0.1.0 for inspection and supported column edits."
metadata:
  author: "Frank Holz (Allplan)"
  version: "1.1.0"
  allplan-version: "2027"
---

# Allplan reports

## Purpose and inputs

Use for Allplan report creation, edits, and blank-output diagnosis. Require a source/template, attribute definitions, quantities/units, and output location; ask only for blocking inputs.

Use [environment.md](references/environment.md) and `assets/allplan-paths.json` for local inputs. Python 3.8+ runs the helper; Allplan Report Viewer and a known model are needed for runtime acceptance. Do not assume remote access to Windows folders.

## Workflow

1. **Establish evidence.** Identify inputs and changes. If the user supplies a project state file for continuation work, read it. Separate user-confirmed requirements, inspected source behavior, and assumptions.
2. **Inspect.** Run `scripts/allplan_report_tools.py inspect "<source.rdlc>"`; see [tools.md](references/tools.md) for lookup and CLI syntax. Read [report-rules.md](references/report-rules.md) for family-specific patterns. Use [rdl-mcp.md](references/rdl-mcp.md) only when that optional helper is available.
3. **Confirm a plan and mockup before creating or changing RDL/RDLC.** Fill [report-plan.md](assets/report-plan.md): object/query selection, mappings, formatting, grouping, sorting, units, totals, page, header, and footer. Show illustrative rows and obtain confirmation; retain already-approved decisions for the same scope.
4. **Edit a working copy.** Select a same-family template through [report-catalog.md](references/report-catalog.md). Preserve its provider, namespace, layout dialect, parameters, and resources. Keep tables compact and quantities traceable. Do not combine reinforcement placements without explicit approval.
5. **Validate.** Run `scripts/allplan_report_tools.py validate "<output.rdlc>"`, review the diff, and follow [validation.md](references/validation.md). Resolve errors and review warnings; reconcile quantities and render multi-page cases in Allplan. Request test evidence if runtime access is unavailable.
6. **Deliver.** Provide the report, approved plan/mockup, change note, and performed-versus-pending validation results. For continuation work, update the project's state file (kept outside this skill) with source identity, decisions, issues, and next actions; do not turn reusable instructions into a session log.

## Constraints and failure handling

- Keep Allplan `@...@` expressions and ALLPLAN integration; do not introduce external SQL/stored procedures unless requested. Verify new mappings against definitions, source, or explicit user instruction.
- Preserve unique report-item names and direct-field detail sorting. Do not force a legacy `Table` into Tablix. For blank output, zero totals, unit errors, or missing rows, use the diagnostic branches in [validation.md](references/validation.md).
- Never overwrite installed `Etc` libraries automatically, silently change filters/aliases, or replace missing originals with invented equivalents.
- Separate XML checks, reconciliation, and rendering. Do not claim unseen history, unavailable files, or unperformed tests were reviewed.

## Resource selection

Use the catalog to choose the final reinforcement example, fixture examples, or incremental tests. Reserve legacy diagnostics for failure comparison, never as the default baseline.

Use `assets/report-manifest.json` to check report identity and provenance.

After helper edits, run `scripts/test_report_tools.py`; its synthetic tests need no Allplan installation.
