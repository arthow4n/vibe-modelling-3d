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
FULCRUM = 25.30
PRESS = 23.35
TOE = -1.20
TIP = 29.36
SPAN = 11.30
SHORT = 33.0
HEIGHT = 2.30
DECK = 4.20
BORE = 1.11
PIN = .875
LENGTH = 58.
INNER = 12.35
OUTER = 16.65
ARC = 13.81
WALL = 2.20
GAP = .46
FLOOR = .40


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
        lambda e: e.Center().y > HINGE).fillet(1.32)
    shape = path.union(barrel)
    shape = shape.faces(">Z").edges().fillet(.40)
    # Taper the last 0.6 mm of the horizontal bore on the bed.
    # With a circular roof the slicer ran a 32 mm line in midair.
    roof = (cq.Workplane("YZ", origin=(-40, HINGE, HEIGHT))
            .polyline([(-.84, -.72), (-.19, -1.34), (.19, -1.34), (.84, -.72)])
            .close().extrude(80))
    shape = shape.cut(rod(BORE, 80)).cut(roof)
    return shape


def pivot_rod(r, length):
    return rod(r, length).translate((0, FULCRUM-HINGE, 0))


def drive_pin():
    return pivot_rod(PIN, SHORT)


def depress(part, angle):
    return part.rotate((0, FULCRUM, HEIGHT), (1, FULCRUM, HEIGHT), -angle)


def outline(gap, z, t):
    # The long sides turn in before the two front pin bearings.
    outside = OUTER+gap
    neck = SPAN+gap
    side = [(outside, HINGE-2.45), (outside, 15+gap*.35),
            (neck, 22+gap*.35), (neck, 34)]
    return (cq.Workplane("XY", origin=(0, 0, z))
            .polyline(side+[(-x,y) for x,y in reversed(side)]).close().extrude(t-z))


def rocker():
    # A single flat print. The ends lift the legs close to the hinge.
    plan = outline(0, FLOOR, DECK).intersect(disc(LAND-.52, -1, DECK+1))
    plan = plan.cut(block(-24,24,-15,TOE,-1,6))
    plan = plan.cut(arch(INNER-.1, HINGE-4, -1, 6))
    plan = plan.edges("|Z").fillet(.48)
    shape = plan.cut(block(-25,25,-20,PRESS,DECK-WALL,7))
    shape = shape.edges("|X").filter(
        lambda e: abs(e.Center().y-PRESS)<.01 and abs(e.Center().z-(DECK-WALL))<.01).fillet(.36)
    shape = shape.edges(">Z").fillet(.28)
    # Free the descending end. The cut is 45 degrees from the plate.
    cut = (cq.Workplane("YZ", origin=(-24, 0, 0))
           .polyline([(27.55,FLOOR),(32,4.85),(32,-1),(27.55,-1)])
           .close().extrude(48))
    # Close the top of the bore progressively, as on the loop.
    roof = (cq.Workplane("YZ", origin=(-40, FULCRUM, HEIGHT))
            .polyline([(-.85, .72), (0, 1.29), (.85, .72)])
            .close().extrude(80))
    return shape.cut(cut).cut(pivot_rod(BORE,80)).cut(roof)


def rotor():
    flange = disc(RIM, 0, FLANGE).edges("<Z").chamfer(.23).edges(">Z").fillet(.24)
    crown = disc(LAND, FLANGE-.2, DECK)
    blank = flange.union(crown)
    well = outline(GAP, FLOOR, DECK+1).edges("|Z").fillet(.70)
    heel = block(-OUTER-GAP, OUTER+GAP, HINGE-2.45, HINGE+2.90, -1, FLOOR+.5)
    heel = heel.edges("|Z").fillet(.70)
    # The shield closes the underside of both barrel clearances.
    front = block(-SPAN-GAP, SPAN+GAP, FULCRUM-.3, 32, -1, FLOOR+.5)
    front = front.edges("|Z").fillet(.7)
    shape = blank.cut(well.union(heel).union(front))
    shape = shape.edges("|Z").filter(
        lambda e: e.Center().y > 24 and e.Length() < DECK-1).fillet(.80)
    shape = shape.faces(">Z").edges().fillet(.36)
    return shape.cut(rod(BORE,84)).cut(pivot_rod(BORE,84))


def rocker_on_bed():
    return shift(rocker(), -FLOOR)


def ring_on_bed():
    return shift(ring().rotate((0, 0, 0), (0, 1, 0), 180), DECK)
