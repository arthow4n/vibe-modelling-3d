---
name: documentation-writing
description: Write or reorganize the catalogue, object records and engineering explanations so that the owner can review, print or skip the right revision. Preserve physical history and working evidence links.
---

# Write for the person making the object

Lead with what the reader can do. For a printable item give direct matching
STEP and STL links, material and orientation, special settings, preparation,
assembly and how to use it. If the owner declined it, a trial failed or a
matching part is missing, put the reason and what to avoid before file links.
Replace obsolete advice in place. Never stack conflicting “latest” updates.

Keep the root [catalog](../../../README.md#models) scannable. Summarize the
decision, sample and full print status and link the current record, files
and existing credits. Keep one table row per model folder. Keep the [review list](../../../README.md#open-3d-reviews-from-a-link)
and [current work](../../../README.md#on-the-bench) in step with the object.
The [Pages build](../../../cad_inspection/README.md#share-a-review-on-github-pages)
uses these same rows. The object's README is the entry point. Link directly
to the relevant history or instructions. Avoid chains of redirects.

## Explain the change in terms of its consequence

Name the problem, what changed, how to tell and what remains uncertain.
Use numbers when they explain a choice. A steady 12.6 N push is roughly the
weight of 1.3 kg. A knock may behave differently. A 0.6 mm hook gained little
if play allows 0.7 mm of separation first.

Use meaningful views at the decision. For a mechanism, show the normal
exterior and an SVG section of the action. Identify the holding hand,
the moving part, what flexes into which space, and what signals completion.
Show before and loaded states at comparable scale. Use labels as well as
colour. Explain when colours separate parts of one material. Keep editable
drawings and their source. Link to the [published view](../../../cad_inspection/README.md#share-a-review-on-github-pages)
and matching files on GitHub. Give the recommendation in the message.

## Preserve evidence, links, and verification contracts

Keep the human summary short. Put detailed development records, calculations,
failed investigations, receipts and reproduction commands under linked
`notes/`. Preserve unique dimensions, user comments, negative results, print
conditions and historical attribution. Distinguish observed behaviour from
hypotheses and unprinted proposals. A [print status](../cadquery-3d-design/references/physical-experiments.md#standard-per-object-print-status-record)
is separate from a CAD or slicer result.

Before delivery read the opening as a user. Take dimensions, orientation
and print settings from the matching source or receipt. A summary copied
from memory can change the design brief. Follow file and anchor links in
both directions. Check references from Python, inventories and retained
receipts too. Preserve referenced heading IDs or supply explicit anchors.
Keep tested revisions identifiable. Review the diff for lost evidence.
Verify affected contracts without rerunning unrelated CAD for prose edits.
