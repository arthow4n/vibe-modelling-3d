"""Two different pickup actions on the same small race. The USB end is −Y.

The Bow rocks directly on a single pin. In Glide a pair of round followers
ride up two fixed ramps as the whole band translates towards the camera.
Dimensions in mm from the phone's rear glass.
"""
from dataclasses import dataclass
from math import cos, sin, radians, hypot

import cadquery as cq

from model.pixel_three import casework as c


@dataclass(frozen=True)
class Loop:
    name: str
    hinge: float
    top: float
    thickness: float
    length: float
    slide: float


BOW = Loop("bow", -1.40, 7.7, 2.6, 31.5, 0)
GLIDE = Loop("glide", -2.40, c.TRACK.rest, 2.5, 30.5, 3.60)
SEAT = c.SMALL
OUTER, INNER = 16.9, 12.6
PLAY = .36
HEIGHT = 3.04
LENGTH = 42.
FLOOR = .8
# Move the contact farther from the pivot to steepen the return ramp
# without losing leverage on the first stroke.
CAM_R, CAM_H, CAM_RAD = 9.35, 2.02, .9
SLOPE = .75
LINE = CAM_H + SLOPE*CAM_R - CAM_RAD*hypot(1, SLOPE)
CREST = 4.32
RAMP_EDGE, WEB = 14.94, 15.58


def travel(angle):
    """Translation at tangency to the straight ramp, before free folding."""
    b = radians(angle)
    r, h = CAM_R, CAM_H - HEIGHT
    return (r*(cos(b)-1) - h*sin(b) + (r*sin(b)+h*(cos(b)-1))/SLOPE)


def limit():
    lo, hi = 0., 25.
    for _ in range(50):
        mid = (lo+hi)/2
        if travel(mid) < GLIDE.slide:
            lo = mid
        else:
            hi = mid
    return hi


def fold(model, obj, angle, slide):
    if not 0 <= slide <= model.slide+.001:
        raise ValueError("Slide outside nominal slot")
    obj = obj.rotate((0, model.hinge, HEIGHT), (1, model.hinge, HEIGHT), -angle)
    return c.xy(obj, 0, slide)


def ax(model):
    return c.crossbar(c.PIN, LENGTH, model.hinge, HEIGHT)


def profile(model, lo, hi):
    # Work in distance out from the hinge. Material runs to positive Y
    # at the back edge of the barrel, the −r side of this drawing.
    def at(r, z):
        return model.hinge-r, z
    p = cq.Workplane("YZ", origin=(lo, 0, 0)).moveTo(*at(-.52, model.top))
    p = (p.lineTo(*at(-2.04, HEIGHT+.45))
         .lineTo(*at(-2.04, HEIGHT))
         .threePointArc(at(-1.4425, HEIGHT-1.4425),at(0, HEIGHT-2.04))
         .lineTo(*at(1.42, HEIGHT-2.04)).lineTo(*at(2.24, 1.90)))
    underside = model.top-model.thickness
    if model.slide:
        # The crown over the ramp sits behind the follower. Keep the
        # heel thin enough for the fixed ramp when the loop is flat.
        p = (p.lineTo(*at(2.24, 3.44)).lineTo(*at(4.23, CREST+.24))
             .lineTo(*at(6.90, CREST+.24)))
        # A circular nose, tangent to the ramp when folded.
        def nose(a):
            b = radians(a)
            return at(CAM_R+CAM_RAD*cos(b), CAM_H+CAM_RAD*sin(b))
        p = p.lineTo(*nose(201)).threePointArc(nose(270), nose(320))
        p = p.lineTo(*at(11.16, underside))
    else:
        p = (p.lineTo(*at(2.24, c.BACK)).lineTo(*at(12.7, c.BACK))
             .lineTo(*at(15.0, underside)))
    return (p.lineTo(*at(35, underside)).lineTo(*at(35, model.top))
            .close().extrude(hi-lo))


