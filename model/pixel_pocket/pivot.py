"""Level folding loop and centred turntable, mm. +Y towards camera.
Z=0 is the inner face of the flange, shield and phone underneath."""
import cadquery as cq

Y = -21.0  # Move the bearing towards USB, keep it on the centreline.
BACK = 3.40
SHEET = .36
LEDGE = 1.48
FLANGE = 1.40
LAND = 31.0
RIM = 36.4
FIT = .24
POCKET = RIM + .30
FLOAT = BACK - LEDGE - FLANGE - SHEET
HINGE = 0.
HEIGHT = 2.30
DECK = 4.20
BORE = 1.11
PIN = .875
LENGTH = 60.
INNER = 12.35
OUTER = 16.65
ARC = 13.81
WALL = 2.20
GAP = .46
APERTURE = 27.0


def shift(part, z):
    return part.translate((0, 0, z))


def turn(part, azimuth):
    return part.rotate((0, 0, 0), (0, 0, 1), azimuth)


def roll(part, angle):
    return part.rotate((0, HINGE, HEIGHT), (1, HINGE, HEIGHT), angle)


def disc(radius, z, t):
    return cq.Workplane("XY", origin=(0, 0, z)).circle(radius).extrude(t - z)


def block(x0, x1, y0, y1, z, t):
    return (cq.Workplane("XY", origin=(x0, y0, z))
            .box(x1 - x0, y1 - y0, t - z, centered=False))


def arch(r, y, z, t):
    mid = HINGE + ARC
    return (cq.Workplane("XY", origin=(0, 0, z)).moveTo(-r, y)
            .lineTo(-r, mid).threePointArc((0, mid + r), (r, mid))
            .lineTo(r, y).close().extrude(t - z))


def rod(r, length):
    return (cq.Workplane("YZ", origin=(-length/2, HINGE, HEIGHT))
            .circle(r).extrude(length))


def pin():
    return rod(PIN, LENGTH)


def ring():
    # The flat outer face prints on the bed. The gently bevelled rear
    # edge of the barrel stays inside the space above the shield.
    barrel = (cq.Workplane("YZ", origin=(-OUTER, HINGE, 0))
              .polyline([(-.82, DECK), (-1.92, 3.10), (-1.92, 1.68), (-.77, .35),
                         (1.63, .35), (2.32, 1.04), (2.32, DECK)])
              .close().extrude(2*OUTER))
    barrel = barrel.edges("|X").filter(lambda e: e.Center().z < 4.).fillet(.31)
    legs = arch(OUTER, HINGE-.60, DECK-WALL, DECK)
    hole = arch(INNER, HINGE+2.32, -1, DECK+1).edges('|Z').fillet(2.4)
    # Round both sides underneath except where the arms merge with the barrel.
    path = legs.cut(hole)
    path = path.faces("<Z").edges().filter(
        lambda e: e.Center().y > HINGE).fillet(1.32)
    shape = path.union(barrel)
    shape = shape.faces(">Z").edges().fillet(.40)
    # Taper the LAST 0.6 mm of the horizontal bore on the bed.
    # With a circular roof the slicer ran a 32 mm line in midair.
    roof = (cq.Workplane("YZ", origin=(-40, HINGE, HEIGHT))
            .polyline([(-.84, -.72), (-.19, -1.34), (.19, -1.34), (.84, -.72)])
            .close().extrude(80))
    shape = shape.cut(rod(BORE, 80)).cut(roof)
    return shape


def rotor():
    # Open centre all the way through to the thin TPU shield.
    flange = disc(RIM, 0, FLANGE).edges("<Z").chamfer(.23).edges(">Z").fillet(.24)
    crown = disc(LAND, FLANGE-.2, DECK)
    blank = flange.union(crown)
    # Keep a transverse rib behind the barrel. Open the opposite
    # bay down to the shield. The outer rim takes the axial load.
    cheeks = block(-34, 34, -8.1, 6.6, -2, DECK+3)
    rebate = block(-OUTER-GAP, OUTER+GAP, -2.45, 8, -2, DECK+2)
    opening = disc(APERTURE, -1, DECK+1).cut(cheeks).union(rebate)
    # Let the far curve fill a short sector of the circular face.
    nose = arch(OUTER+1.50, 9.0, -1, DECK+1)
    opening = opening.union(nose).edges("|Z").fillet(.62)
    shape = blank.cut(opening)
    def outer(e):
        return e.Center().y > 24 and e.Length() < DECK-1
    shape = shape.edges("|Z").filter(outer).fillet(1.6)
    shape = shape.faces(">Z").edges().fillet(.40)
    # The bearing is centred on the pin. The curved end sits on two
    # short shelves when folded. Leave the middle open for a curled pad.
    shelf = turn(block(21.65, 28.5, -3.1, 3.1, 0, DECK-WALL)
                 .edges("|Z").fillet(2.4).edges(">Z").fillet(.45), 51)
    shape = shape.union(shelf).union(shelf.mirror("YZ"))
    return shape.cut(rod(BORE, 84))


def ring_on_bed():
    return shift(ring().rotate((0, 0, 0), (0, 1, 0), 180), DECK)
