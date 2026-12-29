"""A rigid cradle and two shields on one flat, flexing TPU lining. Millimetres.

The lower cradle is upright. Lay out the soft sheet with +X across the case,
−Y from the rear anchor to the pull tab and +Z outwards towards the shields.
The three attachment tracks face the same way. Flip just the rigid shields
for printing. An open cover stands against the outside of the back wall.
"""
from functools import cache
from math import pi, sin, cos

import cadquery as cq
from model.sunglasses_slide.slide import box, yz, pair, close_to
from model.sunglasses_slide.cushion import core, wall, end_panels, perforate, SEAT
from model.tpu_damping_box.l20_standard import TOTAL

FLOOR = 2.6
SILL, REAR, HIGH = 33., 57.4, 67.
HALF, LIP = 82., 42.
ORIGIN = 41.
SKIN = 42.2
BEND, RADIUS, OFFSET = 57.8, 8., .8
LENGTH = pi*RADIUS/2
START = BEND - ORIGIN
ROOF = START + LENGTH
EDGE = ROOF + 70.
FACE = EDGE + LENGTH
END = FACE + 57.
SHEET = 77.5
ARMOUR = 6.6
ROOT_GUIDE = START/2
ROOF_GUIDES = (ROOF+9., EDGE-9.)
FACE_GUIDES = (FACE+6.6, FACE+18.6)
# Use an actual centre section for the first print.
TEST = 23.


def round_plate(half, d0, d1, z0, z1, radius):
    return box(-half, half, d0, d1, z0, z1).edges('|Z').fillet(radius)


def outline(offset, z0, z1):
    return round_plate(HALF-offset, -LIP+offset, LIP-offset, z0, z1, 10.-offset)


def split(part, front, back):
    """The exposed edge follows the low front and the taller back."""
    front_x, rear_x, ledge = 76., 76., 31.
    cutter = box(-front_x, front_x, -60, -ledge, front, 80)
    cutter = cutter.edges('|Y and <Z').fillet(6.)
    rear_cut = box(-rear_x, rear_x, ledge, 60., back, 80)
    rear_cut = rear_cut.edges('|Y and <Z').fillet(4.)
    return part.cut(cutter).cut(rear_cut)


def rail(u, x0, x1, *, socket=False):
    # The panel grooves narrow towards the opening. The rear socket
    # prints upright, so its upper lip must grow from the outer wall.
    # A skew key bears under that slope and hooks behind the lower lip.
    if socket:
        a, b = 1.8, 4.75
        p, q = 2.4, 5.15
    else:
        a, b = 1.8, 4.4
        p, q = 2., 4.4
    low, high = (4.8, 2.05) if socket else (4.4, 2.)
    if u != ROOT_GUIDE:
        low, high = p, q
    return yz(x0, x1, [(-u-low, a), (-u+p, a), (-u+p, 2.), (-u+q, b),
                       (-u-high, b), (-u-low, 2.)])


def guides(part, stations, short, *, socket=False):
    for u in stations:
        if socket:
            part = part.cut(rail(u, -(19.4 if short else 71.4), 85., socket=True))
        else:
            spans = [(-19., 19.)] if short else [(-71., -48.), (-14., 14.), (48., 71.)]
            for x0, x1 in spans:
                part = part.union(rail(u, x0, x1))
    return part


def upright(part):
    return part.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, SKIN, ORIGIN))


def anchor(short):
    # A continuous ramp carries the slotted back edge without bridging.
    r = TEST if short else 74.
    p = yz(-r, r, [(41., 31.), (49., 39.), (49., 56.9),
                   (44.5, 56.9), (44.5, 40.6), (41., 40.6)])
    p = p.edges('|Z').filter(lambda e: close_to(e.Center().y, 49.)).fillet(2.)
    p = p.edges('|X and >Z').filter(lambda e: e.Center().y>47).fillet(.7)
    return p.cut(upright(rail(ROOT_GUIDE, -(19.4 if short else 71.4), 85., socket=True)))


@cache
def button():
    # The head is wider than the stem. Both small ears open the two
    # side bars of the tongue on the way on and on the way off.
    outline = [(-6.7, -41.), (6.7, -41.), (6.7, -44.12),
               (8.80, -46.20), (8.80, -46.92), (6.75, -49.),
               (-6.75, -49.), (-8.80, -46.92), (-8.80, -46.20),
               (-6.7, -44.12)]
    head = cq.Workplane('XY', origin=(0, 0, 17.8)).polyline(outline).close().extrude(12.6)
    head = head.edges('|Z').filter(lambda e: e.Center().y < -41.8).fillet(.5)
    head = head.intersect(yz(-12, 12, [(-40, 16.4), (-52, 28.4), (-52, 32), (-40, 32)]))
    return head.edges('>Z').fillet(.32)


def end():
    p = yz(79.4, 82., [(-33, 19.8), (-44.12, 30.92), (-44.12, 56.),
                      (-33., HIGH), (32., HIGH), (41.8, 57.2), (41.8, 28.8), (32., 19.)])
    p = p.edges('|X').fillet(5.)
    return p.edges('|Z').fillet(.6)


