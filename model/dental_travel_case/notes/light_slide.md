# Lightweight lined case with a sliding bolt

## Design feedback

On 2026-11-27 the user rejected the appearance of the exposed sliding lock and
asked to iterate on both aesthetics and practical use. Every lock component
must remain captive after initial assembly, including when the lid is removed.
This was a design review. No physical print result was reported for this bolt
revision. [Recessed closure concepts](recessed_closure.md) carry the feedback forward.
The CAD and slicer results below document the historical build.

## Historical layout

The archived layouts include the [PLA body, lid and bolt](../light_slide_case.step) and the small
[TPU 95A thumb button](../light_slide_button.step). The matching meshes are
[PLA STL](../light_slide_case.stl) and [TPU STL](../light_slide_button.stl).
Reuse the two [uniform L20 liner cups](../../dental_travel_case_liner/notes/uniform_l20.md).
The new rigid halves and bolt are a matching set.

![Closed case and bolt section](../renders/assembled/light_slide/light_slide_assembled_inspections/sheet.png)

## What changed

- The main vertical walls are 1.25 mm in the body and 1.35 mm in the lid. The
  rigid shell uses **27.2% less CAD material** than the covered rotary shell
  (159.32 to 115.93 cm³, or 117.71 cm³ including the new bolt). The liner,
  2 mm end floors and 30 mm overlap sleeve were preserved. The new shell is
  74.3 × 51.3 × 264 mm before the external lock. Printed weight depends on the
  material profile and extrusion paths.
- The bolt passes through a wide lid eye between two body guides. An upward
  pull on the locked lid loads the bolt across two nominal shear sections.
  The TPU button keeps the bolt captive and gives it a detent at each end of
  travel. Its open-top guide track gives access for cleaning. Lid pull is carried by the bolt and guides.
- The bolt lies on a long face during printing, so uninterrupted extrusion
  can run along it. The bolt has about 39.6 mm² of net section at each
  measured shear plane, and its button socket is outside those planes.
  As an illustrative static screen, a 20 N lid pull corresponds to about
  0.25 MPa average bolt shear with equal load sharing, or 0.51 MPa if one
  plane initially carries the load. Eye bearing, root bending, printed
  bonding and impact can govern before this nominal shear calculation.
  The screen supplies no load rating.

## Print and install

Use 0.4 mm nozzle and 0.2 mm layers. Start with three configured walls,
Arachne and solid rectilinear fill for both jobs. This fills the PLA bolt and guide
roots are solid. The main walls are thin enough to limit the number of paths.
Keep the export orientations. The body and lid stand on their closed ends.
The bolt is horizontal with the socket facing outward and up. The separate
TPU button prints thumb-face-down. Select the temperatures for your actual
filaments. Leave supports off.

1. Clear any first-layer lip or strings from the bores. Seat the lid with its
   eye between the two body guides. Push the bolt in from the open end of the
   longer guide. Aim the socket toward the external slot. The socket should
   appear in the slot's end pocket closest to the lid eye.
2. Press the TPU button into the socket until it seats and stays captured
   under a light outward tug. Slide toward the far end of the long guide to
   unlock. The bolt retracts clear of the lid eye and remains in the body.
   Support the body from below and lift the lid. Seat the lid before sliding
   the button back toward the eye to lock.
3. Fit the existing L20 cups using their [installation instructions](../../dental_travel_case_liner/notes/uniform_l20.md).
   For the first functional check, use the intended materials and layer
   heights. Cycle the empty case several times and check that both detents
   are distinct and the button stays in place. Then seat the lid and try a
   controlled lift with the loaded body just above a padded surface. Check
   for bolt migration, cracking, whitening, or excessive lid play. The full
   build tests the shell roots, closed seam and actual packing together.

## Verification

The [CAD checks](../light_slide_checks.py) exercise 21 bolt positions, nine
locked cap offsets, nine retracted withdrawal poses and all four seating
lands. They also check both soft detent seats, interference through the
throat and pull-out obstruction at the socket. The same published L20 outer
envelopes clear the revised shell along the sampled path. Existing TPU cup
installation, actual contents fit, hand effort and durability remain physical
observations.

OrcaSlicer 2.4.2 accepted both matching STLs on the Qidi Q2C at the supplied
placement with no notices or automatic supports. The 0.4 mm nozzle, 0.2 mm
layer, three-wall Arachne process used diagnostic Qidi PLA Rapido Matte
and Generic TPU 95A filaments. Straight-wall toolpath sections at body
layer 75 mm and lid layer 40 mm each had three extrusion lines. The initial closed button slot produced an
overhang warning. Opening the top of the exterior track removed the warning
and retained both CAD detent checks. These slices cover STL toolpaths.
[PLA receipt](light_slide/pla_slice.json) · [TPU receipt](light_slide/tpu_slice.json).

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test pieces | N/A | None | Check the complete lined case to include shell and guide movement. |
| Revised final case | No | `light_slide_case.step`, `light_slide_button.step` and matching STLs | Check button retention, unlocking effort, shell stiffness and loaded lift. |
| Existing L20 liner | Yes | `rotary_l20_uniform_liner.step` and STL | Usable in the earlier shell. Physical fit in the new shell is pending. |

Regenerate the two printable layouts via `./evaluate_model.py` with their
respective Python source files and `--export`. Run the archived-variant-aware
checks with `./execute.py model/dental_travel_case/verification.py --variant light-slide-pla`.

Primary language model: OpenAI GPT-6 family, exact identifier and reasoning
effort not exposed. Harness: Codex. User supplied the physical feedback and
approved autonomous iteration. [Prior physical report](matte_rotary.md#user-feedback).
