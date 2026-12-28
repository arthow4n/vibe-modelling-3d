# PETG · four walls · solid · Arachne

[solid.json](solid.json) derives from the [four-wall Q2C PETG process](../../dental_cup/profiles/ATTRIBUTION.md)
and changes two fields. Set `wall_generator` to `arachne` to fill the
narrow springs and update `name`. It retains the upstream preset name
in `inherits`. Original profiles by the OrcaSlicer and Qidi contributors.

Process JSON licensed under [AGPL-3.0](../../dental_cup/profiles/LICENSE.txt).
The model and notes retain the repository's default licence.

[panels.json](panels.json) is the current process. Starting from the
solid preset, use four top and bottom layers, zero top thickness override
and 31% rectilinear infill with a 2400 mm² minimum sparse area. Rename
the preset. In the retained Q2C paths this opens up only the core of the
large panels, between four solid layers on each side. The two test pieces
have no sparse infill. Check again if you change the profiles or part sizes.
