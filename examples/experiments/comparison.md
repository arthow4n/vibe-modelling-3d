# What changed in the first model?

A CAD run already built, measured and illustrated a specified design.
It could end successfully with **the decisive comparison still unasked**.
On the unchanged [press](../press.py), the ordinary comparison produced
189 checked poses and nine labelled stills. The labels gave the outcome
away. The pictures alone left the input force and what happened between
stills uncertain.

At `5addf8ca`, [product verification](../../product_verification/acceptance.md)
already retained requirements across replacements and refused incomplete
claims. The [real-use screen](../../.agents/skills/cadquery-3d-design/references/design-decisions.md#pre-cad-concept-screen)
already required tracing the entire human action before building a proxy.
Both were necessary. Neither chose the next uncertain input in a rough
model. The [new route](../../execution/README.md#try-to-disprove-a-design)
returns a nearby measurement and a runnable countercheck beside the result.

The useful idea from [Ronacher’s compiler experiment](https://lucumr.pocoo.org/2027/1/1/agents-dont-hallucinate/)
was to let cheap, discriminating failures guide the next trial. Mechanics
has an extra trap. A tool can reliably answer a question about the wrong
physical situation. Harbour below is a control for that error.

## What each kind of evidence added

These are known regressions, reviewed in sequence by one implementer.
The problem statements and earlier decisions were already in context.
There is no independent visual score or estimate of vision accuracy.

| Evidence opened or run | First useful observation | What it missed or changed |
| --- | --- | --- |
| [Archived numbers](../../model/pixel_pickup/notes/mechanics.md) | The ring carried load after exit. The guides took it back. | No wrist, other fingers or fabric in the calculation. |
| [Fixed carry](../../docs/images/pickup/carry.webp) and [loss](../../docs/images/pickup/slip.webp) | The similar-looking contacts carried different loads. | A frame of apparent contact could mislead. Read the actual force. |
| [Numbered views](views/01.png) at the same scale | The blue shapes occupy the same loop. Only one extends down the phone. | Looking along the probe hides how far it stands out. |
| [Real handling](../../model/pixel_pickup/notes/handling.md) and [chosen profile](views/after.png) | Real fingers stayed outside the seam. The stem crossed a hypothetical front when the tip cleared. | [Measure the return](README.md#what-changes-in-profile). Reject access inference, retain instrument readings. |

I opened those boards and the linked handling sequences during this review.
I also opened both press comparisons. In the unlabelled one the centre
sequence returned while its neighbours changed sides. It gave no basis
for estimating drive. On the same three 63-pose series the labelled and
numbered commands took 32.5 and 36.3 seconds wall time. The ordinary
press command now offers a one-series first look, which ran in 15.6 s.
There is no speed claim. Scene generation still costs time.

The first float sweep took 5.0 s end to end and 0.014 s in the experiment.
Comparing five sizes took 1.54 s warm and 0.075 s in the experiment.
The pickup pair took 5.6 s and the side boards 5–15 s each across runs.
The float, pickup, Harbour and Rail adapters contain 35, 109, 32 and 45
Python lines respectively. No historical session logs establish who
opened the original pictures. The run history records generation only.

## Replay the old counterexamples

Run from the root in a clone with history. Use separate, empty paths.
The old study commands rebuild their own evidence. The ordinary tests
exercise the current checks and the [new examples](README.md).

```sh
root=$(mktemp -d)
git worktree add --detach "$root/arc" 6eb29441
git worktree add --detach "$root/probe" 08489a7c^
git worktree add --detach "$root/controls" 5addf8ca
git worktree add --detach "$root/rail" 10f9747a
(cd "$root/arc" && node model/pixel_arc/touch.mjs)
(cd "$root/probe" && ./execute.py --threads 2 --isolated model/pixel_pickup/study.py --check)
(cd "$root/controls" && ./execute.py --threads 1 model/pixel_harbour/contact.py --check)
./evaluate_model.py examples/experiments/harbour.py --summary
./execute.py --threads 1 examples/experiments/rail.py "$root/rail"
uv run --locked pytest -q tests/test_execution_{experiment,pilots}.py tests/test_product_verification_pixel.py
node --test tests/harbour-contact.test.mjs tests/pixel-arc.test.mjs
```

- **Arc.** The installed geometry and disc checker match `6eb29441`
  byte for byte. The original Ø56 disc cleared by 0.20 mm. Lowering
  each [full 65 × 100 mm rectangle](../../model/pixel_arc/verification.py)
  onto the historical parts found just two rotor lands at Z = 7.50 mm.
  Centre load missed their support by 24.89 mm centrally and 9.89 mm
  shifted 15 mm toward USB. An 80 × 150 mm flat slab had +32.5 mm
  margin in both placements. The [same regression](../../tests/test_product_verification_pixel.py)
  still denies the print. A positive disc alone was too narrow a test.
- **Unaligned USB approach.** [The existing stroke](../../model/pixel_arc/notes/touch.json)
  at Z = 1.15 mm used three lateral aims 6 mm apart over 18 swivel
  settings each. Of 54 starts, 29 met an obstruction, five drove closed
  and 20 drove open. At X = 1.66 mm the aligned 1 N push gave +4.691 N·mm,
  versus −12.786 at −45° and −1.749 at +45°. Never pre-align to count a
  successful reach. These samples cannot establish a full pickup.
- **Pickup.** The copy immediately before the correction regenerated
  48 trials and 12 replays in 400 s. The [adapter](pickup.py) pins the
  same public frame bytes. It neither fits a hand nor changes the solve.
- **Harbour.** The working commercial draw sets a test of the representation.
  Of 48 starts, 13 cleared the scene and seven found pad contact. Even the
  most favourable available opening arm was −8.176 mm against a 0 mm
  sign boundary. Treating that as a human failure would be a false alarm.
  [The adapter](harbour.py) reports the inference as **inconclusive**.
  Keep collision screening. The upright control cleared 77/77 poses
  and the 12 mm shift cleared 0/20. The native replay took 748 s.
- **Rail.** [Rotate the actual head box](rail.py) at the measured axis.
  Both endpoints cleared the old pan. With a 27 mm handle and 0.95 mm
  advance, 30° overlapped by 0.05490 mm³. At 45° it still overlapped,
  at 52.5° the gap was 0.303 mm. The 30 mm handle and zero advance
  controls stayed clear. The existing correction at `4c5c1e04` cleared
  all 22 matched settings, minimum 0.75 mm. This 8.8 s comparison
  explains a known fault. Keep the [full swept-volume check](../../model/dental_duo/checks.py)
  for other angles, the lid and button. [Earlier timing](../../performance/reviews/2027-01-01-024534-measured-dental-beds.md).

## Independent checks

[Eight matched modelling runs and the separate answer key](../../performance/reviews/2027-01-02-080313-first-model-experiments.md)
showed useful tool use, no consistent improvement in geometry and **no
verified independent adoption**. Parent instructions leaked into the
subagent contexts. Use [prepare.sh](prepare.sh) to supply only the normal
request in a separate session. The script does not invoke an agent.

```sh
copies=$(mktemp -d)
examples/experiments/prepare.sh maple "$copies"
examples/experiments/prepare.sh cedar "$copies"
examples/experiments/prepare.sh holly "$copies"
examples/experiments/prepare.sh ash "$copies"
```

For an independent visual trial give the reviewer only [01.png](views/01.png)
and the real pickup task, with no repository or answer key. Ask what
they expect and what view would challenge it. Record the first reading
before supplying more context. If they ask for profiles, generate a
numbered board with the command below and send only the PNG. Compare
their prediction with the [held-back measurements](README.md#what-changes-in-profile)
afterward. No real footage is copied here.

```sh
./evaluate_model.py examples/experiments/pickup.py --compare before --compare after --first-look --summary
```

At a normal session check, if the agent is rounding corners while only
the two end positions have been tried, Dot can say “Keep the detail work
local. Turn the rough blank through the tight recess now. Show the closest
intermediate approach and a passing neighbour before choosing the trim.”
A supported choice can stay. No extra review is needed for a spacer.

OpenAI GPT-6 in Codex Cloud. Reasoning effort and inference cost unknown.
Subagents supplied the new brief and the matched, unblinded modelling runs.
