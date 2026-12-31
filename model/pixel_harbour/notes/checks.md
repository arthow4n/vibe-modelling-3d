# What failed on the fitted case?

[Case and files](../README.md) · [Bank](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#bank) · [Finger room](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#room&at=10&detail=1) · [Assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour-f8dffb0ca127.html#play=all) · [Reproduction](repeat.md)

**Skip printing.** The wide back supports a flat bank in nominal CAD. It leaves little room to reach through the hoop, it still permits rocking on an uneven surface and it cuts into the path of a large USB plug. This is the only full-size build in the investigation. The other [mechanisms](loads.md) stalled before detailed design.

## A bank can look level while a charger rocks

| Whole bank | Small charger over the opening | Change of load on a ridge |
| --- | --- | --- |
| ![Complete rectangle on the back](../../../docs/images/harbour/bank.webp) | ![Shifted disc](../../../docs/images/harbour/shift.webp) | ![Sight along the back](../../../docs/images/harbour/rock.webp) |

[Move the face](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#bank&size=40&base=-15&y=-5). Only the fixed PETG face at 7.00 mm above the phone back earns support. The folded ring is 0.90 mm below this face. Rotation about the back normal preserves that distance. The flexible rim, estimated high camera and bearing floor are respectively 0.60, 2.40 and 5.80 mm lower.

- [Full contact calculation](../support.py) uses 60 × 95, 65 × 100 and 70 × 110 mm rectangles at centre and 15 mm towards USB. Combine 0 and ±5 mm offsets on both axes with 0 and ±5° of skew. The Ø40 and Ø56 discs get the same offsets at centre. Together these make 180 placements across 72 folded turns, or **12,960 nominal poses**. These comparison dimensions do not establish which charger, mount or bank will fit.
- With load shifts of 8 mm on the rectangles and 4 mm on the discs, the conservative [continuous placement bound](../../pixel_bridge/seating.py) leaves 14.79 and 9.29 mm respectively inside the support polygon. The extra 18 disc placements extend towards USB. The least margin at Ø40, X = 0, Y = −20 is just **2.00 mm** at the sampled contact points. The continuous bound above covers the original range only.
- The 8,016 height cases include 320 placements between grid points. The maximum simulated downward excursion is 0.261 mm. Subtract that, 0.20 mm of error on each opposed height and an assumed 0.20 mm upward play for the hoop. Only 0.039 mm remains over the hoop. The rim bound is **−0.061 mm** without play. This loses the clearance guarantee. A negative bound alone does not locate a collision.
- [Reverse the load](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#rock&at=1&detail=1). Give the back a transverse crest at Y = 5, with a 0.20 mm drop over 20 mm on either side. A Ø40 disc centred on that crest can settle against either slope. Shift the force 4 mm to either side. The loaded halves contain actual supporting material. Each direction produces **atan(0.20 / 20) = 0.573°**, beyond the 0.5° screen. The same issue remains if the opening is completely filled. The longitudinal and diagonal ridge tests also reach 0.573° on a small disc. Among the rectangles the largest tilt is 0.468° and the largest rise is 0.538 mm.

The ridge is a test of sensitivity to a possible height error. No particular printer or accessory has been measured here. These rigid planes omit contact flattening, magnetic force, gravity at an inclined car mount, vibration and sustained pressure. A positive nominal margin cannot settle them.

## The back takes space from the finger

The loose opening clears a Ø24 cylinder by 0.10 mm and hits Ø25. With the phone in place and the grip upright, try a **36 mm long** rod through the centre, extending 18 mm each way. The fixed surface resumes just beyond the hinge.

| [Probe](../room.py) | Result in the full assembly |
| --- | --- |
| Ø18 and Ø20, straight | Clear at the centre. |
| [Ø22 low](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#room&at=2&detail=1) | 36.54 mm³ inside the back. A second longitudinal position overlaps by 52.62 mm³. |
| [Ø22 raised 0.90 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#room&at=4&detail=1) | Straight clears. At −12° the hoop intersects. At +12° both hoop and back intersect. |
| [Ø23 raised 0.45 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#room&at=10&detail=1) | Straight intersects the back by 41.23 mm³. Even at −6° the hoop cuts in. Every sampled Ø23 position hits something. |

These rods test straight paths. They cannot establish personal comfort or the force a bent finger can apply. In the [hand comparison](control.md), 39 trials contain 308 sampled poses. A separate set of 48 fresh starts compares flat and slightly tilted rest at four swivel positions. A 77-pose insertion through an open comparison ring clears, and a 12 mm error blocks all 20 deliberately shifted poses. The folded comparison remains unresolved. There is no credited force where the pad misses, no demonstrated handoff when the phone clears the pocket and no tested return into the pocket.

The case measures 16.8 mm across the back and screen lips. Above the 3.40 mm reference surface, the PETG back and ring occupy **20.389 cm³** together. [Key](../../pixel_key/notes/checks.md) measured 17.6 mm and 4.598 cm³ by that comparison. Filling to the edges costs volume even though maximum thickness went down. No pocket or appearance approval is implied.

## Can the joint stay together?

| Lower both ends | Fit the bearing floor | Check the screen side |
| --- | --- | --- |
| ![Two heads enter from the inside](../../../docs/images/harbour/feed.webp) | ![Floor before installing the phone](../../../docs/images/harbour/cover.webp) | ![Fitted phone viewed from the front](../../../docs/images/harbour/screen.webp) |

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour-f8dffb0ca127.html#play=all) · [Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour-f8dffb0ca127.html#view=rim&sample=16). A table supports the back, and the installer must keep the floor down until the handset takes over. The hoop, floor and phone each clear the earlier parts at 13 samples. Of 19 checked positions for the relaxed rim, the first violation is sample 10 against the phone at 1.49 mm³. The peak is 469.90 mm³ against the back at sample 16. Even in the final position, the relaxed rim and phone share 2.47 mm³. Actual stretching, recovery, button preload and retention under pull remain unknown.

[Motion](../parts.py) covers nine fold angles at each of five swivel positions. The checked angles through 100° are clear. At 110° the hoop overlaps the back by 0.75 mm³. At 135° it intersects the back and floor by 45.24 and 1.27 mm³. The manual view stops at upright. No continuous loaded sweep was established.

[Capture](../retention.py) depends on a 4.00 mm inscribed shoulder, a 3.60 mm throat and a 3.20 mm neck. Opposing errors of 0.10 mm per surface can consume the whole nominal 0.40 mm difference on either fit. Of 36 disturbance probes, a folded hoop clears a 0.20 mm rise and intersects at 0.30 mm. Raising it 0.10 mm, shifting 0.20 mm sideways and tilting 0.40° already gives a 0.104 mm³ intersection. A hard stop is no proof of retained strength. Pulling on one shoulder would load the groove, the surrounding face and the rim against the phone. Friction, escape by tilting, creep, wear and fatigue are unresolved.

## What still reaches the phone?

![USB end and audio openings](../../../docs/images/harbour/usb.webp)

[End probes](../parts.py) clear the two lower audio paths by at least 2.20 mm and the microphone by 0.40 mm. The rounded 12.35 × 6.50 mm plug with 2.60 mm corner radius clears by 0.75 mm centrally and 0.15 mm at the worst tested 0.90 mm sideways and 0.60 mm height offsets. A **14 × 8 mm** plug with 1.40 mm corners touches at centre and overlaps the hard back by 1.92 mm³ at each upper offset. Deny access. No cable or audio test on a device has taken place.

![Three separate button covers](../../../docs/images/harbour/buttons.webp)

The [envelope check](../guards.py) gives a 1.30 mm screen lip and 2.40 mm above the 4.60 mm high camera estimate. The 82° wide and 123° ultra-wide test cones clear fixed material by 3.83 and just 0.248 mm respectively. The rotating envelope leaves 2.12 mm on the ultra-wide cone. These estimates depend on lens position and field. Flash, flare, impact and actual photos are untested. At the three button centres a 0.24 mm nominal gap is smaller than a 0.30 mm possible change in projection. No reliable actuation or return follows.

## What came out of OrcaSlicer

Two actual **QIDI Q2C 0.4 mm** jobs, centred on the High Temp Plate, OrcaSlicer 2.4.2, 0.20 mm layers, 100% infill. Both had zero slicer notices and no generated supports. Start commands matched the stated initial temperatures. Times and mass are slicer estimates. The TPU profile is diagnostic.

| [Bed](../slice.sh) | Solids | Walls | Layers | Bed / nozzle at start | Mass | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [PETG STEP](../rigid.step) | 3 | 4 | 35 | 80 / 245 °C | 36.14 g | 1 h 9 min 15 s |
| [TPU 95A STEP](../soft.step) | 1 | 2 | 81 | 35 / 230 °C | 18.25 g | 1 h 56 min 55 s |

The slicer used matched meshes from the same bed solids. Maximum coordinate discrepancies from STEP were 0.002422 and 0.000184 mm respectively. Neither export has an enclosed void. The check does not exercise a GUI STEP import.

[Command inspection](../paths.py) compares the footprint at each new extrusion chain after layer one with the previous layer. The least positive overlap in 8,312 rigid starts was just 0.0023 mm. At **three of 1,331 TPU starts** there was no positive overlap. The worst gap was 0.0492 mm on an overhang at bed-relative X −40.424, Y −39.265, Z 8.60 mm. This is a risk at the button edge despite the clean slicer report. A commanded footprint is an estimate of where the bead lands.

On the ring, the minimum contiguous commanded width through the centre on layers 4–10 was 2.876 mm across the ten inner sampled neck sections. At the two end sections 21.4 mm from the centre it dropped to 1.148 mm. Bearing roof probes found 6 or 11 layers and nine deck sites had 9 layers each. The three key web probes each had at least 0.7595 mm across 27 layers. None of these measurements establishes adhesion, fracture load or repeatable movement.

## Release record

| Family check | Result |
| --- | --- |
| Bank and nominal alignment | Two passes in the stated envelope. |
| Balance, access and slice | Three failures. Each is sufficient to stop release. |
| Approach, transfer, hold, retention, bulk, fitted stack, kit and use | Eight inconclusive. The mechanism and assembly can be inspected. There is no verified successful pickup. |
| Printed seating, blind pickup, wear, carry, fitted device, device protection and actual print | All seven physical results missing. |

Both print and product decisions are **DENY**. Rechecking the earlier controls still gives a centred disc pass and full bank failure for Arc. Bridge, Roll and Key pass the centred bank check and fail the approach check. Bridge and Key fail transfer. Roll's transfer remains inconclusive. [Commands and evidence](repeat.md)
