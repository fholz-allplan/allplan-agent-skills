# Upstream planning, research, and MCP workflow

This is a synthesis of the ALLPLAN-maintained
`NemetschekAllplan/pythonparts-vibe-coding` repository, not a bundled plugin.
Its reviewed plugin and this skill target Allplan 2027. Confirm all configured
paths and inspection tools use that major version. Other versions require
an explicit retargeting decision, not an assumed fallback.
Sources are pinned below; they describe behavior that was not executed while
authoring this reference.

## Requirements before implementation

Separate planning from coding for new or underspecified tools. Resolve:
- Whether to create or modify objects, and whether output is native geometry
  or an editable PythonPart.
- How creation and modification interact, including selection, input,
  preview, confirmation, and cancellation.
- Palette controls and whether built-in controls cover the requested UI.
- Destination: dedicated development directory, user resources, or office
  resources. Do not infer a shared deployment from a user-local example.

Ask missing questions together and do not repeat already answered questions.
A useful plan records purpose, behavior/UI, destination, source-backed
framework findings, file structure, and technical risks. Obtain acceptance
before implementation. For an explicit small change, the request itself may
be sufficient; avoid a redundant planning exercise.

Unknown behavior or an unverified API belongs in a risk list. A missing user
decision must be resolved, not disguised as a technical assumption.

## Establish the MCP environment

The repository distinguishes two services:

| Service | Role and requirements |
|---|---|
| `pythonparts-local-mcp` | Local installation inspection, symbol inspection, snippets, type checking; plugin launches through `uvx` |
| `pythonparts-knowledge-mcp` | Hosted versioned knowledge resources/examples; README requires ALLPLAN Connect sign-in |

Check tool availability through discovery before invoking anything. For local
work, use `get_allplan_info` to establish version, paths, and environment.
Keep these conditions distinct:
- Valid configured paths: proceed.
- `Not set. Use set_allplan_paths()` or placeholder paths: configuration is
  incomplete, not evidence that the API or installation is absent.
- Tool unavailable or call failed: a discovery/service problem, not a negative
  geometry result.

When configuration is needed, obtain actual Std and Usr paths from the user;
Allplan shows them under **Allmenu > Service > File Explorer**. Do not populate
them from guessed defaults or another installed major version.
For hosts using `set_allplan_paths`, inspect rejected paths, warnings, and
the persistence result, then re-read `get_allplan_info`.

The upstream setup guidance distinguishes persistent plugin-data configuration
from paths active only in the current session. It documents a host-dependent
`mcp.json` fallback only when persistence fails; `.mcp.json` is a different,
Claude-specific configuration. Do not edit either without identifying the host
and obtaining authorization. Validate JSON after an authorized change and
explain update/restart implications. Never claim persistence without checking.

If a chosen workflow depends on MCP and setup is broken, repair it or report
the blocker rather than silently hard-coding paths or skipping a promised
type check. Authentication, installation, and plugin configuration changes
are separate actions requiring appropriate permission.

## Evidence-first API research

1. Discover knowledge resources with `list_resources`; read only relevant
   entries using their returned identifiers with `read_resource`.
2. Select one to three examples matching the actual interaction/output
   contract. Use resource-provided paths for `get_example`; never guess them.
3. Check workspace examples first. The upstream 2027 guidance also identifies
   `<Usr>\Library\Examples\PythonParts` for palettes and
   `<Usr>\Library\PythonPartsExamples` for scripts. Use the confirmed Usr path
   and stay within authorized filesystem scope.
4. If examples are absent, report that and point to the PythonParts SDK's
   **Download examples** feature; do not claim the examples were inspected.
5. Resolve uncertain classes, modules, and signatures with `inspect_symbol`
   against the installed version.
6. For Python framework behavior, inspect only the relevant function/class
   under the confirmed `<Etc>\PythonPartsFramework`, not entire modules.
   Python's `inspect` may help if the sandbox can import that module.
   `NemAll_Python_*` bindings are C++: do not expect Python source for them.
7. Mark undocumented/private helpers as internal and version-sensitive.
   Use web results only after primary resources; retain uncertainty until
   installed inspection or an appropriate experiment confirms behavior.
8. Record the answer, necessary signature, source, pitfalls, environment,
   and anything still unverified. Keep research bounded to the task.

The upstream separates researcher/planner/coder roles. Those are useful
responsibility boundaries, not a requirement to spawn agents. A portable
agent can perform this sequence directly; do not require particular agent
names, models, or client commands.

## Small experiments and validation

Use sandbox snippets to settle one concrete API fact, printing observable
coordinates, counts, return values, or bounds. Do not execute the complete
interactive tool as a substitute for Allplan.

The upstream researcher notes that the sandbox process is reused: imports
can persist between calls. Use distinct experiment names and explicitly
initialize inputs; avoid interpreting stale module state as a fresh result.
There is no model document, project, or UI in that sandbox. Palette events,
snapping, selection, and real model operations remain live-Allplan checks.

Type-check changed Python files, repair genuine errors, and rerun. A
`NemAll_Python_*` diagnostic may be waived only when the exact usage matches
documented or inspected API evidence; report the specific exception.
Do not rewrite working code merely to satisfy an imperfect stub.
Do not generalize the exception to unrelated Python errors.

Upstream's implementation skill uses type-check completion as its coding
checkpoint. This skill deliberately retains a stricter final acceptance gate:
actual palette launch, placement, persisted attributes, and modification.
No clean type check proves those behaviors.

Do not send private project files, credentials, or confidential data to a
hosted knowledge service. Use it for documentation identifiers and public
API questions; local source work belongs in authorized local tools.

## Reviewed upstream sources

Pinned revision: `021fce52443b4f5f0dd01e2a5cbeaa01815cb111`.
The manifest at that revision identifies plugin `2027.0.1-beta.4`.

- [README: scope, prerequisites, examples of setup](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/README.md)
- [Planning skill](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/skills/plan-pythonpart/SKILL.md)
- [Implementation skill and stub exception](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/skills/implement-pythonpart/SKILL.md)
- [MCP setup and persistence](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/skills/pythonparts-mcp-setup/SKILL.md)
- [Researcher: evidence order and sandbox limits](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/agents/pythonparts-researcher.md)
- [General MCP configuration](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/mcp.json)
- [Claude-specific MCP configuration](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/.mcp.json)
- [Plugin manifest](https://github.com/NemetschekAllplan/pythonparts-vibe-coding/blob/021fce52443b4f5f0dd01e2a5cbeaa01815cb111/plugins/pythonparts-2027/plugin.json)

These plugin instructions/configurations are not the server's implementation.
Server internals, authentication, persistence, and snippet isolation were not
independently tested for this package. No upstream source files are vendored.
