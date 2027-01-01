# When to recommend a print

[Arc](../model/pixel_arc/README.md) clears a centred charging disc. A flat
power bank tips on the folded grip. **Skip both Arc prints.** The same
command can report a passing disc, a failed bank and an untested hand
movement. Only a separate, explicit decision can support a recommendation.

## Choose the claim

| Purpose | Evidence and command |
| --- | --- |
| Explore, diagnose or publish a rejected attempt | Run the [ordinary command](README.md#running-during-iteration), optionally with `--check`. A completed report exits 0 even with failed or unanswered questions. |
| Try a bounded sample | Use **Trial only**. Identify the exact parts, setup, question, remaining risks and when to stop. No prior successful print or whole-product approval is needed. Respect existing stops. |
| Recommend the complete print | Add `--accept print`. Every applicable digital obligation needs a current PASS. An unreported physical trial may remain open. Known physical failure blocks the recommendation. |
| Claim verified use | Add `--accept product`. The physical obligations also need current passing evidence. |

Acceptance runs the whole plan. Read `acceptance.decision` and
`acceptance.reasons` alongside `exit_reason`, `error` and the measurements.
Only PASS exits 0 in this mode. A wrong candidate, invalid checker or
missing input can prevent a report. A failed criterion can deny acceptance
even when other work remains unresolved.

## Check both claims

When you need both decisions on the same observations, use `--accept both`.
For example, [Lookout Flex](../model/squirrel_lookout_flex/notes/checks.md#acceptance)
passes the digital checks. Its physical use remains unverified. Run these
commands separately. The first should exit 1.

```sh
./execute.py --threads 1 model/squirrel_lookout_flex/verification.py --variant flex --accept both > /tmp/flex-claims.json
jq '.print.acceptance, .product.acceptance' /tmp/flex-claims.json
```

Expect print **PASS** and product **DENY**. Each key holds the same full
receipt as its single-claim command. Check both `error` fields as well as
the decisions. A missing input, interrupted evaluation or invalid report
denies both. Use `--accept` only once, without `--check` or `--help`.

The [verifier](acceptance.py) checks the registered plan, runs every check
once and compares input identities again before applying each decision
rule. This gives one observation. For a repeatability test, or after an
edit, run the plan again. Each provider still checks its own retained
measurements. The CLI has no option to import a saved run for approval.

## Keep the behaviour when the design changes

Use the family's existing [reviewed inventory](../model/pixel_arc/notes/verification_sources.json).
Keep the user IDs, meaning, sources and explicit criteria. Give each
requirement a digital behaviour in `digital`. Keep physical use separate in
`physical`. Describe the outcome in one line per question so a removal or
relaxation is visible in the diff. Explain a changed comparison in the
object record. A superseding user instruction needs its own provenance.

Register every replacement in `candidates`, even if its name and folder
change. The original family's `verification.py` must offer the same variants.
Build from [`reviewed(root, variant)`](acceptance.py) and supply checks or
applicable retained evidence for the declared targets. Keep design-specific
questions local. A replacement can retire derived joint checks, change the
calculation and supply different checks for the same behaviour. Preserve
any active directive, including a recorded rejection in `declined`.

List the actual design, dependencies, settings, evidence sources and offered
STEP files in the candidate's `inputs`. For a required comparison, link its
source in `fixtures` and return the measured fixture and result in
`Evidence.observations`. A test label alone cannot establish coverage.
The command checks the recorded user requirements and input identity before
and after evaluation. Missing, stale, partial or conflicting evidence cannot
be repaired by adding another PASS.

## Publish the decision

Save stdout from a successful single-claim run in the **candidate's**
`notes/acceptance.json`. From a paired run, save only the complete receipt
for the passing claim you reviewed, such as `jq '.print' /tmp/flex-claims.json`
for Flex. The paired wrapper cannot support a catalog claim. In the
[catalog row](../README.md#models), use
`**Print-ready · variant**` or `**Product verified · variant**` with that exact
variant. Link the receipt and matching STEP set. Stage these together with
the sources. Link other summaries to the record. Use **Study only**,
**Unverified**, **Trial only**, **Rejected**, **Declined** or **Archive** to
share work without a positive claim.

Run `node docs/build-index.mjs --check`. The [Pages build](../docs/build-index.mjs)
resolves the owner from the staged registrations, checks the linked files and
reapplies the same decision to the staged report and Git blobs. It runs no
model code. The [publication test](../tests/test_product_verification_acceptance.py)
exercises a positive recommendation, edited evidence and changed STEP bytes
through both the index check and the builder.

## Repeat the comparison

Run from the repository root. The last command deliberately exits 1.

```sh
uv run --locked pytest -q tests/test_product_verification*.py
node --test tests/pages.test.mjs tests/pixel-arc.test.mjs
node model/pixel_three/access.mjs glide
./execute.py --threads 1 model/pixel_arc/verification.py --variant arc --check disc
./execute.py --threads 1 model/pixel_arc/verification.py --variant arc --accept print
```

[At 0°](../model/pixel_arc/notes/checks.md#folded-accessories) the installed
swivel meets both 65 × 100 mm faces first at Z = 7.50 mm. The flat lands
miss the centre load by 24.89 mm at the body centre and 9.89 mm after a
15 mm shift towards USB. These dimensions are comparison assumptions.
[The positive control](../tests/test_product_verification_pixel.py) uses a
level slab. It passes both placements. A disc, a missing placement or a
face with the right bounds and a hole cannot stand in for the two faces.

[Bridge's separate report](https://github.com/arthow4n/vibe-modelling-3d/blob/c560fdc71c1e429f3049f3169860a6a41e4bc73a/model/pixel_bridge/notes/digital.json)
passed the bank. The alternate hand crossed the ring or case in 308 of
533 poses. Approach and transfer failed and hold remained inconclusive.
Both the digital and product decisions were DENY. This is a read of the
archived report. Arc keeps the eight [recorded Pixel user requirements](https://github.com/arthow4n/vibe-modelling-3d/blob/c560fdc71c1e429f3049f3169860a6a41e4bc73a/model/pixel_bridge/notes/verification_sources.json)
unchanged. The 0° check can rule out a design. A replacement still needs
the other positions and load cases. No Bridge geometry is needed here.

### What the earlier checks missed

Compare against `98f775841409c7add4c5334786e0cfd6bb03775f`. This runs
the same CLI tests on the earlier module in a disposable directory.

```sh
old=$(mktemp -d)
git archive 98f775841409c7add4c5334786e0cfd6bb03775f product_verification | tar -xf - -C "$old"
cp tests/test_product_verification_cli.py "$old/"
cases='empty_plan or silently_substitute or predicate_is_not or legacy_measurements'
uv run --locked sh -c 'cd "$1" && python -m pytest -q test_product_verification_cli.py -k "$2"' sh "$old" "$cases"
uv run --locked pytest -q tests/test_product_verification_cli.py -k "$cases"
```

| Probe | Earlier behaviour | Current behaviour |
| --- | --- | --- |
| Empty plan | `verification_complete` | `unresolved_evidence`, no approval |
| Wrong variant or assertion callback returning False | Completed, PASS | Checker error, no PASS |
| Missing check or conflicting answers | Exit 0 with UNKNOWN or FAIL | Diagnostic still exits 0. Acceptance denies with the affected question. |
| Removed requirement | Only guarded if the factory called the audit | Acceptance calls the audit even if the factory omits it |
| Only the centred disc left | All 256 earlier reporting tests and the Glide comparison passed | Glide rejects the missing face. The slab control fails and acceptance reports both missing placements. |
| Arc catalog status changed to Print-ready without a report | Index check passed | Build rejects the missing receipt |

For the disc mutation, in **disposable copies** of each revision replace
`gauges` in `docs/objects/three-seating.mjs` with
`[{name:'56 mm',y:0,r:28}]`. Run the Python tests and Glide command above.
Try labelling the disc `65 × 100 mm` at both offsets. Restore the original
fixtures before any real assessment. For the catalog mutation change Arc's
status to `**Print-ready · arc**`, stage the root README and run the index
check. Keep the actual rejected record intact.

## ChatGPT Dot review

At normal session checks and before integration, ChatGPT Dot reads the
actual diff, commands, logs, measured results and published claim together.
On relevant pushes to `codex/*`, [Check print claims](../.github/workflows/verification.yml)
shows the changes against master and builds the catalog without deploying.
Compare the requirements and fixtures with the base. Watch for dropped
coverage under a new name, easier reference cases, lower thresholds without
evidence, a false print label, unnecessary infrastructure or a test tied to
a retired mechanism.

If a change loses coverage, steer the same session with the smallest
counterexample. Ask for the failure and the working control to be rerun
through the command and publication path. Report the discrepancy, correction
and verified outcome. Hold the unsupported claim until the evidence, files,
CI and catalog agree. Continue exploration and sound method changes without
waiting for Dot. No separate watcher or extra agent is required.

The checks cannot infer family relationships from arbitrary names, interpret
all prose, prove a checker truthful, discover every undeclared dependency or
detect a coordinated rewrite of evidence and its baseline. Review still
matters. The Arc test covers two rigid load placements at one swivel angle.
It cannot establish printed performance or every accessory position.

Verification work by OpenAI Codex with GPT-6 in a shared cloud workspace.
Exact model variant and reasoning effort unknown. No subagents.
