# Five dental beds on two CPUs

Scope: Local checks at `193c745c` on 2027-01-01. Linux, Python 3.14.11,
CadQuery 2.8.0, OCP 7.9.3.1 and OrcaSlicer 2.4.2. Earlier modelling
traces were unavailable. Historical elapsed time, repeat work, tokens
and inference time remain unknown.

Measurements: I timed each [replay](../README.md#five-dental-beds) from
shell launch through the common path audit with two CPUs and two job
slots. Each rebuilt the five Cove and Rail shapes, reused verified exports
and ran fresh primary and support slices with centred Q2C PETG settings.
Acceptance ran separately. Times are seconds. Comparisons use medians.

| Run order | Serial | Concurrent support probe | Two bed groups |
| --- | ---: | ---: | ---: |
| Probe, groups, serial | 214.89 | 123.74 | 105.18 |
| Groups, serial, probe | 253.83 | 120.35 | 117.12 |
| Serial, probe, groups | 234.76 | 123.37 | 110.72 |
| Median | 234.76 | 123.37 | 110.72 |

Findings: Two groups cut elapsed time **52.8%**. The [analyzer](../WORKFLOW.md)
measured 149.78 s of Orca activity serially and 72.58 s grouped, counting
overlap once. In groups, 185.86 s of summed calls occupied 109.82 s.
Across 99 calls, admission waits totalled 0.008 s and nested waits 0.006 s.
The repeats were deliberate. New paths gave distinct command identities.

Both alternatives also preloaded CAD imports for exchange checks.
In three pairs, preloading alone cut five exchanges from 29.02 to 12.25 s
with byte-identical results. Three earlier pairs with fixed entry paths
gave 188.07 s serially and 93.77 s grouped. Times varied by run.

Implications: Check motion early. Applying the [roll check](../../model/dental_duo/checks.py)
to tray geometry from `10f9747a` caught both corner collisions despite
passing upright fit. Sweeping just the head on unfinished trays took
1.84 s for Cove and 1.47 s for Rail, versus 6.60 and 5.17 s for the
detailed test. Both sizes hit Cove and only 27 mm hit Rail. Those hits
survived detailing. Both corrected shapes cleared the sweep. This screen
omits the lid and button.

Focused Harbour balance and access checks took 6.26 s against 15.85 s
for print acceptance. Sprig's hand check took 1.11 s against 10.60 s.
The same failures appeared in full reports. These comparisons used
three paired runs per variant on fixed inputs.

Changes or recommendations: [Group settled work](../../execution/README.md#dependency-and-capacity-planning).
Retain raw paths once when needed. In three pairs on the Cove trial STL,
ordinary cached reviews took 0.52 s against 8.91 s forced fresh. Mesh
and brim changes missed the cache. An unchanged launcher could still
return a saved review after its underlying executable became unavailable.

Keep the broad Python guard. In a disposable tree, rebuilding a
declared trial after an unrelated Python edit took 5.74 s against 0.77 s
on immediate repeat across three pairs. The [entry test](../README.md#check-which-entry-supplied-the-mesh)
returned the wrong shape in eight of ten opt-in calls. Distinct complete
declarations kept both trials correct. Adding the selected source to
the key in a disposable test fixed the collision but made all 11 Lookout
Flex checks inconclusive. Restoring the code restored the exact print pass.

Verification and limitations: All 45 beds matched their respective STEP,
STL and effective settings byte for byte. Primary and support G-code matched
after excluding only the timestamp comment for comparison. Raw primary
hashes were checked separately. Each run checked 50,665 starts with zero
misses. Altering the STL, G-code, STEP reference or profile
caused rejection. An omitted input produced stale geometry. Declared file,
helper, environment and lockfile edits forced rebuilds. Undeclared dynamic
code ran afresh. After an injected Cove failure, Rail finished and the
final audit stayed blocked.

Of ten full claims, only Lookout Flex print passed. Seven saved reports
matched exactly. Harbour retained both bank placements. The runs used
existing hand evidence without repeating all playback studies. Physical
performance remains open.

Three paired shallow HTTPS checkouts of the same revision took 98.88 s
in full and 115.45 s omitting 199 archived solver files. Git packs shrank
from 736 to 385 MB, but checkout slowed in every pair. These are local
network measurements. The push workflow stays unchanged.
