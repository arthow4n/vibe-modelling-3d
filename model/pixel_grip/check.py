"""Reopen the bed layouts, remove only the intended ties and exercise the grip.

Millimetres in rear view unless identified as bed coordinates. Ideal rigid
parts. This cannot free a drooping bridge or bend a real TPU lip.
"""

from itertools import combinations
from math import hypot
from pathlib import Path

import cadquery as cq

from model.pixel_grip import jacket as j
from model.pixel_grip import joint as g
from model.pixel_grip.openings import openings
from model.pixel_grip.registration import bearing
from model.pixel_grip.stop import fold


def bed(name):
    parts = cq.importers.importStep(str(Path(__file__).with_name(name + ".step"))).solids().vals()
    assert all(p.isValid() and abs(p.BoundingBox().zmin) < 1e-5 for p in parts)
    return parts


def shoe(part):
    # A straight pull towards -Z has no undercut. At every XY position
    # a shoe can only move through its own footprint or below the bed.
    for face in part.Faces():
        if face.geomType() == "PLANE":
            if face.normalAt().z < -1e-6:
                assert face.BoundingBox().zmax < 1e-5
        else:
            assert face.geomType() == "CYLINDER"
            assert abs(face._geomAdaptor().Axis().Direction().Z()) > 0.99999


def clear(a, b):
    volume = a.intersect(b).Volume()
    assert volume < 1e-5, volume


def release(hinge, fixed, dial):
    """Cut just three one-layer ties on each tab, then follow its exit.

    Conservative blocks sweep from the notch side. Rocking is a separate
    rigid clearance check on loose waste. It cannot predict fracture.
    """
    cuts = [
        g.slab(6.76, 8.04, -3.60, 6.50, 4.40, 4.60),
        g.slab(6.76, 8.04, 3.40, 6.50, 6.20, 6.40),
    ]
    removed = hinge.intersect(
        cq.Compound.makeCompound([p.val() for c in cuts for p in (c, c.mirror("YZ"))])
    )
    assert len(removed.Solids()) == 6
    expect = (0.52 * 2.90 + 1.08 * 0.94 + 0.63 * 1.10) * 0.20
    assert abs(removed.Volume() - 2 * expect) < 1e-5
    rest = hinge.cut(removed).Solids()
    assert len(rest) == 4
    left, first, second, right = sorted(rest, key=lambda p: p.Center().x)
    rotor, loop = sorted((first, second), key=lambda p: p.Center().z)
    assert abs(hinge.Volume() - sum(p.Volume() for p in rest) - 2 * expect) < 1e-4
    assert abs(rotor.Volume() - g.rotor().val().Volume()) < 1e-4
    assert abs(loop.Volume() - g.hoop().val().Volume()) < 1e-4
    for side, tab, other in [(-1, left, right), (1, right, left)]:
        x = side * g.WEB
        a, b = x - 0.52, x + 0.52
        rail = g.slab(a, b, -8.20, 6.45, 4.60, 6.20)
        head = (
            cq.Workplane("YZ", origin=(a, 0, 0))
            .polyline(
                [
                    (-8.20, 4.60),
                    (1.72, 4.60),
                    (1.72, 13.80),
                    (-10.56, 13.80),
                    (-10.56, 7.56),
                    (-8.20, 5.20),
                ]
            )
            .close()
            .extrude(1.04)
        )
        slide = rail.union(head).val()
        lift = g.slab(a, b, -10.56, 1.85, 4.60, 48).val()
        grip = g.slab(a - 3.1, b + 3.1, -40, 0, 8.0, 12.55).val()
        out = tab.translate((0, -4.60, 0))
        assert tab.cut(slide).Volume() < 1e-5
        assert out.cut(slide).Volume() < 1e-5
        assert out.cut(lift).Volume() < 1e-5
        rest = cq.Compound.makeCompound([rotor, loop, fixed, dial, other])
        spaces = [v.distance(rest) for v in (slide, lift, grip)]
        print("Tab", side, "slide, lift, jaw clearance", spaces, flush=True)
        assert min(spaces) > 0.19 and spaces[2] > 0.69
        for direction in [-1, 1]:
            roll = tab.rotate((x, 0, 5.4), (x, 1, 5.4), direction * side * 8)
            if direction < 0:
                assert roll.intersect(rotor).Volume() > 1e-5
            else:
                assert roll.distance(rest) > 0.12
    return rotor, loop


