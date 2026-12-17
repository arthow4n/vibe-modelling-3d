"""Registration against the delivered STEP in the assembled rear frame."""
from itertools import combinations, product
from math import pi, sqrt
from model.pixel_11_pro_xl_case.exchange import delivered
import cadquery as cq
from model.pixel_11_pro_xl_case.assembly import parts
from model.pixel_11_pro_xl_case import shell, grip, interface as fit


def clear(a, b):
    assert a.intersect(b).Volume() < 1e-6, "Nominal collision"


def catches(a, b):
    assert a.intersect(b).Volume() > .01, "No positive stop"


def body(name):
    return parts()["phone"].val() if name == "phone" else delivered()[name]


def seating():
    for a, b in combinations(parts(), 2):
        clear(body(a), body(b))
    case, phone = body("case"), body("phone")
    catches(case, phone.translate((0, 0, .1)))
    # Each corner must individually catch withdrawal on the rolled edge.
    lifted = phone.translate((0, 0, -.6))
    for i, j in product((-1, 1), repeat=2):
        corner = cq.Workplane("XY", origin=(36*i, 79*j, -11)).box(18, 18, 6).val()
        catches(case.intersect(corner), lifted)
        def radial(r, z):
            return (i*(25.75+r/sqrt(2)), j*(68.85+r/sqrt(2)), z)
        assert case.isInside(radial(11.2, -12.8))
        assert not case.isInside(radial(10.9, -12.8))
        assert case.isInside(radial(12.5, -13.35))
    # Loading envelope with local outward roll of the lip. Remove only
    # potential rail/key obstructions, retaining the rear, insert and camera.
    relief = shell.rounded(.15, -15, 11.6)
    keys = cq.Workplane("XY", origin=(-38, 15, -10)).box(2, 42, 12)
    opened = case.cut(relief.val()).cut(keys.val())
    for drop in (.4, 1, 2, 4, 7, 10, 14, 18):
        item = phone.translate((0, 0, -drop))
        clear(opened, item)
        clear(body("guard"), item)
        clear(body("carrier"), item)
    # Thin air above the central glass footprint with phone seated.
    glass = (cq.Workplane("XY", origin=(0, 0, -12.15)).box(73.4, 159.6, .24)
             .edges("|Z").fillet(10.95).val())
    clear(case, glass)
    assert phone.isInside((0, 0, -11.89)) and not phone.isInside((0, 0, -11.91))


def controls():
    case, phone = body("case"), body("phone")
    for x, sign, w, h in ((0, -1, 12, 6), (-17.5, -1, 11, 3),
                           (17.5, -1, 11, 3), (-25, 1, 3, 2)):
        assert not phone.isInside((x, sign*81, -7.4))
        assert phone.isInside((x, sign*80.6, -7.4))
        clear(case, cq.Workplane("XY", origin=(x, sign*82, -7.4)).box(w, 5, h).val())
    for y in (28.95, 10.4, .4):
        assert phone.isInside((-38.74, y, -7.2))
        assert not case.isInside((-38.94, y, -7.2))
        assert all(case.isInside((-x, y, -7.2)) for x in (39, 39.5, 40, 40.6))
        for z in (-9, -5.4):
            assert not case.isInside((-39.44, y, z))
            assert case.isInside((-39.48, y, z))


def optics():
    guard = body("guard")
    assert guard.distance(body("phone")) >= .49
    for direction in (-1, 1):
        catches(guard.translate((0, 0, direction*.4)), body("case"))
    # Tolerance for lateral misregistration in each direction at the seated depth.
    for dx, dy in ((.3, 0), (-.3, 0), (0, .3), (0, -.3)):
        moved = guard.translate((dx, dy, 0))
        clear(moved, body("case"))
        clear(moved, body("phone"))
    # Outward cone envelope around the entire capsule at the nominal crown.
    # Piecewise constant supersets, slope 2.2 (~65.6 degrees off normal).
    for step in range(10):
        z = .6 + .09*step
        gauge = shell.capsule(2.2*(z+.09-.6), z, z+.09).val()
        clear(guard, gauge)
    for y in (55.45-15, 55.45+15):
        assert guard.isInside((0, y, 1.48))
    assert body("phone").isInside((0, 55.45, .59))
    # For photography park the fold with its crown toward the bottom.
    parked = body("hoop").rotate((0,0,0), (0,0,1), 180)
    for start, z in ((.6, 1.5), (1.5, 3), (3, 6), (6, 8), (8, 10)):
        # Conservative bands covering everything outward from the nominal crown.
        rays = shell.capsule(2.2*(z-.6), start, z).val()
        clear(parked, rays)
        clear(body("carrier").rotate((0,0,0), (0,0,1), 180), rays)
    # Nominal supporting plane between the low end and surround.
    table = (cq.Workplane("XY", origin=(0, 0, 5.84)).box(120, 200, 10)
             .rotate((0,0,.84), (1,0,.84), .58).val())
    assert table.distance(body("phone")) > .60
    assert table.distance(guard) < .1 and table.distance(body("case")) < .1


