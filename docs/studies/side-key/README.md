# A sideways key that actually closes

A workbench control should respond to a short sideways nudge. A straight
downward rest on its approach should leave it open. The switch sits on
its side in a fixed base. Can a sliding cap do that without depending on
a sticky finger? [Compare the loaded shapes](contact.md) and see why a short guide binds.
This is a dimensioning study, with no print files.

## The trap in the measured stroke

The Blue specimen closes at 2.045 mm under 0.510 N. A **0.60 N** drive
looks sufficient there. It meets **0.667 N at 1.595 mm** while the circuit
is still open. Even frictionless guides would stall on a slow approach.
[ThereminGoat's separate Blue measurement](https://github.com/ThereminGoat/force-curves/blob/0cba1c16815a3d9479f335dffe2ec2df80868242/Cherry%20MX%20Blue/Cherry%20MX%20Blue%20Raw%20Data%20CSV.csv)
peaks at 65.8 gf (0.645 N) in the first 3 mm. The same choice fails there.

| Specimen | Stable close | Stable open on return | Largest load to 3 mm | Smallest return force |
| --- | ---: | ---: | ---: | ---: |
| Cherry MX Blue RGB | 2.045 mm | 1.590 mm | 0.668 N | 0.190 N |
| Cherry MX Red | 1.705 mm | 1.725 mm | 0.538 N | 0.229 N |
| Cherry MX Hyperglide Brown | 2.165 mm | 2.165 mm | 0.565 N | 0.250 N |

Red has a small ordering reversal in the recorded channels. Brown first
breaks at 2.195 mm, then bounces. Use the last transition in each trace.
These are corrected, separately recorded branches of a full cycle.

## Design bet

Use a **2.4 ± 0.1 mm stop** with **0.3 ± 0.2 mm initial compression** so
the spring can pull the slider all the way home. These are allowances to
design for. Together they give 2.4–3.0 mm total switch travel at the stop.
Aim to deliver **0.80 N after losses** through 2.4 mm at the stem and
keep unloaded return drag below 0.08 N. Check the entire path, including
the force peak and the trip home.

The three traces above set the scale. The other eight in [reduce.mjs](reduce.mjs)
were selected for matching corrected columns. Keep them out of sizing.
Predict that the same 0.80 N limit through 2.4 mm closes them and that
0.08 N return drag still allows reopening and return to 0.1 mm. Count
misses against their force and electrical channels separately. Also try
a fixed 2 mm stroke and a 0.60 N drive. This tests transfer between
switches. The finger and guide need their own tests.

## What happened on the eight other switches?

[Prediction before the check](https://github.com/arthow4n/vibe-modelling-3d/commit/7162e243568d6493003812306780d27e0ead2dd8)
· [Measurements](curves.mjs) · [Calculation](loads.mjs) · [Checks](check.mjs)

| Force limit and stroke | Closed | Reached stop | Returned home |
| --- | ---: | ---: | ---: |
| 0.80 N to 2.4 mm | 8 | 8 | 8 |
| 0.80 N to 2.0 mm | 2 | 8 | 8 |
| 0.60 N to 2.4 mm | 7 | 6 | 8 |

**Keep the last 0.4 mm.** In the short-stroke trial six switches reach a
convincing hard stop with an open circuit. With less force the Melodic stalls
before closing. The Black closes, then stalls. All closed switches reopen
against the assumed 0.08 N return drag. Melodic has just 29 mN spare on
return, so a stiffer guide can undo the result.

| Reserved specimen | Close mm | Open mm | Peak mN | Weakest return mN |
| --- | ---: | ---: | ---: | ---: |
| Gateron Yellow 2 | 2.200 | 2.210 | 467 | 264 |
| Akko KTT CS Jelly Black | 2.210 | 1.835 | 467 | 299 |
| Gateron Melodic | 2.030 | 2.020 | 608 | 109 |
| Gateron Oil King | 1.790 | 1.850 | 528 | 326 |
| Gateron Milky Blue | 2.265 | 2.160 | 546 | 261 |
| Kailh Archon Art Box Brown | 2.125 | 2.135 | 546 | 141 |
| Gateron Milky Clear | 1.960 | 1.930 | 316 | 128 |
| Cherry MX Hyperglide Black 2 | 2.185 | 2.185 | 631 | 301 |

The last two columns cover 0.1–2.4 mm. Starting at 0.1 mm, advance until
the next interval requires too much force or the stem reaches the stop.
Release against the specified drag. Only then consult the recorded contact
edges. The success counts are a calculation on measured switch traces, with
each return estimated from the recorded full upstroke. Short reversals and
a printed cap can change the loads. These specimens are a fixed challenge
set, with one recording per switch.

## Reproduce the measurements

[bluepylons, Open Switch Curve Meter](https://github.com/bluepylons/Open-Switch-Curve-Meter/tree/af772d91768f48b3223b7d64b3cdbd5cd1ad02eb/Force%20curve%20measurements),
**[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)** for the force
measurements. The derived data retain this licence. From the pinned ODS
sheets, read corrected down and up travel, load and electrical state
(columns F through K). Over 0.1–3 mm, take the largest down and smallest up
force in each closed 0.05 mm interval. Round outwards to millinewtons.
Each interval includes both endpoints. Several files lack readings
below 0.02 mm, outside the tested range. Keep stable contact
edges in micrometres. The independent CSV check uses ThereminGoat's data,
from the first row to just before 3 mm on the first press.

Run `node check.mjs` here with Node 20+. To regenerate the data with unzip,
pass the measurements directory at the pinned revision and optionally
the linked Blue CSV.

```sh
node reduce.mjs "/path/to/Force curve measurements" "/path/to/Cherry MX Blue Raw Data CSV.csv" > regenerated.mjs
diff -u curves.mjs regenerated.mjs
```
