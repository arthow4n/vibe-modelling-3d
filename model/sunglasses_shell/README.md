# Sunglasses case with slimmer hinges

<a id="e-with-smaller-hinges"></a>

[**Compare the original and slimmer hinges**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html) · [**Look along the hinge**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#back&side=1) · [**See the lined interior**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#open)

**Keep using the [printed case (revision E)](../sunglasses_case/notes/printing_and_design.md).**
The owner likes how it works but finds the two hinges bulky. This unprinted
revision reduces the closed depth by **7.07 mm** in CAD while preserving the
space for the glasses, [soft liners](../sunglasses_case_liner/README.md) and
front latch. Pull the loop away from its latch insert (keeper) and lift the
lid. It still opens flat.

[Try both hinges on a short strip](#making-the-smaller-hinges) before
printing the whole case. Smaller pins may stick, wear or pull out under
twist. The latch and liners have a print history. The new hinges do not.
For the [two-thumb latch](print.md) use the separate fold trial and case.

| Printed case (E) · 105.82 mm deep | Smaller hinges · 98.75 mm deep |
| --- | --- |
| ![E, back](../../docs/images/sunglasses/e-old.webp) | ![Short hinges, same scale](../../docs/images/sunglasses/e-new.webp) |
| ![E, along the hinge](../../docs/images/sunglasses/e-orig.webp) | ![Short hinges, along the hinge](../../docs/images/sunglasses/e-end.webp) |

The hinges extend **7.25 mm beyond the back wall**, down from 14.32 mm. The axis sits 3.80 mm off
the wall, with a 3.45 mm barrel radius. Both hinge centres stay 60 mm
apart. The cone root radius falls from 3.50 to 2.25 mm. There's less
material to resist a twist. Don't load the lid as a handle.

I compared the closed STEP assemblies outside the two hinge feet by
symmetric volume difference. Both halves and the keeper match to
0.001 mm³. This preserves the 158 × 78 × 63 mm interior with 7 mm
corners. The liners leave 154.4 × 74.4 × 59.4 mm between flat surfaces.

## Making the smaller hinges

Both plates are unprinted. OrcaSlicer estimates for the QIDI Q2C follow.

- **Hinge strip** · [STEP](hinge_trial.step) · [STL](hinge_trial.stl) · [Source](hinge_trial.py) · 29.57 g, 1 h 03 min
- **Slim case with a pull-loop latch** · [STEP](compact_e.step) · [STL](compact_e.stl) · [Plate](compact_e.py) · [Parts](short_hinge.py) · 183.84 g, 4 h 22 min

![Two short walls hold both hinges in their actual positions.](../../docs/images/sunglasses/e-hinge.webp)

1. Use PETG, QIDI Q2C [0.4 mm and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/),
   [panel preset](profiles/panels.json), 0.20 mm, four Arachne walls.
   Centre in mm, as supplied. Keep the hinges together. Supports off.
   The retained High Temp Plate setup starts at 80 °C bed and 245 °C
   nozzle, then 250 °C nozzle. Use the actual surface and a suitable release layer.
2. Cool, remove brim and strings, then move both ends evenly. The
   [trial](notes/e-trial.svg) keeps both [hinges](notes/e-cone.svg) at the
   full spacing. Reject binding, whitening, splitting or pins riding out
   of their sockets. A light tack suggests checking the 0.25 mm radial
   and 0.20 mm side gaps. If a free joint wobbles or pulls out, keep E's
   larger bearings. The strip can't test long-panel warp or service life.
3. On the [full bed](../../docs/images/sunglasses/e-bed.webp), leave the
   [keeper](notes/e-keeper.svg) on its side. Slide the narrow end, printed
   last, into the receiver until flush. Ramp up, square shoulder down.
   Pull the loop outwards and lift to open. Place the folded sunglasses inside the liner.
   Press the front shut. Check that the loop seats, first with the box empty.

**Orca flags the original [12 mm loop bridge](notes/e-loop.svg).** Its 10 mm
automatic probe put interface only there, between the legs. The unsupported
plate uses overhang walls across the gap. This loop worked on E. Check for
sag and incomplete capture. Keep supports out of the bearings.

The [panel core](notes/panel.svg) uses 31% rectilinear infill between
four solid layers on each side. Sparse paths occur only at layer tops
1.0–2.2 mm on the full case and nowhere on the strip. Under the same
settings E estimates 190.64 g and 4 h 42. Neither time is a printer measurement.

[Assembly and retention checks](verify_e.py) · [Source and export hashes, slicer results and desktop STEP import checks](beds.json).
Run `./execute.py --isolated model/sunglasses_shell/verify_e.py` from the root.
The check samples the hinge sweep through 180°, verifies obstruction
without release and checks room for the rail held outwards during the
first 6°. Force, fatigue and protection in a bag remain unmeasured.

## Another way to open

The [two-thumb version](alternate.md) has its own [interactive review](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#open)
and [fold trial](print.md). It saves another 2.7 mm and adds
[stops to hold the lid upright](support.md).
Its two new springs and stops add uncertainty. The printed case already has a working
lock. The smaller hinges address the main complaint directly.

## Credits

Case revision and renders by OpenAI GPT-6 in Codex Cloud. Reasoning effort unavailable.
