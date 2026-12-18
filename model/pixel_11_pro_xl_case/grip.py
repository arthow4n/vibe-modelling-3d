"""Two separate PETG prints. +Z points away from the phone, Z0 at the case back."""
import cadquery as cq
from model.pixel_11_pro_xl_case import interface as fit

DECK = 1.8
AXIS = DECK + 3.25
Y = 0.
INNER, BAND, ARM = 13.1, 4.2, 16.4
PLAY, PIN, RADIAL, ENGAGE = .28, 2.3, .24, 2.35
BOTTOM = 2.0
Z0 = -fit.WEB - fit.FLANGE_T


def shaft(x, length, radius):
    return cq.Workplane("YZ", origin=(x, Y, AXIS)).circle(radius).extrude(length)


def swivel(bore):
    journal, bead = bore-fit.PLAY, bore+.8
    flange = fit.disk(fit.FLANGE, Z0, -fit.WEB).edges("<Z").chamfer(.3).edges(">Z").fillet(fit.ROOT)
    body = flange.union(fit.disk(journal, -fit.WEB, DECK))
    body = body.edges().filter(fit.edge(journal, -fit.WEB)).fillet(fit.LIP)
    # One short lead, expanded by rolling the free TPU edge over it.
    lead = bead - journal
    stop = (fit.disk(bead, .1 - (bore-journal), DECK)
            .edges("<Z").chamfer(lead).edges(">Z").fillet(.65))
    body = body.union(stop)
    return body


def carrier(*, bore, inner):
    half = inner - PLAY
    tip = half - ENGAGE
    body = swivel(bore)
    # Blind sockets, small circular roofs. The solid middle keeps grit out.
    boss = (cq.Workplane("XY", origin=(0, Y, DECK-.2))
            .box(2*half, 8.6, AXIS-DECK+4.2, centered=(True, True, False))
            .edges("|X and >Z").fillet(3.9).edges("|Z").fillet(.65))
    for sign in (-1, 1):
        boss = boss.cut(shaft(sign*(tip-.4), sign*4, PIN+RADIAL))
    return body.union(boss)


def hoop(*, inner):
    tip = inner - PLAY - ENGAGE
    radius = inner + BAND
    # Open U, curved crown and two opposed integral journals. Flat pin chords
    # share the print bed with both arms instead of cantilevering in air.
    mid, outer = (inner+radius)/2, Y+ARM
    z = AXIS-BOTTOM
    band = (cq.Workplane("XY", origin=(0, 0, z))
            .moveTo(radius, Y).lineTo(radius, outer)
            .threePointArc((0, outer+radius), (-radius, outer)).lineTo(-radius, Y)
            .threePointArc((-mid, Y-BAND/2), (-inner, Y)).lineTo(-inner, outer)
            .threePointArc((0, outer+inner), (inner, outer)).lineTo(inner, Y)
            .threePointArc((mid, Y-BAND/2), (radius, Y)).close().extrude(BOTTOM+2.35)
            .edges("<Z").chamfer(.55).edges(">Z").fillet(1.15))
    clip = cq.Workplane("XY", origin=(0, Y, z+4)).box(50, 10, 8)
    for sign in (-1, 1):
        pin = shaft(sign*tip, sign*(mid-tip), PIN)
        pin = pin.faces("<X" if sign == 1 else ">X").edges().chamfer(.25)
        band = band.union(pin.intersect(clip))
    return band


def folded(loop, angle):
    return loop.rotate((0, Y, AXIS), (1, Y, AXIS), angle)


def plate(*, bore, inner):
    return (cq.Assembly(name="rigid")
            .add(carrier(bore=bore, inner=inner), name="carrier", loc=cq.Location((-24, 0, -Z0)))
            .add(hoop(inner=inner), name="hoop", loc=cq.Location((37, -15.8, BOTTOM-AXIS))))
