# What the owner can judge

[Turn the figure and compare the earlier gestures](../../../docs/reviews/squirrel-sprig.html). The tilted face, long tail, one-colour finish and gap beside the back are ready to critique. The [first fit](../../../docs/reviews/squirrel-sprig-89c125090a7f.html) shows an ideal straight insertion. Both links point to downloadable HTML on this branch.

**Study only · DENY.** The negative result matters even though the parts fit in nominal CAD. The hand targets failed and several physical effects remain unresolved.

| Check | Result and boundary |
| --- | --- |
| [Shape](form.md) | The same three views compare the finished pair with nine sketches. Appearance is for the owner to judge. |
| [Weight and travel](load.md) | The complete brush has a rigid gravity barrier at nominal clearance. Gravity-only balance is positive at all sampled bends, even with 25% extra tail mass. A deliberate bend needs the other hand. |
| [Flexibility](load.md#why-the-waist-got-smaller) | The revised waist needs less estimated force. Return, creep and material response remain unresolved. |
| [Retention](load.md#how-much-can-the-stem-rock) | Actual contact after taking up play remains unresolved. A wider slot loses the proof and removing the stop leaves the equilibrium test inconclusive. |
| [First fit and use](handling.md) | The 19 CAD poses clear, with three deliberately bad fits detected. The tested two-hand grip fails. A successful alternative and a complete supported withdrawal remain open. |
| [Printing](print.md) | Both STEP identities and Q2C jobs match. Exterior support removal and a robust clearance at the lip remain unresolved. |
| Physical qualification | No whole print or separate printed trial is on record. |

## Browser exercise

I opened Sprig from the locally built workshop in Chromium, paused and resumed the movement, switched between all five actions, opened the marked removal pose again and returned from the transparent assembly step to the figure. The two readers each kept a mark and two numbered notes through a fresh chat reader. Each of the 36 canvas comparisons matched its expected raster. The portable assembly opened at 390 × 844 and 320 × 690. The managed browser blocked direct navigation to a local file URL. The portable mode was exercised via localhost. Actual desktop or phone file associations and other browsers remain untested.

The silent H.264 exports at 1× were 15.00 seconds for the whole use guide, 3.89 seconds for removal and 12.63 seconds for assembly. Their captions and model motion were inspected. [The browser check](../review/browser.mjs) records the [observed frames and video metadata](playback.json). [The mesh check](../review/geometry.mjs) follows the displayed geometry independently of the player controls.

## Repeat the decision

Run from the repository root. Each explicit acceptance command should exit 1 with a complete report and a DENY decision. Missing or changed inputs must never inherit passing comparisons.

```bash
./execute.py --threads 1 model/squirrel_sprig/verification.py --variant sprig --accept print
./execute.py --threads 1 model/squirrel_sprig/verification.py --variant sprig --accept product
```

[Recorded obligations and file identities](verification_sources.json) · [Evaluation](../verification.py) · [Original brief and supersession](brief.md) · [Rebuild the studies](print.md#repeat-the-studies)
