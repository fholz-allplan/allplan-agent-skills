---
name: allplan-interactive-pythonparts
description: Create and modify Allplan 2027 PythonParts with wall-face selection, mixed line and three-point arc input, editable geometry, linked library fixtures, and quantity attributes. Use for interactive cast-stone or similar wall-mounted solids, palette changes, input-state bugs, and deployment troubleshooting; includes US Toolbox examples and distinguishes Script Objects from generated fixture placements. Maintained by Frank Holz at Allplan.
compatibility: Windows with Allplan 2027 and its matching PythonParts framework and stubs. Runtime acceptance requires Allplan 2027. Optional local API inspection and geometry sandbox tools supplement, but do not replace, in-application checks.
metadata:
  author: "Frank Holz (Allplan)"
---

# Interactive Allplan 2027 PythonParts

## Purpose and activation

Build reliable interactive modeling tools, not merely geometry generators.
Activate for face selection, point/arc input, persistent edit state, repeated
placement, palette-driven cuts, linked fixtures, or model quantity attributes.
For a parameter-only fixture, use the contract distinction below rather than
imposing interactive state on it.

The target is **Allplan 2027**. Confirm the installed 2027 build, framework,
stubs, and configured paths before coding or validation. If only another
major version is available, report the mismatch rather than silently retarget.
Some patterns originate in 2026-era sources; those are historical examples,
not authority over the 2027 API or proof of 2027 runtime compatibility.

## Required inputs

- Installed Allplan 2027 build, framework/stub location, and permitted workspace.
- Actual `.py`, `.pyp`, data files, and any selected `.pfx` or `.lfx`.
- Output contract: ordinary PythonPart solid, generated fixture, or linked library placement.
- Dimension semantics, units, input sequence, cancellation behavior, attribute IDs,
  and intended development/installed script paths.
- A test drawing and permission before creating or changing model objects.

Inspect existing files before editing. If specifications, source, and feedback
disagree, record the discrepancy; do not silently choose a new behavior.
Never assume a named example, helper, library file, or test harness is present.

## Workflow

For a new or ambiguous tool, clarify requirements and obtain an accepted plan
before implementation. A small, clearly specified change does not need a
separate planning phase. Keep unresolved requirements distinct from technical
risks. Read [upstream research and MCP workflow](references/upstream-workflow.md)
when planning, configuring research tools, or verifying framework behavior.

1. **Establish evidence and deployment.** Locate the palette and follow its
   `<Script><Name>` to the exact executing file. Confirm the Allplan version.
   Distinguish source inspection, historical test reports, user confirmation,
   and checks performed now. Preserve the permitted filesystem boundary.
   If using local MCP, confirm its environment and Std/Usr configuration
   before relying on paths, snippets, or type checking.
2. **Choose the contract.** Use `create_script_object` and `BaseScriptObject`
   for interactive input and linked children. Use `create_element` for a
   parameter-built fixture with a placement click. A solid containing an
   optional library fixture does not thereby become a fixture placement.
   Read [palette and fixture contracts](references/palette-and-fixtures.md).
3. **Specify the state machine before geometry.** Define selection, outline,
   and completed states; pending arc points; Undo; shape changes; Esc;
   multi-placement; and modify-mode restoration. Read
   [interactive input](references/interactive-input.md).
4. **Separate math from document interaction.** Within the self-contained
   fixture script, keep parameter validation, coordinate transforms, edge
   layout, dimensions, and cutter calculations independently callable.
   Keep `execute()` repeatable: no explicit document creation/deletion,
   file reads, or library probing. Resolve files and refresh cached inputs
   at initialization or appropriate input/property callbacks.
5. **Build one consistent geometric model.** Derive previews, final solids,
   cutters, fixture orientation, and dimensions from the same frame and
   edges. Research relevant knowledge resources and examples, then validate
   API overloads against the target installation; do not code APIs from memory.
   Read [wall geometry and quantities](references/wall-geometry.md) and select
   a matching [US Toolbox script/palette pair](references/us-toolbox-examples.md).
6. **Wire the palette and persistence.** Match Python parameter names to XML,
   preserve established defaults and attributes, refresh dependent controls,
   and store enough hidden geometry to reconstruct edits. Do not restore
   a prior creation's transient state on a fresh launch.
7. **Validate in layers.** Perform source/XML checks, available pure-math or
   sandbox checks, then actual palette launch, placement, and reactivation.
   Type-check each changed Python file when local MCP is configured; fix and
   rerun, allowing only individually evidenced C++ stub limitations.
   Use [validation and troubleshooting](references/validation.md).
8. **Deliver the exact executing files.** Include required CSVs and available
   icons. Verify paths after deployment; use scoped cache cleanup only when
   appropriate. Return permanent palette filenames after iteration.

## Constraints that must not change accidentally

- Retain a single self-contained `.py` per fixture; do not introduce shared
  modules or a `library` subfolder as part of an unrelated edit.
- Use Allplan 2027 documentation and schema for new palettes. Do not copy an
  older example's schema or permissive version guard as a compatibility claim;
  preserve existing files unless an authorized migration requires changing them.
- Lengths are mm internally; palette dimensions use `Length`. Angles in
  the palette use `Angle` in degrees; convert explicitly for trig functions.
- Keep entry-point/preview contracts distinct: Script Objects use
  `create_library_preview`; ordinary `create_element` tools define `create_preview`.
- Keep linked library elements outside PythonPart views.
- Preserve stable type UUIDs, parameter names, and hidden-state encoding when
  modifying a tool. New tool types need their own identity.
- Do not mirror the outline when reversing extrusion. Do not replace true
  arcs with display tessellation merely to simplify quantity calculations.
- Model geometry is not structural design approval for lifting inserts,
  dowels, chamfers, or their interaction.

## Acceptance criteria

The requested behavior must work from the intended palette file in
Allplan 2027, survive placement and modification, and preserve
unaffected behavior. Confirm invalid inputs cannot silently create misleading
results, linked children remain linked, and attributes have correct units.
Static parsing or sandbox success alone does not satisfy runtime acceptance.
If Allplan 2027 is unavailable, deliver the change with runtime acceptance
explicitly pending.

## Common failures

Check wrong deployment copies before blaming caches; distinguish closure
from commitment when counting Esc presses; reset one-shot and hidden state;
do not drop the arc through-point or major/minor choice on radius edits.
Do not infer API existence from similar names or dismiss every type-check
error as a known stub issue. Detailed diagnostics are in the references.

## Expected deliverables

Provide the changed script and palette, required data/assets, synchronized
behavior documentation, an exact deployment mapping, and a short evidence
ledger: checks performed, user-confirmed behavior, unresolved discrepancies,
and runtime checks still required. Keep temporary project status outside
this reusable skill.
