"""Two separate PETG prints. +Z points away from the phone, Z0 at the case back."""
import cadquery as cq
from model.pixel_11_pro_xl_case import interface as fit

DECK = 1.8
AXIS = DECK + 3.25
Y = -5.8
INNER, BAND, ARM = 13.1, 4.2, 16.4
OUTER = INNER + BAND
PLAY, PIN, RADIAL, ENGAGE = .28, 2.3, .24, 2.35
HALF = INNER - PLAY
TIP = HALF - ENGAGE
BOTTOM = 2.0
Z0 = -fit.WEB - fit.FLANGE_T


def shaft(x, length, radius):
    return cq.Workplane("YZ", origin=(x, Y, AXIS)).circle(radius).extrude(length)


def carrier():
    flange = fit.disk(fit.FLANGE, Z0, -fit.WEB).edges("<Z").chamfer(.3).edges(">Z").fillet(fit.ROOT)
    body = flange.union(fit.disk(fit.JOURNAL, -fit.WEB, DECK))
    body = body.edges().filter(fit.edge(fit.JOURNAL, -fit.WEB)).fillet(fit.LIP)
    # One short lead, expanded by rolling the free TPU edge over it.
    lead = fit.BEAD - fit.JOURNAL
    stop = (fit.disk(fit.BEAD, .1 - (fit.BORE-fit.JOURNAL), DECK)
            .edges("<Z").chamfer(lead).edges(">Z").fillet(.65))
    body = body.union(stop)
    # Blind sockets, small circular roofs. The solid middle keeps grit out.
    boss = (cq.Workplane("XY", origin=(0, Y, DECK-.2))
            .box(2*HALF, 8.6, AXIS-DECK+4.2, centered=(True, True, False))
            .edges("|X and >Z").fillet(3.9).edges("|Z").fillet(.65))
    for sign in (-1, 1):
        boss = boss.cut(shaft(sign*(TIP-.4), sign*4, PIN+RADIAL))
    return body.union(boss)


def hoop():
    # Open U, curved crown and two opposed integral journals. Flat pin chords
    # share the print bed with both arms instead of cantilevering in air.
    mid, outer = (INNER+OUTER)/2, Y+ARM
    z = AXIS-BOTTOM
    band = (cq.Workplane("XY", origin=(0, 0, z))
            .moveTo(OUTER, Y).lineTo(OUTER, outer)
            .threePointArc((0, outer+OUTER), (-OUTER, outer)).lineTo(-OUTER, Y)
            .threePointArc((-mid, Y-BAND/2), (-INNER, Y)).lineTo(-INNER, outer)
            .threePointArc((0, outer+INNER), (INNER, outer)).lineTo(INNER, Y)
            .threePointArc((mid, Y-BAND/2), (OUTER, Y)).close().extrude(BOTTOM+2.35)
            .edges("<Z").chamfer(.55).edges(">Z").fillet(1.15))
    clip = cq.Workplane("XY", origin=(0, Y, z+4)).box(50, 10, 8)
    for sign in (-1, 1):
        pin = shaft(sign*TIP, sign*(mid-TIP), PIN)
        pin = pin.faces("<X" if sign == 1 else ">X").edges().chamfer(.25)
        band = band.union(pin.intersect(clip))
    return band


def folded(loop, angle):
    return loop.rotate((0, Y, AXIS), (1, Y, AXIS), angle)


def plate():
    return (cq.Assembly(name="rigid")
            .add(carrier(), name="carrier", loc=cq.Location((-24, 0, -Z0)))
            .add(hoop(), name="hoop", loc=cq.Location((37, -10, BOTTOM-AXIS))))
