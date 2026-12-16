# Biltema U-lock anti-rattle ring

## At a Glance

This continuous TPU ring fits over one detached shackle leg of the
[Biltema 19.5 cm U-lock (Bygellås), article 27-0643](https://www.biltema.se/cykel-elcykel/cykeltillbehor/cykellas/bygellas-195-cm-2000044596).
It aims to quiet axial play by yielding slightly between the shoulder and the outside of the lock body.

- **First fit only.** Print one [STEP](biltema_lock_ring.step) or [matching STL](biltema_lock_ring.stl) at 100%. CAD and TPU slicing passed. Physical fit and noise reduction are unverified.
- **Trial setup** — QIDI Q2C, TPU, 0.4 mm nozzle, 0.20 mm layers, two walls, 7% adaptive cubic, supports off. Lay either flat end on the bed with the bore vertical.
- **Remove the ring if either leg fails to seat and latch fully with normal effort.** Keep all TPU outside the lock opening.

![Closed ring in print orientation](renders/print/biltema_lock_ring_isometric.png)

## First fit on the bench

1. Close and open the bare lock first. Note how far both legs seat, how the key operates and how much the closed shackle rattles. Confirm the exposed gap at full engagement. Check that the free end can pass through the bore and that both exterior seats can support the ring without any edge folding into the socket. Skip the trial if uncertain.
2. Check the cooled print for flat faces, a clear bore, first-layer spread and loose strands. Measure its length and bore. With the shackle detached, slide the ring over one free end up to the shoulder. It should slide freely and sit square. Leave the insertion end completely clear.
3. With the lock off the bike, guide both legs home normally. Stop at any extra resistance, buckling or intrusion. Never force the key or squeeze the lock shut. Check both legs reach the bare-lock seating position, remove the key as usual and pull firmly on each leg to confirm engagement.
4. Repeat opening and locking several times before relying on it. If anything changes or engagement is doubtful, remove the ring and recheck the bare lock. Only after these checks, compare rattle with the same gentle shake. Recheck for movement, wear or permanent flattening after use.

Conceptual section along one leg, with the two sides of the same ring shown.

```text
             shoulder
             ┌──────┐
          ┌──┴┬────┬┴──┐
          │TPU│leg │TPU│   exposed gap
   ───────┴───┘    └───┴───────  outer face of lock body
              │    │
              │    │       only the leg enters
```

## Dimensions and tuning

The [CadQuery source](biltema_lock_ring.py) separates approximate measurements from trial allowances. All dimensions are in mm.

| Input | First-fit choice | Result |
| --- | --- | --- |
| Shaft diameter ≈16 | Add 0.4 diametrically | 16.4 bore, 0.2 nominal clearance per side |
| Wall ≈4.2, interpreted radially | Add 4.2 on each side of the bore | 24.8 outside diameter, 4.4 radial reach from the nominal shaft surface |
| Exposed straight span ≈8.6–8.7 | Use 8.7 plus 0.1 axial allowance | 8.8 free length, 44 nominal layers |

Only if that span equals the fully seated gap would the nominal ring need to shorten by 0.1–0.2 mm.
The available shoulder width, socket clearance, print error, TPU hardness, installation force and actual compression remain unknown.
The sketch gives no seat dimensions. Keep both faces square for full contact.

If the print binds on the shaft, increase `DIAMETRAL_CLEARANCE` and recheck the outside diameter.
If closure changes, remove the ring. For a shorter bench trial, change `AXIAL_ALLOWANCE` to −0.1 (8.6 length) and repeat all checks.
If rattle persists, check where the play occurs before adding any thickness.

## Verification, limits and print status

CadQuery 2.8.0 validated the geometry and exported the same placement to STEP and STL.
The 24.8 × 24.8 × 8.8 mm part fits the 270 × 270 × 256 mm bed volume.
The full annular base supports straight vertical walls throughout. Closure loads act across the layer stack.

OrcaSlicer 2.4.2 completed centered STL plate 1 with the setup above, Generic TPU 95A as a trial preset, a 9 mm³/s flow limit and 0.42/0.45 mm outer/inner lines. No notices appeared. The automatic tree support probe generated no support.
The toolpaths show an internal bridge over sparse infill at Z = 8.0 mm followed by four covering layers through Z = 8.8 mm. Inspect the printed top for sag or bumps.
This check excludes GUI STEP import and physical performance.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test piece(s) | N/A | None | Trial uses the complete ring |
| Final printable object(s) | Unknown | `biltema_lock_ring.step`, `biltema_lock_ring.stl` | Fit, full engagement, rattle and wear |

### Reproduce from the repository root

```sh
./evaluate_model.py model/biltema_lock_ring/biltema_lock_ring.py \
  --views isometric --output-dir renders/print --slice --slice-placement center \
  --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
```

### Attribution

The user supplied the concept and approximate dimensions. Primary model GPT-6.3 Astra, medium reasoning effort (user-provided attribution). Environment OpenAI Codex Cloud. Provider OpenAI.
