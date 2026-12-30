# Arc · Pixel 11 Pro XL case and ring grip

**Declined in design review on 30 December 2026. Skip both prints.**
No trial or complete print was reported. With the ring folded, a flat
power bank lands on the swivel first and can tip. The old disc example
missed this. [See the folded edge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#close&at=0&eye=1.6032645196995892%2C-0.009467315990053259%2C1)
and the [full-face check](notes/checks.md#folded-accessories).

A fingertip was meant to lift the bow from USB. Its integral ends turn
under printed arches and the whole grip turns in the back. The following
files and instructions identify the rejected proposal.

[How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#lift&play=use) ·
[Turn it in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#lift&at=105) ·
[Play all · Case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#play=all) ·
[Play all · Trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#play=all&start=trial-wheel) ·
[Inspect step · Feed the bow](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=hoop&sample=15)

| Fold towards USB | Catch with one finger | Turn the case |
| --- | --- | --- |
| [![Ring folded over the scoop, in one colour](../../docs/images/arc/folded.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#close&at=0&detail=1&plain=1) | [![Bow raised on its two short pivot ends](../../docs/images/arc/raised.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#lift&at=105&detail=1) | [![The case in landscape with the bow still upright](../../docs/images/arc/turn.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#turn&at=90) |

A rigid back, swivel, bow and thin cover are PETG. One flexible TPU 95A
rim holds the back against the handset and wraps the screen edge. Eight
short pads grip the back. Four ramps meet the rounded screen edges.
The cover closes both pivot seats from inside.
**Keep the stack together until the rim is on.**
Loose parts can come out when the case is off. There is no separate axle,
screw, nut, magnet, insert or adhesive. The colours identify parts.

## Print files

Archived setup only. Do not make Arc for use.

Use one 0.4 mm nozzle and print each bed by layer at 0.20 mm, flat as
exported. Keep the STEP in millimetres, centred at 100%. Use four walls
for PETG, two for TPU, solid infill and no supports or brim. Check the
[first layer and small bridges](notes/print.md) after import.

| Job | Printed? | Matching files | QIDI Q2C estimate |
| --- | --- | --- | --- |
| Test frame plus swivel, bow and cover | Unknown | [Trial STEP](arc_trial.step) · [Source](arc_trial.py) | 14.54 g PETG · 32 min 20 s |
| Back alone, to reuse the three sound parts | Unknown | [Back STEP](arc_back.step) · [Source](arc_back.py) | 29.87 g PETG · 45 min 9 s |
| Back, swivel, bow and cover together | Unknown | [Full PETG STEP](arc_full.step) · [Source](arc_full.py) | 39.68 g PETG · 1 h 6 min 40 s |
| Soft rim with camera guard and button covers | Unknown | [Rim STEP](arc_rim.step) · [Source](arc_rim.py) | 21.23 g TPU 95A · 2 h 25 min 46 s |
| Whole case | Unknown | **Back alone plus three trial parts** or **full PETG set**. Add **one rim** either way. | From scratch, 60.91 g · 3 h 32 min 26 s |

OrcaSlicer estimates include the selected setup. The slices used
matching source meshes. Check the STEP import in your own slicer.
The [phone model](../pixel_11_pro_xl/README.md) is a provisional gauge.
The grey board and purple plug in the assembly are test aids.

## First test

1. **Check the four PETG parts.** Let them cool. Look for curled edges,
   loose strands under the arches, bulging first layers or a bowed cover.
   Keep the pivot ends full size. Stop for a split or a rough bearing.
2. **Seat the swivel.** Hold the frame inside up over a gap, scoop
   towards you. Match the two short lines on the outside and lower the
   wide disc into its recess.
3. **Tip in the bow.** Feed the curved end first, towards the scoop,
   at about 65° to the back. Set the two ends under the arches. Hold
   them in while folding the bow towards the scoop.
   [A straight push hits the bridge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=hoop-trial&sample=7).
   Leave the arms apart.
4. **Back the cover.** Fit its tongue into the scoop, smooth bed face
   towards the dummy. For this trial, hold a flat piece of rigid scrap
   firmly against that face. Keep the frame pressed against it throughout.
5. **Leave the sample unloaded.** With the bow pointing down the scoop,
   try to catch it from below with the middle finger alone. Try a slight
   diagonal. Lift before turning. Fold, lift and turn ten times. Check
   that both short lines come back together. Watch the ends under the
   arches. Stop if an end rises out, the disc rocks, the cover shifts,
   a seam opens or the hinge binds. The trial cannot test the soft rim.

| Insert from the inside | Close both pivot seats |
| --- | --- |
| [![Bow tipped through the swivel of the test frame](../../docs/images/arc/feed.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=trial-hoop&sample=15) | [![Cover lined up with the opening towards USB](../../docs/images/arc/cover.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=cover&sample=5) |

## Try the complete case

Assemble the rigid back as above. Hold it against a smooth, inert
dummy of the right size. Seat the camera end of the rim, then roll the
soft lip over the corners one at a time. Check [the side pads and front ramps](notes/checks.md#two-different-fits).
Make sure the screen lip returns all round, the camera guard stands proud, the keys release and the back
cannot slide or click against the rim. Recheck the ring. It should turn
and fold freely, with no stand setting.

**Use a weighted dummy with an independent catch.** Secure the dummy
itself to a short slack restraint and keep thick padding directly below.
The ring and case must be outside the catch's load path. Keep a second
hand close underneath. Start light. Only after a clean fit, increase
towards **300 g total including the case**, the calculation example.
Secure ballast inside the dummy. Leave the bearing faces flush. Skip
the loaded test if you cannot catch a separated dummy independently.

Transfer weight gradually, a few millimetres above the pad. Stop for
movement of the back, spreading, ticking, roughness, whitening, cracks
or slip. Support the weight again before each turn or change of grip.
Try ten slow cycles, inspect, leave overnight unloaded and recheck.
No jerks, drops, free swinging or load on a jammed bow.

## Pocket use to try on the dummy

- Put the camera end down. Park the bow over the scoop and match the marks.
  Reach from USB with a low fingertip. A high fingertip can ride over.
  If the bow has turned away, try sweeping a flat arch back with a
  fingertip while the dummy is supported. Stop if the dummy follows
  or if the ring catches. Keep skin out of the hinge. Take the case
  edges before lifting.
- Support the dummy with the other hand to turn it. Relax the edge grip,
  leave a finger through and turn to landscape. Return to portrait and
  line up the marks. Slide out towards USB and guide the bow down.
- The assembled thickness is about **17.5 mm** including the screen lip.
  The grip rises 4.1 mm above the rigid back. A centred 56 mm flat disc
  [just clears in CAD](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#mount) when aligned.
  Magnetic hold, charging and heat are untested. Remove the case for
  wireless charging.

The [hand study](notes/handling.md) found a possible grip and a conflict
between two finger models. First lift, comfort, wear, real fit and carrying
strength remain physical questions. [Fit, protection and loads](notes/checks.md) ·
[Q2C paths and print settings](notes/print.md) ·
[Design source](arc.py) · [Print beds](prints.py) · [Assembly](arc_guide.py)

Arc replaces the [original loose Glide](../pixel_three/README.md#glide-print-feedback--2026-12-30).
R2 and R3 remain earlier proposals. R3 was declined in review before printing.
No earlier pin, fastener or hinge is used here.

Designed in Codex Cloud by GPT-6, OpenAI. Reasoning effort unknown.
The owner supplied the handling requirements, material choices and prior
print evidence. The shell uses the earlier Pixel button and screen details.
The hand study links the imported models and their credits.