def band_blank(model):
    h = model.hinge
    blank = c.block(-OUTER, OUTER, h-model.length, h+4, 0, model.top)
    blank = blank.edges("|Z").filter(lambda e: e.Center().y<h).fillet(11.6)
    window = c.block(-INNER, INNER, h-model.length+4.8, h-2.6, -1, 10)
    window = (window.edges("|Z").filter(lambda e: e.Center().y<h-15).fillet(8.6)
              .edges("|Z").filter(lambda e: e.Center().y>h-3).fillet(2.5))
    # Ease the skin contact round the bow before joining it to the heel.
    legs = blank.cut(window)
    legs = legs.cut(c.block(-22,22,-46,h-15,-1,model.top-model.thickness))
    legs = legs.edges().filter(lambda e: e.Center().y<h-15.5 and
            abs(e.Center().z-model.top+model.thickness)<.001).fillet(
            1.83 if model is BOW else 1.68)
    obj = legs.intersect(profile(model, -20, 20))
    if model.slide:
        # Keep a deeper beam beside each ramp. The outer wall bridges
        # the narrow section over the crest even with the loop shifted.
        web = c.block(WEB, OUTER, h-9.36, h-2.15, 2.03, model.top-.45)
        obj = obj.union(web).union(web.mirror("YZ"))
        # A finger 5 mm off centre caught the inside of the heel on
        # the last few degrees of opening. Keep the central tread flat.
        obj = obj.edges().filter(lambda e: abs(abs(e.Center().x)-INNER)<.01
                and h-12<e.Center().y<h-6.5 and e.Center().z<3.6).fillet(.50)
    obj = obj.edges("|X").filter(lambda e: abs(e.Center().z-(HEIGHT-2.04))<.01
                                 and abs(e.Center().y-h+1.42)<.01).fillet(.36)
    obj = obj.faces(">Z").edges().fillet(.38)
    return obj


def band(model):
    return band_blank(model).cut(c.bore(model.hinge, HEIGHT, upside_down=True))


def ramps(model):
    first = (LINE-CREST)/SLOPE
    last = (LINE-FLOOR)/SLOPE
    shape = [(first, FLOOR-.2), (first, CREST),
             (last, FLOOR), (last, FLOOR-.2)]
    ramp = (cq.Workplane("YZ", origin=(12.35, 0, 0))
            .polyline([(model.hinge-u, z) for u, z in shape]).close().extrude(RAMP_EDGE-12.35))
    ramp = ramp.edges("|X").filter(lambda e:e.Center().z>3.8).fillet(.17)
    return ramp.union(ramp.mirror("YZ"))


def slot(model):
    h, k, r = model.hinge, model.hinge+model.slide, c.BORE
    # The slot is only as long through the material as the outside cheek.
    groove = c.crossbar(r, 54, h, HEIGHT).union(c.crossbar(r,54,k,HEIGHT))
    return groove.union(c.block(-27,27,h,k,HEIGHT-r,HEIGHT+r))


def hub_blank(model, *, play):
    land = SEAT.land
    top = model.top if model.slide else c.BACK
    solid = c.flange(SEAT).union(c.disc(land, c.FILM+.6, top))
    if not model.slide:
        # Only the two cheeks stand proud. The long bearing is in the bow.
        pillar = c.block(-24,24,model.hinge-2.11,model.hinge+3.1,c.BACK-.5,5.52)
        solid = solid.union(pillar.intersect(c.disc(land, 2, 6)))
    x = OUTER+play
    h = model.hinge
    front = h-(11.5 if model.slide else 2.91)
    rear = h+model.slide+(5.2 if model.slide else 6.3)
    well = c.block(-x,x,front,rear,FLOOR,10).edges("|Z").fillet(.33)
    if play < PLAY:
        # Narrow only the loaded cheeks. The two USB-end corners run
        # into the thrust surface and must keep the original outline.
        x = OUTER+PLAY
        well = well.union(c.block(-x,x,front,h-6,FLOOR,10).edges("|Z").fillet(.33))
    solid = solid.cut(well)
    if model.slide:
        # Under the outer legs, leave two small closing lands.
        cuts = c.block(-x,x,-24,front+.6,3.6,8)
        solid = solid.cut(cuts)
        crest = (cq.Workplane("YZ", origin=(-9.65, 0, 0))
                 .polyline([(-20.9,3.54),(-15.2,top),(-7.15,top),
                            (-7.15,FLOOR-.08),(-15,FLOOR-.08),(-15,3.41)])
                 .close().extrude(19.3))
        crest = crest.edges("|X").filter(lambda e: 0.1>abs(e.Center().z-top)
                                        and e.Center().y<-9).fillet(3.2)
        solid = solid.union(ramps(model)).union(crest)
        # Keep the shoulder over the slots. Thin the crown towards the rear.
        slope = (cq.Workplane("YZ",origin=(-24,0,0))
              .polyline([(11.8,top),(19.8,3.54),(24,3.54),(24,8),(11.8,8)])
              .close().extrude(48))
        slope = slope.edges("|X").filter(lambda e: abs(e.Center().y-19.8)<.01).fillet(3)
        solid = solid.cut(slope)
    return solid.edges(">Z").chamfer(.31)


def hub(model):
    tool = slot(model) if model.slide else c.bore(model.hinge, HEIGHT, upside_down=False)
    return hub_blank(model, play=PLAY).cut(tool)


def print_band(model):
    return c.shift(c.invert(band(model)), model.top)
