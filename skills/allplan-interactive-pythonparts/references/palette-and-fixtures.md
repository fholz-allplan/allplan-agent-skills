# Palette and fixture contracts

## Palette invariants

- Use `Length` for dimensions, not `Double`; `Angle` values are degrees.
- Use sentence-case labels and drawing letters at the end where applicable.
- Use agreed real-world defaults, converting imperial sizes to mm exactly;
  do not replace a specified standard with a nearby round metric size.
- Use `CheckBox` defaults `0` or `1`; read with `int(value) != 0`.
  `bool("False")` is true and is not a safe conversion.
- A radio group's value equals the selected child's value, not its position.
- Do not quote read-only `Text` values; quotation marks display literally.
- Set `ReadLastInput=True` while deliberately resetting transient input state.
- Rows of checkboxes may need separate `Text` labels. Multi-column length
  rows need explicit headers. XML parsing cannot establish visual alignment.
- Resolve adjacent CSV data relative to the script, not the working directory.
  Declare header/encoding/fallback behavior; verify dropdown refresh in Allplan.

Always follow `<Script><Name>` to the executing script. Development and
installed paths often differ. An unchanged palette version string is not
proof that two copies contain identical code.

## Ordinary PythonPart with linked children

For an interactive solid, put the solid in a
`PythonPartUtil.add_pythonpart_view_2d3d(...)` view.
Add linked fixtures with `add_library_elements(...)`, outside that view,
then call `create_pythonpart` with the tool's stable identity.
At least one view is required by the documented pattern.

Point-fixture extension is `.pfx`, not `.pxf`; line fixtures use `.lfx`.
Resolve picker values using `FileNameService.get_global_standard_path`
and verify file existence outside `execute()`.
Use `LibraryElementProperties` with `eFixtureSingleFile` and an orientation
matrix. For a line fixture, set its polyline.

Native edits to fixtures placed inside a view can be lost on reactivation.
Do not copy the older `PythonPart(..., library_elements=...)` pattern from
a legacy tool when `PythonPartUtil` is the project's established contract.

## Generated point fixtures are a separate workflow

For geometry-built fixture placements:
1. Read parameters and validate before building.
2. Build BRep sections, tessellate each with `Geo.Tesselate`, union matching
   polyhedra iteratively, and wrap the result in one `ModelElement3D`.
3. Produce a 3D slide and six orthographic 2D slides in a `FixtureElement`,
   then a `FixturePlacementElement`.
4. Provide Elements/Fixture `output_mode` values 0/1.
   Show catalog, tokenized name, name format, and material only in Fixture mode.
5. Always write material attribute 508 on the placement, even if empty.
6. Define ordinary entry points including `create_preview`, delegating to
   `create_element`. Do not substitute this for a Script Object preview method.

Keep geometry, 2D views, builders, dataclass validation, and name-format helpers
in the self-contained file. Do not apply these six-slide or material-palette
requirements to a cast-stone solid that uses current Allplan common properties.

## 2D projection invariants

| View | Screen coordinates before placement offsets |
|---|---|
| Top | `(X, Y)` |
| Bottom | `(-X, Y)` |
| Front | `(X, Z)` |
| Back | `(-X, Z)` |
| Left | `(-Y, Z)` |
| Right | `(Y, Z)` |

Bake reflection into primitive coordinates rather than relying on uncertain
2D reflection matrices. Reflect arc start and signed sweep consistently.
Tag crosshairs, remove them from fixture slides, and translate every remaining
element by `(-crosshair_ox, -crosshair_oy)`. Each slide must align at the same
physical insertion point; choose that point to suit the part.

The bottom-view enum in the documented API is `eBOTTOM_VIEW`; other 2D enums
include `e2D_TOP_VIEW`, `e2D_FRONT_VIEW`, `e2D_BACK_VIEW`,
`e2D_LEFT_VIEW`, and `e2D_RIGHT_VIEW`.

`Arc2D` uses an axis angle, absolute end angle, and direction flag, unlike
`Arc3D`'s signed sweep conventions. Verify CW/CCW and nonzero start-angle cases
in the target API instead of blindly converting a signed delta.

## API traps

The inspected guide records these rejected approaches:
- `Geo.Circle3D`, `BRep3D.CreateSweptBRep3D`, and
  `Geo.ConvertBRepToPolyhedron`: use documented free functions/arc primitives.
- Manual `Polyhedron3D` node/face construction: use sweeps and tessellation.
- `Polygon3D.Append`: use constructor points or `+=`; close polygons explicitly.
- Mixed `Polyhedron3D`/`BRep3D` union: convert to matching types first.
- Keyword arguments to `CreateSweptBRep3D`: use positional arguments.
- Chaining `Vector3D.Normalize()`: it mutates in place and returns `None`.
- Treating `MakeSubtraction` as a solid: unpack error and geometry.

For library-geometry probes, do not assume a ray-cast success code means a
hit: the guide reports `IntersectRayPolyhedron` misses with `err=0`.
Check `FaceIdx >= 0` and ray position. Probing mutates the document; obtain
permission, isolate and clean up the temporary objects, and never probe
inside `execute()`. Keep a manual fallback when automatic contact fails.
