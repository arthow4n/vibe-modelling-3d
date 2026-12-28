"""Backed assembly at rest, under pull and during the fold, mm.

These are kinematic checks. The TPU deformations, contact force, wear
and creep have to be tested separately. The reference phone is nominal.
"""

from math import asin, atan2, degrees, hypot, radians, sin

from model.pixel_grip.openings import openings
from model.pixel_pocket import cover as c, pivot as p
from model.pixel_pocket.review import parts


def install(obj, depth=0):
    return obj.translate((0, p.Y, depth))


def drive(fold):
    # Rotate the upper end of each arm into the ring frame. It bears on
    # the flat underside, 0.30 below the hinge. Only use before handoff.
    drop = p.HEIGHT - (p.DECK-p.WALL)
    arm = p.FULCRUM-p.TOE
    lift = (p.FULCRUM-p.HINGE)*sin(radians(fold))-drop
    return degrees(asin(lift/hypot(arm,drop)) + atan2(drop,arm))-fold


def lever(objects):
    body, rod, arms = (objects[n] for n in ("disk", "axle", "rocker"))
    for up in (10, 4, .5, .15):
        assert p.shift(arms, up).val().distance(body.val()) > 0
    for start in (40, 29, 15, 7, 0):
        slide = rod.val().translate((start, 0, 0))
        assert min(slide.distance(part.val()) for part in (body, arms)) > .2
    for angle in (0, 1, 2.5, 5, 10, 15, 20, 25, 27, 30, 35, 40):
        tilt = drive(angle)
        part = p.depress(arms, tilt).val()
        ring = p.roll(objects["band"], angle).val()
        # Check both active contact and absence of interpenetration.
        assert part.distance(ring) < .001
        assert part.intersect(ring).Volume() < 1e-5
        assert part.intersect(body.val()).Volume() < 1e-5
        assert part.distance(rod.val()) > .2
        assert part.BoundingBox().zmin > 0
        print(f"Drive {tilt:.3f}° · loop {angle:g}° · back gap {part.BoundingBox().zmin:.3f}", flush=True)
    # The upper contact line can drift as a loose pin settles.
    tip = ((p.LAND+p.FIT)**2-(p.FULCRUM+p.PIN)**2)**.5
    print("Rocker drift, opposite engagement", tip-p.SHORT/2, p.SHORT-tip-p.SPAN-p.GAP)


def fold(objects):
    carrier, pin = (objects[n].val() for n in ("disk", "pin"))
    band = objects["band"]
    for depth in (5, 2, .5, .15):
        assert p.shift(band, depth).val().distance(carrier) > 0
    for start in (60, 45, 37, 22, 8, 0):
        rod = pin.translate((start, 0, 0))
        assert min(rod.distance(part) for part in (band.val(), carrier)) > .2
    print("Fold · gap to carrier · bottom over shield · top over case")
    for degrees in (0, 1, 5, 10, 20, 35, 45, 60, 75, 85, 90, 95, 100, 103, 105, 110):
        loop = p.roll(band, degrees).val()
        base = carrier.distance(loop)
        bounds = loop.BoundingBox()
        z = bounds.zmax + p.SHEET - p.BACK
        cut = loop.intersect(carrier).Volume() if base < 1e-5 else 0
        print(f"{degrees:g}° · {base:.3f} · {bounds.zmin:.3f} · {z:.3f} · {cut:.5f} mm³", flush=True)
        assert bounds.zmin > 0
        assert loop.distance(pin) > .2
        if degrees <= 105:
            assert cut < 1e-5
    for angle in (-2, 110):
        stop = carrier if angle > 0 else objects['rocker'].val()
        contacts = p.roll(band, angle).val().intersect(stop).Solids()
        print(f"{angle}° · stops at", [tuple(round(c, 2) for c in h.Center().toTuple()) for h in contacts])
        assert contacts
    # Max axial travel to a rigid mouth. The real mouth is flexible.
    tip = ((p.LAND+p.FIT)**2-(abs(p.HINGE)+p.PIN)**2)**.5
    print("Axial drift, opposite engagement", tip-p.LENGTH/2, p.LENGTH-tip-p.OUTER-p.GAP)


def assembly(objects):
    case, guard, phone = (objects[n].val() for n in ("shell", "guard", "phone"))
    sheet = install(objects["sheet"], -p.BACK).val()
    assert case.intersect(phone).Volume() < 1e-5
    print("Camera guard to phone", guard.distance(phone))
    assert guard.distance(phone) > 0 and case.intersect(sheet).Volume() < 1e-5
    print("Phone clearance at moving parts, headroom behind shoulder", p.SHEET, p.FLOAT)
    print("Radial capture, ignoring rounded corners", p.RIM - p.LAND - p.FIT)
    # The bearing and flange are circular. Their rotation does not alter
    # these contacts. The three pad interferences are intentional.
    for up in (0, p.FLOAT):
        disk = install(objects["disk"], p.SHEET-p.BACK+up).val()
        cuts = disk.intersect(case).Solids()
        print(f"Lift {up:.2f} · pad overlaps mm³", [round(s.Volume(), 3) for s in cuts])
        assert len(cuts) == len(c.PADS)
        for hit in cuts:
            assert (hit.Center().x**2+(hit.Center().y-p.Y)**2)**.5 > p.RIM-c.BRAKE-.01
        assert disk.distance(phone) > .3
    openings(p.shift(c.old.invert(objects["shell"]), c.old.g.REAR-p.BACK).val())


if __name__ == "__main__":
    objects = parts()
    assembly(objects)
    fold(objects)
    lever(objects)
