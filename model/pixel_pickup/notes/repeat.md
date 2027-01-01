# Repeat the instrument checks

[Decision](../README.md) · [Calculations](mechanics.md) · [Rocker](rocker.md) · [Gauge results](fill.md) · [Bench protocol](bench.md)

**Scope.** These commands verify an independent diagnostic and the existing negative controls. The diagnostic has no acceptance entry point, candidate STEP files, fitted product, assembly sequence or human motion. It issues no release. Keep both decisions at DENY.

## Recompute the public data

From the repository root, use the locked environment and the [execution wrapper](../../../execution/README.md).

```sh
./execute.py --threads 2 --isolated model/pixel_pickup/study.py --check
uv run --locked pytest -q tests/test_pixel_pickup.py
node --test tests/pixel-pickup.test.mjs tests/pixel-pickup-browser.test.mjs
```

[study.py](../study.py) runs four independent batches under the shared thread budget, performs the continuous contact and solid tests and compares both output files byte for byte after rounding to eight significant figures. Replace `--check` with `--write` to regenerate [the report](results.json) and [the public traces](../../../docs/objects/pixel-pickup.json) together. The report records input digests, MuJoCo version, case parameters, controls, full trial summaries and accessory measurements. Changing a solver or platform can change a marginal catch. Investigate differences before replacing either record.

The [Python tests](../../../tests/test_pixel_pickup.py) check known ray intersections, first-contact leverage against a clearance derivative, the rocker against an independent 3D closest point, zero and nonzero payout and leverage, hanging and falling reactions, contact loss and momentum. They deliberately substitute a puck for a bank, drop a pose, substitute a hang for a fall and lower the bank into the support surface. Each mistake must be detected. They also check that the nominal support margin cannot conceal rocking.

## Read the replay

Each replay sample contains time in milliseconds, block origin XYZ in mm, orientation quaternion WXYZ, swivel and fold in degrees, probe centre XYZ in mm, three upward forces in N through hoop, backing and guides, total applied probe moment on the hoop in N·mm, compressive probe load on the hoop in N, signed guide clearance in mm, contact centre XYZ or null, normal contribution to that moment in N·mm and rise of the combined centre of mass in mm. Positive moment opens. The hanging and falling controls have no guides.

The [3D viewer](../../../docs/objects/pixel-pickup.mjs) draws the rigid transforms from these samples. Red bands are hinge markers. A red dot is a force-weighted contact location. The visible loop joins the same 32 centreline stations used by the capsule chain. The first-contact map draws a separate 96-sided approximation to the analytic circle. Only the recorded calculations determine forces and clearances. The plots and player use decimated samples every 10 ms plus exact events, including each loss and resumption of hoop load during the draw. On the chart, red bands span the recorded interruptions in hoop force. The displayed distance checks the actual capsule segments separately. Compare the [diagonal gap and downward contact](mechanics.md#is-there-an-actual-gap). A new compression may oppose the lift. Inspect the signed force as well. The calculations use every solver step. Slider positions on the dynamic pages are **sample indices**, with elapsed seconds shown separately. The falling control leaves the frame of a fixed probe quickly. Use the event buttons to compare.

| Check direction | Check the load cell | Vary the swivel |
| --- | --- | --- |
| [![Start underneath the hoop](../../../docs/images/pickup/lever.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#lever) | [![Pre-engaged suspension](../../../docs/images/pickup/hang.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#hang) | [![First contact around a turn](../../../docs/images/pickup/map.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#map&tilt=15) |
| [![Temporary support](../../../docs/images/pickup/carry.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#carry) | [![Higher traction](../../../docs/images/pickup/catch.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#catch&detail=1) | [![Diagonal contact break](../../../docs/images/pickup/diagonal.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal&detail=1) |

[Inspect the return](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#return&detail=1) · [Still at 4.03 s](../../../docs/images/pickup/return.webp)

[Geometry checks](../../../tests/pixel-pickup.test.mjs) use a separate rotation matrix across all 2,921 display poses, check that each force occurs within reach and measure complete gauge extents. [Browser checks](../../../tests/pixel-pickup-browser.test.mjs) require Playwright and Chromium. A skip leaves that evidence missing. At 390 px they compare the actual painted geometry with the recorded states at every event button and inside every cue of the 17-chapter guide. They also exercise the approach map, offsets, skew, opposite load, rocker and strip controls, a 320 px layout, **Mark**, two numbered **Draw** notes, reopening the copied link, the local blank CSV and captioned MP4 export. None of these checks represents a human completing the action.

Start in the [workshop](https://arthow4n.github.io/vibe-modelling-3d/#review-pixel-pickup). Choose **Inspect loss**, step back to **Clear**, then return to **Lost**. The first pose has cleared the guides. The second has lost the hoop. Use **Force back** to see a short recovery, then **Last loss** and **End** to see the drop. Play the guide and use **Inspect** to stop on a recorded pose. The grip at 0.50 friction is a different run. Compare the bank at both centre settings, then press in both directions on each tilted surface. The [section comparison](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bench) has separate controls from the 3D views.

## Preserve the old failures

The [unchanged family entry point](../../pixel_arc/verification.py) still owns the older variants. Read the report as well as the process exit code. The three acceptance invocations below are expected to return status 1. Run each independently.

```sh
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant arc --check disc
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant arc --accept print
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant bridge --check bank --check approach --check transfer
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant roll --check bank --check approach --check transfer
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant key --check bank --check approach --check transfer
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant harbour --accept print
./execute.py --threads 1 --isolated model/pixel_arc/verification.py --variant harbour --accept product
```

| Observed report | Bank | Approach | Transfer | Decision |
| --- | --- | --- | --- | --- |
| Arc, disc alone | Unknown | Unknown | Unknown | Centred Ø56 passes. Focused report exits 0 with unresolved evidence. |
| Arc, print | Fail | Unknown | Unknown | DENY. The narrow disc result cannot cover a whole bank. |
| Bridge, selected checks | Pass | Fail | Fail | Failed criterion, focused report exits 0. |
| Roll, selected checks | Pass | Fail | Inconclusive | Failed criterion, focused report exits 0. |
| Key, selected checks | Pass | Fail | Fail | Failed criterion, focused report exits 0. |
| Harbour, print and product | Pass | Inconclusive | Inconclusive | Both DENY. Independent height, bulk and access failures stand. |

These reports help catch false confidence. The new instruments do not ingest or validate the earlier hand fits. Keep the [family acceptance tests](../../../product_verification/acceptance.md) and [publication checks](../../../.github/workflows/verification.yml) intact.
