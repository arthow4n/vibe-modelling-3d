# Can the same short case lock, hold, open and do it again?

This is the pre-outcome protocol for a small historical comparison. A person
holds the base, seats the lid with the control open, secures it, tries to lift
it, lets go of the pull, opens it and takes the lid off. The intended control
must still be there for the next use. The samples test the closure only.

## Cases selected from their original operating instructions

Read the linked **Try it** or operating steps at these commits. Each commit
also fixes the parts and their placement. Ignore subsequent diagnoses, changes
to the full product and outcomes when choosing the tests.

| Sample | Intended input and source | Candidate geometry in model/dental_travel_case |
| --- | --- | --- |
| 55 mm mini | [Thumb on bolt grooves](https://github.com/arthow4n/vibe-modelling-3d/blob/3912bf26139794a332db52925b6f00b5dd11bf41/model/dental_travel_case/notes/inset_mini.md#try-it), 16.65 mm left to lock, right to open | 3912bf2 inset_mini, both temporary ties removed |
| R1a | [Turn the swivel tab](https://github.com/arthow4n/vibe-modelling-3d/blob/8a282712a9c1a8e82d42d916293eb6fc1d33caac/model/dental_travel_case/notes/rotary_r1.md), upright to lock, sideways to open | 8a28271 rotary_r1_test, stock pivot |
| Short indexed wheel | [Turn the spring wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/4caea0c6778ece29bb30c93c92331c4734f70d69/model/dental_travel_case/notes/quick_rotary.md#assemble-and-try) between its two positions | 4caea0c rotary_quick_test, rounded seats and rotary_printed_fasteners |
| Tall indexed wheel, held out | [Same operation](https://github.com/arthow4n/vibe-modelling-3d/blob/11ea5e5762eda0c6af79c92d8d0a5738a9d71f73/model/dental_travel_case/notes/rotary_refinement.md) with the longer guide | 11ea5e5 rotary_index_test and rotary_printed_fasteners |

Develop on the first three. Apply the same predicates and wheel method to
the fourth without tuning. This tests transfer across fixtures within one
family. Labels remain sealed through recording the predictions. If these
records lack an observed working or failed operation, the reserve case is
[B1](https://github.com/arthow4n/vibe-modelling-3d/blob/e5673cf85f795c67f318dec131b9b293e1814c1e/model/dental_travel_case/notes/slider_b.md#what-to-test),
e5673cf slider_b_test, sliding the lid-mounted yoke 10 mm out to lock.

The brief named the mini and rotary trials and warned of retrospective false
passes. The shared mechanics guide links a related full-size bolt contact
study. These are leads, so this is a retrospective test with withheld
outcomes, not an independent blind replication. The criteria below come
from the operating steps. Record earlier checks separately before comparing
with the later evidence. No postmortem is a reference label for a print.

## Fixed tests

Start once with the installed mechanism, lid free and control open.
Operate the **same parts for two complete consecutive cycles**. Two is the
minimum that tests the state left behind. Keep every moving part's state
across phases. Use the same straight guidance and no upward pull during
control travel as instructed.

1. Lower the clear lid until the seats bear. It must reach its seated
   position without being blocked by the open latch or another rigid part.
2. Use the exposed control to lock. Check the whole stroke, including
   transitions. The control must stay on its guide or pivot, reach its
   intended position and remain engaged after the driving input ends.
3. Pull the lid straight up. Find the first obstruction **from contact**.
   Allow free play. The catch must oppose further lift before the guide
   disengages, with support back to the base. An unrelated jam is a failure.
4. Unload the catch and seat again. Drive the same control to open.
   The pull must now carry the lid entirely clear. The control must stay
   captive with its carrier, ready for the next cycle.
5. Where a detent is specified, check departure, passage and return in
   both directions. Require a real barrier and recovery into the intended
   rest for positive indexing. A mere position cue is a separate observation.

## What counts as evidence

Use the historical solids throughout. Bind inputs, seats, supports, stops,
elastic regions and directions from the corresponding design. A user can
command displacement of the lid or exposed control. Do not prescribe catch
engagement, passage through solid material, spring return or success of an
output. Check physical accessibility and a way to transmit the input in
both directions. If grip, friction, flex or reactions decide the result,
state the needed conditions and leave unsupported effort or recovery unknown.
Test ordinary straight use, without a helper tool, an extra grip on a hidden
part, rocking, impacts, wear or accidental loads. Use geometric limits and
measured transitions. Numerical resolution is separate from acceptable play.
Do not invent an effort threshold or infer feel from any digital pass.

Report the limiting phase, contact pair, position and discrepancy. A proven
obstruction or loss of required contact fails that operation under the stated
assumptions. Report an incomplete run, missing contact evidence or unresolved
physics separately. Distinguish travel possible in ideal geometry from
manually driving it, and from actual operation. Keep failed prefixes.
Reject a replay with a reset between uses and one that ends partway through.
Challenge at least one necessary contact with a negative control.

## Decision

Compare the existing checks on each pinned candidate with this trial,
then consult the repository print records. Match only observations with the
same operation and state how certain the revision is. Count a gain only
when a new test diagnoses a recorded failure that the old checks would
have let through, without rejecting the corresponding working cases.
Separate historical omissions from contrary predictions, and regression
controls from new findings beyond today's checks. Report misses, false
alarms, unknowns and costs. No score, general adoption or print request.
