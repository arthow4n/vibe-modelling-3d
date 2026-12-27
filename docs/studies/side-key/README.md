# A sideways key that actually closes

A workbench control should respond to a short sideways nudge. A straight
downward rest on its approach should leave it open. The switch sits on
its side in a fixed base. Can a sliding cap do that without depending on
a sticky finger? This is a dimensioning study, with no print files.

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

## Reproduce the measurements

[bluepylons, Open Switch Curve Meter](https://github.com/bluepylons/Open-Switch-Curve-Meter/tree/af772d91768f48b3223b7d64b3cdbd5cd1ad02eb/Force%20curve%20measurements),
**[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)** for the force
measurements. The derived data retain this licence. From the pinned ODS
sheets, read corrected down and up travel, load and electrical state
(columns F through K). Over 0.1–3 mm, take the largest down and smallest up
force in each closed 0.05 mm interval. Round outwards to millinewtons.
Each interval conservatively includes both endpoints. Keep stable contact
edges in micrometres. The independent CSV check uses ThereminGoat's data,
from the first row to just before 3 mm on the first press.

With Node 20+ and unzip, from this directory, pass the local measurements
directory from the pinned revision and optionally the linked Blue CSV.

```sh
node reduce.mjs "/path/to/Force curve measurements" "/path/to/Cherry MX Blue Raw Data CSV.csv"
```
