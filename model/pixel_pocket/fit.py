"""Backed assembly at rest, under pull and during the fold, mm.

These are kinematic checks. The TPU deformations, contact force, wear
and creep have to be tested separately. The reference phone is nominal.
"""

from math import asin, atan2, cos, degrees, hypot, radians, sin

from assembly_geometry import PairRequirement, check_pair
from model.pixel_grip.openings import openings
from model.pixel_pocket import cover as c, pivot as p
from model.pixel_pocket.review import parts

PIN_RUN = 68.
PIN_FIT = PairRequirement('Straight filament through the carrier and ring', min_gap_mm=.2)


def pin_path(carrier, band):
    # A straight cylinder advancing along its own axis sweeps one longer
    # cylinder. This covers the *whole* feed and depends on a straight pin.
    swept = p.rod(p.PIN, p.LENGTH + PIN_RUN).translate((PIN_RUN/2, 0, 0))
    for name, part in [('carrier', carrier), ('ring', band)]:
        gap = check_pair(swept, part, PIN_FIT, first='swept pin', second=name).require_passed()
        print(f'Pin travel · minimum gap to {name} {gap.gap_mm:.4f} mm')


def install(obj, depth=0):
    return obj.translate((0, p.Y, depth))


def drive(fold):
    # The low edge of the rectangular support carries the entire plate.
    # Rotate its upper toe into the ring frame and put it on the underside.
    angle = radians(fold)
    toe = p.DECK - p.WALL
    arm, height = p.FULCRUM - p.TOE, toe - p.FLOOR
    reach = (p.FULCRUM-p.HINGE)*sin(angle) + (p.HEIGHT-p.FLOOR)*cos(angle)
    return degrees(asin((reach + toe - p.HEIGHT)/hypot(arm, height))
                   - atan2(height, arm)) - fold


def lever(objects):
    body, foot, plate = (objects[n].val() for n in ("disk", "foot", "rocker"))
    # Install from the phone side with the ring and pin already in place.
    for depth in (6, 2, 1, .2, 0):
        for part in (plate, foot):
            slide = part.translate((0, 0, -depth))
            assert slide.distance(body) > .2
            if depth:
                assert slide.distance(objects["band"].val()) > .05
        if depth:
            assert foot.translate((0, 0, -depth)).distance(plate) > 0
    # The lower edge of the 45 degree nose lands on the backed shield.
    limit = degrees(asin(p.FLOOR / (p.STOP-p.FULCRUM)))
    lo, hi = 0, 40
    for _ in range(40):
        mid = (lo+hi)/2
        if drive(mid) < limit:
            lo = mid
        else:
            hi = mid
    for angle in (0, 1, 5, 10, 15, 20, 25, 28, lo):
        tilt = drive(angle)
        part = p.depress(objects["rocker"], tilt).val()
        ring = p.roll(objects["band"], angle).val()
        assert part.distance(ring) < .001 and part.distance(foot) < .001
        assert part.intersect(ring).Volume() < 1e-5
        assert part.intersect(foot).Volume() < 1e-5
        assert part.distance(body) > .15
        z = part.BoundingBox().zmin
        assert z > -.0001
        print(f"Drive {tilt:.4f}° · loop {angle:.4f}° · clearance to shield {z:.4f}", flush=True)
    assert abs(z) < .0001
    # Each ear must be trapped behind the rim, even when the ring is up.
    for part in (foot, plate):
        assert part.translate((0, 0, 1)).intersect(body).Volume() > 0
        for sign in (-1, 1):
            assert part.translate((0, .20*sign, 0)).distance(body) > 0
            assert part.translate((0, .65*sign, 0)).intersect(body).Volume() > 0
    print("Both sets of ears located", flush=True)


def fold(objects):
    carrier, pin = (objects[n].val() for n in ("disk", "pin"))
    band = objects["band"]
    for depth in (5, 2, .5, .15):
        assert p.shift(band, depth).val().distance(carrier) > 0
    pin_path(carrier, band)
    print("Fold · gap to carrier · bottom over shield · top over case")
    for degrees in (0, 1, 5, 10, 20, 35, 45, 60, 75, 85, 90, 95, 100, 103, 105, 110, 112):
        loop = p.roll(band, degrees).val()
        base = carrier.distance(loop)
        bounds = loop.BoundingBox()
        z = bounds.zmax + p.SHEET - p.BACK
        cut = loop.intersect(carrier).Volume() if base < 1e-5 else 0
        print(f"{degrees:g}° · {base:.3f} · {bounds.zmin:.3f} · {z:.3f} · {cut:.5f} mm³", flush=True)
        assert bounds.zmin > 0
        assert loop.distance(pin) > .2
        assert loop.distance(objects["foot"].val()) > .2
        if degrees:
            assert loop.distance(objects["rocker"].val()) > 0
        if degrees <= 105:
            assert cut < 1e-5
    for angle in (-2, 112):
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
