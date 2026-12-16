# Biltema U-lock anti-rattle rings

## At a Glance

For the [Biltema 19.5 cm U-lock (Bygellås), article 27-0643](https://www.biltema.se/cykel-elcykel/cykeltillbehor/cykellas/bygellas-195-cm-2000044596).

**Do not repeat either 8.8 mm print or rely on the grip for normal lock operation.** Shorter trials are pending.

## Owner feedback on the 8.8 mm rings

**Observed.** The owner printed both original designs. The smooth ring A was much too loose. The three-strip ring B stayed in place and the grip concept worked, but the lock was hard to pull apart. With one side fitted, the other leg still rattled back and forth. Full latch engagement was not confirmed.

**Open questions.** Excess axial compression might explain the difficult release. Incomplete engagement is a concern, not a reported diagnosis. The source of A's looseness was not isolated. Retain B's radial grip for shorter comparisons. Leave the other leg clear pending measured geometry and direction of play.

The reference designs are in revision `c4a15a5`. The exact printed files, print date, process, orientation, material grade and cooled dimensions were not reported. The slicer settings below describe digital checks only.

## Original files for reference only

| Print choice | STEP | STL tested in Orca | CadQuery |
| --- | --- | --- | --- |
| **A + B together** • two separate parts, 12 mm apart edge to edge | [Pair](grip_pair.step) | [Pair](grip_pair.stl) | [Layout](grip_pair.py) |
| A • original plain bore | [Plain](biltema_lock_ring.step) | [Plain](biltema_lock_ring.stl) | [Plain](biltema_lock_ring.py) |
| B • three flexible strips | [Grip](grip.step) | [Grip](grip.stl) | [Grip](grip.py) |

[Plate view](renders/print/grip_pair_top.png) shows A on the left and B on the right.
The review used TPU on a QIDI Q2C with a 0.4 mm nozzle, 0.20 mm layers, Classic walls, two loops, 7% adaptive cubic and supports off. The bore runs vertically.
The bed face of B faces the shoulder. The recessed face points toward the body.

**Remove the ring immediately if either leg needs extra effort to seat or fails to latch fully. Never allow TPU inside the lock opening.**

![Free sections through both rings and the body-side recess](renders/print/comparison.png)

The [section drawing](renders/print/comparison.svg) shows the free shapes over a nominal shaft. Orange and teal are the same TPU. The arrows show intended motion. The lock faces are schematic.

## What changes between rings

The approximate shaft is Ø16 mm. A adds 0.4 mm diametrically for a Ø16.4 bore. Interpreting the reported 4.2 mm wall radially gives Ø24.8 outside. Both rings keep that diameter and an **8.8 mm free length**. The working gap of 8.7 mm plus 0.1 mm allowance implies 0.1–0.2 mm shortening only if the fully seated gap really is 8.6–8.7 mm.

B keeps a full-height 2.25 mm radial outer wall, about 159 mm² of continuous annular face per end. Its three strips span the inside at 120° intervals and join the rim at both ends. They bow into separate open spaces to create friction against the shaft. There are no loose tips, slits or clips. The strips stop 0.6 mm short of the body face, leaving the outer wall to carry axial compression. Actual stiffness and bulging can differ from A.

Each strip starts with a 1 mm ramp from radius 8.25 to 7.65 mm, runs straight for 6.2 mm and ramps out again. The middle is 1.15 mm thick with 1.35 mm of room behind its centre. The nominal shaft asks for 0.35 mm outward motion. A smooth, concentric tip no larger than Ø16.5 mm can enter the ideal mouth before meeting a ramp. Real tip shape, eccentricity and print errors could prevent this.

- For a sensitivity check, use Ø15.8–16.2 shafts and ±0.10 mm radial strip placement error. The overlap ranges from 0.15 to 0.55 mm. These are trial assumptions, not measured tolerances. A Ø15.3 shaft at nominal strip placement would have zero preload.
- At the high end, 0.80 mm of the central relief remains geometrically available. The free span along the strip back is about 10.1 mm. A smooth trial bow that falls from 0.55 mm at centre to zero at the roots fits that relief. See the [fit calculation](notes/fit.md). Actual forces remain unknown.

## Verification, limits and print status

CadQuery 2.8.0 validated the individual rings and paired placement. The two-part footprint is 61.6 × 24.8 mm within the 270 × 270 × 256 mm volume. The annular bases and strips start on the bed. The ramps shift at most 0.12 mm per 0.20 mm layer. The strips bend in the layer plane and the outer seat takes load across layers.

OrcaSlicer 2.4.2 completed each centred STL on one plate, 44 layers, with the setup above and the Generic TPU 95A trial profile (9 mm³/s limit). No notices or automatic supports appeared. Both grip layouts retained two perimeter paths per strip through 41 layers, with open central relief. The [check notes](notes/fit.md) explain the exit taper correction. GUI STEP import was not checked. These checks did not predict acceptable release or full engagement.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test piece(s) | N/A | None | Compare complete rings |
| Final printable objects A and B | Yes | `biltema_lock_ring.step`, `biltema_lock_ring.stl`, `grip.step`, `grip.stl` | A too loose. B retained, difficult release. Engagement unconfirmed. |
| Combined layout | Unknown | `grip_pair.step`, `grip_pair.stl` | Print layout unknown |

### Reproduce from the repository root

Keep all three Python files together for the paired layout. Substitute `grip.py` or `biltema_lock_ring.py` for an individual build.

```sh
./evaluate_model.py model/biltema_lock_ring/grip_pair.py \
  --views top --width 1100 --height 560 --output-dir renders/print --slice --slice-placement center \
  --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
```

### Attribution

The user supplied the concept and approximate dimensions. Primary model GPT-6.3 Astra, medium reasoning effort (user-provided attribution). Environment OpenAI Codex Cloud. Provider OpenAI.