@cache
def cradle(*, short=False):
    if short:
        p = box(-TEST, TEST, -42, 42, 0, FLOOR)
        p = p.union(box(-TEST, TEST, -42, -39.4, 0, SILL))
        p = p.union(box(-TEST, TEST, 39.4, 42, 0, REAR))
        p = p.edges('|X and <Z').chamfer(1.7)
    else:
        p = outline(0, 0, HIGH).edges('<Z').chamfer(2.)
        p = p.edges().filter(lambda e: close_to(e.Center().z, 2.)).fillet(4.)
        p = p.edges('<Z').fillet(.48)
        p = p.cut(outline(FLOOR, FLOOR, HIGH+1))
        # The curved end walls support the two shields under external load.
        p = p.cut(box(-90, 90, 32., 46., REAR, HIGH+1))
        p = p.cut(box(-90, 90, -46., -32., SILL, HIGH+1))
        p = p.edges('|X').filter(lambda e: (close_to(e.Center().z, SILL) or
                          close_to(e.Center().z, REAR)) and e.Length()>100).fillet(.44)
        p = pair(p, end())
    if short:
        p = p.edges('>Z').fillet(.36)
    return p.union(anchor(short)).union(button())


@cache
def liner(*, hollow):
    p = outline(2.8, SEAT, 63.8).cut(outline(4.8, SEAT+TOTAL, HIGH))
    p = split(p, SILL-.6, REAR-.6)
    p = p.edges('>Z').fillet(.42)
    if not hollow:
        return p
    cavities = [core(158.4, 78.4).translate((0, 0, SEAT)),
                wall(144, SEAT, REAR-.6, 37.2), wall(144, SEAT, SILL-.6, -39.2),
                *end_panels(SEAT, 60.)]
    return perforate(p, cavities)


def armour(half, start, end, fillet):
    p = round_plate(half, -end, -start, 2.2, ARMOUR, fillet)
    p = p.edges('>Z').chamfer(1.05)
    p = p.edges().filter(lambda e: close_to(e.Center().z, ARMOUR-1.05)).fillet(1.6)
    return p.edges('>Z').fillet(.38)


@cache
def roof(*, short=False):
    part = armour(TEST if short else HALF, ROOF+.4, EDGE-.4, 5.25)
    return guides(part, ROOF_GUIDES, short, socket=True)


@cache
def visor(*, short=False):
    part = armour(TEST if short else HALF, FACE+.45, FACE+24.6, 4.2)
    return guides(part, FACE_GUIDES, short, socket=True)


@cache
def tongue():
    a = FACE+BEND
    p = box(-10.6, 10.6, 12.8-a, 33.-a, 0, 1.6)
    # Reach from below the floor. A high short bar only gave the
    # thumb the outside of its radius and depended heavily on friction.
    pull = round_plate(15.8, -END, 16.8-a, 0, 12.2, 5.)
    # A 0.98 rise per lateral mm gives the thumb an outward bearing
    # while the upside of each printed layer stays under the next.
    pull = pull.intersect(yz(-17, 17, [(11.06-a, -.2), (11.06-a, 1.4), (.48-a, 12.2),
                                        (.48-a, 13.), (18.-a, 13.), (18.-a, -.2)]))
    pull = pull.edges('>Z').fillet(1.35)
    hole = round_plate(8.05, 17.85-a, 31.45-a, -.2, 2., 1.45)
    return p.union(pull).cut(hole)


@cache
def flats(*, short=False, hollow=False):
    half = TEST if short else SHEET
    root = box(-half, half, -START, 0, 0, TOTAL)
    top = box(-half, half, -EDGE, -ROOF, 0, TOTAL)
    front = box(-half, half, -FACE-25.8, -FACE, 0, TOTAL)
    front = front.edges('|Z and <Y').fillet(3.)
    front = front.union(tongue())
    front = front.edges('|Z').filter(lambda e: close_to(abs(e.Center().x), 10.6)
                                    and close_to(e.Center().y, -FACE-25.8)).fillet(4.2)
    if hollow:
        for part, u, span in ((top, (ROOF+EDGE)/2, 70.), (front, FACE+12.9, 25.8)):
            air = core(2*half, span).translate((0, -u, 0))
            if part is top:
                top = perforate(top, [air])
            else:
                front = perforate(front, [air])
    return (guides(root, [ROOT_GUIDE], short), guides(top, ROOF_GUIDES, short),
            guides(front, FACE_GUIDES, short))


@cache
def mat(*, short=False, hollow=False):
    root, top, front = flats(short=short, hollow=hollow)
    half = TEST if short else SHEET
    back_band = box(-half, half, -ROOF, -START, 0, 1.6)
    front_band = box(-half, half, -FACE, -EDGE, 0, 1.2)
    return root.union(back_band).union(top).union(front_band).union(front)


def opened(*, short=False):
    parts = dict(cradle=cradle(short=short))
    if not short:
        parts['cup'] = liner(hollow=False)
    parts.update(sheet=upright(mat(short=short)), roof=upright(roof(short=short)),
                 visor=upright(visor(short=short)))
    return parts


def hard_bed(*, short=False):
    """Three separate pieces. The two shields print exterior down."""
    def flat(p, station):
        return p.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, station, ARMOUR))
    return (cq.Assembly(name='rigid')
            .add(cradle(short=short), name='cradle')
            .add(flat(roof(short=short), 63.-ROOF), name='roof')
            .add(flat(visor(short=short), 147.-FACE), name='visor'))


def soft_bed(*, short=False):
    """The long sheet prints flat. The narrow trial has no liner cup."""
    parts = cq.Assembly(name='soft').add(mat(short=short, hollow=True), name='sheet')
    if not short:
        parts.add(liner(hollow=True).translate((0, 49., -SEAT)), name='cup')
    return parts
