"""Backed assembly at rest, under pull and during the fold, mm.

These are kinematic checks. The TPU deformations, contact force, wear
and creep have to be tested separately. The reference phone is nominal.
"""

from math import radians, sin, cos

from model.pixel_grip.openings import openings
from model.pixel_pocket import cover as c, pivot as p
from model.pixel_pocket.review import parts


def install(obj, depth=0):
    return obj.translate((0, p.Y, depth))


def fold(objects):
    carrier, shoe = (objects[n].val() for n in ("disk", "shoe"))
    band = objects["band"]
    # U first, through the front face. The underside is still open.
    for depth in (-8.8, -6, -3, 0):
        d = p.shift(band, depth).val().distance(carrier)
        print(f"Feed loop at {depth:g} · carrier clearance {d:.3f}")
        assert d > 0
    for depth in (-8, -4, -1, 0):
        key = shoe.translate((0, 0, depth))
        d = min(key.distance(part) for part in (carrier, p.roll(band, 24).val()))
        print(f"Feed key at {depth:g} · minimum clearance {d:.3f}")
        assert d > 0

    print("Fold · carrier clearance · key clearance · top above case")
    for degrees in (p.PARK, 8, 15, 25, 45, 60, p.UP, p.STOP):
        loop = p.roll(band, degrees).val()
        base, foot = (part.distance(loop) for part in (carrier, shoe))
        z = loop.BoundingBox().zmax + p.SHEET - p.BACK
        print(f"{degrees:g}° · {base:.3f} · {foot:.3f} · {z:.3f}", flush=True)
        for part, gap, limit in [(carrier, base, p.STOP), (shoe, foot, p.PARK)]:
            if degrees == limit:
                assert gap < 1e-5 and loop.intersect(part).Volume() < 1e-5
            else:
                assert gap > 0
    for angle, play, solid in ((2, (0,0,0), shoe), (80, (0,0,0), carrier),
                              (85, (0,p.CHANNEL-p.AXLE,.15), carrier)):
        loop = p.roll(band, angle).translate(play)
        hits = loop.val().intersect(solid).Solids()
        print(f"{angle}° · interference at", [round(h.Center().x, 2) for h in hits])
        assert len(hits) == 2 and all(abs(h.Center().x) > p.INNER for h in hits)
    a = radians(p.PARK)
    gap = p.HEIGHT + p.SHEET - p.BACK + (p.TOP-p.WALL)*cos(a) + (p.ARC+p.INNER+1.75)*sin(a)
    print(f"Centreline under crown at inner underside tangent {gap:.3f}")

    # Pushing down at the free end can lever the axle up to the roof.
    # Put the upper corner of the flattened pin 0.001 below it. With
    # no lateral play these two poses bracket first contact on the feet.
    for angle in (4.2, 4.4):
        a = radians(angle)
        height = p.TOP*cos(a) + (p.AXLE**2-p.TOP**2)**.5*sin(a)
        rise = p.ROOF - p.HEIGHT - height - .001
        loop = p.shift(p.roll(band, angle), rise).val()
        cut = loop.intersect(shoe).Volume()
        gap = p.HEIGHT + p.SHEET - p.BACK + rise + (p.TOP-p.WALL)*cos(a)
        gap += (p.ARC+p.INNER+1.75)*sin(a)
        print(f"Press {angle}° · pin up {rise:.3f} · cut {cut:.5f} mm³ · under arc {gap:.3f}")
        assert loop.distance(carrier) > .0005
        assert cut > 1e-6 if angle == 4.2 else loop.distance(shoe) > .02
    for angle in (p.PARK, 35, p.UP):
        sideways = p.roll(band, angle).translate((.35, 0, 0))
        assert sideways.val().distance(carrier) < 1e-5


def assembly(objects):
    case, guard, phone = (objects[n].val() for n in ("shell", "guard", "phone"))
    sheet = install(objects["sheet"], -p.BACK).val()
    assert case.intersect(phone).Volume() < 1e-5
    print("Camera guard to phone", guard.distance(phone))
    assert guard.distance(phone) > 0 and case.distance(sheet) > 0
    print("Phone clearance at moving parts, headroom behind shoulder", p.SHEET, p.FLOAT)
    print("Radial capture, ignoring rounded corners", p.RIM-p.LAND-p.FIT)
    # The bearing and flange are circular. Their rotation does not alter
    # these contacts. The three pad interferences are intentional.
    for up in (0, p.FLOAT):
        disk = install(objects["disk"], p.SHEET-p.BACK+up).val()
        cuts = disk.intersect(case).Solids()
        print(f"Lift {up:.2f} · pad overlaps mm³", [round(s.Volume(), 3) for s in cuts])
        assert len(cuts) == len(c.PADS)
        for hit in cuts:
            assert (hit.Center().x**2+(hit.Center().y-p.Y)**2)**.5 < p.LAND
        assert disk.distance(phone) > .3
    openings(p.shift(c.old.invert(objects["shell"]), c.old.g.REAR-p.BACK).val())


if __name__ == "__main__":
    objects = parts()
    assembly(objects)
    fold(objects)
