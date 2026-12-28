"""Measure lug footprints and try to reach the stops with the key off-centre.

Distances are in mm. Positive Z toward the hand. These are individual
positions in the available play, not a model of where the hand drives it.
"""

from math import cos, radians, sin

from model.pixel_grip import jacket as j
from model.pixel_grip import joint as g


def bearing(wheel, socket):
    def flats(body):
        return [
            f
            for f in body.Faces()
            if f.geomType() == "PLANE"
            and abs(f.Center().z + g.SEAT) < 1e-5
            and abs(f.normalAt().z) > 0.999
        ]

    ledges = flats(socket)
    areas = [sum(f.intersect(h).Area() for h in ledges) for f in flats(wheel)]
    assert len(ledges) == len(areas) == 4
    return areas


def shift(body, deg, x, y):
    # Reuse the same lateral errors relative to the pilot key. The first
    # version clocked the receiving windows at 70 degrees.
    t = radians(g.MOUNT - 70)
    return g.rotate(body, deg).translate((x * cos(t) - y * sin(t), x * sin(t) + y * cos(t), 0))


def release(socket, key, wheel, x, y, yaw, dx=0, dy=0, delta=0, *, wide=False):
    pilot = shift(key, yaw, x + dx, y + dy)
    actuated = shift(wheel, yaw + delta + g.TURN, x, y)
    # First check that this combination could exist without the lugs.
    assert pilot.distance(socket) > 0.01
    assert pilot.distance(actuated) > 1e-5 or pilot.intersect(actuated).Volume() < 1e-6
    pressed = g.move(actuated, -0.96)
    overlap = pressed.intersect(socket).Volume()
    gap = actuated.distance(socket)
    print("Release", x, y, yaw, "pressed overlap, drawn gap", overlap, gap, flush=True)
    if wide and x:
        assert overlap > 4
    elif wide:
        assert 0 < gap < 0.05
    else:
        assert overlap < 1e-5 and pressed.distance(socket) > 0.03
        assert min(gap, g.move(actuated, 1.1).distance(socket)) > 0.04


def check():
    socket = g.receiver().val()
    pocket = j.invert(j.sample()).val()
    # With two flats the receiver sat flush upside down. Try all four
    # quarter-turns from inside, centred on the opening.
    for a in range(0, 360, 90):
        v = g.rotate(socket, a).intersect(pocket).Volume()
        print("Insert", a, "overlap", v, flush=True)
        assert v > 20 if a else v < 1e-6
    key = g.move(g.stator(), -g.LOCK).val()
    for arc in (30, g.ARC):
        wide = arc == 30
        wheel = g.move(g.dial(arc=arc), -g.LOCK).val()
        faces = bearing(wheel, socket)
        print("Degrees, seated areas, total", arc, faces, sum(faces), flush=True)
        assert min(faces) > 40 and sum(faces) > 170
        release(socket, key, wheel, 0, 0, 1.45, wide=wide)
        release(socket, key, wheel, 0.095, 0.260, 2.18, wide=wide)
        if wide:
            continue
        release(socket, key, wheel, 0.142, 0.320, 1.77, -0.294, -0.17, 0.92)
        # Try the other end stop under a pull.
        lock = shift(wheel, -2.18, -0.095, -0.26)
        for part in (shift(key, -2.18, -0.095, -0.26), lock):
            assert g.move(part, -0.96).distance(socket) > 0.03
            assert part.intersect(socket).Volume() < 1e-6
        offset = bearing(lock, socket)
        print("Offset seated areas", offset)
        assert min(offset) > 39
        assert g.move(lock, 0.3).intersect(socket).Volume() > 40


if __name__ == "__main__":
    check()
