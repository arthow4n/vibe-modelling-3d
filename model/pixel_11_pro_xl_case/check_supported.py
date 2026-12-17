"""V4S comparisons on the delivered plates, millimetres in the print frame."""
from functools import cache
from pathlib import Path

import cadquery as cq
from model.pixel_11_pro_xl_case import check_fit as fit, grip, interface, port_support as ports


def solids(name, axis):
    parts = cq.importers.importStep(str(Path(__file__).with_name(name+".step"))).solids().vals()
    assert all(p.isValid() for p in parts)
    return sorted(parts, key=lambda p: p.Center().toTuple()[axis])


def same(a, b):
    for first, second in ((a,b), (b,a)):
        delta = first.cut(second).Volume()
        assert delta < 1e-5, delta


def box(center, size):
    return cq.Workplane("XY", origin=center).box(*size).val()


@cache
def plate():
    case, guard = solids("supported_case", 1)
    inserts = [ports.insert(x).val() for x in ports.CENTRES]
    return case, guard, case.cut(*inserts), inserts


@cache
def module():
    carrier, hoop = solids("compact_ring", 0)
    return dict(carrier=carrier.translate((24,0,-2.8)), hoop=hoop.translate((-37,15.8,3.05)))


@cache
def body(name):
    if name in ("carrier", "hoop"):
        return module()[name]
    if name == "case":
        return plate()[2].rotate((0,0,0), (0,1,0), 180)
    return fit.body(name)


def release():
    case, guard, clean, inserts = plate()
    old, old_guard = solids("pixel_11_pro_xl_case", 1)
    strip, frame, trial_guard = solids("supported_trial", 1)
    same(guard, old_guard)
    same(guard, trial_guard)
    strip = strip.translate((6,-69,0))
    same(strip, case.intersect(box((0,-81,7), (58,16,18))))
    same(frame, case.intersect(box((0,66,7), (90,60,18)).fuse(box((39,15,7),(13,52,18)))))
    # Removing the nominal sacrificial volumes must restore the original
    # shell except for the new mic, key pockets and swivel bore.
    keys = box((40,15,7), (5,48,10))
    bore = interface.disk(19,-1,5).val()
    same(clean.cut(keys,bore), ports.pointed(cq.Workplane(obj=old)).val().cut(keys,bore))
    # Compare the entire cleared lower rail separately, without masking the openings.
    zone = box((0,-82,7), (60,8,18))
    same(clean.intersect(zone), old.intersect(zone))
    for x, insert in zip(ports.CENTRES, inserts):
        assert insert.cut(case).Volume() < 1e-6
        for travel in (.2, 1, 2, 4):
            fit.clear(clean, insert.translate((0,-travel,0)))
        for foot in ports.FEET:
            assert case.isInside((x+foot,-82.4,ports.floor(x)+.4))
            assert not case.isInside((x+foot+.45,-82.4,ports.floor(x)+.4))
    # New top cut only enlarges the V4 throat.
    mic = box((25,82,7.4), (12,8,10))
    assert clean.intersect(mic).cut(old).Volume() < 1e-6


def actuation():
    clean = plate()[2]
    original, split = solids("buttons", 0)
    window = box((36,15,7), (12,56,18))
    old, _ = solids("pixel_11_pro_xl_case", 1)
    same(original.translate((46,15,0)), old.intersect(window))
    mark = cq.Workplane("XY", origin=(30,-9,0)).circle(1.6).extrude(5).val()
    same(split.translate((24,15,0)), clean.intersect(window).cut(mark))
    phone = fit.body("phone").rotate((0,0,0), (0,1,0), 180)
    for y in (.4,10.4,28.95):
        # Move just one contact land. Determine rigid onset and location,
        # without inferring how the elastic skin transmits the motion.
        land = clean.intersect(box((39.8,y,7.2), (2.5,4,2)))
        assert abs(land.distance(phone)-.22) < .001
        fit.clear(land.translate((-.20,0,0)), phone)
        contact = land.translate((-.26,0,0)).intersect(phone)
        assert contact.Volume() > .01
        assert contact.cut(box((38.75,y,7.2),(1,4.1,3))).Volume() < 1e-6
    rib = clean.intersect(box((39.8,5.4,7.2),(2.5,1,2)))
    assert abs(rib.distance(phone)-.32) < .001
    for y in (3.6,7.2):
        assert not clean.isInside((39.5,y,7.2))
        assert clean.isInside((39.6,y,7.2))


def limits():

    upright = grip.folded(body("hoop"), 90)
    old = grip.folded(fit.body("hoop"), 90)
    # Ø32 would require squeezing the arms. V4's hoop cannot thread this seat.
    for part, radius in ((upright,16), (old,16.8)):
        assert part.cut(interface.disk(radius,-1,42).val()).Volume() > .01
    # Finger cylinder passes through the open hoop above the hinge.
    gauge = cq.Workplane("XZ", origin=(0,10,21.4)).circle(11.9).extrude(20).val()
    fit.clear(gauge, upright)
    fit.clear(gauge, body("carrier"))
    # Recovered planar area relative to the actual V4 faces.
    def area(get):
        def flat(part):
            return max((f for f in part.Faces() if f.geomType()=="PLANE"
                        and abs(f.Center().z+1.4)<.0001), key=lambda f:f.Area())
        return flat(get("case")).intersect(flat(get("carrier"))).Area()
    assert abs(area(fit.body)-2856.40)<.01
    assert abs(area(body)-3012.54)<.01
