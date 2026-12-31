"""Independent Key supports. Preserve the entire Bridge and Roll survey.

All heights in mm. The short ridge is imposed on the *whole* back and
the complete, rigid accessory lowers onto it. No magnetic load assumed.
"""
from itertools import product
from math import asin, atan, cos, degrees, hypot, radians, sin, tan

import cadquery as cq
import numpy as np

from model.pixel_bridge import seating as s
from model.pixel_key import key as k


def cells(xy):
    """Subdivide the same yaw domain without dropping the coarse result.

    A corner moves at most the half-cell diagonal plus the chord for
    the half-step of yaw. Erode the site mask first, then move the load
    through the complete diagonal allowance towards the nearest hull edge.
    """
    spec = s.SPEC
    a, b = min(spec['xy_offsets_mm']), max(spec['xy_offsets_mm'])
    lo = a + min(spec['rectangle_centres_y_mm'])
    hi = b + max(spec['rectangle_centres_y_mm'])
    w, h = (min(dim) for dim in zip(*spec['rectangles_mm']))
    yaw = max(map(abs, spec['bank_yaw_deg']))
    shift = hypot(.5, .5)
    inset = shift + sin(radians(.25))*hypot(w, h)
    tests = []
    for x, y, t in product(range(a, b), range(lo, hi), range(-yaw, yaw)):
        face = s.Face(w, h, x+.5, y+.5, t+.5)
        _, hull = s.contact(xy, face, extra=inset)
        if hull:
            tests.append((hull['residual_mm']-shift, face.label))
    margin, label = min(tests, default=(None, None))
    return dict(cells=(b-a)*(hi-lo)*2*yaw, covered=len(tests), inset_mm=inset,
                residual_mm=margin, at=label)


def ridges(xy):
    """Screen each footprint against the short ridge in three directions.

    These are sampled witnesses. The CAD calculation below also tests the
    full edges for the centred bank and a displaced round gauge.
    """
    result = {}
    for f in s.fixtures():
        sites, support = s.contact(xy, f)
        if not support:
            raise ValueError(f'No contact at {f.label}')
        for name, axis, crest in [('Y', [0, 1], 5.), ('X', [1, 0], 5.),
                                  ('diagonal', np.full(2, 2**-.5), 0.)]:
            dz = -s.SPEC['land_spread_mm'] * np.minimum(1., abs(sites@axis-crest)/20.)
            planes = s.upper(sites, dz, f)
            slope = planes[:, :2]
            rise = max(f.span(slope))
            centre = slope @ (f.x, f.y) + planes[:, 2]
            # Worst difference at a common corner, or exact maximum
            # over the circle for each pair of support planes.
            if f.bank:
                corners = np.array(list(product((-1, 1), repeat=2)))*[f.width/2, f.length/2]
                reversal = np.ptp(centre[:, None] + slope @ f.axes @ corners.T, axis=0).max()
            else:
                pair = slope[:, None] - slope[None, :]
                reversal = (centre[:, None]-centre + f.width/2*np.linalg.norm(pair, axis=2)).max()
            tilt = degrees(atan(np.linalg.norm(slope, axis=1).max()))
            key = name+('_bank' if f.bank else '_disc')
            row = result.setdefault(key, dict(count=0))
            row['count'] += 1
            for tag, value in [('rise_mm',rise), ('tilt_deg',tilt), ('reversal_mm',reversal)]:
                if tag not in row or row[tag]['value'] < value:
                    row[tag] = dict(value=float(value), at=f.label)
    return result


