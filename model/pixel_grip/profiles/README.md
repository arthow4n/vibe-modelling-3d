# Q2C processes for the detachable grip

Use the same [0.4 mm printer](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
for both materials. These snapshots assume Orca's **High Temp Plate**,
the setting in a fresh Q2C desktop project here. Match the plate to the
one actually fitted. The owner's surface and calibration are unknown.

- [PETG](petg.json) derives from the [four-wall solid Arachne process](../../sunglasses_shell/profiles/README.md).
  The name, plate, back seam and no-brim selection change.
- [TPU 95A](tpu.json) derives from the [two-wall 7% TPU process](../../filament_swatch_box_study/notes/quiet_q1_profiles/ATTRIBUTION.md).
  The name, plate and layer height change. Keep the 0.20 mm first layer,
  then 0.16 mm, as in the [earlier case](../../pixel_11_pro_xl_case/notes/v4s.md).

The JSON presets retain [AGPL-3.0](../../dental_cup/profiles/LICENSE.txt).
Original profiles by the OrcaSlicer and Qidi contributors. Model geometry
and notes retain the repository's default licence.
