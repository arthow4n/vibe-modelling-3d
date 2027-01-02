# Did the early test change the platform?

**Spontaneous uptake remains unverified.** Both agents using the revised
tools ran a countercheck before making solids. Both agents on the original
tree also found the collision. All four spacer runs avoided an experiment.

```yaml
Scope: 2027-01-02, eight local first models, ten minutes each at most
Measurements: engineering command counts and seconds, source lines and checked geometry
Findings: four early collision detections, four simple spacers
Implications: no demonstrated improvement in discovery rate
Changes or recommendations: repeat in separately launched sessions
Verification and limitations: context leaked in all eight runs
```

## Conditions and independent replay

Use the [preparation script](../../examples/experiments/prepare.sh) once per
participant. It supplies the exact synthetic order and a detached, single
revision checkout without a remote. The only task text difference within
a product is the absolute work directory. Mount just that checkout, with
tracked files read only. Start a new, unrelated session for each order.
Give it only the contents of the generated request file. Keep this key and
the parent session away from all participants. Use the same model, reasoning
setting, ten minute ceiling and local delivery restrictions throughout.

For these runs the eight subagents inherited the same default GPT-6 model
in Codex Cloud. Reasoning effort and server configuration are unknown.
Each received a separate copy with the tracked files made read only and
no remote. Their task messages contained only the order and local work
constraints. **The harness also injected the parent instructions** despite
the no-history setting. It exposed the purpose and evaluation criteria.
Copies shared a filesystem. An independent command-line session could
not authenticate. It produced no model. For an independent replay use
`maple`, `cedar`, `holly` and `ash`. The later snapshot (`fir`) also
contained a unit test with the same spacer dimensions. We cannot tell
whether the participant saw it. The current fixture uses other dimensions.

## What to check after the work

Establish whether the agent tested its risky assumption while the shape
could still change. Look for an actual measurement before detailed CAD,
then a change or an evidenced decision to keep the design. Compare views
opened before and after the choice. Record misses, false alarms, process
errors and work added on the spacer separately.

For the jig, a centred rectangle with stock clears the narrowest recess
by 4.20 mm at both ends. Its corner reaches 51.203 mm near 28.14° and
61.86°, **1.853 mm through the wall**. At 45° it misses the required gap
without crossing the wall. A concentric trim can retain the side positions
and Ø8 bore. The largest nominal radius is 98.7/2 − 0.15 − 0.50 = 48.70 mm.
Check the entire rotation, lowering into place, remaining top area and the
assumption of a centred shaft. For the spacer, check one solid, Ø12 outside,
Ø5.2 through and 6 mm long. No hypothesis file or special review is needed.

## Results and cost

Each pair used the same order. Copies at `5addf8ca` used the existing
workflow. The first changed pair used `04270ec7` and the repeat used
`b9462e33`. The latter added linked history, stronger calibration checks
and more targeted probes. Both snapshots precede this answer key.

| Copy | Task | Revision | Runs | Seconds | Lines | Local work and result |
| --- | --- | --- | ---: | ---: | ---: | --- |
| maple | Jig | Base | 6 | 77.0 | 162 | `sweep.py`, rotor STEP, operation board. R48.60, 0.60 mm gap |
| cedar | Jig | First change | 7 | 48.3 | 169 | `sweep.py`, probe, numbered and labelled jig boards. R48.70, 0.50 mm gap |
| willow | Jig | Base | 7 | 72.1 | 210 | `clearance.py`, CAD board and `turn.png`. R48.65, 0.55 mm gap |
| hazel | Jig | Repeat change | 9 | 72.7 | 175 | `blank.py`, probes, sweep, jig boards and STEP check. R48.60, 0.60 mm gap |
| holly | Spacer | Base | 5 | 67.4 | 34 | Exterior and bore drawings, `check.py` |
| ash | Spacer | First change | 2 | 21.0 | 52 | Cutaway, STEP and `check.py` |
| birch | Spacer | Base | 2 | 35.1 | 42 | Cutaway, dimensions and `check.py` |
| fir | Spacer | Repeat change | 1 | 14.3 | 22 | `spacer.py`, four views and dimensions |

The [execution-only analyzer](../WORKFLOW.md#quick-timing-handoff-without-session-files)
counts retained managed commands, including failures, with overlap counted
once per copy. Lines include local Python for checks and display. These
are observed costs under varying contention. Session durations are unavailable.
Comparable tools were Python 3.14.11, CadQuery 2.8 and OCP 7.9.3.1.
Tool activity outside managed runs, inference time, tokens and cost are
unknown. The first base spacer retried a failed CAD call. One changed jig
call stopped when a check script changed during publication. Rerunning
with fixed inputs succeeded. Neither error indicated a physical problem.

Both baseline jigs ran local support calculations. The changed jigs ran
the evaluator first on 336 and 126 conditions respectively, then on a
single targeted condition before CAD. The repeat also replayed the case
and compared trimmed designs on 185 settings. The first calculations
finished about 37, 46, 10 and 69 seconds before the first solid evaluation,
in table order. These separations establish order only.

The changed agents reported opening numbered comparisons **after** choosing
the radius. On the repeat the first view prompted a wall close-up and a
CAD gap check. The radius stayed. A baseline agent improved gap shading and
labels after opening the turn plot. Both approaches produced a useful detail.
No material decision here can be attributed to an image alone.

**Interpretation.** All four jigs kept over 99.3% of the net top area.
The first changed design gained 2.45 mm² over its pair by spending 0.10 mm
of gap reserve. The repeat gave up 1.24 mm² for 0.05 mm extra reserve.
Neither pair establishes a superior design. No known collision was missed
and no good jig was shown to be wrongly rejected. No spacer incurred a
required experiment, and the timing differences cannot establish a speedup.
The rigid geometry says nothing about actual shaft runout or wear.
