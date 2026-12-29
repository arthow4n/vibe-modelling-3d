# Screw-lock connector for a cord and a key ring

<a id="two-ended-connector--all-printed-hand-locks"></a>

Each end opens separately so you can change the cord or key ring while
the other stays attached. Turn the threaded sleeve four turns toward the
middle to expose the opening. Slip the loop over the tip and turn the
sleeve back until it covers the tip. The sleeve stays on the connector.

**No physical trial reported.** This is the first modelled option (D).
It assumes a cord about 3.2 mm thick and ring wire up to 3 mm. Check that
the parts fit and can be operated by hand. There is no load or shaking rating.

[**Watch all seven steps**](https://arthow4n.github.io/vibe-modelling-3d/reviews/connector-439eedb43b73.html#play=all) ·
[Inspect the first sleeve](https://arthow4n.github.io/vibe-modelling-3d/reviews/connector-439eedb43b73.html#view=first) ·
[**Why the sleeve must be retracted**](https://arthow4n.github.io/vibe-modelling-3d/reviews/connector-439eedb43b73.html#view=seat-trial&sample=9)

Put each sleeve on its loose stem first. Leave it retracted while
lowering the pair into the frame. The extended sleeve fits at the end
but hits the hook with 4 mm left to travel. Red marks the overlap.
Compare the same position with the sleeve retracted.

| [Extended sleeve hits the hook](https://arthow4n.github.io/vibe-modelling-3d/reviews/connector-439eedb43b73.html#view=seat-trial&sample=9) | [Retracted sleeve passes](https://arthow4n.github.io/vibe-modelling-3d/reviews/connector-439eedb43b73.html#view=seat&sample=9) |
| --- | --- |
| ![Red overlap at the right hook](../../docs/images/assembly/hook.webp) | ![Gap between the teal sleeve and hook](../../docs/images/assembly/clear.webp) |

[**Both ends closed**](renders/d/d_barrel_gate_inspections/closed.png) ·
[**One end open**](renders/d/d_barrel_gate_inspections/open.png) ·
[**Exploded view**](renders/d/d_barrel_gate_inspections/assembly.png) ·
[**Lock section**](renders/d/d_barrel_gate_inspections/section.png)

**Threaded sleeve trial (D)** · [STEP](d_barrel_gate.step) · [STL](d_barrel_gate.stl) ·
[Python entry point](d_barrel_gate.py). Read the [assembly and print instructions](notes/d_model.md).
The layout has eight separate parts. Printing the assembled model shown
above would fuse them together. Print as supplied in PLA or PETG with a
0.4 mm nozzle, 0.2 mm layers and solid fill. Use a 5 mm brim for the small
stems and screws. Leave supports off for the first trial.

The next options in the requested sequence are the screw-driven bolt (E)
and rotary gate (F). Both are still [concept drawings](renders/hand_locks/hand_lock_options.svg).
They replace the earlier A, B and C proposals.

## Concept comparison retained for E and F

D's CAD differs from its sketch: separate keyed stems and a two-piece frame make
its assembly route possible, giving eight parts rather than the proposed five.
The dimensions are approximately 62 × 23 mm in plan, with 10.8 mm barrels. The
comparison below preserves the schematic concept targets; these are not CAD
measurements for E/F.

![Three all-printed hand locks](renders/hand_locks/hand_lock_options.png)

| Retained concept SVG | Original sketch envelope | Daily operation | Original sketch part count |
| --- | --- | --- | --- |
| [D — threaded barrel gate](renders/hand_locks/d_barrel_gate.svg) | 44 × 22 × 10 mm | Turn the barrel down to expose a mouth; turn back until it cups the opposite horn. No hinge. | 5: body, two barrels, two printed stop tips |
| [E — captive screw-driven bolt](renders/hand_locks/e_retracting_bolt.svg) | 48 × 24 × 11 mm | Turn a recessed thumbwheel; a guided bolt retracts into the central body. Reverse to seat it in the opposite horn. | 8: body, cover, two bolts, two lead screws, two printed cover screws |
| [F — rotary gate with index lock](renders/hand_locks/f_rotary_index.svg) | 46 × 24 × 11 mm | Back out a captive thumb lock, then rotate the gate clear. Close and advance the lock tip into its hole. | 8: body, cover, two rotors, two thumb locks, two printed cover screws |

All include both ends. Assembly screws and stop tips are printed too; they are
not removed during normal opening. Two-hand operation is assumed. None self-closes.

## Holding and deliberate release

D needs repeated rotation before the opening appears; its sleeve bridges the
mouth while engaged. E converts repeated thumbwheel rotation into bolt travel;
the bolt cannot retract directly without turning the lead screw. F uses a lock
tip crossing a rotor hole to block gate rotation, rather than squeezing the rotor
with friction. Withdrawing the tip alone leaves the gate covering the opening.
Each detail sheet shows the two-ended object, one open end, an enlarged lock
section, the release sequence and proposed assembly.

These are different ways to resist an accidental single pull or bump. **None has
proved resistance to shaking.** Thread back-out, rubbing against other keys,
wear and deliberate opening effort remain physical questions. No springless lock
here is claimed to be automatically vibration-proof. D had the fewest parts
in the sketches. Its CAD now has as many as E and F propose. E conceals gate
travel but needs more housing. F adds a distinct second motion.

## Sizing and manufacture assumptions

The user delegated generic sizing. Retain ~3.2 mm cord section, key-ring wire up
to 3 mm, ~6 mm loading mouths and slim free horns targeting ~3.2 × 4 mm local
sections. The cord's nominal bore is 7.6 mm across flats. Actual horn passage,
attachment routing, gate travel and finger clearance must be checked in CAD if a
concept proceeds; the enlarged lock sections are not dimensioned part drawings.

Separate parts are intended to print without freeing a print-in-place joint.
Body, covers and flat gates print broad face down; coarse screws upright and
barrels upright with an open bore. Assume a 0.4 mm nozzle and 0.2 mm layers.
Coarse thread lead, assembly retention, fit, clearances and load-bearing sections
are still design work. The mechanisms require rigid relative motion, not useful
PLA/PETG spring behavior. This is not yet a printability or strength result.

## Evidence and print status

The retained SVGs were generated, XML-parsed, rendered to PNG and visually reviewed.
The comparison uses consistent object scale; lock sections are enlarged separately.
Navy is body, teal gate, orange hand control or stop; all are the same printed
material. Gray indicates existing attachments, not supplied parts.

| Item | Print status | Artifact(s) | Remaining work |
| --- | --- | --- | --- |
| D complete prototype | Unknown | `d_barrel_gate.step`, `d_barrel_gate.stl` | Thread fit, assembly by hand, opening effort, shaking, wear and pull remain physical tests. |
| E / F | N/A | SVG concepts retained | Next sequential CAD increments, not printable yet. |
| Final rated connector | N/A | None | Experimental mechanism comparison only. |

[D geometry and assembly](notes/d_model.md) · [D native CAD/slice receipt](notes/d_cad_review.json) ·
[D requirement checks](notes/d_verification.json) · [Development record](notes/development_record.md) ·
[Current decisions and correction](notes/hand_lock_decisions.md) ·
[Historical A/B/C rationale](notes/concept_decisions.md) ·
[Historical A/B/C handoff](notes/r1_handoff.md).
Regenerate only the retained concept sheets with
`./execute.py model/double_ended_connector/draw_hand_locks.py`.
The [generator](draw_hand_locks.py) is drawing source, not a CadQuery model.

## Attribution

Primary language model: GPT 6.1, reasoning F4 Medium, as explicitly supplied by
the user; runtime identity and effort are not independently exposed. Harness:
Codex CLI. Provider: OpenAI. No external artwork or third-party mechanism drawing
was used. Material contributors: user requirements, clarification and cord print
feedback. Historical A/B/C attribution remains in the linked handoff.
