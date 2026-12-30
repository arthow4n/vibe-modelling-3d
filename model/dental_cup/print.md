# Printing the electric toothbrush travel case and stand

<a id="from-the-two-seats-to-a-complete-dental-kit"></a>

[**Return to the kit**](README.md) · [See the parts in use](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open) · [Reopened layouts and slicing record](beds.json)

**Unprinted prototype.** The lower cup holds the toothbrush and toothpaste
upright when the cover (hood) lifts off. Start with the two flexible test
pieces. One fits around the brush handle, the other around the toothpaste
tube above its closed cap. A narrow shoulder or a flip-top hinge can
change the fit. A 27 mm
handle and a 30 mm handle will feel very different in the same sleeve.
The trial uses about 7% of the filament for the kit.

<img src="../../docs/images/dental/trial.webp" width="490" alt="The tube sample on the left has four wide fingers and an annular stop. The brush sample on the right has six fingers and a through hole.">

## Choose a plate

Start with job 1. [Check both fits](#which-result-changes-the-decision)
before making the full kit. Estimates are from OrcaSlicer 2.4.2 on a QIDI Q2C.

1. **Trial grips in TPU 95A** · [STEP](seat_trial.step)
   · [Contact sections](seat_trial.py). Both samples together take 13.21 g and 1 h 52 min.
2. **Cup and hood in PETG** · [STEP](dental_cup.step)
   · [Layout](dental_cup.py) · [Shells](cup.py). Allow 141.23 g and 3 h 56 min.
3. **Insert and end pad in TPU 95A** · [STEP](cushions.step)
   · [Layout](cushions.py) · [Lining](boot.py). Allow 55.77 g and 8 h 05 min.

The full kit uses **jobs 2 and 3**, about 197 g and 12 h 01 min in total.
The estimated time often runs long on this printer. There is no measured
correction here. All three are single plates. Centre each layout as a unit,
in mm, with the supplied spacing and orientation. No purchased parts,
generated supports or glue. The colours in the pictures distinguish the
parts. Both hard halves print together in one colour.

## Which result changes the decision?

1. **Before printing**, allow for any tab or hinge. The cap needs to pass
   a 33.88 mm opening. The outside of a flat 30 mm lid can sit a little
   higher on the tapered floor than the rounded one in the model. The
   handle end must pass a 31.7 mm bore. Check for a flare.
2. **Fit the two samples over a towel.** Put the closed tube into the
   four wide fingers on the left. The cap should sit on the annulus. Pull
   the tube out by its flats. Try straight and a little off centre.
   The guide can be loose on a narrow shoulder. Reject it if it catches the
   hinge, opens the lid, dents the tube or folds under it. Adjust the opening
   for the actual closure if needed. Slide the six fingers on the right
   up the handle from the butt, pointing toward the head. Put the narrowest
   part of the grip about 85 mm from the butt. A gentle sideways shake
   should leave the handle guided and a straight pull should free it.
   Change the throat if it jams or rattles. Never force it past the switch
   or pull on the bristles. Try both dry and damp. The shortened supports
   have different compliance from the complete boot.
3. **Try the empty shells.** Remove strings and any brim. Check both spring
   slots, the rounded ramp and both pairs of catches for burrs. Press the
   ridges and lower the hood, level either way round. Let go. Check the
   joint sits level and the pad returns. Try a light pull without the thumb.
   Hold the cup normally and press first, then lift. Repeat slightly tilted.
   Stop for binding, an awkward reach, whitening or a false click. Check guide
   drag with the button held before changing the spring. A small lock coupon
   missed the [effect of a full box](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15).
4. **Only then finish the lining.** Check the sleeve stays in the cup
   as each item comes out. For a loose heel, adjust the cams. For a difficult
   pickup with a secure heel, reduce the grip. Check upright and tilted use
   with the other item in place. Over something soft, try lifting the packed
   case briefly by the hood with the thumb away from the release. Check for
   separation, switch movement, noise, tube movement, wear and dislodgement
   after carrying. Hold the cup for transport until these checks are convincing.

## Install, remove and dry

| Cup | Hood |
| --- | --- |
| ![Tall sleeve above the right side, deep notch behind the button](../../docs/images/dental/install.webp) | ![Solid pad behind the oval in the closed end](../../docs/images/dental/port.webp) |
| Face the button. Put the handle sleeve on the right and match the deep notch to the guard. Press the floor past all three cams with a blunt handle. To remove, empty the cup, lift at the tall sleeve and peel the foot past the cams. | Stand the hood on its closed end. Lower the pad with the narrower bed face down. Press each short end under its lip with a long, smooth handle. To remove, press through the oval with a blunt eraser end, ease the lifted pad sideways toward that end, then tip it out. |

The old pad was unreachable 17 cm down. Even free of its clips it would
have met the catches by 0.46 mm per side. The narrower pad now clears them
by 0.80 mm per side when centred. Either end can cover the oval with solid
TPU. The [reopened STEP check](service.py) sees rigid interference as the
pad tilts 1–2°, clears by 3° and passes the mouth at the sampled heights.
The boot needs to flex at the three heel cams over the first 3 mm of travel.
**Both removals need a physical check.** Stop if excessive force is needed.

Drain, rinse and dry the parts separately. Check for retained water or residue
around the slots, behind the pad, under the raised seat and along printed
seams. Leave open to air dry. Treat as a transport cover. There is no water,
dust or hygiene rating. Avoid packing a wet brush for storage.

## Print settings and actual paths

Use the [Q2C 0.4 mm setup](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/).
Both use 0.20 mm, Classic walls, 100% rectilinear infill, by layer,
supports off. Keep the 0.4 mm **modelled voids**. They serve a different
purpose from slicer infill.

For the reported slices I selected **High Temp Plate** to match a fresh
Q2C desktop project. The PETG job starts at 80 °C bed and 245 °C nozzle,
then 250 °C nozzle. TPU uses 35 °C bed and 230 °C nozzle. Select the
surface actually fitted and check adhesion and release for that pairing.
Orca's command line otherwise picked Cool Plate here, 60 and 30 °C.
The changed bed commands left the trial and kit estimates unchanged.

- PETG uses [four walls](profiles/process.json) with Generic PETG from the
  Q2C setup. Stand both halves on their closed ends. The 175.8 mm hood fits
  below the 256 mm height limit. Inspect the first layers on both curved
  feet, the seam near the sliding fit and any curl on the tall free end.
- TPU 95A uses the [two-wall L20 process](../tpu_damping_box/profiles/l20-uniform-process.json)
  and [9 mm³/s filament profile](../tpu_damping_box/profiles/tpu95a.json)
  for **both** flexible jobs. Four top and bottom layers, top ironing at
  50% flow. Print fingers up. Check for strings, a raised ironed edge, a
  bridged-over slot, a snag in the bore and an uneven floor.
  The previous [uniform liner](../dental_travel_case_liner/notes/uniform_l20.md)
  had a rough floor despite usable walls.

![Actual PETG toolpaths through the spring root, thumb pad and hood catches](notes/spring.svg)

At the spring centre, 7% infill had left a 2.10 mm internal gap at
Z 27 in an earlier slice. Solid fill here leaves 0.076 mm between
nominal strokes. The adjacent stem has eight passes at Z 32.
See the **vertical sections** through the [root](notes/root.svg),
[shoulder](notes/tooth.svg), [keeper](notes/keeper.svg) and [oval](notes/slot.svg).
Check the stepped undersides even if the automatic support probe stays quiet.

![Tops of the three openings, twin handle walls and four shoulder fingers](notes/liner.svg)

Compare [the trial layer](notes/trial.svg), [tube](notes/seat.svg)
and [handle](notes/cuff.svg) with the full [shoulder](notes/cap.svg) and
[handle](notes/finger.svg) cuts. The [upright barrel](notes/shell.svg)
has two skins and intermittent ties. The [end pad](notes/floor.svg)
bridges its core and turns solid at the [oval](notes/landing.svg).
A 3.2 mm round at the top of each window under the tube drew tree supports
inside the stand. Reducing the radius at just the [peaks](notes/arch.svg)
to 1.05 mm removed the support request. Check for sag there.
These are centreline and nominal width reconstructions. The red contour
in a section is the archived slice mesh. Bonding, sag, local swelling and real
surface texture remain open.

## What was checked

[Each bed](beds.json) records the source, profiles, STEP, STL and sliced
plate hashes. Both solids on each STEP reopen as valid. Every edge in
each binary STL has two opposite uses. Individual skin bounds and centres
agree within 0.003 mm, signed volumes within 0.062%, including 15 enclosed
air pockets in the liner pair. This screens gross mismatch. The corresponding
STLs were sliced in Orca. All three support probes were clear, with no
reported notices.

[Checked the STEP route separately](../../cad_inspection/README.md#check-a-step-import-in-orca).
All three opened as single layouts in Linux OrcaSlicer 2.4.2 on Q2C 0.4,
linear 0.003 mm and angular 0.50 with splitting off. The saved meshes
retained paired edges and all 15 air spaces. The largest differences
from STEP for a single surface were 0.0021 mm and 0.062% by volume.
Other settings can give different triangles. If Orca reports a seam or
tries to repair a piece, use the [archived input](#reproduce-from-the-root) on a fresh plate.

The [assembled beds](service.py) seat both ways. With assumed 140 g brush
and 135 g tube at heights 98 and 148 mm, uniform 1.27 and 1.21 g/cm³ plastic
and 5 mm allowed for the bevel, the loaded cup would tip at about 13° on
a non-slipping surface. For the hood on its crown, about 19°. Keep both away
from the counter edge. A lateral tug, slick surface or a tight brush that
lifts the base calls for the other hand.

[Packed projections](packing.mjs) leave 2.42 mm at the tip of a 255 mm brush
and over 6 mm sideways around the brush on a centred vertical lift. The
modelled tube leaves about 3.3 mm to the hood. A 2 mm rectangular crimp
gives 3.17 mm in the [packing view](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#fit).
At 160 mm above the cap just 1.2° of lean can consume that room. Guide the
hood the last part of the way. A folded seal, turned brush, wider tube or
different cap can change the result. The illustrated seat recovery and
72 withdrawal samples show no unexpected triangle crossings on the tested
skins. They exclude individual bristles and the joint ring during pickup,
and allow contact at the seat and cup floors. [Turn the case over](packing.md)
for the full and short tube checks. The end pad is 27.8 mm above the full
tube. With a turned seal the hard roof round can be closer.

### Reproduce from the root

```sh
q=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
t=model/tpu_damping_box/profiles
d=model/dental_cup
uv run --locked python -m execution.print_mesh "$d/dental_cup.step" "$d/seat_trial.step" "$d/cushions.step"
./evaluate_model.py --slice-existing "$d/dental_cup.stl" --isolated --slice-keep-run \
  --slice-placement center --slice-bed "High Temp Plate" \
  --slice-printer "$q/qidi-q2c-0.4-nozzle.json" --slice-process "$d/profiles/process.json" \
  --slice-filament "$q/generic-petg-qidi-q2c-0.4.json"
for job in seat_trial cushions; do
  ./evaluate_model.py --slice-existing "$d/$job.stl" --isolated --slice-keep-run \
    --slice-placement center --slice-bed "High Temp Plate" \
    --slice-printer "$q/qidi-q2c-0.4-nozzle.json" --slice-process "$t/l20-uniform-process.json" \
    --slice-filament "$t/tpu95a.json"
done
uv run --locked python -m cad_inspection.exchange --mm .04 --fraction .002 "$d"/*.step
./execute.py --isolated "$d/service.py"
./execute.py --isolated "$d/riser.py"  # CalculiX
./execute.py --isolated "$d/review.py"
node "$d/packing.mjs"
node "$d/hands.mjs"
```

Re-exporting can change timestamps and file hashes. The [paired archive](../../execution/README.md#recover-an-earlier-slice-input)
retains the original slice inputs. Use [matched sections](../../cad_inspection/sliced.py)
with the retained slice for a fresh revision.
