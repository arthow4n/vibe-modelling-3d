"""Arc geometry checks in mm. Run with ./execute.py model/pixel_arc/fit.py.

The stationary collar includes more material than the actual back. A bound on
the travel of every point between angular samples makes the nominal sweep
independent of swivel direction. It allows the swivel to translate, and omits tilt, flex and debris.
"""
from itertools import combinations
import json
from math import cos, degrees, hypot, radians, sin
from pathlib import Path
import sys

import cadquery as cq

from model.pixel_arc import arc as a
from model.pixel_grip.openings import gauge


def rigid(parts):
    gaps = {}
    for key, shape in parts.items():
        assert shape.isValid() and len(shape.Solids()) == 1, key
    for (i, one), (j, other) in combinations(parts.items(), 2):
        distance = one.distance(other)
        if distance < 1.e-6:
            assert one.intersect(other).Volume() <= 1.e-5, (i, j)
        gaps[i+"_"+j] = distance
    outside = a.sleeve().val()
    contact = outside.intersect(parts["plate"])
    assert len(contact.Solids()) == 8
    for item in contact.Solids():
        box = item.BoundingBox()
        assert abs(min(box.xlen, box.ylen)-a.SQUEEZE) < 1.e-5
        assert .3 < box.zmin and box.zmax < 3.1
    # The front seats follow the tangent of the rolled glass edge only.
    seats = outside.intersect(parts["dummy"])
    assert len(seats.Solids()) == 4 and 0 < seats.Volume() < 1
    for ramp in seats.Solids():
        box = ramp.BoundingBox()
        assert box.zmin > -a.phone.D and abs(abs(box.center.y)-51) < .001
    # The loose handset presses into the front returns when pulled away
    # from the glass-side bearing cover. Demonstrate the first 0.01 mm.
    front = parts["sleeve"]
    assert gaps["sleeve_dummy"] < 1.e-6
    probe = parts["dummy"].translate((0, 0, -.01))
    bite = front.intersect(probe).Volume()
    assert bite > .03
    # Sensitivity of the ideal 45 degree tangent if only the roll changes.
    # Positive interference is measured in Z, not normal to the surface.
    bias = {str(roll): a.EDGE_PRESS+(2-2**.5)*(a.phone.ROLL-roll)
            for roll in (1.25, 1.50, 1.75)}
    # Moving an inflexible screen return over the stack is a bad assembly.
    wrong = outside.translate((0, 0, 6)).intersect(parts["dummy"]).Volume()
    assert wrong > 1
    return dict(gaps=gaps, natural_land_overlap_mm3=contact.Volume(),
                front_seat_overlap_mm3=seats.Volume(), lift_001_mm3=bite,
                edge_bias_mm=bias, rigid_lip_overlap_at_6_mm3=wrong)


def swept_collar(dr=0., dz=0.):
    """Conservative axisymmetric boundary about (0,Y).

    Fill the scoop and the index lines. Narrow every opening by dr and
    raise every top edge and lower every ceiling by dz. The cover has
    its own whole-angle check below. The aperture's long straight sides
    extend past both diameters.
    """
    assert -78+11 < a.Y-a.WINDOW and a.Y+a.WINDOW < 35-11
    seat = a.wheel(a.BEAD+a.REGISTER-dr, -11, a.THRUST-dz)
    block = a.wheel(48., -10, a.TOP+dz)
    return (block.cut(a.wheel(a.WINDOW-dr, a.BACK+dz, 10))
            .cut(a.wheel(a.RACE+a.RUNNING-dr, -11, 11))
            .cut(seat.edges(">Z").fillet(.20)).val())


def floor(moving):
    # Prove separately that no angle can bring a centred pivot through
    # the backed cover. In the print frame every point outside the pivot
    # cylinder is on the USB side, with |z| <= R. Rotation adds a positive
    # contribution from -y while sin(angle + pitch) stays non-negative.
    assert 0 < a.PITCH and a.PITCH+130 < 180
    flat = a.move(a.lift(moving, -a.PITCH), y=-a.AXIS, z=-a.HEIGHT)
    arm = a.block(-24., 24., -30., 0., -a.RADIUS, a.RADIUS)
    bound = arm.union(a.cylinder(a.RADIUS, 24., 0, 0))
    assert flat.cut(bound).val().Volume() < 1.e-6
    space = a.HEIGHT-a.RADIUS-a.COVER-a.FREE/2
    assert space > .099
    return space


