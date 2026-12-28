# What happens when the tube slides?

[**Travel kit and print status**](README.md) · [Try packing the tube](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#fit)

**Decision.** Move the tube up and put the soft fingers on the
shoulder above its cap. All three sketches below use the same shell and
160 mm tube. The distances show straight travel if the tube slips when
you turn the case upside down. They assume a rigid, unfolded seal.

![Left to right, the low cap grip leaves 64 mm above the tube. Two ribs in the roof bring this down to 12 mm. A taller stand leaves 28 mm without any ribs.](notes/seat-height.webp)

## Why move the grip?

A closed flip top has to come out past the narrowest part. In the
[first insert](https://github.com/arthow4n/vibe-modelling-3d/blob/ff1bd17/model/dental_cup/boot.py)
a 30 mm cap spreads a 28.9 mm throat. Six fingers would slide across
the lid seam on **every pull**. A hinge or thumb tab makes this worse.

- [Tube drawings and closures](https://www.huccipack.com/40-80g-oral-care-toothpaste-aluminum-plastic-tube-packaging)
  show different heights and shoulders. The [D35 flip cap](https://www.functionpackaging.com/custom-d35-empty-eco-friendly-toothpaste-tube-packaging-with-double-color-cap_p385.html)
  has a recessed thumb opening. A [printed stand for Crest](https://makerworld.com/en/models/1154442-crest-vertical-toothpaste-stand)
  shows the appeal of a socket when you know the cap. Here the [measurement](../dental_travel_case/notes/README.md#measured-items-and-user-intent)
  is only an approximate diameter.
- A 55 mm flat seal corresponds to about 35 mm round if the perimeter
  stays the same. Keep the 40 mm full tube in the fit check. Try both
  widths for grip. A finger that just brushes one tube can squeeze the other.
- Cap up worked with effort in the [narrow case](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15).
  The full-width seal would have to pass the narrower cup rim and find
  its seat out of sight. Cap down leaves the diagonal adjustment visible.

## Why leave the roof flat?

![Looking along the brush from the roof. The tufts clear both curved ribs when facing the button. Turn the handle and the tufts intersect a rib.](notes/roof-ribs.webp)

The two curved stops would work with the hood either way round. Then I
turned the brush 123° toward the back left. In that position the posed
bristles cross the rear stop while the head still clears the hood and
tube. The control on the handle clears the cup too. There would be
nothing to warn you. Shortening the stops left them easy to miss with
a leaning or differently angled seal. Drop the stops.

## How high?

![One hand holds the cup while the other can reach the tube below the seal. A detail shows four guides around the shoulder, above the white lid.](notes/shoulder.webp)

A 55 mm increase brought the seal nearly level with the brush head.
Both hand poses still fit. It would ask you to guide two loose ends into
the hood together. **36 mm higher** gives the brush about a 25 mm head
start. After a straight 27.8 mm slide the cap would still sit about 6 mm
inside the guide. A shorter or folded tube can come free. A lid tab
can still touch on a crooked pull.

## Turn it upside down

| [Full · 160 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#inside&at=2) | [Short · 145 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#inside&at=3) |
| --- | --- |
| <img src="../../docs/images/dental/inverted.webp" width="270" alt="The cap sits partly inside the four fingers"> | <img src="../../docs/images/dental/short.webp" width="270" alt="The cap can clear the seat by 9 mm"> |
| 6.1 mm still inside | 8.9 mm clear of the seat |

The [two views](packing.mjs) use the delivered contours with the hard shell
hidden. Slide both items straight to the end pad with the seal at 127°.
The slide is prescribed. A turned or leaning seal can hit the hard corner
first. Keep the tube closed, and check its position on opening after travel.
The four fingers leave about 1.9 mm around a centred 30 mm cap on the way out.
A 1 mm tab leaves less than a millimetre. Try the [two samples](print.md)
with the real contents before trusting a damp or crooked pull.

## A firmer seat for 10 g more TPU

[Stand comparison](riser.py) with the top edge pushed sideways in X or Y.
The vertical comparison loads the annulus under the cap. A few newtons of
downward pressure while loading are plausible. The narrow legs in the sketch
could fold under that much.

| Openings under the seat | Stand cm³ | Sideways mm/N, X and Y | Ideal axial buckling load |
| --- | ---: | ---: | ---: |
| Four tall | 8.87 | 8.31, 8.31 | 3.7 N |
| Two low | 13.88 | 0.64, 1.02 | 50 N |
| **Three low** | **13.41** | **0.86, 0.86** | **36 N** |

Three low arches leave access for rinsing in more directions and similar
support on both axes. With a 2.4 mm mesh target instead of 3.29 mm,
both deflections changed by less than 1% and the first instability by 1%.
CalculiX uses the [stand solid](boot.py), 26 MPa TPU, a clamped root and
evenly shared nodal loads. Large motion, the air layer under the feet,
print defects and impacts can all change the result. These are comparison
values, not safe loads.

The complete revision adds 9.91 g and about 78 minutes to the Orca
estimate. Estimated loaded tipping angle drops from 15° to 13°.
The gain is easier access, less free travel and a route for the lid.
[Both pickup checks](pickup.md) still leave room for the other item.

Original CAD studies and posed hands, OpenAI GPT-6 in Codex Cloud.
[Hand model credits](form.md). No physical tests of these arrangements.
