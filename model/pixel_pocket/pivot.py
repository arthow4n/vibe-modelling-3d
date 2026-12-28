"""Level folding loop and flush lifting lever, mm. +Y towards camera.
Z=0 is the inner face of the flange, shield and phone underneath."""
import cadquery as cq

Y = -25.0  # Move the bearing towards USB, keep it on the centreline.
BACK = 3.40
SHEET = .36
LEDGE = 1.48
FLANGE = 1.40
LAND = 31.0
RIM = 36.4
FIT = .24
POCKET = RIM + .30
FLOAT = BACK - LEDGE - FLANGE - SHEET
HINGE = -6.70
FULCRUM = 19.80
PRESS = 22.65
STOP = 27.90
TOE = -2.0
TIP = 28.30
EAR = 19.30
HEIGHT = 2.30
DECK = 4.40
BORE = 1.11
PIN = .875
LENGTH = 58.
INNER = 12.35
OUTER = 16.65
ARC = 13.15
WALL = 2.40
GAP = .46
FLOOR = 1.00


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
    # A shallow chord clears the rocker without reducing the inside span.
    legs = legs.cut(block(-25, 25, HINGE+TIP, 40, -1, 6))
    legs = legs.edges("|Z").filter(lambda e: e.Center().y > HINGE+TIP-.01).fillet(6)
    hole = arch(INNER, HINGE+2.32, -1, DECK+1).edges('|Z').fillet(2.4)
    # Round both sides underneath except where the arms merge with the barrel.
    path = legs.cut(hole)
    path = path.faces("<Z").edges().filter(
        lambda e: e.Center().y > HINGE).fillet(1.12)
    shape = path.union(barrel)
    shape = shape.faces(">Z").edges().fillet(.40)
    # Taper the last 0.6 mm of the horizontal bore on the bed.
    # With a circular roof the slicer ran a 32 mm line in midair.
    roof = (cq.Workplane("YZ", origin=(-40, HINGE, HEIGHT))
            .polyline([(-.84, -.72), (-.19, -1.34), (.19, -1.34), (.84, -.72)])
            .close().extrude(80))
    shape = shape.cut(rod(BORE, 80)).cut(roof)
    return shape


def depress(part, angle):
    return part.rotate((0, FULCRUM, FLOOR), (1, FULCRUM, FLOOR), -angle)


def outline(gap, start, z, t):
    # Keep two fixed shoulders beside the paddle for a flat accessory.
    side = [(OUTER+gap, start), (OUTER+gap, 19.60+gap*.40),
            (15.25+gap, 21.00+gap*.40), (15.25+gap, 34)]
    return (cq.Workplane("XY", origin=(0, 0, z))
            .polyline(side+[(-x,y) for x,y in reversed(side)]).close().extrude(t-z))


def rocker():
    """The plate drops in from behind. Its front rim receives the finger.
    Its opposite edge bears on both legs. Nothing protrudes when closed.
    """
    plan = outline(0, TOE, FLOOR, DECK).intersect(disc(LAND-.35, -1, DECK+1))
    plan = plan.edges("|Z").fillet(.78)
    shape = plan.cut(block(-25,25,-20,PRESS,DECK-WALL,7))
    shape = shape.edges("|X").filter(
        lambda e: abs(e.Center().y-PRESS)<.01 and abs(e.Center().z-(DECK-WALL))<.01).fillet(.30)
    shape = shape.edges(">Z").fillet(.34)
    # At full press the line at STOP reaches the backed shield.
    # A printable 45 degree chamfer lets the rest of the nose swing past.
    cut = (cq.Workplane("YZ", origin=(-24, 0, 0))
           .polyline([(STOP,FLOOR),(32,FLOOR+32-STOP),(32,-1),(STOP,-1)])
           .close().extrude(48))
    shape = shape.cut(cut)
    # Stiffen the span with a single pad inside the ring.
    spine = arch(10.9, TOE, FLOOR, 3.9).edges("|Z").fillet(2.4)
    spine = spine.faces(">Z").edges().fillet(1.05)
    tabs = block(-EAR,EAR,18.1,21.3,FLOOR,2.0).edges("|Z").fillet(.52)
    return shape.union(spine).union(tabs)


def foot():
    """Flat PETG fulcrum. The edge at +Y carries the press across its width."""
    surface = block(-OUTER, OUTER, -3.40, FULCRUM, 0, FLOOR)
    wings = block(-EAR, EAR, 10.60, 14.40, 0, FLOOR)
    return surface.union(wings).edges("|Z").fillet(.50)


def rotor():
    flange = disc(RIM, 0, FLANGE).edges("<Z").chamfer(.23).edges(">Z").fillet(.24)
    crown = disc(LAND, FLANGE-.2, DECK)
    blank = flange.union(crown)
    well = outline(GAP, HINGE-2.90, -1, DECK+1).edges("|Z").fillet(.70)
    through = disc(LAND+.08, -1, FLANGE+.1).union(disc(RIM, FLANGE, DECK+2))
    shape = blank.cut(well.intersect(through))
    shape = shape.edges("|Z").filter(
        lambda e: e.Center().y > 26 and e.Center().z>2 and e.Length() < DECK-1).fillet(.8)
    shape = shape.edges(">Z").fillet(.36)
    # Separate pockets trap the moving and fixed ears under the rim.
    stop = block(-EAR-.38, EAR+.38, 17.75, 21.85, -1, 3.6)
    bed = block(-EAR-.38, EAR+.38, 10.25, 14.75, -1, 3.2)
    # Rise at 45 degrees from three sides to finish the roofs.
    stop = stop.edges(">Z").chamfer(1.02).edges("|Z").fillet(.45)
    bed = bed.edges(">Z").chamfer(1.80).edges("|Z").fillet(.45)
    return shape.cut(stop.union(bed)).cut(rod(BORE,84))


def rocker_on_bed():
    return shift(rocker(), -FLOOR)


def ring_on_bed():
    return shift(ring().rotate((0, 0, 0), (0, 1, 0), 180), DECK)