def swing(parts):
    collar = swept_collar()
    ring, hub = parts["ring"], parts["rotor"]
    hub_air = hub.distance(collar)
    assert hub_air > .099
    wide = swept_collar(a.RUNNING, a.FREE/2)
    keep = cq.Compound.makeCompound([wide, hub])
    box = ring.BoundingBox()
    reach = hypot(max(a.AXIS-box.ymin, box.ymax-a.AXIS),
                  max(a.HEIGHT-box.zmin, box.zmax-a.HEIGHT))
    assert reach < 30 and hypot(reach+abs(a.OFFSET), a.END) < 48
    # The remote camera cannot reach the ring even above the collar.
    assert a.Y+reach+abs(a.OFFSET) < 35
    moving = cq.Workplane(obj=ring)

    def at(angle):
        return a.lift(moving, angle).val()

    # Each leaf uses a CAD distance d at the centre of an angular
    # interval. No ring point can move by more than the chord to either
    # endpoint. Subdivision continues until there is positive space.
    checks = []

    def certify(lo, hi):
        mid = (lo+hi)/2
        margin = at(mid).distance(keep)
        travel = 2*reach*sin(radians(hi-lo)/4)
        if margin <= .001:
            raise ValueError(f"Unresolved swing at {mid:g} degrees, {margin:g} mm")
        if margin-travel > .001:
            checks.append((lo, hi, margin, margin-travel))
        else:
            certify(lo, mid)
            certify(mid, hi)

    floor_space = floor(moving)
    folded = at(0).distance(keep)
    assert folded > .09
    certify(0., 130.)
    assert all(x[1] == y[0] for x, y in zip(checks, checks[1:]))
    wrong = {str(angle): at(angle).intersect(hub).Volume() for angle in (-2, 160)}
    assert min(wrong.values()) > .1
    # Additional detail at the actual stops. These are positions about
    # the nominal axis only. Clearance allows a journal to shift.
    assert at(-.5).distance(cq.Compound.makeCompound([collar, hub])) > 0
    assert at(150).distance(keep) > 0
    # Extra point tests with the bow also displaced relative to its
    # journals. At 0.20 down the heel can already touch the cover. This
    # checks the surrounding lip only, with tilt and friction omitted.
    shifted = swept_collar(.45, .20)
    near = {str(n): at(n).distance(shifted) for n in (0, 1)}
    assert near["0"] > 0 and near["1"] > .15
    trapped = at(-.5).intersect(wide).Volume()
    assert trapped > .001
    return dict(hub_mm=hub_air, folded_mm=folded, point_radius_bound_mm=reach,
                disc_shift_mm=[a.RUNNING, a.FREE/2], floor_mm=floor_space,
                extra_045_020_mm=near, adverse_negative_half_mm3=trapped,
                range_deg=[checks[0][0], checks[-1][1]], intervals=len(checks),
                least_centre_mm=min(row[2] for row in checks),
                least_bound_mm=min(floor_space, min(row[3] for row in checks)),
                wrong_way_mm3=wrong)


def puck(parts):
    grip = [cq.Workplane(obj=parts[k]) for k in ("ring", "rotor")]
    disc = a.disc(28., a.BACK, 11.)
    # Three contacts on the plate in the flat portion of the gauge. The
    # centre is inside their convex hull. They carry no claimed load.
    for x, y in ((-21., -13.), (21., -13.), (0, 25.)):
        assert hypot(x, y) < 28
        assert parts["plate"].isInside((x, y, a.BACK-.01))
    result = {}
    samples = [(angle, 0, 0) for angle in range(16)]
    for angle, x, y in samples+[(0, 1, 0), (0, 0, -1), (0, 0, -2)]:
        test = a.move(disc, x=x, y=y).val()
        poses = [a.revolve(p, angle).val() for p in grip]
        gap = min(test.distance(p) for p in poses)
        overlap = sum(test.intersect(p).Volume() for p in poses) if gap < 1.e-6 else 0
        result[f"{angle}deg_{x}_{y}"] = [gap, overlap]
    for angle, _, _ in samples:
        assert (result[f"{angle}deg_0_0"][1] > .0001) == (angle >= 6)
    assert result["0deg_0_0"][0] > .19
    assert result["0deg_0_-2"][1] > .1 and result["10deg_0_0"][1] > .1
    return result


