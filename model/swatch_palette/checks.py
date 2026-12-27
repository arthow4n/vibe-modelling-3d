"""Run ./execute.py model/swatch_palette/checks.py from the root."""

import cadquery as cq

from sizing import choose, options, tipped, Trial
from swatch_palette import FRAME, STARTS, RIM, result
from pickup_trial import CARD, FINGERS, RADII, SHAFTS, compare, drive


def check():
    assert sum(1 for _ in options()) == 13 and choose() == FRAME
    assert len(result.Solids()) == 1 and result.isValid() and CARD.isValid()
    bbox = result.BoundingBox()
    print('Frame mm', *(round(v, 2) for v in (bbox.xlen, bbox.ylen, bbox.zlen)),
          'volume cm3', round(result.Volume()/1000, 2))
    assert abs(bbox.zmin) < .001 and bbox.xlen+10 < 270 and bbox.ylen+10 < 270
    for x in STARTS:
        loaded = CARD.translate((x, 0, FRAME.seat))
        assert result.intersect(loaded).Volume() < .001
        # The whole 50 x 8 field, including all five steps, plus a margin.
        light = (cq.Workplane().box(51.2, 9.2, RIM+2)
                 .translate((x+50, 9, RIM/2)).val())
        assert result.intersect(light).Volume() < .001
    print('Clear in all three bays, including 0.6 mm around each five-step field')
    for slide in (False, True):
        print('Sliding' if slide else 'Sticking', tipped(FRAME, Trial(slide=slide)))
    compare()
    frames = drive()
    assert frames[300]['normal']['press'] > 0 and frames[300]['edge'] > 6
    assert abs(drive(aim=24., lift=False)[300]['edge']) < 1
    assert max(r['drift'] for r in frames.values()) < .3
    # Exact distance to the capsule axis checks the entire shaft as well
    # as the pad. A negative margin indicates a missed collision.
    for name, radius, axis in zip(FINGERS, RADII, SHAFTS):
        line = cq.Edge.makeLine(cq.Vector(0, 0, 0), cq.Vector(*axis))
        clearance = min(result.distance(line.moved(f['poses'][name]))-radius
                        for f in frames.values())
        print(name, 'minimum CAD clearance to frame mm', round(clearance, 3))
        assert clearance > -.05
    for t in (300, 500, 750, 950, 1350, 1600):
        part = CARD.moved(frames[t]['poses']['lake'])
        print(t, 'card and frame shared mm3', round(result.intersect(part).Volume(), 5))


if __name__ == '__main__':
    check()
