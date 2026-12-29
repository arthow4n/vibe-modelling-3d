"""Case back and protected pockets, mm. +Y camera, +Z out from rear glass.

The shell alone uses the original face-down print coordinates. The bearing,
pin and grip use local XY with the swivel as origin. Z always starts at glass.
"""
from dataclasses import dataclass

import cadquery as cq

from model.pixel_pocket import cover as reference
from model.pixel_pocket.pivot import block, disc, shift, turn

s = reference.s
invert = reference.old.invert
BACK = s.BACK
FILM = .40
RIM = 1.40
FLOAT = .16
SHOULDER = FILM + RIM + FLOAT
MOUTH = .24
RADIAL = .30
TROUGH = 51.
CORNER = 5.75
PIN = .875
BORE = 1.075


@dataclass(frozen=True)
class Seat:
    y: float
    land: float
    flange: float
    trough: bool
    trial_min: float
    trial_max: float
    rest: float = 0.
    pad_gap: float = -.10


SMALL = Seat(-19.2, 21.8, 27.4, True, -60., 34.)
TRACK = Seat(SMALL.y, SMALL.land, SMALL.flange, True, -60., 53., 6.10)
# Allow steering by a push on the outer shoulders. The TPU pads still
# limit side play, but should contact only under load on the arch.
LARGE = Seat(-20.0, 32.25, 36.5, False, -47., 43., pad_gap=.12)


def xy(obj, x, y):
    return obj.translate((x, y, 0))


def rounded(width, y0, y1, base, top, radius):
    return block(-width/2, width/2, y0, y1, base, top).edges('|Z').fillet(radius)


def crossbar(radius, length, y, z):
    return cq.Workplane("YZ", origin=(-length/2, y, z)).circle(radius).extrude(length)


def bore(y, z, *, upside_down):
    # The last strands meet over a narrow ridge, not down a long round tunnel.
    sign = -1 if upside_down else 1
    roof = (cq.Workplane("YZ", origin=(-42, y, z))
            .polyline([(-.84, sign*.66), (-.124, sign*1.48),
                       (.124, sign*1.48), (.84, sign*.66)]).close().extrude(84))
    return crossbar(BORE, 84, y, z).union(roof)


def flange(seat):
    return disc(seat.flange, FILM, FILM+RIM).edges("<Z").chamfer(.22).edges(">Z").fillet(.23)


def shell_blank():
    # Keep the phone's solved corner, lip, key, camera, microphone and sill geometry.
    blank = s.with_keys(skin=.76, air=.22, split=True, bore=None, dock=lambda obj: obj)
    rails = reference.old.port_support.pointed(blank)
    step = reference.old.g.REAR - BACK
    return shift(reference.old.lower_edge(shift(rails, step)), -step)


def mask(seat, *, rigid):
    # The throat is continuous, even at the USB end. Pads live behind it.
    # No intentional press fit on the rigid test frame.
    mouth = disc(seat.land+MOUTH, -1, BACK+1)
    outer = seat.flange+RADIAL
    cavity = disc(outer, BACK-SHOULDER, BACK+1)
    if not rigid:
        stop = xy(disc(3, -1, BACK+1), seat.flange+seat.pad_gap+3, 0)
        slit = (cq.Workplane("XY", origin=(outer+1.65, 0, BACK-SHOULDER))
                .slot2D(10, 1.10, 90).extrude(BACK))
        for a in (90, 210, 330):
            cavity = cavity.cut(turn(stop, a))
        cavity = cavity.edges("|Z").fillet(1)
        for a in (90, 210, 330):
            mouth = mouth.union(turn(slit, a))
    cut = mouth.union(cavity.edges("<Z").fillet(.22))
    if seat.trough:
        # A separate, closed, backed floor lowers the incoming pad at USB.
        # It never cuts through the thrust shoulder around the small bearing.
        cut = cut.union(rounded(TROUGH, -55.2, -28.7, -1, BACK+1, CORNER))
        cut = cut.union(rounded(TROUGH+5, -57.6, -26.4, BACK-.57, BACK+1, CORNER+2.4))
    if seat.rest:
        cut = cut.union(bridge(seat, tool=True))
    return cut


def bridge(seat, *, tool=False):
    """Fixed shoulder towards the camera. Seat the wide foot from inside."""
    y = 21.25 - seat.y
    fit = .27 if tool else 0
    z = BACK - 1.12 if tool else 0
    end = BACK + 1 if tool else .94
    k = (rounded(38+2*fit, y-6.75-fit, y+6.75+fit, z, end, 6.65+fit))
    foot = k if tool else k.edges('<Z').chamfer(.22)
    crest = rounded(34+2*fit, y-4.75-fit, y+4.75+fit, -1 if tool else .73,
                    BACK+1 if tool else seat.rest, 4.65+fit)
    if not tool:
        crest = crest.edges('>Z').fillet(1.15)
    return foot.union(crest)


def skin(seat):
    disk = disc(seat.flange-.45, 0, FILM)
    if not seat.trough:
        return disk
    apron = rounded(TROUGH+4.3, -57.25, -26.75, 0, FILM, CORNER+2.05)
    # A thin tongue fixes the orientation of the ramp while the case is off.
    link = rounded(12, -41, -21, 0, FILM, 3)
    floor = rounded(TROUGH-.7, -54.85, -29.05, FILM-.1, 3.2, CORNER-.35)
    # The glass-backed approach trough reaches the two-layer sheet.
    # An extra 0.4 mm here made a flatter stroke press Glide shut.
    sweep = (cq.Workplane("YZ", origin=(-TROUGH/2, 0, 0))
             .polyline([(-55.2,3.4),(-49.3,FILM),(-32.45,FILM),(-28.5,3.4),(-28.5,6),(-55.2,6)])
             .close().extrude(TROUGH).edges("|X")
             .filter(lambda e: e.Center().z < 1).fillet(4))
    return disk.union(link).union(apron).union(floor.cut(sweep))


def frame(seat, *, trial, blank=None):
    if trial:
        solid = rounded(s.SIDE*2,seat.trial_min,seat.trial_max,0,BACK,16.8 if seat.trough else 10)
        # One, two or three circular IDs, recessed in the face against the board.
        count = (SMALL,TRACK,LARGE).index(seat)+1
        for i in range(count):
            solid = solid.cut(xy(disc(1.6,BACK-.6,BACK+1),32.9,seat.trial_max-9-5*i))
    else:
        solid = blank if blank is not None else shell_blank()
    body = solid.cut(xy(mask(seat, rigid=trial), 0, 0 if trial else seat.y))
    body = (body.faces("<Z").edges().filter(lambda e: e.geomType()=="CIRCLE"
            and abs(e.radius()-seat.land-MOUTH)<.001).chamfer(.23))
    if seat.trough:
        centre = 0 if trial else seat.y
        edge = TROUGH/2+1
        sel = cq.selectors.BoxSelector((-edge, centre-56, -.01), (edge, centre-28, .01))
        body = body.edges(sel).chamfer(.75)
    return body


def installed(shell):
    return shift(invert(shell), BACK)


def guard():
    return reference.guard()


def on_phone(seat, obj):
    return xy(obj, 0, seat.y)