def separate():
    parts = bed("grip_trial")
    assert len(parts) == 9
    # Reuse expensive exact bounds. Skip only pairs already separated
    # by more than the required 0.19 mm in the Y direction.
    boxes = [p.BoundingBox() for p in parts]
    for (a, aa), (b, bb) in combinations(zip(parts, boxes), 2):
        if min(aa.ymax, bb.ymax) + 0.19 >= max(aa.ymin, bb.ymin):
            assert a.distance(b) > 0.19
    hinge, fixed, dial, rim, floor, *loose = parts
    for pad in loose:
        shoe(pad)
    hinge = hinge.translate((0, -36, 0))
    rotor, loop = release(hinge, fixed.translate((0, -36, 0)), dial.translate((0, -36, 0)))
    low = g.disk(35, 1.4, 1.6).cut(g.disk(25, 1.3, 1.7)).val()
    high = g.disk(18.7, 3.2, 3.4).cut(g.disk(17.25, 3.1, 3.5)).val()
    moving = []
    pads = []
    for group, ties in ((fixed, high), (dial, low)):
        body, a, b = sorted(
            group.translate((0, -36, 0)).cut(ties).Solids(), key=lambda s: -s.Volume()
        )
        offcuts = group.translate((0, -36, 0)).intersect(ties).Solids()
        assert len(offcuts) == 2
        assert all(abs(n.Volume() - 0.59 * 0.74 * 0.2) < 1e-5 for n in offcuts)
        moving.append(body)
        for p in (a, b):
            shoe(p)
            pads.append(p)
    for pad in pads:
        for part in moving:
            assert pad.distance(part) > 0.19
    stator, control = moving
    grip = [rotor, loop, stator, g.rotate(control, -g.TURN / 2)]
    assert all(p.isValid() for p in grip)
    centre = grip[-1].Center()
    offset = hypot(centre.x, centre.y)
    assert offset < 1.7
    print("Release centre of mass offset", offset, flush=True)
    print(
        "Two handles, four rim ties, eight clear shoes",
        [round(p.Volume(), 2) for p in grip],
        flush=True,
    )
    return (*grip, j.invert(rim.translate((34, 32, 0))), floor.translate((-34, 32, -g.REAR)))


def seated(rim, floor):
    # Install both hard parts from the inside before the phone goes in.
    raw, loose = bed("pixel_case")
    openings(raw)
    body = j.invert(raw)
    trim = loose.translate((0, j.shell.BAR_Y - 106, -j.TRIM_FOOT))
    phone = g.move(cq.importers.importStep(str(j.shell.PHONE)).val(), -g.REAR - j.shell.D)
    for a, b in combinations([body, trim, phone, rim, floor], 2):
        clear(a, b)
    print(
        "Camera rim, screen rise, lens surround to phone",
        trim.BoundingBox().zmax,
        phone.BoundingBox().zmin - body.BoundingBox().zmin,
        trim.distance(phone),
        flush=True,
    )
    assert trim.BoundingBox().zmax - phone.BoundingBox().zmax > 0.99
    assert phone.BoundingBox().zmin - body.BoundingBox().zmin > 1.49
    assert trim.distance(phone) > 0.45
    assert abs(floor.BoundingBox().zmin + g.REAR) < 1e-5
    (trial,) = bed("seat_trial")
    seat = j.invert(trial)
    for shell in (body, seat):
        for z in (-3, -1, -0.15, 0):
            clear(shell, g.move(rim, z))
        assert g.move(rim, 0.15).intersect(shell).Volume() > 40
        clear(shell, floor)
    clear(rim, floor)
    assert g.move(floor, 0.15).intersect(rim).Volume() > 10
    print("Socket seated in both TPU prints", flush=True)
    return trim


