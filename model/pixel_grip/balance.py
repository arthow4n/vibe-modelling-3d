"""When can the weight of the dial itself turn it?

Use installed CAD in mm, uniform PETG, and a vertical phone. Look from
behind with the camera end on the right, gravity in +X. Assume enough
prior inward movement to bypass every seat and no axial friction. This
deliberately removes the lock's protection under an outward pull.
"""

from math import atan2, cos, degrees, hypot, pi, radians
from pathlib import Path

import cadquery as cq

from model.pixel_grip import joint as g

GRAVITY = 9810
DENSITY = 1.27e-6  # kg/mm³, supplied PETG profile


def arc(radius, phase, inertia_per_mass, resistance, end, dt=0.00025):
    """Stop at the window or first stall, with constant opposing torque.

    Torque is expressed as an arm in mm times the dial weight. In the
    absence of drag the arm available is just the vertical drop per radian.
    """
    angle = speed = time = 0.0
    while time < 2:
        arm = radius * cos(angle + phase) - resistance
        speed += dt * GRAVITY * arm / inertia_per_mass
        if speed <= 0:
            return degrees(angle), time
        time += dt
        angle += dt * speed
        if degrees(angle) >= end:
            return end, time
    raise ValueError("No stall or arrival within two seconds")


def report(name, body, travel, angle=0):
    centre = body.Center()
    r = hypot(centre.x, centre.y)
    phase = atan2(centre.x, -centre.y) + radians(angle)
    inertia = cq.Shape.matrixOfInertia(body)[2][2] / body.Volume() + r**2
    weight = GRAVITY / 1000 * body.Volume() * DENSITY
    print(name, "offset mm, phase deg, J/m, max bias N mm", r, degrees(phase), inertia, weight * r)
    for duration in (0.8, 0.3):
        # Symmetric accelerate/brake through one quarter turn.
        print(
            "Turn phone, seconds and starting inertial arm",
            duration,
            2 * pi / duration**2 * inertia / GRAVITY,
        )
    for mu, journal, load in [
        (0.08, 16, 1),
        (0.18, 16, 1),
        (0.25, 16, 1),
        (0.35, 16, 1),
        (0.18, 16, 3.5),
    ]:
        drag = mu * journal * load
        a, t = arc(r, phase, inertia, drag, travel)
        fine, elapsed = arc(r, phase, inertia, drag, travel, dt=0.00005)
        assert abs(a - fine) < 0.05 and abs(t - elapsed) < 0.001
        print("drag arm mm, angle deg, time s", round(drag, 2), round(a, 2), round(t, 3))
    return r


def check():
    # Earlier comparison, in the pressed plane. V9 prints at mid travel.
    file = Path(__file__).parents[1] / "pixel_11_pro_xl_case" / "bayonet_pair.step"
    prior = cq.importers.importStep(str(file)).solids().vals()[-1]
    baseline = report("V9", prior, 37, -19)
    assert 1.7 < baseline < 1.8
    travel = g.TURN - g.HALF_WINDOW + g.ARC / 2
    radius = report("Release", g.dial().val(), travel)
    assert radius < baseline


if __name__ == "__main__":
    check()