def rock(parts):
    """Opposing actual equilibria with a one-course transverse ridge.

    For each direction, the flat beyond 20 mm is the translated plate.
    A plane through the ridge shallower than the ramp clears every inner
    site. Check that it touches that outer zone on both sides of X=0,
    and that 0.01 further down it intersects real material.
    """
    crest, half = 5., 20.
    dz = s.SPEC['land_spread_mm']
    plate = parts['plate']
    top = plate.BoundingBox().zmax
    low = plate.translate((0, 0, -dz))
    raised = plate.intersect(k.block(-45, 45, -90, 90, top-1, top+1).val())
    end = raised.BoundingBox().ymax
    assert raised.BoundingBox().xmax < 32.5 and raised.BoundingBox().xmin > -32.5

    def support(x, y, z=top, gauge=None):
        for sign in (-1, 1):
            site = cq.Vertex.makeVertex(sign*x, y, z)
            assert site.distance(plate if gauge is None else low) < .00001
            if gauge is not None:
                assert site.distance(gauge) < .00001

    # Both straight rails cover the ±4 mm load travel and continue
    # beyond it. Verify uninterrupted strips, not just their endpoints.
    for x in (-18.,18.):
        strip = k.block(x-.1,x+.1,-.1,10.1,top-.1,top).val()
        assert strip.cut(plate).Volume() < 1e-6
    face = s.Face(65, 100, 0, 0, 0)
    length = face.length/2+crest
    angles = [asin(dz/length), -atan(dz/(end-crest))]
    cases = {}
    for name, t, load in zip(('USB','camera'), angles, (-face.load,face.load), strict=True):
        assert abs(tan(t)) < dz/half
        bank = face.gauge(top).rotate((0,crest,top), (1,crest,top), degrees(t))
        assert bank.intersect(low).Volume() < .00001
        cut = bank.translate((0,0,-.01)).intersect(low).Volume()
        assert cut > 0
        y = crest-length*cos(t) if t > 0 else end
        support(31. if t > 0 else 18., y, top-dz, bank)
        support(18., crest)
        fraction = (load-crest)/(y-crest)
        assert 0 < fraction < 1 and abs(y-crest) > half
        gaps = {key:bank.distance(p) for key,p in parts.items() if key != 'plate'}
        assert min(gaps.values()) > 0
        cases[name] = dict(load_y_mm=load, contact_y_mm=y, outer_load_fraction=fraction,
                           tilt_deg=degrees(t), rise_mm=face.length*abs(sin(t)),
                           gaps_mm=gaps, further_001_mm3=cut)
    disc = s.Face(40, 0, 0, crest, 0)
    alpha = atan(dz/half)
    assert disc.load < 5 and hypot(18,5/cos(alpha)) < 20
    cases['D40'] = dict(load_shift_mm=disc.load, tilt_deg=degrees(alpha),
                        rise_mm=40*sin(alpha), reversal_mm=40*sin(alpha))
    # At the USB end use the same material point in the two bank poses.
    reversal = length*(sin(angles[0])-sin(angles[1]))
    maximum = s.SPEC['max_face_rise_mm']
    need = crest+dz/tan(asin(maximum/face.length))
    # A lower limit on the flatness control needed by *any* pair of
    # continuous rails spanning this crest. Meeting it for this profile
    # cannot settle other shapes, load directions or print variations.
    spread_cap = dict(bank_mm=(end-crest)*tan(asin(maximum/face.length)),
                      D40_mm=half*tan(radians(s.SPEC['max_tilt_deg'])))
    ok = reversal <= maximum and all(abs(v['tilt_deg']) <= s.SPEC['max_tilt_deg'] and
                                      v['rise_mm'] <= maximum for v in cases.values())
    return dict(cases=cases, reversal_mm=reversal, crest_y_mm=crest, half_run_mm=half,
                spread_mm=dz, end_mm=end, needed_end_mm=need, spread_cap=spread_cap, passes=ok)


def study(parts):
    # Keep the original whole-back limits. Include button free play
    # separately, since the button and hoop are independently captured.
    from model.pixel_key.fit import play
    survey = s.survey(parts, bearing=k.Y, play=play(parts))
    xy = s.land(parts['plate'], k.LAND)
    base = s.judge(survey)
    return dict(baseline=base, fine=cells(xy), ridges=ridges(xy), exact=rock(parts),
                **{name:v for name,v in survey.items() if name != 'rows'})


if __name__ == '__main__':
    import json
    parts = {name:p.val() for name,p in k.installed().items()}
    print(json.dumps(study(parts), indent=2, allow_nan=False))
