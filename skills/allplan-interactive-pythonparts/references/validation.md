# Validation, deployment, and troubleshooting

## Evidence levels

Report these separately:
1. **Inspected:** source/XML contains the intended implementation.
2. **Static:** syntax, XML parsing, parameter matching, and installed-stub checks.
3. **Geometry tested:** named math/kernel cases ran with recorded outcomes.
4. **Runtime tested:** actual palette, preview, placement, attributes, and
   modification were exercised in Allplan 2027, with the build recorded.
5. **User reported:** scope and timing of feedback, without expanding it to
   later edits.

These projects have no established build/lint/test runner in the inspected
workspace. Do not invent one or report a suite as passing. A normal Python
interpreter does not provide `NemAll_Python_*` modules.

Optional local inspection/type-check/sandbox services can supplement checks.
Discover available tool schemas before use; do not assume server availability.
Historical documentation says a geometry sandbox could not import
`BaseScriptObject` because of `ViewWorldProjection`. In that environment, test
only isolated math/geometry definitions with explicit dependencies; do not
claim input-loop coverage. Documentation services may target a newer version
than the installed stubs.

The historical record identifies `DrawElementPreview` and some document
creation/deletion calls as stub/type-check false positives. Verify each
reported symbol against the target installation before suppressing an error.
The upstream implementation skill similarly limits exceptions to evidenced
`NemAll_Python_*` binding/stub mismatches, not arbitrary diagnostics.
Type-check changed Python files when the configured service is available and
record each remaining exception. Its coding checkpoint does not replace this
skill's live-Allplan acceptance criteria.

Upstream also documents a reused sandbox process: initialize each experiment
explicitly and avoid stale imported modules. Keep experiments small and
fact-specific; missing model/UI context prevents end-to-end input validation.

## Focused checks for interactive solids

| Area | Required cases when affected |
|---|---|
| Frame | Vertical and tilted wall; reversed normal; flip without outline mirroring |
| Outline | Rectangle corner orders; CW/CCW polygon; curved top; invalid and zero-area input |
| Arcs | Through-point preserved; degenerate rejection; radius clamp; major/minor arcs |
| Input | Line/Arc/Arc-once; snapping; Undo; shape switch; each Esc transition |
| Faces | Slopes just below/above angle limit; exact boundary; large-angle precedence |
| Cuts | Each enabled side; short holdback intervals; no lifter/no gap; failed boolean warning |
| Dimensions | Rectangle; longest-edge polygon; KEYSTONE; exact curved extents |
| Volume | Uncut analytic block; each isolated cut; combined cuts; linked insert excluded |
| Persistence | Fresh launch versus remembered values; repeated placement; modify and save |
| Palette | CSV list; conditional fields; radius rows; checkbox and length-column alignment |
| Attributes | Correct IDs, persisted values, and unit conversion on a placed object |

For simple non-overlapping cuts, compare volume changes to analytic formulas.
Do not sum overlapping cutter volumes as if disjoint. Mass calculation and
attribute persistence are different checks.

Generated fixtures additionally require checking all six views, mirror
direction, crosshair alignment, output modes, token expansion, and empty
material attribute presence.

## Deployment-first diagnosis

When a new option appears ineffective:
1. Confirm the running Allplan 2027 build and the palette copy actually opened.
2. Follow its script path; compare source and deployed file content or hashes.
   Copy all dependent files together when deployment is authorized.
3. Exercise a discriminating case. An angle threshold will not visibly
   change a horizontal edge; test a sloped edge between old/new thresholds.
   Some drawing previews refresh only after cursor movement.
4. Only after verifying the copy, investigate caching and in-memory loading.

Historical feedback corrected one cache diagnosis: the modified files had
not been copied, and the user then reported the existing features working
in Allplan 2027. Therefore cache clearing or restarting is a hypothesis,
not the first proven explanation for unchanged behavior.

## Scoped cache workflow

During iteration, the documented convention increments a numeric suffix on
the `.pyp` filename, clears compiled caches, and relaunches from the palette.
Restore the permanent filename for delivery.

When a workspace provides an inspected `Clear-PyPCache.ps1`, run it from that
workspace as exactly `.\Clear-PyPCache.ps1`. The observed helper uses its own
directory as root and deletes `__pycache__` directories and `*.__pyp__` files
below it. It is not included in this skill.

Inspect helper scope and concrete deletion targets before approval; do not
move it to a broad parent directory or run indiscriminate recursive cleanup.
Do not promise that an agent can disable permission prompts. Preserve the
user's approval boundary. Cache-file deletion does not establish replacement
of a script already loaded in memory; a controlled restart may still be
needed after confirming deployment.

Evidenced in-memory cache (Allplan 2027, 2026-11-14):
- The edited `.py` was confirmed in place, yet the run log showed the old code.
  Script modules stay imported for the whole Allplan session.
- Renaming the `.py` (`_v2`, `_v3`, …) and updating `<Script><Name>` loaded the
  new code every time without a restart. Clearing `__pycache__` alone is not enough.
- Still check deployment first.

Other evidenced pitfalls:
- `ReadLastInput` restores the previous palette values, so a changed `<Value>`
  default does not show. Bumping `<Script><Version>` in the `.pyp` made the new
  default appear, but it also resets all remembered values.
- `pythonparts-local-mcp` `typecheck_file` kept using the 2026 stubs after
  `set_allplan_paths` pointed to 2027, so `StartMenuFunction` was reported missing.
  Confirm such symbols in the 2027 `InterfaceStubs` before accepting them.

## Allplan 2027 source references

- [Allplan 2027 manual](https://pythonparts.allplan.com/2027/manual/)
- [Allplan 2027 geometry API](https://pythonparts.allplan.com/2027/api_reference/InterfaceStubs/NemAll_Python_Geometry/)
- [Allplan 2027 PythonPart schema](https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd)
- [Official PythonParts examples](https://github.com/NemetschekAllplan/PythonPartsExamples)

Consult the installed 2027 `InterfaceStubs` and `GeneralScripts` for exact
signatures. These links are lookup resources, not a claim that their complete
contents were reviewed. If web access fails, use the configured 2027 knowledge
service and local framework rather than silently falling back to older APIs.
