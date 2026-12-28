# Spend a print on a decision

## Optional test prints for physical validation

Would a good result and a bad one lead to different actions? If both leave
you with the same design problem, resolve that problem first. A print is
poor value for finding obvious obstructions, missing hand purchase,
unsupported drive, confusing operation or a silhouette the user dislikes.
Use [rough comparisons](design-decisions.md#inexpensive-visual-and-form-exploration)
and [physical reasoning](../../engineering-method-selection/SKILL.md) first.

Print evidence matters for fused or loose fits, friction, flex, sound,
appearance of real surfaces, spring return, wear, finish and comfort.
Choose the least costly trial that retains the relevant conditions, including
the owner's time to prepare, assemble, report and perhaps repeat it.
Compare [plate estimates](../../orca-slicer-printability/SKILL.md#read-the-result)
on matching settings. Orca estimated 84 g for the [dental mini](../../../../model/dental_travel_case/notes/inset_mini.md)
against 174 g for the full case. The [owner's experience](user-preferences.md#printer-manufacturing-and-available-hardware)
makes slicer times a poor basis for the decision.

| Question left open | What to keep | What may still differ |
| --- | --- | --- |
| Do a thread and driver fit? | Actual matching threads, head, tool access, layer direction and seated stop | Full fastening load and attached parts. The [book screw](../../../../model/book_reading_plate/README.md#what-changed-after-the-successful-l-sample) fit, yet the socket finish needed work. |
| Can a catch close and release? | The guide, latch, spring root, stops, real direction of entry, opposing hand purchase and any hinge governing the path | A short box changes leverage and stiffness. The [M1 body](../../../../model/dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15) opened too easily despite promising samples. |
| Will a liner survive installation? | Height, both skins, corners, print paths and insertion restraint | A flat print can answer finish while missing wall breakage or the bends needed to install it. |
| Will people like handling the whole thing? | Life-size grip, weight, contacts, surroundings and coordination | A mockup can answer reach. Feel under real use may require the full print. |

For a structural coupon derive the force, moment and restraint from the
whole assembly. Keep section, print direction, attachment, free length and
contact geometry. Do not scale down a mechanism or shorten its flexure to
save filament. For a small, coupled or straightforward item the full object
can be the most informative first print.

## Recommend a first print without blocking modelling

Name the matching files, what to print first and why. Include setup, preparation,
how to hold and operate it and the observation that changes the design.
Make the contrast visible or tangible. For example, can you close it normally,
pull it open without releasing, then release it deliberately? Say which
outcome means stop. Avoid asking the owner to diagnose it.

Reuse the production construction. Export and slice a sample as carefully
as a final part. If changing a shared interface, update matching active
deliverables together. Batch variants only if distinguishable and comparable.
Put readable IDs off working surfaces. For multiple trials a few rows of
**file · change · expected observation · observed result · decision** in
the object's notes suffice. Include estimated print cost when it affects
the decision.

Complete the authorized phase without waiting on optional tests. If the
phase ends with a specimen, deliver that. State which dependent choice
actually needs the observation. No automatic coupon or repeat print.

## Standard per-object print-status record

Keep the two scopes distinct in the object and [catalog](../../../../README.md#models).
Use the existing record. In [reader-facing text](../../documentation-writing/SKILL.md)
explain the result of the trial and name the version. Translate the status
into ordinary language such as “No print reported” or “No separate trial”.
Keep the distinctions below.

| Item | Print status | Files | User observation or remaining question |
| --- | --- | --- | --- |
| Test pieces | Yes / No / Partial / N/A / Unknown | Exact matching names | What happened in the trial? |
| Whole object | Yes / No / Partial / N/A / Unknown | Exact matching names | What is still untried? |

No report means **Unknown**. Use **No** for a confirmed nonprint,
**Partial** for incomplete work and **N/A** where no such artifact applies.
A printed part may be untested in use. A preference for an image cannot
establish a physical result. Update the same record as information arrives.

## Learning from trial prints

Record the observation in the owner's terms. Include date, matching revision
or hash, orientation, settings and material **when known**. Note uncertain
identity. A single observed effort combines stiffness, tolerance, contact and
friction. Keep any proposed cause separate.

Transfer successful geometry deliberately. Preserve the working control,
including its mating part. Recheck the changed interfaces, surrounding
leverage, installation, layer alignment and process. A change to the full
product can invalidate the comparison even with identical local geometry.

## When product use fails

Correct the recommendation in the object, catalog and applicable verification
record immediately. Distinguish a declined concept, slicer problem, incomplete
print and actual use failure. Mark matching untried designs at risk without
claiming they failed physically. Preserve prior evidence and discontinue
rejected directions. Do not repeat the same print for confirmation.

Identify which question the previous evidence answered and what it missed.
If the [owner cannot operate a printed lock](../../../../model/dental_travel_case/notes/inset_mini.md),
a collision-free bolt path is still CAD evidence, and hand operation has
failed. Reconsider how the person acts on the whole object before tuning
clearance or stiffness. Only reopen the product within the user's scope.
