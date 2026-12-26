# Reference-driven concept discovery

Use before selecting a consequential unresolved mechanism, product layout or
visual direction, including when a previously chosen concept is causing
substantial rework or whole-product rejection. This reference supports
[form exploration](design-decisions.md#inexpensive-visual-and-form-exploration)
and the [architecture gate](design-decisions.md#product-architecture-gate); it
establishes better inputs to those decisions. It is not a separate approval or
documentation stage.

## Find references for the actual problem

Start with the user outcome, normal interaction, occupied envelope, print process,
materials and assembly constraints. Inspect applicable
[user preferences](user-preferences.md#form-and-handling), user-supplied references
and [reusable evidence](reusable-model-lessons.md). If an established arrangement
already answers the choice, reuse it and its applicable evidence. Otherwise
actively search outside the repository before inventing a mechanism or settling
a consequential unspecified form.

Search for the task in its ordinary product vocabulary (e.g. compact removable
cover, one-handed cable clip, quick-release accessory), then for the underlying
constraint or motion (e.g. captive keeper, quarter-turn coupling, elastic
detent). Search adjacent product categories with similar motion or load paths;
do not limit discovery to the mechanism first imagined or to the same CAD engine.

Select the source types that answer the open questions:

| Source type | What to inspect |
| --- | --- |
| Real products in the same or analogous use | Product photos at useful angles and scale, manual or operating demonstrations, exploded views/teardowns for hidden mechanisms; overall form, controls, seam placement, assembly and operation. |
| Mechanism and engineering references | Sections, drawings, motion sequences, operating principles, material assumptions and known limitations; the geometry that actually guides, seats, supports, retains or releases. |
| Printable designs | Actual photos, build/assembly instructions, independent makes and comments, including failed prints; necessary supports, orientation, materials, hardware, tolerances and observed failures. |

Use available web/image search, manuals, catalogues, or permitted local
references. Open relevant source material and inspect useful images when the
choice depends on shape or motion; a search snippet or an AI-generated image
cannot establish how an existing product works. Prefer first-hand descriptions,
clear sections, actual print/use reports and independent corroboration where
consequential. Search until the meaningful choice is informed, not until a
fixed number of references is collected. Routine spacers, established geometry
and isolated revisions do not need an external survey.

Useful starting points, rather than a required catalogue or approved designs:

- [507 Mechanical Movements](https://507movements.com/about.html): illustrated
  motion principles; look for the applicable mechanism, not a print-ready model.
- [Southco quarter-turn latch example](https://media.southco.com/media/static/Literature/e9.en.pdf):
  an example of a manufacturer catalogue with installation, operating states
  and section dimensions. Search other hardware manuals for the relevant family.
- [BOSL2 hinges](https://github.com/BelfrySCAD/BOSL2/wiki/hinges.scad) and
  [joiners](https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad): documented
  parametric geometry patterns; the source engine is not a requirement for using
  the principle.
- [Larry L. Howell's compliant-mechanism research](https://www.larryhowell.org/):
  research starting point for mobility based on material deformation.
- [Printables](https://www.printables.com/): printable model examples and
  community print reports; inspect the specific model and license.

## Convert precedents into original, printable concepts

For each useful reference, identify the specific idea being borrowed and its
limits: observed operating sequence, physical principle or visual relationship;
why it helps this task; and what would change for the available FDM process and
materials. A commercial enclosure may hide a steel spring or use molded
undercuts, tight tolerance and isotropic material; its successful operation
does not qualify an all-PETG adaptation. A mechanism principle independently
illustrated in several sources can inform new geometry without importing a mesh.
Separate observations from inferred hidden mechanics, and distinguish a render,
a manufacturer's specification and a demonstrated physical result.

Turn the findings into plausible candidate architectures. For example, compare
an overlapping lift-off cover, integrated compliant capture, sliding interlock
or rotary engagement only where the actual retention and handling requirements
allow them. Do not model infeasible families to fill a comparison. The
[architecture gate](design-decisions.md#product-architecture-gate) and
[concept screen](design-decisions.md#pre-cad-concept-screen) govern comparison,
rejection and selection.

For appearance, extract the particular silhouette, proportion, surface, seam
or control relationship that makes a reference suitable. Different products
may inform appearance and mechanics. Translate those relationships into
original rough SVGs or dimensionally meaningful geometry; do not reproduce
ornamentation, branding or incompatible construction. Follow the existing
[form exploration workflow](design-decisions.md#inexpensive-visual-and-form-exploration).

Retain only decision-relevant links, the observed/borrowed idea, transfer limits,
selected alternative and decisive tradeoff in the existing object notes. Preserve
licensing/attribution for reused assets or code according to
[repository provenance rules](../../../../AGENTS.md#delivery-and-provenance).
Link third-party images rather than committing copies without permission.

If external sources or visual access are unavailable, use applicable supplied and
local references, state the gap when it matters, and distinguish unverified
concept hypotheses from observed precedents. Continue with a meaningful rough
comparison within the authorized scope; ask only when the unresolved decision
requires user input. Do not fabricate a reference, claim the research succeeded,
or install a new search framework for an ordinary design task.
