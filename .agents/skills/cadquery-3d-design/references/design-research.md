# Learn from products in use

Look outside the repository while the [layout](design-decisions.md#inexpensive-visual-and-form-exploration)
can still change. A routine spacer or local fix with unchanged handling
and access needs no survey. For a consequential open choice, find out how someone already
does the job, including the version without an accessory.

## Find references for the actual problem

For a new or reworked consumer product shape, start with several verified
manufacturer or retailer photos of products on sale. Open the photos and
compare real examples before sketching. Favour a familiar silhouette
with proportions, closure and seams that make sense together.
Compare the proposal and references side by side at comparable angles and scale. Identify each product, link
its source and state what the view shows. Omit trademarks and leave
hidden dimensions unknown unless documented or measured.

Use earlier repository designs for measured requirements and fit. Follow
their exterior only when the owner explicitly accepted it. Never use a
rejected shape as the primary visual reference.

Search by **what people do** and where. Then look for the movement,
load path or visual effect elsewhere. For example, to show a state across
a desk, [a clock](https://lexon-design.com/en/flip-classic) or [a time
tracker](https://timeflip.io/) can use the side facing up. Borrow the
legible change of pose. Could the desk do the job of the pivot? A [press
on a folded strip](../../../../physical_analysis/README.md#design-backwards-from-a-press)
can change the pose without picking anything up.

- For appearance, inspect actual photos at useful scale and angles. Look
  for the proportion, silhouette, finish, opening or seam that makes the
  object belong there. Read the operating instructions. What does the hand
  hide? How much space does it occupy open? What happens after use?
- For mechanisms, follow a section, assembly drawing or demonstration.
  [507 Mechanical Movements](https://507movements.com/about.html),
  [Southco quarter-turn catalogue](https://media.southco.com/media/static/Literature/e9.en.pdf)
  and [Howell on compliance](https://www.larryhowell.org/) offer different
  kinds of evidence. A steel spring or moulded undercut can change the
  whole comparison in printed PETG.
- For printed precedents try [Printables](https://www.printables.com/),
  [BOSL2 hinges](https://github.com/BelfrySCAD/BOSL2/wiki/hinges.scad)
  or [joiners](https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad).
  Seek independent makes and failures. Check material, orientation,
  supports, hardware and cleanup against the [owner's setup](user-preferences.md#printer-manufacturing-and-available-hardware).

## Watch the action

Name the job in its setting, such as getting a phone out of a pocket.
Search across real products and demonstrations by task, including ordinary
use without the proposed mechanism. Open the photographs and step through
camera footage of a person doing it. Inspect the lead-in and aftermath.
A posed still or product shot can show shape. Neither establishes motion.
Captions, search previews and generated images cannot supply an observation.

With the object, link the original public source and identify the photo
or video timestamps and view. Say what you saw, what you inferred and
what remains hidden. Record visible contacts and hand orientation
relative to the object. Compare size, openings, support and mechanism.
A different catch may explain the reach but say nothing about release.
Keep each take separate across cuts and examples. Never join fragments
into an observed sequence. Seek another angle or demonstration for a
decisive gap. Keep third-party media and private feedback out of GitHub.
No private recording is required.

## Convert precedents into original, printable concepts

Inspect the source. Separate observed operation from inferred internals and
a render from a physical print. An AI-generated picture can suggest a form
but cannot show how an existing product works. Seek corroboration when
consequential. If access fails, use supplied material or [local evidence](reusable-model-lessons.md)
only for what it shows. Leave gaps open. Stop when the choice is informed.

Try the borrowed principle with the **actual constraints**. Draw it in
[original sketches](design-decisions.md#inexpensive-visual-and-form-exploration)
and [try to rule it out](design-decisions.md#pre-cad-concept-screen). Is
it still easier to carry, operate, put away and make? Preserve only
decision-relevant links, observations, transfer limits and rationale with
the object. Link to third-party images at the source.
Respect [licensing and attribution](../../../../AGENTS.md#delivery-and-provenance).

## What to borrow from other modelling workflows

The [Claude 3D Builds example](https://claude.com/resources/articles/claude-3d-builds)
shows one display assembled, pulled apart and with the centre singled out.
Its [help page](https://support.claude.com/en/articles/19151300-get-started-with-claude-3d-builds)
describes pointing to a change, restoring versions and viewing the print
bed. It also warns that edits can leave instructions stale and that a part
stress test omits joints, tipping and impacts. The display example shows
a calculated deformation. A load test would need separate evidence.

- Borrow the short path from seeing to asking. [Save a pose and surface
  point](../../../../docs/objects/view-link.mjs) in a link. Show the real
  finish as well as a highlight. [The Pixel notch](../../../../model/pixel_grip/finish.md)
  needed a physical cue after the colours were removed.
- Keep the print steps beside the versioned source. A [snap-fit
  designer](https://www.reddit.com/r/MechanicalEngineering/comments/1ys37jq/example_design_output_from_claude_opus_56/)
  reported getting a friction study, assembly sequence and offline scripts,
  with printing still ahead. A [different user](https://www.reddit.com/r/ClaudeAI/comments/1ytm8u2/not_even_close/)
  reported many extra parts after questioning robustness. Both are individual
  accounts. Compare against the simpler product before adding parts.
- [Prusa's modelling guide](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)
  connects fit to orientation, process and material. Keep those conditions
  in a trial. [Both E hinges on one strip](../../../../model/sunglasses_shell/README.md#making-the-smaller-hinges)
  also keep the spacing. They can test joint freedom but miss long-panel warp.