def hinge(base, loop, key, dial, trim):
    # PETG bed coordinates except trim. Require a continuous pin inside
    # two complete bearing rings on the parts left after clipping.
    z = 8.25

    def axle(x):
        return cq.Workplane("YZ", origin=(x, g.OFFSET, z))

    core = axle(-8.6).circle(1.8).extrude(17.2).val()
    assert core.cut(loop).Volume() < 1e-5
    for x in (-4.35, 4.35):
        eye = axle(x - 1.6).circle(3.64).circle(2.74).extrude(3.2).val()
        assert eye.cut(base).Volume() < 1e-5
    gauge = cq.Workplane("XZ", origin=(0, 12, z + g.grip.ARM)).circle(11.9).extrude(20).val()
    assert gauge.distance(loop) > 0.09 and gauge.distance(base) > 0.58
    for x in (-0.48, 0.48):
        assert loop.translate((x, 0, 0)).intersect(base).Volume() > 1
    for angle in range(-80, 81, 10):
        assert fold(loop, angle).distance(base) > 0.05
    for angle, rise in ((74.32, -0.327), (81, 0), (87.59, 0.327)):
        for sign in (-1, 1):
            gap = fold(loop, sign * angle, rise).distance(base)
            assert 0 < gap < 0.01

    # A body of revolution containing the entire swivel clears both
    # adjacent parts, regardless of the relative angle of the dial.
    sweep = g.revolved(
        [
            (0, -0.01),
            (10.35, -0.01),
            (10.35, 0.24),
            (8.57, 2.02),
            (8.57, 2.37),
            (10.35, 4.15),
            (10.35, 4.4),
            (11.41, 5.46),
            (11.41, 12.46),
            (0, 12.46),
        ]
    ).val()
    assert base.cut(sweep).Volume() < 1e-5
    assert sweep.distance(key) > 0.30 and sweep.distance(dial) > 2
    # Above the pin centre |y| bounds the drop in a fold up to 90°.
    # Below it use the radius. Rotation around Z cannot change height.
    above = g.slab(-18, 18, g.OFFSET - 2.56, g.OFFSET + 2.56, z, 46).val()
    cylinder = axle(-18).circle(2.56).extrude(36).val()
    assert loop.cut(above, cylinder).Volume() < 1e-5
    low = z - 0.327 - 2.56
    assert low > max(dial.BoundingBox().zmax, key.BoundingBox().zmax) + 0.16
    assert low - g.RUN > trim.BoundingBox().zmax + 0.8
    print("Centred swivel clears a full turn. Band Z bound", low, flush=True)


def turn(carrier, key, dial, rim, floor):
    # The insert is printed upside down. Work in installed coordinates.
    wheel = g.move(dial, -g.LOCK)
    fixed = g.move(key, -g.LOCK)
    areas = bearing(wheel, rim)
    assert min(areas) > 40 and sum(areas) > 170
    print("Four seated areas", areas, flush=True)
    for a in range(0, 41, 4):
        item = g.rotate(wheel, a)
        clear(g.move(item, -1), rim)
        assert g.move(item, -0.82).distance(rim) > 0.17
        clear(item, fixed)
        if a not in (0, 40):
            assert item.distance(fixed) > 0.29
        assert g.move(item, -1).distance(floor) > 0.18
    clear(fixed, rim)
    exposed = g.rotate(wheel, 40)
    for p in (fixed, exposed):
        for z in (-1, -0.82, -0.4, 0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.0):
            clear(g.move(p, z), rim)
    for p in (dial, key, carrier):
        assert g.move(p, -g.RUN).distance(floor) > 0.19
    for p in (wheel, fixed):
        assert g.move(p, -1.05).intersect(rim).Volume() > 4
    for a in (-1, 41):
        assert g.rotate(wheel, a).intersect(fixed).Volume() > 0.01
    for a in (5.25, 8, 15, 28, 34):
        item = g.rotate(wheel, a)
        for z in (0.3, 0, -0.4, -0.58):
            assert g.move(item, z).intersect(rim).Volume() > 0.02
        clear(g.move(item, -0.61), rim)
    for a in (0, 4.6):
        assert g.rotate(g.move(wheel, 0.3), a).intersect(rim).Volume() > 54
    for a in (35.4, 36, 39, 40):
        clear(g.rotate(g.move(wheel, 0.3), a), rim)
    for z in (-0.6, 0.6):
        assert g.move(carrier, z).intersect(key).Volume() > 11
        assert g.move(key, z).intersect(dial).Volume() > 16
    print("Straight press, turn, lift, obstruction and axial capture samples passed")


if __name__ == "__main__":
    base, ring, key, wheel, socket, disc = separate()
    surround = seated(socket, disc)
    hinge(base, ring, key, wheel, surround)
    turn(base, key, wheel, socket, disc)
