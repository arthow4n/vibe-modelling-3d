"""Local contact assumptions for the five archived plates. All distances in mm."""
from math import cos, hypot, radians, sin, sqrt

import cadquery as cq
from scipy.optimize import brentq

from assembly_geometry import ContactSurface, first_touch_offset

# Rigid gauge only. Radius of MyoArm distal_thumb_coll_r, myo-sim 0.2.3.
RADIUS = 6.5


def tab_out(q, play):
    """Minimum outward shift to clear the stock tab's bump and sloped stop."""
    a = radians(q)
    # A 0.6 sphere must fit inside the 0.85 pocket at the inner tab face.
    d = min(hypot(x*cos(a)+2.8*sin(a)-2.8, 2.8*cos(a)-x*sin(a)+play-2.8)
            for x in (-2.8, 2.8))
    # Intersect the two spheres at their common section, 0.4 behind the face.
    r = min(.6, max(0., (.85**2-.6**2-d*d)/(2*d))) if d else .6
    bump = sqrt(.6**2-r*r) - .4
    # Hub top at x=-3.8, where the 45 degree stop starts, 4 above shaft.
    stop = play + sqrt(5.5**2-3.8**2) - 4.
    return max(0., bump, stop)


def relief(part, centre, direction, radius, room):
    """Move the local spring contact just enough to admit the round follower."""
    def gap(d):
        p = tuple(x + d*n for x, n in zip(centre, direction))
        return part.distance(cq.Vertex.makeVertex(*p)) - radius

    return 0. if gap(0.) >= 0 else brentq(gap, 0., room, xtol=1e-7)


class Contacts:
    """Fixed carrier, moving control and local spring contact in the carrier frame."""
    def __init__(self, sample):
        s = self.s = sample
        self.carrier = s.lid if s.carried else s.body
        self.catch = s.body if s.carried else s.lid
        self.hard = s.control
        if s.name == "mini":
            # Clip only the projecting tooth. Its contact is solved separately.
            box = cq.Solid.makeBox(2.2, 2.35, 12, (-15.1, 26.5, 7))
            self.dog = s.control.intersect(box)
            self.hard = s.control.cut(box)
            self.rail = s.body.intersect(cq.Solid.makeBox(21, 2.6, 11, (-33, 26, 7.5)))
        elif s.name in ("short", "tall"):
            # Only the spring-pin contact gets an equivalent compliance.
            pin = cq.Solid.makeCylinder(1.2, 1.4, (-10.5, -33.7, s.pivot), (0, 1, 0))
            self.carrier = s.body.cut(pin)
            self.band = s.control.cut(cq.Solid.makeCylinder(
                11.3, 12, (0, -38, s.pivot), (0, 1, 0)))
        elif s.carried:
            for side in (-1, 1):
                bump = cq.Solid.makeSphere(1., (-18, side*28.4, 21.4), angleDegrees1=-90)
                self.carrier = self.carrier.cut(bump)

    def flex(self, q, play, moved):
        """Least deflection against a positive restoring stiffness, no set or friction."""
        s = self.s
        if s.name == "mini":
            # Parallel tip on the two ramps. 2.35 is the free slot to the spine.
            h = first_touch_offset(s.pose(self.dog, q, play), self.rail, from_side=(0, 1, 0))
            if h is None or h > 2.35:
                raise ValueError(f"Unresolved tip travel at {q} mm")
            return max(0., h)
        if s.carried:
            # Opposed arms. 1.8 is the assembly spreading envelope, not a force limit.
            return max(relief(moved, (-18, side*28.4, 21.4), (0, -side, 0), 1., 1.8)
                       for side in (-1, 1))
        if s.name == "tab":
            return 0.  # position cue moves the tab axially, no spring
        r = hypot(10.5, play)
        return relief(s.pose(self.band, q, play), (-10.5, -33., s.pivot),
                      (10.5/r, 0, play/r), 1.2, 1.3)  # radial relief 14 to 15.3

    def bearing_points(self, play):
        """Points on the intended keeper, in the carrier frame, at engagement."""
        s = self.s
        if s.name == "mini":
            return [(14, 31, 7.4+play)]
        if s.carried:
            return [(0, y, 26.7-play) for y in (-28., 28.)]
        return [(0, -25.85 if s.name == "tab" else -27.8, s.pivot+13.3+play)]

    def mini_start(self, q, play, radius):
        # Centre the stroke between the ends of the window. Approach the real
        # grooved face, not a plane through the lands. Allow a new grip per stroke.
        s = self.s
        x = (-16.5+7.5+s.stroke)/2
        hit, = ContactSurface(s.control).touch((x, 0, 13-play), radius_mm=radius,
                                               from_side=(0, 1, 0))
        return cq.Vector(x-q, hit.center_mm[1], 13.)

    def gauge(self, play, radius=RADIUS, depth=0.):
        """Continuous centre path on the exposed surface. No claim about a whole hand."""
        s = self.s
        if s.name == "mini":
            a = self.mini_start(0., play, radius)+cq.Vector(0, depth, 0)
            path = cq.Edge.makeLine(a, a+cq.Vector(-s.stroke, 0, 0))
        elif s.carried:
            # Side pinch on the external bridge, tangential traction along X.
            a = cq.Vector(-41.4, 32.2+radius, 24.85-play)
            path = cq.Edge.makeLine(a, a+cq.Vector(-s.stroke, 0, 0))
        else:
            # Front face traction at a 12 mm lever. Innermost plane bounds tab lift.
            y = -(29.4 if s.name == "tab" else 36.8)-radius
            z = s.pivot+play
            path = cq.Edge.makeThreePointArc((0, y, z+12), (sqrt(72), y, z+sqrt(72)),
                                             (12, y, z))
        # A gauge missing the control would trivially clear. Check both ends
        # on the rigid material point that travels with the control. For the
        # tab these checks use the innermost face and path together.
        ends = (s.stroke, 0.) if s.carried else (0., s.stroke)
        for q, point in zip(ends, (path.startPoint(), path.endPoint())):
            moved = s.pose(s.control, q, play).translate((0, depth, 0))
            if abs(moved.distance(cq.Vertex.makeVertex(*point))-radius) > 1e-5:
                raise ValueError(f"{s.name} gauge misses control at {q}")
        obstacles = [s.body, s.lid] + ([s.axle] if s.axle else [])
        return min(path.distance(p) for p in obstacles) - radius
