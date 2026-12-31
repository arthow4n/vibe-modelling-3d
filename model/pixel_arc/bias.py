"""One course spread across a 40 mm span, common to all gauges.

The two rails have one transverse high line 5 mm towards the camera.
Drop from there by 0.20 mm over 20 mm either way. Keep the rest low.
The Ø40 gauge sees two straight slopes, even with the full rail area.
The rectangular gauge can touch the far ends beyond the sloping zone.
"""
from math import asin, atan, atan2, cos, degrees, hypot, sin, tan

import cadquery as cq
from model.pixel_bridge.seating import Face, SPEC
from model.pixel_pocket.pivot import block


def rock(parts):
    crest, spread, half = 5., SPEC['land_spread_mm'], 20.
    plate = parts['plate']
    low = plate.translate((0,0,-spread))
    top = plate.BoundingBox().zmax
    result = {}
    # A projection of the entire raised back at both extremes of the
    # opening. No unseen corner or rounded end extends farther.
    raised = plate.intersect(block(-45,45,-90,90,top-1,top+1).val())
    end = raised.BoundingBox().ymax
    assert abs(end-31.26) < .00001
    def level(x,y):
        return all(cq.Vertex.makeVertex(sign*x,y,top).distance(plate) < .000001
                   for sign in (-1,1))

    assert all(level(13,y) for y in (0,1,5,9,10))
    # Project the support points onto the normal-load plane. The
    # centred 65 x 100 face covers the two full raised rails in X.
    assert raised.BoundingBox().xmax < 32.5 and raised.BoundingBox().xmin > -32.5
    face = Face(65,100,0,0,0)
    # USB contact is the bank edge. The camera side touches the 0.50
    # rail fillet. Solve the exact tangent from the transverse crest.
    length = 50+crest
    r = .50
    d = end-r-crest
    angles = [asin(spread/length), -(atan2(r+spread,d)-asin(r/hypot(d,r+spread)))]
    pivot = (0,crest,top)
    for label,angle,load in zip(('USB','camera'),angles,(-face.load,face.load),strict=True):
        assert abs(tan(angle)) < spread/half
        # A plane through the crest therefore clears the two inner
        # straight ramps. The outer zones are a pure translation.
        tool = face.gauge(top).rotate(pivot,(1,crest,top),degrees(angle))
        assert tool.distance(low) < .00001 and tool.intersect(low).Volume() < .00001
        cut = tool.translate((0,0,-.01)).intersect(low).Volume()
        assert cut > 0
        gap = min(tool.distance(p) for k,p in parts.items() if k != 'plate')
        assert gap > 0
        if label == 'USB':
            y = crest-length*cos(angle)
            assert level(25,y)
        else:
            y = end-r-r*sin(angle)
            z = top-spread-r+r*cos(angle)
            for sign in (-1,1):
                v = cq.Vertex.makeVertex(sign*20,y,z)
                assert max(v.distance(low),v.distance(tool)) < .00001
        assert min(crest,y) < load < max(crest,y) and abs(y-crest) > half
        result[label] = dict(load_y_mm=load,contact_y_mm=y,tilt_deg=degrees(angle),
                             rise_mm=100*abs(sin(angle)),gap_mm=gap,cut_001_mm3=cut)
    # Both opposing Ø40 contact patches contain points on either
    # side of the displaced load. At ±4 mm the centroid is between
    # the two ±13 mm pairs at the crest and at y=0 or 10.
    disc = Face(40,0,0,crest,0)
    angle = atan(spread/half)
    assert disc.load < 5 and hypot(13,5/cos(angle)) < 20
    result['D40'] = dict(load_shift_mm=disc.load,tilt_deg=degrees(angle),
                         rise_mm=40*sin(angle), reversal_mm=40*sin(angle))
    reversal = length*(sin(angles[0])-sin(angles[1]))
    ok = all(abs(v['tilt_deg']) <= SPEC['max_tilt_deg'] and
             v['rise_mm'] <= SPEC['max_face_rise_mm'] for v in result.values())
    return ok and reversal <= SPEC['max_face_rise_mm'], dict(
        cases=result, reversal_mm=reversal, crest_y_mm=crest, half_run_mm=half, spread_mm=spread)
