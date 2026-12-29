# Try the grip on the object

Start with the contents and the intended action. Pose both hands. Check
that the palms, grips and arms really fit together. Turn the whole thing
over. Look for an edge that could drag across skin as the load comes off.
Show a cut through the tightest place as well as an outside view.

[Rejected two-hand grip](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html)
· [Reproduce the two checks](../../model/sink_kit/hand-check.mjs)
· [Slide the section](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html#palm)

[Follow the contact through the action](motion.md) ·
[How a clear wrap grip failed](../../model/sunglasses_wrap/notes/grip.md) ·
[Compare real and simulated presses](pump.md)

## Use the same hand for the picture and the check

- [Place the joints](../../docs/objects/myohand.mjs) with
  `hand(side,q,R,wrist)`. Side is `'l'` or `'r'`. The first three
  variables are pronation, wrist deviation and flexion. The other 20
  are independent digit coordinates. Angles are in radians, dimensions
  in mm and R holds the three columns of a proper rotation. The arm is
  freely placed at the wrist. Use the complete shoulder model when reach matters.
- [Fit the surface](../../docs/objects/palm.mjs) with `flesh(h)`. Keep it
  visible. It includes the thumb mound, the heel under the little finger,
  the webs and the bulk of muscle and other tissue inside the skin.
  [Check](hand-clearance.mjs) for self-crossings, exposed muscle and
  tendon sites, crossings with other hands and parts, and enclosed
  volumes. Test the separate contact shapes too. Each approximation
  can miss an obstruction caught by the other.
- `crossings(A,B)` locates triangle crossings. It skips coplanar touch.
  It cannot detect complete containment on its own. `encloses` uses ray
  parity on closed surfaces. `meshIndex` checks segments with thickness.
  If the ball around a nail hits, use `inspectSurface(mesh).bound(s)`
  with the **oriented** ellipsoid in mesh coordinates. It checks the
  triangles in the unit sphere's frame and returns a capped lower bound
  in mm. A negative result indicates intrusion. Its magnitude can exceed
  the depth. [See both kinds of error on the phone](../../model/pixel_grip/handling.md#the-hidden-edge).
  [Sections](../../docs/objects/sections.mjs) link actual triangle cuts
  by shared edges. A distance along a section line is directional.
- Check **where** contact occurs, the available surface normals, the
  actual force and moment path, motion of neighbours, approach, release
  and a misplaced grip. A posed hand by itself supplies no load.
  Keep pressure and tissue compliance separate from rigid overlap.

## From grasp to release

For repeated checks, index the fixed triangles once with
`const surface = inspectSurface(mesh)`. Use `surface.against(handMesh)`
for crossings in moving / fixed order and `surface.near(shape, distance)`
for the closest point within the search distance. Keep the mesh fixed
while using the index. The [sunglasses check](../../model/sunglasses_shell/hands.mjs)
puts both hands into lid coordinates to follow the real opening. A
diagonal forearm can span the whole case in projection. Clipping its
centre line against expanded bounds saves many distance tests.

Use [sampled contacts](contact.mjs) to compare support after release.
It returns object points, inward directions and gaps. Rule out overlap
before assuming a small gap can close. The [loaded and empty grip](../../model/sunglasses_shell/handling.md#can-the-right-hand-let-go)
isolates the hand left holding the box. One finger short of the middle
changed the load by more than an order of magnitude.

## What is in this hand

[MyoArm 0.2.3 chain](https://github.com/MyoHub/myo_sim/blob/0a3e0814f68d01be9bd0700054d759236e1ea951/myo_sim/models/arm/assets/myoarm_r_chain.xml)
under [Apache 2.0](../../docs/objects/myosim-license.txt). The wrist model
keeps the radius subtree, local translations, hinge axes, ranges and
27 collision shapes. The left side reflects the chain. The landmark
check uses hand sites of OP, RI2–5, LU_RB2–5, UI_UB2–5, FPL and FDP2–5.
The sections show the tissue enclosing those points. They do not resolve
individual muscle boundaries or simulate muscle activation.

[WebXR reference hand](https://github.com/immersive-web/webxr-input-profiles/blob/f4992299601614adbfefd398dc8e281556bb7444/packages/assets/profiles/generic-hand/right.glb)
under [MIT](../../docs/objects/webxr-license.txt). The [neutral data](../../docs/objects/webxr-hand.mjs)
weld matching seams into a closed surface of 1,159 vertices and 2,314
triangles. Each vertex retains its source joints and blend weights, rounded
to ten-thousandths and normalised. The neutral mesh was registered to the
wrist, thumb and knuckles, then the finger axes. Relaxing against original
edge vectors preserves the webs. A final correction expands the surface
around exposed muscle sites and distal contact points before posing. The
registration uses no object geometry. Both sides share one rest mesh.

With an attached arm, keep the edge of the hand mesh on the forearm.
[The binding](../../docs/objects/palm.mjs) blends towards the radius
across the wrist, from 8 mm distal to 14 mm proximal in the neutral mesh.
These distances shape an illustrative envelope. The hand-only studies
keep their original weights. Use `skinPoint(ids,weights,true)` for an
attached arm when fitting a point in this region. The [wrist test](../../tests/wrist.test.mjs)
compares the fitted and painted positions on both sides through a bend.

The skin is a generic rigged model. Linear blending can narrow or crease
bent joints. Recheck the surface for every pose. The static check on the
tray compares opposing pad positions and directions against a recorded
MuJoCo run, checks both fitted skins and tests the displayed section against
two clear slices. Run it from the root with `node model/sink_kit/hand-check.mjs`.
