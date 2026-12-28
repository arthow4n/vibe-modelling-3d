# Printing the sunglasses case with a two-thumb latch

<a id="alternate-catch--print-the-mechanism-before-the-box"></a>

**Unprinted prototype · QIDI Q2C** · [**See the fold**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#trial) · [The design](alternate.md) · [The grip](handling.md) · [Loads and limits](support.md) · [File checks](beds.json)

These files are for the unprinted alternative that opens by pressing
the lower tab down and lifting the upper tab. For the original pull-loop latch, use the
[printed case](../sunglasses_case/notes/printing_and_design.md) or the
[slimmer hinge prototype](README.md#making-the-smaller-hinges).

The two-thumb latch reduces the depth further and needs no separate
insert. Start with the hollow test piece. Check that the latch releases
under deliberate thumb pressure and holds against a gentle pull.

![The hollow frame as printed and folded. The two rails keep the real distance between the ledges and pivots.](trial.webp)

| One PETG plate per row | Primary | Matching mesh | Source | Orca 2.4.2 estimate |
| --- | --- | --- | --- | --- |
| 1 · Fold trial | [STEP](fold_trial.step) | [STL](fold_trial.stl) | [Frame](fold_trial.py) | 69.77 g · 2 h 25 |
| 2 · Complete case | [STEP](sunglasses_shell.step) | [STL](sunglasses_shell.stl) | [Bed](sunglasses_shell.py) · [Geometry](shell.py) | 200.01 g · 5 h 04 |

The frame is a separate experiment. It contributes no parts to the full case.
It keeps both thumb contacts, both pivots, both stops and the actual
closing arc. A strip through the middle would miss the pads. Its hinges
are 48.6 mm apart instead of 98. It weighs much less and can flex differently.
It cannot check one-handed support, lid balance, bag protection or full-length warping.

## From the bed

<img src="plate.webp" width="460" alt="The full box opens flat on the print bed. The two large ends lie flat and the catch grows upwards.">

1. **Keep the two solids together**, centred in mm as supplied, both
   outer faces down. No supports, assembly, pins or glue. Use the Q2C
   [0.4 mm printer and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
   with [this process](profiles/panels.json). 0.20 mm layers, four
   **Arachne** walls, 31% rectilinear infill with a 2400 mm² minimum sparse
   area. Only the [large panels](notes/panel.svg) have a sparse core. Allow for the
   5 mm auto brim. These are slicer estimates. Both jobs use
   **High Temp Plate** in Orca (`--slice-bed "High Temp Plate"`), as on a
   fresh Q2C desktop project here. Bed 80 °C, nozzle 245 then 250 °C.
   Select the actual surface and use the appropriate release layer.
   Leaving the CLI bed setting out gave 60 °C on this setup.
2. **Fold once from flat.** Let it cool. Remove any brim and strings,
   especially inside the spring pocket and between the ears. Hold the
   two ends evenly. Start closing like a book. Expect some resistance
   as the back passes the stops. Keep fingers out of the hinge line.
   Stop for a solid obstruction, splitting, white roots or one side
   moving ahead of the other. A stuck pivot needs more clearance or a
   process adjustment. A free pivot that jams at the bump implicates
   the stops. Never lever a stuck lid with a tool.
3. **Check the catch.** Press centrally to close. Both halves should sit
   flush. Keep thumbs outside the seam. Pull gently on the two halves, then spread the offset shelves
   with the pads of both thumbs. Close and repeat several times. Reject
   a false click, a catch that pops free when handling one half, one that
   needs a nail or one that loosens. Check for strings and excess width
   before altering [the springs](catch.md).
4. **Only then try the full box.** Repeat empty. Guide the lid to its
   natural stop, about upright. Keep a hand there at first and see if
   it stays up, both held and on a flat surface. Do not bend it back to
   the print position in daily use. Stop for excessive play, whitening,
   loose cones, a lid that falls across the fingers or a base that tips.
5. **Protect the lenses.** Smooth any rough contact surfaces. Dry-fit
   the [two accepted S16 liners](../sunglasses_case_liner/README.md#installation).
   Use at most 0.20 mm tape. Leave the working liners in E if removal
   would damage them. Check lid balance again. Try a soft dummy load over
   a towel before the real glasses. Check the folded arms are down and
   the lid passes freely in the chosen orientation. Do not force it.
   Recheck after carrying, particularly if it gets warm. No crush or drop rating.

## What the actual slice changed

| Classic, despite solid infill | Arachne, delivered setup |
| --- | --- |
| ![Open channels behind the points of the two springs](notes/classic.svg) | ![The same cut now filled along the stems and points](notes/claw.svg) |

The [earlier trial](https://github.com/arthow4n/vibe-modelling-3d/blob/e37eaa9/model/sunglasses_shell/print.md) with Classic left a **0.49 mm** central channel in each stem
and up to **1.20 mm** missing near the tooth. Turning on small gap fills
closed the long channel but left up to 0.68 mm near the tooth. Arachne
closed the centre cuts. The revised 3.38 mm stems on the two plates
retain that fill at the [centre cut](notes/claw.svg). The shorter frame
keeps both bearings and both inclined shelves. Hold it close to the front.
Its rails can flex much more than a full panel.

The conical clearance changed too. At 0.20 mm radial gap and 0.20 mm layers,
the ends of the nominal strokes on adjacent layers nearly met across the
45° taper. With 0.25 mm radial clearance, the [trial](notes/trial.svg)
and [new case](notes/cone.svg) show about **0.04 mm** spare in the same cut.
Side gaps stay 0.20 mm. Even a small bulge or strand could still tack a joint.
Inspect the [socket wall](notes/pin.svg), [stop](notes/leaf.svg) and [key](notes/key.svg).
White pockets inside solid areas are gaps between nominal path widths.
Actual swelling, sag, local fill and bonding are unknown.

## Reopening the delivery

Both STEP layouts reopen as two valid solids. Each triangle edge of the
matching STL has two opposite uses. Per-surface bounds and centres agree
within 0.001 mm and volumes within 0.008%. Orca sliced those meshes,
with no notices or generated paths in the automatic support probes.
[Checked both STEP imports too](../../cad_inspection/README.md#check-a-step-import-in-orca).
In Linux OrcaSlicer 2.4.2 on Q2C 0.4, linear 0.003 mm and angular 0.50,
splitting off, both retained paired edges at the same bounds above.
If another tessellation gives an edge warning, use the matching STL on
a fresh plate. Check the hinge gaps again before printing.

[Hashes, settings and estimates](beds.json) · [Geometry check](check.py)
· [Catch calculation](catch.py) · [Stop calculation](rear.py).
Run each Python check from the root with `./execute.py --isolated` followed
by its path. Run `node model/sunglasses_shell/sweep.mjs` for frame clearance.
