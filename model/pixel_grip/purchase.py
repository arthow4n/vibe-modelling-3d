"""Can the push start a lift and sustain a turn? Quasistatic sensitivity, mm.

The ball is a local curvature and a way to ask which face it meets first.
It does not replace the two whole hands in hands.mjs. No measured friction,
force, printed shape or compliant fingertip is available.
"""

from math import atan2, cos, degrees, hypot, radians, sin, sqrt

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from scipy.optimize import brentq

from model.pixel_grip import joint as g
from model.pixel_grip.stop import fold


def drive(
    mu, *, r=22.3, guide=16.0, zg=-1.05, extra=0.0, track=25.42, height=1.75, sector=g.PADDLE
):
    """Tangential force per unit downward force. x radial, y tangential.

    Fully pressed rim on a circle at Z=-1.8. The sum of sliding tractions
    depends only on the pressure centroid x,y. Take moments about the guide
    centre. Its horizontal reaction is a normal N plus perpendicular mu*N.
    The centre of pressure must lie over the supported arc. A nonnegative
    solution permits balance but cannot exclude rocking or multiple jams.
    """
    dz = height - zg
    a = mu * (-g.DOOR - zg) / track

    def residual(t, details=False):
        x = (r + a * dz * t) / (1 + a * a)
        y = (t * dz - a * r) / (1 + a * a)
        reaction = hypot(-mu * y / track, mu * x / track - t) / hypot(1, mu)
        if details:
            # Keep the more demanding sector bound even though the
            # present runner continues around the other side.
            # Exclude 2.5° at either end for fillets. A point inside
            # the circle but behind the chord requires negative pressure.
            lo, hi = sector
            mid = (lo + hi) / 2
            chord = track * cos(radians((hi - lo) / 2 - 2.5))
            theta = 16 + degrees(atan2(y, x))
            radius = hypot(x, y)
            margin = min(
                radius * cos(radians(-90 + sign * theta - mid)) - chord for sign in (-1, 1)
            )
            return t, radius, reaction, margin
        return t * r - (mu * track + mu * reaction * guide + extra)

    return residual(brentq(residual, 0, 8), True)


def dial_edge(radius, standoff, sign=1, r=22.3, height=1.80):
    """Centre of a rigid pad tangent to the rounded leading face at full press."""
    fillet = 0.42
    u = 1 - (height - standoff) / (radius + fillet)
    v = sqrt(1 - u**2)
    d = sign * ((radius + fillet) * v - fillet)
    a = radians(-90 + sign * 16)
    return (r * cos(a) + d * sin(a), r * sin(a) - d * cos(a), radius + standoff), v / u


def lower_corner(loop, press, radius, standoff=0.35):
    """Slide towards the hinge, just above the back. First contact on centreline."""
    axis = 5.85 + 0.327 - press
    z = radius + standoff

    def dist(y):
        p = cq.Vertex.makeVertex(0, y, z)
        return BRepExtrema_DistShapeShape(p.wrapped, loop.wrapped)

    y = brentq(lambda y: dist(y).Value() - radius, -58, -30)
    p = dist(y).PointOnShape2(1)
    u, v = (p.Y() - y) / radius, (p.Z() - z) / radius
    # Positive opens. The second arm is available only through friction.
    normal = (g.OFFSET - p.Y()) * v + (p.Z() - axis) * u
    tangent = (g.OFFSET - p.Y()) * u - (p.Z() - axis) * v
    return degrees(atan2(v, u)), normal, tangent


def full_press():
    dial = g.move(g.dial(), -g.RUN).val()
    fixed = cq.Compound.makeCompound(
        [g.receiver().val()] + [g.move(s, -g.RUN).val() for s in (g.rotor(), g.hoop(), g.stator())]
    )
    for radius in (6, 7.5, 9.5):
        for standoff in (0.1, 0.6, 1.0):
            others = []
            for sign in (-1, 1):
                (x, y, z), ratio = dial_edge(radius, standoff, sign)
                ball = cq.Vertex.makeVertex(x, y, z)
                # Tangency from the equation is useless if a different
                # part of the dial obstructs the fingertip first.
                assert abs(ball.distance(dial) - radius) < 0.001
                for a in range(0, g.TURN + 1, 4):
                    others.append(g.rotate(ball, a).distance(fixed) - radius)
            print("Pad R, stand-off, drive ratio, other gap", radius, standoff, ratio, min(others))
            assert min(others) > 0.01


def run():
    for mu in (0.18, 0.28, 0.35, 0.40, 0.50, 0.60):
        tests = [
            drive(mu, guide=r, zg=h, track=b)
            for r, h in ((12, -0.5), (16, -1.05), (22.4, -2.8), (24.47, -0.9))
            for b in (24.60, 26.52)
        ]
        low, high = min(t[0] for t in tests), max(t[0] for t in tests)
        print(
            "mu, nominal, range, extra 1.5, max centroid, min chord margin",
            mu,
            drive(mu)[0],
            low,
            high,
            drive(mu, extra=1.5)[0],
            max(t[1] for t in tests),
            min(t[3] for t in tests),
        )
        assert max(t[1] for t in tests) < 24.60
        assert min(t[3] for t in tests) > 0
    # The first fixed cover displaced part of the track needed by
    # a finger pressing towards the inside of the notch.
    for sector in ((-130, -29), g.PADDLE):
        margins = [
            drive(mu, r=r, guide=guide, zg=h, track=b, extra=drag, sector=sector)[3]
            for r in (18.75, 20.0, 22.3)
            for mu in (0.25, 0.35, 0.40, 0.50)
            for guide, h in ((12, -0.5), (16, -1.05), (22.4, -2.8), (24.47, -0.9))
            for b in (24.60, 26.52)
            for drag in (0, 1.5)
        ]
        print(sector, len(margins), "min chord margin", min(margins))
        assert min(margins) > 2 if sector == g.PADDLE else min(margins) < -3
    item = fold(g.hoop().val(), 87.59, 0.327)
    for press in (0, 1):
        for radius in (5, 6, 7, 8, 9, 10):
            loop = item.translate((0, 0, -g.LOCK - press))
            angle, arm, drag = lower_corner(loop, press, radius)
            print(
                "Press, R, angle, lever, mu for 5 mm", press, radius, angle, arm, (5 - arm) / drag
            )
            if press and radius == 10:
                assert arm < -6
    full_press()


if __name__ == "__main__":
    run()
