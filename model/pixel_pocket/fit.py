"""Backed assembly at rest, under pull and during the fold, mm.

These are kinematic checks. The TPU deformations, contact force, wear
and creep have to be tested separately. The reference phone is nominal.
"""

from math import cos, radians, tan

from model.pixel_grip.openings import openings
from model.pixel_pocket import cover as c, pivot as p
from model.pixel_pocket.review import parts


def install(obj, depth=0):
    return obj.translate((0, p.Y, depth))


def fold(objects):
    carrier = objects["disk"]
    print("Angle · ring to carrier · inside and outside Z · bow clearance")
    for degrees in (p.FLAT, 8, 16, 24, p.PARK, 48, 62, p.UP, 76):
        angle = radians(degrees)
        loop = p.roll(objects["band"], degrees).val()
        bb = loop.BoundingBox()
        # A family of admissible bowed shapes, with room for contact at
        # the near edge of a leg. No solved reaction or bend distribution.
        arm = p.SPRING_Y - p.HINGE - p.SPRING_W/2
        height = p.HEIGHT + (p.RELIEF-p.HEIGHT)/cos(angle) + arm*tan(angle)
        bow = objects["bow"] if degrees >= p.PARK else p.spring(height-p.SPRING_T-.06)
        base = loop.distance(carrier.val())
        clear = loop.distance(bow.val())
        print(f"{degrees:g}° · {base:.3f} · {bb.zmin:.3f} to {bb.zmax:.3f} · {clear:.3f}",
              flush=True)
        assert base > 0 and bb.zmin > 0 and clear > 0
        assert carrier.val().distance(bow.val()) > 0
        if degrees == p.FLAT:
            assert bb.zmax < p.DECK
    # Deliberately test just beyond the stop, including displaced axle.
    for angle, play in ((78, (0,0,0)), (85, (0,p.CHANNEL-p.AXLE,.10))):
        loop = p.roll(objects["band"], angle).translate(play)
        hits = loop.val().intersect(carrier.val()).Solids()
        print(f"{angle}° · interference at", [round(h.Center().x, 2) for h in hits])
        assert len(hits) == 2 and all(abs(h.Center().x) > p.INNER for h in hits)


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
    openings(c.old.invert(objects["shell"]).val())


if __name__ == "__main__":
    objects = parts()
    assembly(objects)
    fold(objects)