def light(parts):
    """Reuse the wide cone test for the fixed camera trim.

    The earlier gauge centres and 1.2 mm radial allowance are estimates.
    The coordinate system here starts at back glass, 4 mm below that one.
    """
    from model.pixel_grip.camera import light as cone
    result = {}
    for name, ray in (("wide", cone(-23, 3.9, 82)), ("ultra", cone(-7.4, 6.3, 123))):
        rays = ray.translate((0, 0, 4))
        for key in ("plate", "sleeve"):
            gap = parts[key].distance(rays)
            assert gap > 0
            result[name+"_"+key] = gap
    return result


def ends(parts):
    case = [a.move(a.invert(cq.Workplane(obj=parts[k])), z=4).val() for k in ("sleeve", "plate")]
    holes = [("upper", 25, 8, 4.1, 2.9, .85, True)]
    for x in (-17.5, 17.5):
        holes.append((f"audio_{x}", x, 8, 12.7, 3.6, 0, False))
    for w, h, r in ((12.35, 6.50, 2.60), (14., 8., 1.4)):
        for x, z in ((0, 8), (-.9, 7.4), (.9, 7.4)):
            holes.append((f"USB_{w}_{x}", x, z, w, h, r, False))
    limits = {}
    for name, x, z, width, height, radius, top in holes:
        through = gauge(x, z, width, height, radius, top=top)
        limits[name] = min(p.distance(through) for p in case)
    assert min(limits.values()) > .59
    # Check every corner of the independent reference intervals. Keep
    # stadium ends. This is not a bound for an unknown root flare.
    margins = []
    for dw in (-1., 1.):
        for dh in (-.8, .8):
            for top in (-1., 1.):
                bar = (cq.Workplane("XY", origin=(.7, a.phone.BAR_Y-top-dh/2, 0))
                       .slot2D(a.phone.BAR_W+dw, a.phone.BAR_H+dh).extrude(4.6))
                for key in ("plate", "sleeve"):
                    margins.append(parts[key].distance(bar.val()))
    limits["island_extremes"] = min(margins)
    limits["guard_at_4.6"] = a.TOP-4.6
    assert min(margins) > .25
    return limits


def rest(parts):
    """Two parallel flat supports. The grip sets the rear contact angle."""
    # The front return is continuous along both sides of the screen.
    for x in (-38.15, 38.15):
        for y in (-62, 62):
            assert parts["sleeve"].isInside((x, y, -9.999))
    screen = parts["dummy"].BoundingBox().zmin-parts["sleeve"].BoundingBox().zmin
    assert screen > 1.49

    def highest(key, angle):
        return parts[key].rotate((0, 0, 0), (1, 0, 0), degrees(angle)).BoundingBox().zmax

    # Find the tangent to the two arches and far camera rim, including
    # edge blends. Ensure that the bow is below this plane and the lens
    # envelope clears, even at the high end of both Y and Z intervals.
    low, high = 0., .05
    for _ in range(18):
        mid = (low+high)/2
        if highest("rotor", mid) > highest("sleeve", mid):
            low = mid
        else:
            high = mid
    contacts = {k: highest(k, mid) for k in parts}
    assert abs(contacts["rotor"]-contacts["sleeve"]) < .0001
    z = min(contacts["rotor"], contacts["sleeve"])
    others = max(contacts[k] for k in parts if k not in ("rotor", "sleeve"))
    camera_end = a.phone.BAR_Y+a.phone.BAR_H/2+1.
    lens = z-camera_end*sin(mid)-4.60*cos(mid)
    assert z > others and lens > .60
    return dict(front_margin_mm=screen, rear_tilt_deg=degrees(mid),
                lens_plane_margin_mm=lens, folded_bow_margin_mm=z-contacts["ring"],
                folded_total_mm=max(s.BoundingBox().zmax for s in parts.values())
                -parts["sleeve"].BoundingBox().zmin)


def run():
    parts = {k: p.val() for k, p in a.installed().items()}
    report = {}
    for check in rigid, ends, light, rest, puck, swing:
        result = check(parts)
        report[check.__name__] = result
        print(check.__name__, result, flush=True)
    return report


if __name__ == "__main__":
    data = run()
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(data, indent=2)+"\n")
