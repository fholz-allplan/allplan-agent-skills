# Wall-mounted solids and quantity attributes

These are reusable patterns from a cast-stone implementation, not universal
requirements for every PythonPart. Agree the feature semantics before reuse.

## Frame, projection, and arcs

Use an orthonormal wall frame: origin `o`, horizontal `u`, upward in-plane `v`,
and outward extrusion normal `n`. Orient the selected normal outward using
the selected element when possible; the source uses its bounding-box center
as a heuristic. Unsupported geometry may require manual reversal.

Project `p` by `p' = p - dot(p-o,n)*n`; equivalently, compute local coordinates
with dot products against `u` and `v`. Define a fallback axis for horizontal
faces and explicitly test what "top" means there.

To flip extrusion, negate `n` but preserve `u` and `v`. After this, do not
assume `u cross v == n`: use `u cross v` for arc orientation. Keep front at
extrusion depth `T` and back at depth zero even when flipped.

Reconstruct circular arcs from projected start/through/end points. This is
exact for arcs parallel to the plane, but a circular approximation for a
tilted arc's projection; a true projected circle can be an ellipse.

The inspected solid pipeline uses a closed `Path3D` assembled with `+=`
from `Line3D` and `Arc3D`, then a BRep sweep along the thickness vector.
Its `CreateSweptBRep3D(path, line, False)` overload differs from the
profile-list overload used for generated fixtures. Confirm the overload
against installed stubs. Pass positional arguments and unpack `(err, solid)`.
Check validity and closure, not just existence.

### View/work-plane frame from a face or plan line
- **Face:** z = the face normal, turned away from the element's bounding-box centre (`CalcMinMax`).
  Then x = Z × z (for a horizontal face, Y × z) and y = z × x.
- **Plan line:** z = (end − start, projected to XY) × Z. The same axes then give
  x = line direction and y = Z. The view is from the line's right-hand side.
- **Flip:** negate z; this also reverses x. Reject plan lines with zero length.

## Side classification and cuts

Obtain outward edge normals from tangent and outline winding. Classify arcs
at their midpoint. For a unit outward normal `m` in local coordinates:
- Top: `m.y > cos(angle_limit)`; bottom: `m.y < -cos(angle_limit)`.
- Right/left use the corresponding tests against positive/negative `m.x`.

The reference default is 15 degrees. The code uses strict comparisons, so
the exact threshold is excluded. At limits above 45 degrees, categories can
overlap; the example chooses top/bottom before right/left for dowels.
Treat boundary and precedence behavior as explicit acceptance cases.

**V-reveals:** subtract triangular-prism cutters centered at `T/2`.
Start/end holdbacks are measured along each edge, including arc length.
Overshoot the cutter outside the face by epsilon for clean booleans.
For intended face width `W` and depth `D`, the outer triangle width is
`W * (D + epsilon) / D`. Rotate profiles along curved paths using the verified
sweep overload. Too-short intervals may be skipped with a visible warning.

**Optional lifter:** select the highest qualifying top-edge midpoint,
breaking a height tie by edge length. Insert at half thickness with local X
along the edge tangent and local Z along the face's outward normal.
Only an enabled, resolved lifter creates a centered reveal gap of total
length `2*C`; other top edges retain their reveals.
Whether holdbacks apply per edge or per connected run is a requirements
choice, not an API rule.

**Dowels:** one cylindrical cut per selected matching face, centered along
the edge and offset from the back across thickness. Validate positive
diameter/depth and `radius <= offset <= T-radius`. On arcs, use the local
midpoint normal. Report selected directions with no matching face.

**Chamfers:** independent front/back, top/bottom depth-height pairs. Zero
disables a pair; cut only when both dimensions are positive. Validate
nonnegative values and front-plus-back depths less than thickness.
Keep front/back defined by extrusion depth, not global coordinate sign.

Subtract BRep cutters from a BRep body; keep operand types consistent.
The inspected order is chamfers, reveals, then dowels. Check every boolean.
The example allows failed optional cuts with warnings; do not describe such
a result as fully successful. Agree whether required cuts must instead block
placement. Do not silently change that policy.

## Quantities

Use explicit attribute mappings; do not guess IDs from display labels.
For the cast-stone mapping:

| Attribute | Meaning | Measurement |
|---|---|---|
| 1088 | Panel type | Selected string |
| 18272 | Nominal depth | Thickness in mm before unit conversion |
| 18271 | Nominal length | Outline extent along selected measurement direction |
| 18277 | Nominal width | Extent perpendicular to that direction |
| 1130 | Nominal volume | Finished body after all cuts, excluding linked insert |

Rectangle and case-insensitive `KEYSTONE` use wall-horizontal and wall-vertical
extents. Other polygons choose the longest edge by actual edge length,
then use its start-to-end chord as the direction. Ties and degenerate chords
need a deterministic policy.

For exact arc extents, evaluate both endpoints and extrema in each measurement
direction that lie inside the signed sweep. Endpoint bounds or sampled arcs
are not exact substitutes.

Add strings with `BuildingElementAttributeList.add_attribute`. Add lengths
and volume with `add_attribute_by_unit`, using mm and mm-cubed source values.
Call `CalcMass` on the final body, check its return status, and attach attributes
before `create_pythonpart`. Verify displayed units on a placed object.
The inspected code omits volume on a mass-calculation error; do not claim
attribute completeness without checking that case.

## Known validation limits

The source approximates curved outlines with 16 samples per arc for area
and self-intersection checks. Its segment test detects strict crossings,
not every collinear overlap or tangential contact. This is not robust exact
curve-topology validation. For tighter requirements, obtain an approved
validation strategy and tests rather than treating this example as proof.
