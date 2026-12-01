# Interactive input and persistent state

## Contract and lifecycle

Use `create_script_object(build_ele, script_object_data)` to return a
`BaseScriptObject` subclass. Implement the installed framework's signatures
for `start_input`, `start_next_input`, `execute`, property changes, cancellation,
and `create_library_preview`. The inspected example uses
`modify_element_property(self, name, value)`; an older guide lists a `page`
argument too. Inspect the target framework instead of copying the discrepancy.

`execute()` is called during preview and palette updates, not only placement.
Return `CreateElementResult`; let the framework create the returned elements.
When coordinates are already global, use `placement_point=Point3D()`.
Use `multi_placement=True` when repeated creation is required, with a deliberate
restart path in `start_input`.

## Switching interactors and modal prompts

- After `start_next_input`, `ScriptObjectService` calls `start_input` on a newly
  assigned `script_object_interactor` automatically. If it is None, `execute()` runs.
- An interactor assigned in `modify_element_property(name, value)` (2027 signature,
  no page) is NOT started by the framework.
  - Call `self.script_object_interactor.start_input(self.coord_input)` yourself.
  - Verified for a palette mode switch during input (3D face ↔ 2D line).
- `LineInteractor` / `LineInteractorResult` (in `ScriptObjectInteractors`) gives a
  two-click line in `input_line`. Esc after the first point restarts the line.
- `AllplanUtil.ShowMessageBox(text, MB_OKCANCEL)` returns `IDOK` (1) or `IDCANCEL` (2).
  It is modal inside `start_next_input`.

## State model

| State | Stored/transient data | Next operation |
|---|---|---|
| Select face | No active outline | FaceSelectInteractor, then establish wall frame |
| Draw outline | Vertices, per-edge through-points, optional pending through-point | Point interactor and live preview |
| Outline complete | Serialized frame and edges | Parameter editing, validation, then placement |

Store durable values on `__HiddenPage__`: input state, wall frame, vertices,
arc through-points, and arc flags. The example represents its frame by the
origin and origin plus unit normal, then reconstructs the in-plane axes.
Store unflipped frame data; flipping is a geometry option.

Because `ReadLastInput=True` also restores hidden parameters:
- Reset transient state on new creation.
- Restore geometry only for a valid modification.
- On multi-placement, explicitly retain the selected frame when requested.
- Validate serialized list lengths and frame validity before reuse.

## Mixed line and arc input

Use a custom point-input loop for mixed edges; the documented
`PolylineInteractor` workflow handles straight polylines.

- Line: each completed pick adds an endpoint.
- Three-point arc: first pick is a through-point, second is the endpoint;
  the previous vertex is the start.
- Arc once: switch back to Line only after completing the arc. Reset a
  remembered one-shot mode on fresh launch.
- Undo removes a pending through-point before removing a completed edge,
  then removes the first vertex if nothing else remains.
- Changing to Line drops a pending arc point. Switching Rectangle/Polygon
  during outline input clears the current points.

Three points require computed circle geometry, not an assumed `Arc3D`
three-point constructor. Detect repeated/collinear points. A line-only
prototype may deliberately fall back to a line; a production tool that
promises an arc should report a degenerate arc rather than silently accept it.

Register completed edge geometry after `PointInteractor.start_input` using
`coord_input.AddGeometryFromPreviewElements(...)`. Re-register on each
new interactor. Verify snapping in Allplan: a preview drawing alone is not
proof of registered snap geometry. Before the first completed edge, the
example has no registered geometry.

## Rectangle and editable radius behavior

For Rectangle, project two opposite corners into the wall frame. Construct
the other corners along its `u` and `v` axes; ignore zero-width/height picks.
Esc after one corner clears that corner rather than forgetting the wall.

Expose radii using a `Length` list with `<Dimensions>arc_count</Dimensions>`,
in completed-arc order. On an edit:
1. Preserve endpoints, bulge side, and minor/major selection.
2. Clamp radius to at least half the chord length.
3. Recompute the through-point and serialized geometry.
4. Write the effective radius back to the palette; invalidate geometry caches.

Test semicircles, clockwise/counter-clockwise arcs, major arcs, repeated edits,
and changes during input as well as modification.

## Esc is a transition, not a universal counter

The intended UX is: placement retains the wall; Esc with an empty new
outline forgets it; Esc during face selection exits.
Pending arcs and incomplete outlines introduce intermediate transitions.

The inspected implementation first returns `CONTINUE_INPUT` to close an
outline and later returns `CREATE_ELEMENTS` from the completed state.
Do not promise that one physical Esc both closes and places without testing
the framework's callback sequence. Rectangle completion similarly enters the
completed state; it is not, by itself, proof of immediate document creation.

On invalid completed input, show an error and allow correction; a subsequent
Esc may cancel. In modify mode, do not unintentionally retain the wall for
another creation. Verify actual end-of-edit behavior despite multi-placement.
