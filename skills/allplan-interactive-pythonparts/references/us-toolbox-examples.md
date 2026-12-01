# US Toolbox PythonPart references for Allplan 2027 work

Use [fholz-allplan/us-toolbox](https://github.com/fholz-allplan/us-toolbox)
as a source of concrete script/palette pairs, not as a substitute for the
Allplan 2027 API. References below are pinned to commit
`38390cb4cd647ea3f052ca1f3905979f0a4b21ca`.

The script introductions, parameter code, selected geometry code, and palette
headers were inspected to identify these examples. Their full implementations
were not audited and none was launched or type-checked for this package.

## Choose by behavior

| Example | Useful starting point | Script and matching palette |
|---|---|---|
| Hex Bolt | Simple parameter-built fixture; dataclass validation, name tokens, swept hex head and cylinder, tessellation helpers | [HexBoltFixture.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Fixtures/HexBoltFixture/HexBoltFixture.py) / [Hex bolt.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Fixture%20creation/Fixtures-on-the-fly/Hex%20bolt.pyp) |
| J Bolt | Bent-fixture parameters, bend-radius validation, imperial tokens including `(Rb)`, Elements/Fixture output contract | [JBoltFixture.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Fixtures/JBoltFixture/JBoltFixture.py) / [J bolt.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Fixture%20creation/Fixtures-on-the-fly/J%20bolt.pyp) |
| Rectangular Hatch | Optional lips, doors and handles; `(L)/(W)/(H)` tokens; selectable feet-inches/inches names; dependent dimensions | [RectangularHatchFixture.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Fixtures/RectangularHatchFixture/RectangularHatchFixture.py) / [Hatch rectangular.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Fixture%20creation/Fixtures-on-the-fly/Hatch%20rectangular.pyp) |
| Dowel Bar Coupler | Bar-size lookup, signed hook/return inputs, optional ends, derived coupler dimensions, dropping unused name tokens | [DowelBarCoupler.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Fixtures/DowelBarCoupler/DowelBarCoupler.py) / [Dowel bar coupler.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Fixture%20creation/Fixtures-on-the-fly/Dowel%20bar%20coupler.pyp) |
| PVC Pipe | Inner/outer diameter semantics, derived radii, hidden previous-diameter state, conditional thickness recalculation, void/knockout options | [PvcPipeFixture.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Fixtures/PvcPipeFixture/PvcPipeFixture.py) / [PVC pipe.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Fixture%20creation/Fixtures-on-the-fly/PVC%20pipe.pyp) |
| Arch Pipe Segment | Non-fixture `create_element` solid; CSV-driven dimensions, inches-to-mm conversion, arc profiles, sweeps and joint cuts | [ArchPipeSegment.py](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Buried%20structures/ArchPipeSegment/ArchPipeSegment.py) / [Arch Pipe.pyp](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox/Buried%20structures/Arch%20Pipe.pyp) |

Arch Pipe also names adjacent
[arch_pipe_dimensions.csv](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Buried%20structures/ArchPipeSegment/arch_pipe_dimensions.csv)
and [arch_pipe_joints.csv](https://github.com/fholz-allplan/us-toolbox/blob/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts/USToolbox/Buried%20structures/ArchPipeSegment/arch_pipe_joints.csv).
Both were found in the repository tree; their row contents were not reviewed.
Inspect them before adapting CSV parsing or deploying that example.

## How to reuse a reference safely

1. Read the linked script and its paired palette together. Follow the XML
   `<Script><Name>` rather than assuming the palette filename is the module name.
2. Classify its contract. The five fixture examples declare `create_element`
   and generated fixture output; Arch Pipe also uses `create_element` but
   returns a solid PythonPart. None is evidence for a face-picking Script
   Object's cancellation or modification behavior.
3. Read the complete function you will adapt, its call sites, validation,
   imports, and relevant palette fields. The catalog descriptions do not
   replace that implementation-level review.
4. Resolve API calls against Allplan 2027 resources and installed stubs.
   Retain only the pattern needed for the requested feature; preserve the
   current tool's approved architecture and parameter semantics.
5. Type-check adaptations and exercise the relevant 2027 palette/model cases.
   Keep source inspection separate from compatibility or runtime claims.

## Version and migration cautions

The five fixture palette headers reference the **2026** schema; their script
introductions state a **2024/API 29** minimum. The hatch palette says version
1.3 and the other four say 1.0. These are observed historical declarations,
not the target for this skill.

Arch Pipe describes itself as a 2026 PythonPart; its version guard accepts any
version, and its palette declares version 1.0 without a schema URL. Do not
copy an always-true guard into a new 2027 tool as evidence of compatibility.
Use the 2027 schema for new palettes and verify the installed version argument
contract before choosing a numeric guard.

Comments can lag behind implementation: Hex Bolt's general geometry comment
describes a tip origin/manual polyhedron, while the inspected builder uses
the head/shaft interface and a swept hex profile. Prefer actual code plus
observed behavior over a stale overview.

The PVC example recalculates thickness as `0.06 * D` when the stored diameter
changes. That is example behavior, not a universal pipe-standard rule.
Similarly, bolt/coupler proportional dimensions are modeling choices, not
certified manufacturing data or structural design rules.

## Repository layout and limits

The palettes live under `Library\US Toolbox`; their script paths are relative
to the installation's `PythonPartsScripts` root, beginning with `USToolbox`.
Do not insert the repository prefix `PythonPartsScripts` into `<Script><Name>`
or reuse a local development-only path in a shipped palette.

For broader discovery, browse the pinned
[PythonPartsScripts tree](https://github.com/fholz-allplan/us-toolbox/tree/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/PythonPartsScripts)
and [Library tree](https://github.com/fholz-allplan/us-toolbox/tree/38390cb4cd647ea3f052ca1f3905979f0a4b21ca/Library/US%20Toolbox).
The repository contains other, sometimes multi-file, tools and support code;
it is not uniformly self-contained or uniformly Script Object based.
Do not generalize this fixture workflow to every repository item.

The complete tree at this revision contained no CastStone, StuddedRail, or
ArcPolylinePrototype entries. Their local development knowledge in this skill
must not be represented as downloadable files from this repository.
Legacy `Lifters.py` is present but is not recommended as the template for new
fixture generators. No repository source or data files are bundled here.
