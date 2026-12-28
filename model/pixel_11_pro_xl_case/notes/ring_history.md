# Standalone ring retired

[Current TPU case](../../pixel_grip/README.md) · [Owner feedback and attribution](p5.md#p5-print-report) · [Test history and limits](checks.md#what-the-p5-print-changed)

The owner asked to start with the actual case and design both products together. These fixtures did not include a phone. Do not print them or use their gaps as defaults. The old geometry, drawings, plans and sources remain recoverable at the following revisions.

- [P3 · 89a35f2](https://github.com/arthow4n/vibe-modelling-3d/tree/89a35f2663351a637d8fe31ac07e5bda79e3a19a/model/phone_ring) required disassembly to remove. No print report found.
- [P4 · ddcb713](https://github.com/arthow4n/vibe-modelling-3d/tree/ddcb7137d374d72395f20c07aa24b7577c6cfbfa/model/phone_ring) kept parts captive but exposed press tabs, slits and fork tips. The owner wanted fewer dirt traps. This was a design concern, with no measured contamination or print result.
- [P5 · b47f85a](https://github.com/arthow4n/vibe-modelling-3d/tree/b47f85abb2d7e8b8dd5912da5db198f11f589592/model/phone_ring) used a stretchable oval plate. The owner printed it and rejected the loose print-in-place hinge and the bulk of both hinge and housing. The [feedback commit](https://github.com/arthow4n/vibe-modelling-3d/tree/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/phone_ring) records the limits. Digital motion and separated paths addressed interference and fusion. They could not establish acceptable rocking, side play or folding torque. Which of those dominated is unknown.

## Historical owner intent

The [original requirement IDs and wording](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/phone_ring/notes/verification_sources.json) belong to the retired plan. The owner specified the following goals, with no separate numerical acceptance criteria recorded.

- **mount** — Detachable keyed inside flange on 163 × 77 × 3 test plate, leaving Ø60 open
- **motion** — Captured Ø38 continuous swivel and double-supported Ø6 hinge folding 0–180° with nail access, Ø25 opening and 4–5 mm band
- **kit** — All printed, positive retainers, replaceable friction, separate print bodies
- **carry** — Mount, remove and pocket the complete ring module as one unit without handling any loose parts
- **dust** — Try a print-in-place hinge and protect attached and detached mechanisms from dust without exposed tabs or dirt traps

The fixture, through-window and hinge experiment ended with that project. The case study preserves one-unit carry, a clean surface and rotation about the phone centre. It has no functional joint yet. Evaluate actual folded projection, lint exposure and finger-level movement on the case before committing to a future joint. P3–P5 attribution per owner handoff was OpenAI GPT-6.3 Astra, medium effort, OpenAI Codex Cloud.