def mounting():
    case, carrier = body("case"), body("carrier")
    clear(case, fit.disk(18.19, -14, 1).val())
    assert body("phone").distance(carrier) > .59
    clear(carrier.translate((0, 0, -.29)), case)
    catches(carrier.translate((0, 0, -.35)), case)
    shifted = carrier.translate((0, 0, .2))
    for i, j in product((-1, 1), repeat=2):
        pad = cq.Workplane("XY", origin=(i*22.85, j*22.85, -1.3)).box(3, 3, .2).val()
        assert pad.cut(case).Volume() < 1e-6 and pad.cut(shifted).Volume() < 1e-6
    # Passage with empty case, relaxed flange seat and prescribed local
    # expansion of the TPU web. No material or snap-force model.
    expanded = case.cut(fit.disk(19.2, -fit.WEB-.01, 1).val())
    upright = grip.folded(body("hoop"), 90)
    for travel in (0, .3, 1, 2, 3, 5, 9, 14, 22, 32, 42, 55):
        for part in (carrier, upright):
            clear(part.translate((0, 0, -travel)), expanded)
    # Only the upright hoop should be threaded through the opening.
    clear(upright.translate((0, 0, -18)), case)
    # The whole upright loop fits within radius 17.5 at all axial offsets.
    assert upright.cut(fit.disk(17.5, -2, 41).val()).Volume() < 1e-6
    catches(body("hoop").translate((0, 0, -5)), case)


def bearing():
    case, carrier, phone = map(body, ("case", "carrier", "phone"))
    # Measure the common planar footprint on the delivered mating faces.
    def shoulder(part):
        faces = [f for f in part.Faces() if f.geomType() == "PLANE"
                 and abs(f.Center().z+1.4) < .0001 and f.Area() > 1000]
        assert len(faces) == 1
        return faces[0]

    seat, disc = shoulder(case), shoulder(carrier)
    patch = seat.intersect(disc)
    assert abs(patch.Area() - pi*(35.35**2-18.45**2)) < .01
    assert patch.Area() > 1.48*pi*(35.35**2-25.25**2), "Flat area below 1.48 times V3"
    # Full-thickness land and overlap even at lateral travel, all azimuths.
    land = fit.disk(35.04, -1.4, 0).cut(fit.disk(18.46, -2, 1)).val()
    assert land.cut(case).Volume() < 1e-6
    for sign in (-1, 1):
        offset = carrier.translate((sign*.30, 0, 0))
        clear(offset, case)
        assert land.translate((0, 0, -1.4)).cut(offset).Volume() < 1e-6
    # Prescribed tilt is a forbidden rigid pose. Identify the catching
    # sector and the free opposite edge, without inferring material force.
    for azimuth in range(0, 360, 45):
        def turn(shape):
            return shape.rotate((0,0,0), (0,0,1), azimuth)
        tilted = turn(carrier.rotate((0,0,-1.4), (0,1,-1.4), -.5))
        assert tilted.distance(phone) > .28
        for r in (21, 26, 30, 34):
            for sign in (-1, 1):
                pad = turn(cq.Workplane("XY", origin=(sign*r,0,-1.32)).box(.6, 4, .12).val())
                assert pad.cut(case).Volume() < 1e-6
                if sign > 0:
                    assert pad.cut(tilted).Volume() < 1e-6
                else:
                    clear(pad, tilted)


def motion():
    base = body("carrier")
    loop = body("hoop")
    for fold in range(0, 181, 5):
        hoop = grip.folded(loop, fold)
        assert hoop.distance(base) > .22, fold
        assert hoop.BoundingBox().zmin > 2.2, fold
    for sign in (-1, 1):
        for shift in ((sign*.6,0,0), (0,sign*.6,0), (0,0,sign*.7)):
            catches(loop.translate(shift), base)
    # Carrier below deck is a solid of revolution. Confirm its full angular
    # envelope clears the stationary parts, including at the camera end.
    for angle in range(0, 360, 30):
        carrier = base.rotate((0,0,0), (0,0,1), angle)
        clear(carrier, body("case"))
        assert carrier.distance(body("guard")) > 2.5
        assert carrier.distance(body("phone")) > .59
    # Spreading each pin outward clears the central boss for one-time
    # assembly. Local half-body proxies omit the curved bending crown.
    for sign in (-1, 1):
        box = cq.Workplane("XY", origin=(sign*12, grip.Y, grip.AXIS)).box(24, 12, 10)
        end = loop.intersect(box.val()).translate((sign*2.6, 0, 0))
        for height in (0, 1, 2, 4, 6, 8):
            clear(end.translate((0, 0, height)), base)


if __name__ == "__main__":
    for check in (seating, controls, optics, mounting, bearing, motion):
        check()
        print(check.__name__, "passed")
