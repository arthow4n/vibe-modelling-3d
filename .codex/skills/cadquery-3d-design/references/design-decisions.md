# Requirements and functional decisions

Read only the sections that govern the pending decision. Entry points:

- Next deliverable or unresolved feedback: [adaptive development](#adaptive-development-and-the-next-deliverable) and [continuation](#feedback-and-autonomous-continuation).
- Unresolved mechanism, architecture or consequential form: [design research](design-research.md) before selecting a concept.
- New mechanism/multipart product: [architecture gate](#product-architecture-gate) before detailed interfaces or analysis, then [handling](#whole-object-form-and-handling).
- Consequential fit/load uncertainty or oversized split: [concept screen](#pre-cad-concept-screen) before CAD/joint commitment and [load paths](#structural-load-paths-and-joint-screens).
- Justified mechanism: [interface/motion checks](#deterministic-motion-and-interface-checks) and [effort/retention](#actuation-effort-and-cheap-mechanics) before offering a retention sample.

A simple, established object need not load the mechanism sections.

## Requirements clarification

Reuse the user's known dimensions, printer, material and assembly preferences.
Before detailed CAD, use available requirements for a cheap concept screen and
choose the [next useful deliverable](#adaptive-development-and-the-next-deliverable).
Explain the approach, consequential assumptions and proposed print setup; for a
visual-only phase, defer settings that cannot affect its decision. A choice or
authorization already made in the conversation counts as agreement. Honor
explicit delegation without asking again.
The oversized-assembly joint/load agreement below still applies. Ask only when
an unresolved requirement would materially change fit, function, usability or
manufacturing. Continue independent work while awaiting an essential answer;
do not mistake elapsed time for an answer.

Useful questions establish the intended use, critical interfaces, loads and
whether required hardware or assembly is acceptable. Explain what to measure
and why; do not expect the user to specify every printing detail. Do not assume
access to arbitrary purchased parts merely because the user has a printer, but
use the [on-hand hardware and assembly agreement](user-preferences.md#stock-screws-and-nuts)
when fasteners are needed, and the [existing-tool preference](user-preferences.md#assembly-tools)
when designing adjustment/assembly access.

When a mechanism choice needs user input, recommend one feasible approach and
briefly explain the meaningful tradeoff. When the user has delegated the choice,
select it directly within known constraints. State the interpreted use, print
approach and consequential assumptions before building. After agreement,
complete the phase autonomously, subject to the
[feedback and continuation rules](#feedback-and-autonomous-continuation).
A named fit parameter is not proof that the assumed dimension is correct.
For an existing collection, a measured stack or mating item can cheaply settle
capacity when available; otherwise document the source dimensions and practical
allowance without blocking authorized modelling on a measurement.

## Adaptive development and the next deliverable

First identify which unresolved choice could make the product undesirable or
unworkable, and what evidence would change that choice. Resolve high-impact
uncertainty before work that depends on it. Consider total development, feedback
and print cost, not just CAD build time. Record the next decision, useful evidence
and intended deliverable briefly in existing notes; no new phase schema is needed.

For a consequential investigation, make the practical finish line explicit before
expensive work: the use being protected, the result that would keep or change the
design, and what evidence is enough for the current phase. Explain agent-selected
screening loads in everyday terms and label them as provisional; do not turn them
into new user requirements. When adequate evidence answers that decision, finish
the phase with its scoped conclusion and remaining unknowns. Do not raise the bar
afterward merely because more analysis is possible. An unresolved quantity or a
solver failure alone does not justify a redesign, another solve, or a mandatory
physical-test campaign. Reopen work for a concrete uncovered use/failure or a
result that could change the practical decision. The
[dental side-push feedback](../../../../model/dental_travel_case/notes/short_lap.md#practical-stopping-and-explanation-feedback)
shows how an initially useful investigation drifted into solving the analysis
itself without a clearly communicated stopping decision.

| Task and remaining uncertainty | Appropriate next investment |
| --- | --- |
| Straightforward, well-specified object; little subjective or mechanical uncertainty | Direct complete implementation with applicable CAD, FDM and delivery checks. No preliminary variants, intermediate approvals or coupons by default. |
| Consequential silhouette, proportions or style remain open | A small rough visual comparison before detailed implementation; normally two or three meaningful directions. |
| New mechanism or critical mating behavior | Establish a coherent whole-product concept, then qualify the critical interface with the cheapest adequate checks or representative experiment before dependent full-product work. |
| Both form/use and mechanics remain uncertain | Resolve useful form and normal interaction first, then critical interfaces, then complete the product. |
| Established product with one isolated uncertainty | Preserve the accepted architecture and successful evidence; investigate the affected interface or relationship without restarting product design. |

During initial agreement, recommend the most useful next deliverable: one finished
printable object, one rough complete concept, a few rough visual variants, an
interface sample, a partial-product prototype, or the full product using an already
qualified interface. A request for an object does not automatically require
end-to-end detailing, nor does it automatically require staged discussion.
Use known requirements and authorization to choose; ask only for a consequential
decision that cannot reasonably be resolved within them.

## Levels of investment

Move to a more expensive representation only when it can answer the next question
and current evidence justifies that investment. Skip levels that add no useful
evidence; combine them for simple objects. These are neither five reports nor five
approval gates. A rough model can be the correct final deliverable for a phase.

| Representation | Purpose and sufficient detail |
| --- | --- |
| Concept representation | A short physical description, established reference or sketch that explains the intended experience and architecture; cheap fit/load math can reject impossibility here. |
| Rough complete geometry | Dimensionally meaningful overall form, actual contents or held-item envelopes, major components, openings, approximate proportions and intended motion. A few parametric primitives can suffice. |
| Critical interfaces and representative experiments | Only details that decide feasibility: targeted CAD checks, local geometry, simple mechanics, physical samples or justified numerical studies. |
| Detailed complete product | Finish parametric geometry, necessary verification, manufacturing choices, useful renders, final slicing and matching exports after concept and critical interfaces are sufficiently established. |
| Physical validation | Print the appropriate next sample or complete product; observe real fit, use, appearance and handling, then update object evidence and transferable lessons. |

For CAD-driven fit or assembly questions, prefer simple real parametric CAD to
detailed meshes or attractive illustrations that cannot establish dimensions.
Keep low-detail geometry easy to revise; do not add final fillets, decorative
features, elaborate mechanisms or print-ready exports merely to make a rough
review look finished. Finish/export only the printable specimens agreed for an
experiment phase; rough visual studies do not require slicing.

## Feedback and autonomous continuation

Before a substantial increase in commitment, ask whether the evidence resolves
the decision that investment depends on. Seek focused feedback or stop at a useful
intermediate deliverable when a consequential choice remains unresolved and:

- it is subjective and requires the user's undelegated judgment;
- the next stage costs substantially more and present evidence cannot justify it;
- or a representative small experiment could materially reduce the risk of that
  commitment and its result is needed to choose the design.

Present concrete rough evidence or a reviewable sample and name the decision or
observation needed. Do not ask the user to approve an abstract plan when cheap
independent work can make the choice reviewable. Do not refine dependent mechanisms,
simulate them or finish manufacturing while awaiting concept feedback. If the
agreed phase ends at a rough study or sample, complete that deliverable and stop
there; its existence does not authorize the next phase. An already authorized
next phase can proceed once its dependency is resolved, without renewed approval.
Continue independent authorized work while an answer is pending.

Proceed autonomously when requirements and concept are established, uncertainty
is minor, or adequate evidence supports a reasonable choice within delegated
scope. Do not ask at every level or repeat answered questions. Explicit autonomous
end-to-end implementation normally authorizes routine choices and completion,
with honest reporting of consequential assumptions and remaining physical limits.
It does not establish a physical result or justify major investment in a doubtful
concept. Stop only for a new decision outside that scope or an unjustified
commitment; explain the unresolved dependency and why proceeding would waste work.
The oversized joint/load agreement below still applies.

## Inexpensive visual and form exploration

Identify a consequential design-space choice; variants must be able to change a
real decision. Unspecified visual style in an appearance-driven object is a reason
to explore even without an explicit variants request. A clear reference or an
already adequate straightforward architecture may remove that need. Neither
“always three concepts” nor “always finish one concept” is a general rule.

Normally compare two or three rough alternatives that differ in silhouette,
proportions, open space, support arrangement or interaction as relevant. Share
dimensions, functional constraints, reference contents and builders where useful;
avoid duplicated detailed engineering. Sketches, references, silhouettes, volume
studies or simplified CAD are sufficient when they expose the actual differences.
Screen rough fit and print feasibility, then stop exploring when the choice is
adequately informed. Compare before expensive simulation, manufacturing refinement
and print-ready exports.

For an architectural request, make alternatives change the relationship that
matters. Fewer or rearranged features may retain the same unwanted coupling.
The [black-TPU surface investigation](../../../../model/tpu_damping_box/notes/surface_decoupling.md)
compares print sequence, component separation and support path after the user
finds tie-pattern changes insufficient. Distinguish isolation during manufacture
from local contact or deformation after assembly; neither proves the other.
At this sketch stage, show the chosen bed orientation, layer support for core
starts and roofs, and the complete floor/lid/retention construction. Count the
whole assembly, including loose inserts, and state folding/insertion steps.
The [subsequent print-first correction](../../../../model/tpu_damping_box/notes/print_first_concepts.md)
exposed why a wall-only mechanism drawing was insufficient. Revise or drop an
architecture whose missing components defeat printability or assembly simplicity;
a printable individual core is not a complete printable liner. Before recommending
separate shells, check the retained physical failures of those shells: removing
core junctions does not establish reliability of thin upright walls. In this
case the user set aside P1 on that existing evidence, despite its feasible layer
support and acceptable part count.

Useful SVG proposal sketches are valid design-phase deliverables. Retain their
editable SVGs in the object's `renders/concepts/` directory, with PNG previews
when useful, and link them from the existing decision record. Commit and push
completed proposal work through [the normal Git workflow](../../../../AGENTS.md#git-workflow-and-handoff)
even while concept selection or user feedback is pending; final CAD or a printable
object is not required for this handoff. Label schematic assumptions and unresolved
fit/mechanics, and distinguish superseded sketches from current proposals. Keep
only useful comparisons; this does not require sketches for every model or CAD,
exports or slicing to accompany a drawing. Use direct SVG and existing rendering
tools when adequate; add a drawing helper only for demonstrated repeated work.

Apply the user's [SVG-first proposal preference](user-preferences.md#proposal-workflow):
when comparing unresolved forms, hand off the drawings for discussion before
building several CAD variants. Targeted rough CAD remains appropriate for an
unresolved consequential geometry question; it need not become detailed CAD for
every direction. An explicit request to finish modelling takes precedence.

Choose limited views to answer specific questions: proportions and overall form,
contents in place, hand/tool approach, major component relationships, meaningful
open/closed/operating states, or understandable normal use. Use comparable scale
and context, noting dimensions when separately framed renders are auto-fitted.
Surface detail alone may not distinguish visual directions. Compare the outer
form to the relevant visual precedents and the actual held item/setting: dominant
volumes and proportions, unused space, alignment of seams and openings, transitions
between surfaces and the scale of exposed controls. Establish these relationships
while geometry is cheap to change. Check the assembled appearance in the intended
material or a neutral approximation, without diagnostic colours or cutaways
masking protrusions and awkward transitions. No final textures or perfect
presentation are required. Assess objective conflicts and explain subjective
tradeoffs; never substitute an automated aesthetic score for the user's
preference. Use the feedback rules above to decide whether to hand off or continue.
If the deciding uncertainty is printed texture, finish or feel, renders cannot
settle it; choose a representative physical comparison instead.

## Product architecture gate

Before developing a hinge, snap, latch, detent, release button or similar feature,
establish the specific user problem it solves. Also apply this gate to functional
multi-part or moving products. Use the normal decision record, before detailed
interfaces, tolerance studies, FEA or final slicing. First ask:

- What happens if the mechanism is omitted? Is the simpler product already adequate?
- What practical improvement does it deliver, and could a familiar, simpler physical
  arrangement deliver the same benefit?
- Is that benefit worth the added parts, material, assembly, tolerance sensitivity,
  failure modes and analysis work?

Judge **total product simplicity**, not just individual parts: printed-part and
purchased-fastener counts, assembly steps/tools, opening/closing actions, one- or
two-hand operation, printing/support complexity, adjustment and tolerance
sensitivity. Is the whole object proportionate to its task? A locally elegant
mechanism can still make a poor product. Prefer an ordinary arrangement that works
when added mechanics provide no compelling benefit. Having `SnapFitQuestion`,
FEA, IPC or other tools available is never a reason to invent a mechanism.

For an unresolved architecture, use the [design research](design-research.md)
findings to compare credible alternatives at the level of physical principle,
product layout and user operation. Compare against a plausible simple baseline
(including omitting the mechanism when viable). Changing latch thickness, catch
count or corner radii explores parameters of one family; when that family's
suitability is open, compare a different retention/release or support principle.
Explain which candidate offers the best whole-product tradeoff under the actual
constraints. Resolve the choice in the existing concept record; no fixed variant
count or additional gate is required.

For noise-control products, establish the suspected source and transmission path
before choosing where to add a shield or enclosure. An apparent outlet need not
be the source. When benefit is uncertain, choose the cheapest representative
comparison that could reject the concept before detailed mounting hardware;
geometry, cavity volume and open flow area alone do not establish damping.
Record louder/quieter observations separately from unconfirmed chamber,
resonance or flow explanations. The [discontinued vent enclosure](../../../../model/circular_vent_enclosure/notes/development_record.md#fit-and-sound-trial--discontinued-2026-10-24)
was louder in a clamp-free approach trial and targeted the wrong location. Do not
refine fit or fastening as a substitute for resolving that product-level failure,
or resume a closed task whose original problem is already resolved.

For desktop supports, include the occupied width/depth and front/rear projections
in the whole-product comparison, at a stated scale relative to the supported item.
Identify space consumed by adjustment or release hardware separately from space
required by the contents and load path. A stability screen of a chosen footprint
does not establish its minimum necessary size. If long flexures, prop travel or
support extensions dominate the footprint, challenge that architecture before
refining it. The [phone stand v2 rejection](../../../../model/analysis_phone_stand/README.md#rejection-before-printing-and-footprint-explanation)
shows why permitted rear support and a passing tap screen do not establish
acceptance of the complete object's size.

For enclosures, distinguish connected storage space, the narrowest loading
passage and inaccessible mechanism voids. Check the closed, intermediate and
requested fully open states against storage/access space, not just shell-to-shell
collision. Draw the maximum inward projection and its sweep: hiding a hinge can
trade an exterior bump for obstructive internal shelves even when total material
volume is small. The [C7 rejection and C8 exploration](../../../../model/dental_travel_case/notes/spine.md)
show why this product check must precede mechanism publication. Show actual
sections at the mechanism and beyond it; a larger total void can still leave the contents unable to enter.
Challenge guards and release channels that continue beyond the moving parts,
while preserving the complete guide/receiver travel and structural load path.
When moving guide walls toward the perimeter, recheck corner bearing as well as
flat-face gaps: the [M5 space study](../../../../model/dental_travel_case/notes/m5.md)
recovered unused guard space but first exposed an adverse diagonal route through
mismatched corner profiles. State any larger broad-body dimension even when the
previous maximum envelope stays the same.

Distinguish routine operation from occasional assembly or separation. A permanent
handle or projection for a rare operation needs a benefit worth its effect on
normal grip, appearance and material use. Check simpler release motions before
adding a control, and make their direction clear in the assembled view or
explanation. The [G/H connector feedback](../../../../model/filament_swatch_box_study/notes/cap_comparison.md#h--wider-connector-without-a-handle)
illustrates this tradeoff; its CAD release path does not establish printed effort.

Use the adaptive strategy above. This gate establishes product value before
mechanical investment, not a requirement for every spacer or simple bracket to
produce an intermediate review. For an established product, reuse the accepted
concept and revisit only relationships affected by the change. Passing a rough
self-review is insufficient when consequential subjective choices remain
undelegated: stop at the reviewable concept before doing the dependent engineering.

For the worthwhile architecture, answer these in ordinary physical language:

- What does the user actually do, and where does the stored/held/supported item sit?
- What is each major component's single primary job? Which actual surfaces support
  the item, guide movement, and establish its final seated position or stop?
- Which feature prevents unintended removal/opening, and how does the user undo it?
- What must touch, and what must remain clear?
- What simple sequence takes the normal open/unassembled state to working/closed,
  then through intentional release back to open?

Name consequential mating geometry: “this face seats on this face,” “this rail
constrains this direction,” “this hook sits behind this shelf,” “this gap allows
this motion,” or “this stop carries the closed-position load.” If the responsible
mating geometry cannot be named, resolve the architecture before simulating that
function. Bounding-envelope fit or generic absence of collision is insufficient.

For joints, catches and comparable mechanisms, provide a cross-section SVG that
explains the engagement, guide, seat and intended release motion. Use the
[inspection framework](../../../../cad_inspection/README.md) for reusable actual-CAD
sections, feature close-ups and current pair/motion diagnostics; preserve useful
object-owned explanatory layouts. Prefer sections
from the actual CAD once available; label different section planes, omitted parts
and schematic force arrows. Show the mechanical consequence of a proposed change:
overlay the motion at a common scale, relate movement to the actual capture/gap,
and identify which surfaces meet first. Label enlarged motion and blocked ghost
poses explicitly. A smaller angle or a prettier static section does not establish
that a guide protects the catch; allow relevant lateral play instead of choosing
a favorable fixed pivot. The [dental M4 exploration](../../../../model/dental_travel_case/notes/m4.md)
found that mistake by drawing contact order and changed the product accordingly.

Inspect the drawings and decide whether the change materially protects the
intended load path. Revise the mechanism if the benefit is negligible or arrives
after the weak feature has already been defeated. **Commit useful exploration
drawings, their reproducing source and relevant negative examples with the object
record**; do not leave the evidence only in temporary files or conversation.
These are engineering witnesses, not decoration or a substitute for omitted
material/contact evidence. An understandable load path is part of the deliverable.

Build low-detail **complete geometry** as soon as possible: the actual object,
contents/held item, all major moving parts, and assembled/open states. A local
mechanism coupon answers mechanics, not whole-object architecture. Cheap math may
reject an obviously infeasible concept earlier; do not use it to skip this gate.

For a closure, temporarily subtract the latch/snap: does the rest still align,
guide, seat and stop correctly? If retention disappeared, would the object remain
coherent and usable, merely unable to stay closed under disturbance? One mechanism
carrying alignment, guidance, stopping, structural support and retention is a
complexity warning that needs a concrete reason. Prefer geometry that guides, a
hard surface that seats/stops, enclosure that contains, retention that retains,
and release that releases. Multifunctional parts are allowed when justified.

Before adding a guarded internal spring, consider whether an existing free shell
edge can provide the needed elastic travel outside the storage cavity. Preserve
the wall span in a representative sample, and trace the entire motion after the
snap: a catch near the far overlap tip may rub along the remaining cap unless a
clearance track follows a short retaining lip. The [space-first dental research](../../../../model/dental_travel_case/notes/closure_research.md)
compares broad/end-wall bending, a perimeter bead and a sliding alternative,
with full-section samples and a retained no-track counterexample. Wall flexibility
can save space; it does not independently establish an adequate opening barrier.

Identify a small set of meaningful states along an explicit path: open/unassembled,
initial alignment, partial engagement, mechanism engagement, maximum required
flexure if relevant, seated/working, intentional release and open again. At each,
name which required relationships are established and which forbidden contacts
remain clear. Use deterministic CAD for interface facts where possible; this
requires neither a general motion planner nor a separate review artifact.

Before expensive mechanics, inspect a useful rough assembled/open view with realistic
contents. Explain how the user loads, accesses, browses where relevant, transports,
opens and closes the actual object: fingers, support, movement and regripping.
Add views only for distinct unanswered questions. Ask whether the central task is
improved enough to justify construction and operation. Awkward proportions,
handling requiring too much explanation, poor central-task performance or
accumulating compensating reliefs/guides/windows/shields/stops are stopping
conditions: reconsider or abandon the concept before further engineering.
Other warning signs include a mechanism dominating the usable volume/footprint,
fixes that repeatedly move a problem to another interface, tolerance or assembly
burden disproportionate to the task, and repeated user rejection of the whole
form. These are reasons to revisit the physical principle, not automatic
redesigns. Identify the unmet user outcome, separate actual requirements from
inherited design decisions, and compare the present architecture against a
credible simpler or different-family alternative. Use the cheapest discriminating
sketch, reference, geometry or observation; preserve successful interfaces only
where they remain useful. Do not treat an unaccepted revision as an accepted
architecture merely because its checks passed.

For consequential subjective qualities (appearance, proportions, intuitive handling,
whether the object is worth owning), present the rough object for human review
when those choices have not been delegated, using the feedback rules above.
Automated self-assessment and valid CAD cannot supply that feedback. Explicit
delegation permits autonomous judgment but still requires willingness to reject
a poor concept.

Sunk CAD, tests, simulation or slicing never protects an architecture that fails
its purpose. Reopen the product choice even late; prefer deleting unnecessary
complexity over adding code to defend it. Separate product value from tool
validation: use simulation for a consequential uncertainty in an otherwise
worthwhile design. If an unnecessary mechanism creates the need for extensive
simulation, consider eliminating it first. Keep numerical benchmarks as independent
engineering experiments; a product project must not become a disguised framework
benchmark. A coupon or solver pass cannot settle whole-product value.

## Pre-CAD concept screen

For a minimal multi-item container, screen permitted rotations and staggering
before adopting an aligned box layout as the size baseline. If maxima at different
item sections dominate the result, apply the [packing representation guidance](../../engineering-method-selection/SKILL.md#refine-switch-combine-or-remain-inconclusive)
before treating the envelope as a necessary container size.

Use rough, stated assumptions to answer consequential questions before detailed
geometry. As relevant, calculate a fit stack, mating-surface engagement,
clearance or release travel, full-size assembly path, oriented part envelope,
or a structural load and deflection estimate. Compare alternative concepts at
the level needed to reject one; avoid detailed calculations that cannot change
the choice. If a concept fails even an optimistic bound, revise it before CAD
or a print trial. List what needs actual modelled geometry, such as local weak
sections or motion interference, and what needs a physical print, such as
friction, spring force, sag or feel. Confirm concept estimates with measured CAD
sections and interfaces only where those measurements change the decision.

An assembled object may exceed the repository's practical printable envelope;
do not reject the request for size alone. If it must be divided into printable
parts, discuss and agree on the joint requirements before finalizing the split.
Establish the loads and directions the joints must withstand, whether separation
is acceptable, permanent versus demountable assembly, permitted fasteners or
adhesives, assembly access, and the consequence of failure. Recommend a concrete
joint approach with its strength, printing and assembly tradeoffs. A locating
feature, friction fit, dovetail or simple connector is not automatically a
structural joint. If the user delegates the joint design after establishing the
required loads, assembly permanence, permitted hardware or adhesive, and failure
consequences, choose the details and document the assumptions. Do not substitute
guessed loads for the required agreement on an oversized assembly.

## Structural load paths and joint screens

For force-loaded seated contact against explicit rigid mates, use
[`ContactQuestion`](../../../../physical_analysis/README.md#force-loaded-contact-questions).
Use `StructuralQuestion` for contact-free loads and `SnapFitQuestion` for a
specified passage/return operation. Prefer the existing combined master surface
for several obstacles sharing a slave region; do not duplicate overlapping pairs
without a concrete reason. Retain failed contact/mesh outcomes separately from
simple load screens and physical validation.

For a structurally important part or split assembly, start with a dimensioned
sketch or parameter table before detailed CAD. Derive service and foreseeable
handling cases from intended use, including support and grip positions. Estimate
reactions, bending in each direction that puts a different seam face in tension,
shear, torsion and withdrawal. Estimate required section size and joint or
fastener capacity with stated material allowances. Set provisional limits for
sag and joint rotation from intended use, then estimate whether the concept
meets them. Compare those demands with plausible joint dimensions and print
layer direction; vary uncertain loads, properties and load sharing. Reject a
concept that fails even an optimistic bound before spending time modelling it.

For an overlapping case seam exposed to lateral knocks, choose the bearing span
from the complete halves' leverage, joint rocking and wall/root load path, rather
than just the length needed to guide insertion or package catches. A short lap
can align rigid CAD yet feel unstable in the full print. Longer overlap is a
candidate to assess with its wall sections and loading access, not an automatic
strength cure or universal length ratio. See the [M1 physical result](../../../../model/dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15).

At the same stage, calculate the full-size insertion travel and swept space for
the proposed assembly sequence. Check whether the parts can be aligned, held,
fastened and released with available hand and tool access. A short fit coupon or
collision-free rigid path does not establish that the full assembly is practical.

Once the geometry exists, measure likely weak sections from evaluated CAD,
including reliefs, holes, thin skins and attachment roots. Recalculate the
relevant bending, stiffness, bearing, fastener seating, thread or catch and edge
tear-out screens using the actual assembled load path. Credit friction, a butt
seam, preload or shared contact only when the design and stated assumptions
support it. Record boundary conditions, print orientation, infill,
material-property source and allowance; check sensitivity where uncertain. A
positive geometric lock, clean slice or successful fit test does not establish
strength. A passing calculation is conditional evidence, not a certified load
rating or a substitute for physical validation.

## Functional design

Design functional objects around behavior and interaction, not only shape. Before creating geometry, reason about what must be held, supported, guided, blocked, connected, protected, or constrained; how an item enters or is installed; what retains it after insertion; what prevents accidental movement or release; how it is intentionally removed or adjusted; and what normal forces or disturbances it should tolerate.

Check whether the user can still grab, access, operate, plug in, unplug, or otherwise manipulate the relevant object. Account for required clearance, friction or retention, and flexibility where relevant. Identify obvious everyday failure modes.

For holders, docks, clips, mounts, adapters, organizers, and similar objects, reason through this sequence:

```text
How does the item enter?
How is it retained?
What prevents accidental release?
How is it intentionally removed?
Can the user still access or operate it?
```

A visible slot, opening, hook, or retaining feature is not enough if the held object can fall through, the opening blocks installation, retention is ineffective, or the user cannot reach the object. Avoid designs that require threading a long or attached item through a closed hole when it should be installable in place.

## Whole-object form and handling

Before selecting a mechanism, state the intended task and consequential context:
what is accessed, which hand or surface supports the object, where the operating
hand acts, and the sequence of movement/regripping. Distinguish tasks that need
different layouts, such as frequent selection versus occasional bulk removal.
Use known preferences and document delegated assumptions; a simple object can
need only a sentence in its existing record.

For containers, establish the protection requirement before choosing openings:
dust exclusion, spills, impact and retention imply different closures. Reuse
known preferences; discuss consequential uncertainty when design choices have
not been delegated. Under autonomous scope, ordinary protective storage should
start with a covered cavity and overlapping closure unless ventilation or open
access serves the stated task. Finger cutouts and mechanism slots must not
silently create paths into the stored contents. Keep necessary snap travel or
grips outside a continuous inner enclosure where practical. A covered cavity or
labyrinth seam is dust-resistant geometry, not evidence of airtightness or an
ingress rating. Verify the actual closure and openings in CAD; physical sealing
requires suitable tests. Resolve access within that protection requirement,
rather than treating convenient removal as permission to leave holes. Apply the
user's scoped [protection preference](user-preferences.md#protection-and-mechanism-visibility).
Do not claim a watertight seal from covered geometry alone.

As soon as rough complete geometry exists, review the assembled object and its
normal handling sequence before detailed mechanism refinement or expensive
simulation. Assess whether local features form a coherent, usable object:
proportions, rim/guide transitions, openings, grips and exposed mechanisms. A
contact shape selected for solver robustness still needs deliberate integration
into the product; a successful local analysis does not justify its exterior form.

Before adding a finger cutout, compare the normal grasp with and without it,
including how much of the actual contents already projects above the rim. Remove
a cut that does not enable a needed reach or motion; extra openings can reduce
containment and introduce contact corners without improving access. For a useful
cut, review its final rim junctions through the
[edge-treatment guidance](parametric-and-edges.md#edge-treatment).

When operation moves substantial weight toward or beyond a freestanding object's
table support, screen tipping before refining the mechanism. Include relevant
empty, sparse and full contents distributions and critical opening/withdrawal
poses; state any stabilizing hand. Compare the gravity line with the supported
footprint, including operating forces when consequential. CAD centroids can
screen shape, but solid-volume weights do not predict low-infill printed masses:
use measured/slicer-estimated component masses or explicit mass sensitivity
assumptions. Keep the check and remaining physical observations with the object.
For loose contents, check the CG moment about retaining contact at feasible
intermediate positions as well as the ends; a wall collision alone does not
establish containment. Distinguish nominal rim height from the support remaining
below a flared or rounded entry, unless its actual retaining contact is assessed.
The [swatch cap comparison](../../../../model/filament_swatch_box_study/notes/cap_comparison.md#comparison-at-handoff)
illustrates a gravity screen that motivated a rear foot; its printed stability
remains unqualified.

Check whether protruding catches or unprotected flexible arms could snag, receive
unintended handling loads or obstruct a grip. Consider recessing or protecting
them when useful, while preserving contact travel, access and manufacturability.
Make insertion and opening understandable from the grip and geometry. Inspect
normal assembled and operating views as a person unfamiliar with the CAD: where
would they hold or press, what would they move and in which direction, and how
would they recognize seating, locking and release? Inspect the unannotated
product first, then use an annotated state sequence or section for the hidden
mechanics. If a necessary control is indistinguishable from decoration or the
user must infer a hidden multi-step action, consider a clearer shape, motion or
modest cue before adding instructions. A plausible visual cue or detent does not
establish actual discoverability or tactile feedback; test those when they matter.
When a consequential concept choice or repeated rejection warrants a fresh
perspective, an independent review (if available and authorized) can compare
requirements, references and normal-use views before seeing the designer's
rationale. Use concrete criticisms to change the design or explain the tradeoff,
without a mandatory review agent or numerical aesthetic/usability score.
Coordinate edge treatment and transitions; asymmetry or an exposed mechanism can
be appropriate when it serves the intended use. Do not impose symmetry, concealed
mechanisms or decoration as universal requirements.

For a grip intended to separate parts, identify which part each hand contacts
and the required force direction on each part. Check the accessible surface
normals in the closed assembly: an underside scoop can help lift a part while
providing no downward geometric purchase to hold it against an upward pull.
If operation relies on friction or wrapping fingers onto another face, state
that dependency rather than claiming a positive grip from the recess alone.
A printable ramp and a visible cutout do not establish useful hand-force
direction. Reversing a ramp also needs an access check with the other part fitted.

Apply the user's [mechanism-visibility preference](user-preferences.md#protection-and-mechanism-visibility).
Inspect both the working mechanism and final covered appearance; an inspection
pose is not the product's intended appearance.

Choose the cheapest evidence for the remaining handling question; these are
available methods, not three mandatory stages:

| Method | Establish | Limit |
| --- | --- | --- |
| Task walkthrough and useful views | Supporting/operating contact locations, motion direction, access, surrounding space and understandable operation | A plausible sequence does not establish comfortable handling |
| Targeted CAD checks with reference envelopes or poses | Clearance, reach or extraction along the stated path and sampled poses | Access for an assumed envelope is not a validated human grasp or comfort result |
| Physical handling of a suitable mockup or print | Actual grip, coordination, friction, effort and tactile response in the tested task | A mockup only establishes the behavior it represents; results depend on the tested user/setup |

Reuse clear views and component builders. Add object-owned inspection geometry
only when it answers a question; identify display-only hands, held items and
supports. If line drawings obscure depth, choose a clearer camera or shaded CAD
view when available. Better presentation does not repair awkward geometry.
Style variants are conditional on the unresolved choice; no new rendering tool
or separate review file is required.
Human review of undelegated consequential choices follows the architecture gate;
this is not a repeated approval of routine details.

For a consequential access uncertainty, start with a simple finger/thumb or tool
envelope and selected poses, documenting dimensions, their source/assumption,
approach path and intended contact. Check unintended obstructions rather than
treating deliberate grip contact as a failure. If a pose fails, consider plausible
alternative poses before rejecting the design. Do not infer comfortable skin
contact, grip friction or acceptable human effort from clearance or mechanism FEA
alone.
Keep task-specific poses and checks with the model; extract shared operations
only after a real consumer demonstrates their value, without introducing a
general hand simulator. Translate unresolved assumptions into the
[physical observation plan](physical-experiments.md#recommend-a-first-print-without-blocking-modelling).

Resolve consequential integration problems early and revisit only affected
questions after substantial changes. Protect critical fits, flexure dimensions
and print orientation during visual refinement; changes to contact, attachment
stiffness or supporting geometry require their affected checks. Keep the brief
decision in the object's existing record instead of creating a separate review
report. Continue autonomously within the authorized design scope.

## Critical and vibe dimensions

Separate dimensions that control function from dimensions chosen mainly by visual judgment:

* **Critical dimensions** materially affect fit or function, such as cable diameter, device thickness, shaft diameter, mounting spacing, shelf or desk thickness, insertion clearance, retaining throat/opening, and mating diameter. Ask for these explicitly, infer them conservatively when reasonable, or expose them as named model parameters.
* **Vibe dimensions** do not materially affect function or printability, such as decorative curvature, non-critical taper, visual balance, and cosmetic transitions. External proportions and corner radii belong here only when they do not affect fit, strength, bed contact, or support requirements. Choose and refine these visually as needed.

Critical functional geometry takes priority over cosmetic refinement.

## Translate subjective feedback into a physical question

“Tight” can mean hinge wobble, movement when closed, resistance to accidental
opening, friction during movement, or deliberate release effort. Explain only
the relevant distinctions; ask what happens during use rather than requiring
engineering terminology. Reuse preferences already established.

Trace the load-bearing contact during insertion, seating, attempted opening and
intentional release. Check whether contact blocks motion or cams the parts apart.
Compute engagement from both mating surfaces in a common coordinate frame:
moving both surfaces can leave overlap unchanged. A visible hook, larger tooth,
or collision-free closed pose does not establish positive retention. Where
useful, check that locked movement intersects the catch and released movement
clears it; distinguish rigid motion checks from elastic deformation.

Resolve a known manufacturing defect on a fit-critical surface before offering
another trial that depends on that surface. Disclosing a likely defect does not
make it an informative experiment. Consider orientation, geometry or part
separation within the user's assembly constraints; explain any new tradeoff.

## Deterministic motion and interface checks

Measure actual geometry in a common coordinate frame where feasible: mating
sizes, local wall/gap thickness, undercut, interference and clearance. A bounding
box or nominal parameter alone cannot establish a local gap or retaining contact.
For an asymmetric held item, derive its reference geometry in its source frame
and apply one documented physical rotation/translation to the whole item. Check
front/back, feature location and handedness against that source before tuning a
mate. Reconstructing a recess beside an independently rotated outline can create
a reflected item that cannot be inserted in the illustrated pose. Rendering and
contact assertions using that same invented reference cannot expose the error.
Include a wrong-face or mirrored-item negative check when that failure would
change engagement. When alignment relies on a spring pressing onto a rigid
datum, verify opposing support spans the load region or explain the alternative
restoring constraint; collision-free placement alone does not establish a stable
attitude. Keep these checks tied to the relevant item and contact pairs.
For motion, include the relevant geometry pairs, axis/path, endpoints and intended
contact or exclusions. A shell-only sweep does not check the removed latch;
rigidly translating a latch clear does not establish its elastic release behavior.

Keep a simple model-specific sweep when it is reliable. Extract a reusable helper
only when repeated calculations justify it; do not force unlike mechanisms into
one abstraction. Report range, sample step or method, intersection tolerance,
geometry pair, and any detected collision or sampled minimum clearance/pose.
Use “none detected at sampled poses,” not continuous-motion proof, for a plain
coarse sweep. Zero intersection volume alone does not establish positive clearance.

For multipart identity and diagnostic results, follow the recommended
[assembly representation and opt-out guidance](parametric-and-edges.md#assembly-representation).
The [assembly geometry API](../../../../assembly_geometry/README.md#pair-intent-and-sampled-paths)
supports explicit pair criteria and world-frame rigid sampled paths. Product code
states required contact/obstruction versus forbidden overlap. Solver placement,
geometric acceptance and physical validity remain separate; retain a simpler
local sweep when its evidence is already adequate.

Connect local flexible-motion evidence to the surrounding assembly. A cam/arm
fixture may omit guides, reliefs, root support and shell flexibility. Where an
unmodelled collision could change function, check the relevant deformed envelope
or saved poses against surrounding CAD, or record that integration gap. A head
clearance check does not cover the whole beam. A fixed root is not automatically
conservative for both strain and operating force; qualify the quantities it
screens rather than claiming complete assembly validation.

If a clear/colliding pair brackets contact, refine numerically to useful precision
(e.g. 75–80° to approximately 77.4°), then render a diagnostic pose only if needed.
Bisection locates that transition; it does not exclude earlier narrow collision
intervals. When between-sample contact could change the decision, use adaptive
sampling with a justified clearance/motion bound or a swept-volume/continuous
check. Do not claim a global minimum from sampled distances. Improve coverage
only as far as the required clearance and decision warrant, not arbitrary precision.

## Actuation effort and cheap mechanics

For latches, clips, detents, cams, flexures and over-center mechanisms, geometric
engagement and release are necessary but do not establish intended effort.
Distinguish closed play, retention force, movement friction, insertion effort and
deliberate release effort. Treat “firm enough for a bag, comfortable with one
thumb” as a functional requirement. Where useful, choose and record a provisional
force or torque range at the actual finger contact, based on use and delegated
preferences. Words such as light, firm or near-locking have no universal numeric
scale. Record the target as an assumption, not an achieved measurement.

Define both acceptable deliberate operation and resistance to accidental release
from intended use. A qualitative acceptance condition is sufficient when no
numerical target is justified; autonomous scope allows choosing and documenting
it. Easy opening and positive geometric obstruction alone do not establish
adequate retention. Screen engagement and effort at consequential clearance
extremes, including guide play and alignment, before refining nominal force.
Do not apply every tolerance combination when only one could change the decision.

For a snap-retained enclosure, challenge opening **without operating the
release** through receiver spreading, shell bending, off-center peeling and
rocking. Measure useful retaining land separately from rounded-edge or flank
interference, and check that both leaves can recover at the seated fit extremes.
Trace external opening loads to the actual contact centroid: even a flat shoulder
can retract a long leaf through an eccentric axial load; subsequent leaf rotation
can change its contact normal. Release-button force does not measure that barrier.

Use the complete cups when surrounding compliance or leverage could consume the
capture margin. A coupon transfers only the local relationships it actually
preserves. Retain an established failed full product as a negative benchmark;
if the model cannot expose a plausible weak route, keep its retention prediction
unqualified. The [M1/M2 investigation](../../../../model/dental_travel_case/notes/m2.md)
separates genuine flat capture from corner obstruction and demonstrates inward
leaf motion under actual-CAD axial traction; that traction fixture alone does not
establish pull-off force. Prefer simple CAD checks when they already reject absent
capture, then use [method selection](../../engineering-method-selection/SKILL.md)
for consequential deformable contact. Compare force/work only after checking how
the mechanism engages, which surfaces contact while loaded, and what frees both
catches. Include hook-removal, degraded-engagement or receiver-motion controls
with expected qualitative behavior; preserve numerical uncertainty separately
from provisional design and physical acceptance.

For a retained removable cover, consider the loaded box hanging from the cover
when that is intended or a relevant preference. Separate mandatory carrying from
desirable occasional lifting; the latter need not drive another mechanism.
Identify the mass actually suspended across the joint: base, maximum intended
contents and any explicitly included attached modules, not the held cover itself.
Use measured mass or a documented estimate/range for the actual print; nominal
solid CAD volume is not printed mass. For a gentle vertical hold, weight is
`F_weight = m_suspended_kg * 9.81` newtons. Choose and justify any extra allowance
for lifting acceleration, uncertainty and unequal catch loading rather than
assuming a universal factor or equal force sharing. Compare the supported holding
load before unintended release with that demand; spring force or peak opening
force alone is not a retention rating. Also screen off-centre peel when relevant.
Keep deliberate opening effort a separate target. Start with this cheap screen;
use the existing contact/snap questions only if uncertain deformation/contact
could change the decision. Record a complete loaded lift as physical evidence,
with load, grip/pose and observed separation, without inferring an unmeasured
force margin or long-term durability from one successful lift.

For a joint intended to stay connected, distinguish entry clearance from seated
play. Name what removes that play and holds the parts together: interference with
compliance, a wedge, spring preload, a fastener, or a positive catch. A clearance
key can limit large motion while still rattling or falling out; collision witnesses
alone cannot qualify it. Before exporting a retention sample, screen whether the
actual seated contacts can supply force in the accidental-release direction. A
friction-only fit with a gap and no external normal load has no designed holding
force and must be revised before printing. Use
[`elastic_friction_grip`](../../../../physical_analysis/README.md#friction-only-retention-screen)
for that cheap rejection; positive preload is necessary for this route but does
not by itself establish useful force. Do not substitute more clearance for a
working retention feature or blame printer precision without evidence.
Use the effective preload after the assembly closes, settles or takes up guide
play; interference in an artificially separated pose can disappear during use.

Trace the load path and user leverage: torque = force × perpendicular moment arm.
For tangential finger force, F = torque / finger radius. A strong internal detent
can feel light through a long lever. Inspect retaining contact, required release
displacement, preload, contact angle and friction before enlarging a tooth.

For a roughly rectangular, slender cantilever under a transverse end load, a
cheap small-deflection estimate can reject obviously weak, stiff or high-strain
concepts before slicing/printing. Use effective flexible length L, width b,
bending thickness t, end displacement δ and assumed modulus E:

```text
I = b*t^3/12
k ≈ 3*E*I/L^3
F_spring ≈ k*δ
peak root strain ≈ 3*t*δ/(2*L^2)
```

With lengths in mm and E in N/mm², k is N/mm and force is N; strain is dimensionless.
Record the material/modulus source or explicit assumption, boundary conditions
and useful uncertainty range. These are simplified predictions: printed
anisotropy, root stress concentrations, attachment compliance and large deflection
limit applicability. Compare strain with a defensible material/process allowance;
do not silently assume bulk properties or keep thickening an overstressed arm.

Stiffness scales with b, t³ and 1/L³. All else equal, changing 2.2 mm leaves to
2.8 mm predicts about 2.06 times the stiffness, but also increases strain at the
same displacement. This motivates a physical stiffness comparison, not a claim
of doubled release force. Contact, undercut, preload, friction and finger leverage
can dominate release; beam spring force is not complete latch actuation force.

For rounded detents, use the shared circular-cam spring screen during concept
selection when its assumptions fit; it can expose sliding-force or guide-play
issues before a costly solve. Treat failure of a screen's applicability criterion
as a limit on its evidence, not permission to report a precise force. Use the
[contact-study guidance](../../../../physical_analysis/README.md#plan-a-contact-study)
when deformation and contact remain consequentially coupled.

Use simulation only when a consequential question exceeds simple mechanics,
for example interacting or curved/tapered flexures, large deformation or
contact-dominated release. Full nonlinear FEA is not a routine stage. Use the
existing [question/study API](../../../../physical_analysis/README.md#use)
when it fits, rather than creating another wrapper. Extend it only for a demonstrated
in-scope consumer under the repository shared-tool guidance. Physical calibration
remains necessary for actual feel and wear.
