"""Check the released mechanism using the shipped V4C STEP plates."""
from functools import cache
import cadquery as cq
from model.pixel_11_pro_xl_case import captive as c, check_supported as old
from model.pixel_11_pro_xl_case import check_fit as fit, grip


@cache
def released(stem):
    part, = old.solids(stem, 2)
    printed = part.translate((0, 0, grip.Z0))
    after = printed.cut(*(c.web(x).val() for x in c.WEBS))
    base, loop = sorted(after.Solids(), key=lambda s: s.Center().z)
    assert base.isValid() and loop.isValid()
    return base, loop


def pose(loop, angle):
    return loop.rotate((0,0,c.AXIS), (1,0,c.AXIS), angle-90)


@cache
def body(name):
    if name == "carrier":
        return released("captive_ring")[0]
    if name == "hoop":
        return pose(released("captive_ring")[1], 0)
    return old.body(name)


def passage():
    base, loop = released("captive_ring")
    fit.mounting(body, old.ports.BORE, 16.4, upright=loop)
    gauge = cq.Workplane("XZ", origin=(0,10,c.AXIS+grip.ARM)).circle(11.9).extrude(20).val()
    fit.clear(gauge, loop)
    fit.clear(gauge, base)


def capture():
    base, loop = released("captive_ring")
    sample, test_loop = released("hinge_trial")
    old.same(test_loop, loop)
    # The coupon sacrifices the circular seat, preserving both roots and bearings.
    zone = old.box((0,0,6), (31,10,12))
    old.same(sample.intersect(zone), base.intersect(zone))
    for angle in range(0,181,5):
        moving = pose(loop, angle)
        assert moving.distance(base) > .30, angle
        assert moving.BoundingBox().zmin > 2.1
        for sign in (-1,1):
            fit.catches(moving.translate((sign*.5,0,0)), base)
    for direction in range(0,360,30):
        shifted = loop.translate((0,.5,0)).rotate((0,0,c.AXIS),(1,0,c.AXIS),direction)
        fit.catches(shifted, base)
        part = base.rotate((0,0,0),(0,0,1),direction)
        fit.clear(part, body("case"))
        assert part.distance(body("guard")) > 2.5
        assert part.distance(body("phone")) > .59


def lock():
    base, loop = released("captive_ring")
    fit.catches(base.translate((0,0,.2)), body("case"))
    # Each eye must contain an unbroken annulus around the continuous axle.
    core = cq.Workplane("YZ", origin=(-13,0,c.AXIS)).circle(1.8).extrude(26).val()
    assert core.cut(loop).Volume() < 1e-6
    for x in c.BEARINGS:
        eye = (cq.Workplane("YZ", origin=(x-2,0,c.AXIS)).circle(3.7)
               .circle(2.74).extrude(4).val())
        assert eye.cut(base).Volume() < 1e-6
