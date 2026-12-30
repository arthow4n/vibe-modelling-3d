"""Arc · Pixel 11 Pro XL. All dimensions in mm, seen from the back.

The glass is Z=0, camera +Y. Fold toward USB (-Y). The ring has its own
short, solid journals. They load into two blind saddles from the glass side.
The whole disc, in turn, loads from behind the rigid back. Nothing unscrews.
"""
import cadquery as cq
from model.pixel_11_pro_xl import pixel_11_pro_xl as phone
from model.pixel_11_pro_xl_case import port_support, shell
from model.pixel_pocket.pivot import block, disc, turn

# Rear stack. Axial clearance is shared across the two faces of the flange.
BACK, COVER, THRUST = 3.40, .60, 2.00
FOOT, FREE, BODY = 1.20, .20, 3.20
RACE, BEAD = 24.60, 28.60
RUNNING, REGISTER = .17, .22
Y, OFFSET = -27.30, -1.35
AXIS, HEIGHT = Y+OFFSET, 3.10
TOP = 5.20
WINDOW = 34.90
# Hinge and finger opening. The hoop and both ends lie flat on the same
# print surface, tipped up just a few degrees in the installed position.
RADIUS, END, CAP, PITCH = 2.30, 22., 2.10, 4.50
OUTER, BAND, LENGTH, BEND = 17., 4.40, 28.80, 12.40
DEPTH = 3.00
SIDE, SLOT, TIP = .18, .20, .32
# A 6.80 mm build height avoids a half-course at the roof surface.
CROWN = 7.50
# Keep the approach low even though the raised loop clears the rest of the
# back in a full turn. The fixed shield is indexed by the tongue at USB.
APRON, ENTRY, STOP = 17., -79.65, -54.75
LEAD = .15
SQUEEZE, EDGE_PRESS = .12, .08
INSERT = 60.5
COLORS = dict(ring="#e9a155", rotor="#255962", plate="#83aead",
              shield="#dee1cf", sleeve="#364f65", dummy="#72777b")


def rounded(width, bottom, top, z, t, radius):
    return block(-width/2, width/2, bottom, top, z, t).edges("|Z").fillet(radius)


def move(shape, x=0, y=0, z=0):
    return shape.translate((x, y, z))


def revolve(shape, degrees):
    return move(turn(move(shape, y=-Y), degrees), y=Y)


def lift(shape, degrees):
    return shape.rotate((0, AXIS, HEIGHT), (1, AXIS, HEIGHT), -degrees)


def invert(shape):
    return shape.rotate((0, 0, 0), (0, 1, 0), 180)


def wheel(radius, z, t):
    return move(disc(radius, z, t), y=Y)


def cylinder(radius, half, y, z):
    return cq.Workplane("YZ", origin=(-half, y, z)).circle(radius).extrude(2*half)


def loop():
    """One print. Two short heels, outboard journals and two radiused arms.

    Work normal to the flat print face, Z=CAP. A generous round on the
    underside of the crown leaves a finger an edge to catch. The spine
    locates each heel independently.
    """
    def end(width, length, radius, lo, hi):
        return (block(-width, width, -length, 0, lo, hi)
                .edges("|Z and <Y").fillet(radius))

    arc = end(OUTER, LENGTH, BEND, CAP-DEPTH, CAP)
    arc = arc.edges("<Z and not >Y").fillet(2.05)
    arc = arc.cut(end(OUTER-BAND, LENGTH-BAND, BEND-BAND, -3, 3))
    radius = cq.selectors.NearestToPointSelector((0, BAND-LENGTH, CAP-DEPTH))
    arc = arc.edges(radius).fillet(1.05)
    arc = arc.edges(">Z and not >Y").fillet(.67)
    # A full round axle would start with a single bead. Keep the bed flat
    # through to the tips and relieve only the extreme end edges.
    heel = cylinder(RADIUS, END, 0, 0).edges("%CIRCLE").chamfer(.15)
    # Relieve 0.08 radially on the two bed-facing diagonals. The second
    # outer wall otherwise hangs off the first after foot compensation.
    d = 3.14
    shoe = (cq.Workplane("YZ", origin=(-24, 0, 0))
            .polyline([(-4, -4), (4, -4), (4, d-4), (d-CAP, CAP),
                       (CAP-d, CAP), (-4, d-4)]).close().extrude(48))
    heel = heel.intersect(shoe)
    heel = heel.cut(block(BAND-OUTER, OUTER-BAND, -4, 4, -4, 4))
    # Carry the inside of each arm into its own solid transverse stub.
    for sign in (-1, 1):
        limb = block(OUTER-BAND, OUTER, -11, 0, -RADIUS, CAP)
        ramp = (cq.Workplane("YZ", origin=(11, 0, 0))
                .polyline([(-11, -.37), (-11, CAP), (0, CAP), (0, -RADIUS),
                           (-2, -RADIUS), (-7., -.55)]).close().extrude(7))
        root = limb.intersect(ramp)
        root = root.edges("|Y and >Z").fillet(.67)
        if sign < 0:
            root = root.mirror("YZ")
        arc = arc.union(root)
    return lift(move(arc.union(heel), y=AXIS, z=HEIGHT), PITCH)


def rotor():
    """The saddle arches and retaining flange are one continuous piece."""
    bottom = COVER+FREE/2
    flange = (wheel(BEAD, bottom, bottom+FOOT)
              .edges("<Z").chamfer(.18).edges(">Z").fillet(.22))
    base = flange.union(wheel(RACE, bottom+FOOT-.20, BODY).edges(">Z").fillet(.22))
    # The shoulders are part of the rotor. Keep a stout pillar at each end
    # of each arch. A print bridges only the little flat at its apex.
    wall = OUTER+SIDE
    cheeks = rounded(48.0, AXIS-4.9, AXIS+4.9, BODY-.55, CROWN, 1.55)
    cheeks = cheeks.intersect(wheel(RACE-.05, 2., 8.)).edges(">Z").fillet(1.14)
    base = base.union(cheeks)
    dy = RADIUS+SLOT
    # Give the two sloping faces extra room for the opposing 0.2 mm
    # staircases. Preserve the width at the sides and height at the top.
    knee = dy*(2**.5-1)+.12
    saddle = (cq.Workplane("YZ", origin=(-END-TIP, AXIS, HEIGHT))
              .polyline([(-dy, -4), (dy, -4), (dy, knee), (knee, dy),
                         (-knee, dy), (-dy, knee)]).close().extrude(2*(END+TIP)))
    # Tilt the loop and feed it in from the glass side. The cross opening
    # sits ahead of the saddles. A solid tongue between the arms
    # stops the heels pinching together when the grip is installed.
    opening = block(-wall, wall, AXIS-14.4, AXIS+3.4, -1, 9)
    relief = block(-wall, wall, AXIS, AXIS+6, 1.70, 9)
    tooth = OUTER-BAND-SIDE
    spine = block(-tooth, tooth, AXIS-4.1, AXIS+8, -2, BODY)
    cut = base.cut(saddle.union(opening).union(relief).cut(spine))
    inside = cut.edges().filter(lambda e: abs(e.Center().z-CROWN)<.001 and
                                abs(abs(e.Center().x)-wall)<.001)
    mark = rounded(1.1, Y+RACE-4.9, Y+RACE-1.10, BODY-.40, 4, .45)
    return inside.fillet(.40).cut(mark)


def recess(extra, z, t):
    bottom = ENTRY-extra
    height = Y-16
    return rounded(2*(APRON+extra), bottom, height, z, t, 5.+extra)


def shield():
    """Three courses against the glass. The wider foot cannot exit outward."""
    body = wheel(BEAD+REGISTER-LEAD, 0, COVER)
    tongue = recess(0, 0, COVER)
    return body.union(tongue).edges("<Z").chamfer(.13)


def camera(offset, z, t):
    # Spreading the capsule centre by 0.75 each way in Y guards the
    # uncertain island location without thinning both long side rails.
    extent = phone.BAR_H/2 + offset + .75
    return rounded(phone.BAR_W+2*offset, phone.BAR_Y-extent, phone.BAR_Y+extent,
                   z, t, phone.BAR_H/2+offset)


def plate():
    """Rigid PETG case back. Flat outside down, no inverted lip to bridge."""
    panel = shell.rounded(0, 0, BACK).edges("<Z").chamfer(.32).edges(">Z").chamfer(.25)
    plug = rounded(22., -88., -80.55, -1, 5, 2.)
    mark = rounded(1.1, Y+RACE+1.55, Y+RACE+5.35, BACK-.40, 5, .45)
    panel = panel.cut(camera(1.70, -1, 7)).cut(plug).cut(mark)
    seat = wheel(BEAD+REGISTER, -1, THRUST).edges(">Z").fillet(.20)
    bore = wheel(RACE+RUNNING, -1, BACK+1)
    # The entry is naturally keyed to the round seat and opens from
    # the inside. Retain the thrust lip across the USB side of the wheel.
    key = recess(LEAD, -1, COVER)
    lane = rounded(2*(APRON-1.6), ENTRY+1.60, STOP, -1, 5, 4.1)
    panel = panel.cut(seat.union(bore).union(key).union(lane))
    entrance = cq.selectors.BoxSelector((-17, ENTRY, BACK-.01), (17, STOP+1, BACK+.01))
    panel = panel.edges(entrance).chamfer(.75)
    return panel.edges().filter(lambda e: e.geomType()=="CIRCLE" and
                               abs(e.radius()-RACE-RUNNING)<.001 and
                               abs(e.Center().z-BACK)<.001).chamfer(.21)


def dummy():
    return move(phone.result, z=-phone.D)


def bearings(squeeze):
    """Eight short soft lands against the deck edge, away from the keys."""
    side = shell.W/2
    # Grow into the web at both ends. Two shallow slopes print from the
    # outside toward the screen. The installed flat is a displacement
    # assumption, not a pressure or recoverability calculation.
    land = (cq.Workplane("XZ", origin=(side, 3.3, 0))
            .polyline([(.35, .3), (shell.GAP, .3), (-squeeze, .97),
                       (-squeeze, 2.45), (shell.GAP, 3.1), (.35, 3.1)])
            .close().extrude(6.6))
    end = turn(move(land, x=(shell.H-shell.W)/2), 90)
    for sign in (-1, 1):
        for y in (-51., 51.):
            yield move(land if sign>0 else land.mirror("YZ"), y=y)
        for x in (-19., 19.):
            yield move(end if sign>0 else end.mirror("XZ"), x=x)


def screen_seats(*, fitted=False):
    """Four short TPU ramps follow the rolled edge, away from keys and screen.

    On the upper-right shoulder of the XZ section the contact plane is
    x - z = intercept. The unmodified 45 degree rail permits 0.159 mm of
    axial lift for the provisional 1.5 mm edge roll. Bias this inward only
    at four stations. The displayed profile is tangent to the dummy.
    """
    intercept = phone.W/2+phone.D-(2-2**.5)*phone.ROLL
    if not fitted:
        intercept -= EDGE_PRESS
    x = phone.W/2+shell.GAP
    stop = x-1.22
    rail = (cq.Workplane("XZ", origin=(0, 3.3, 0))
            .polyline([(x+.4, x-intercept), (x, x-intercept),
                       (stop, stop-intercept), (stop, -9.2), (x+.4, -9.2)])
            .close().extrude(6.6))
    for sign in (-1, 1):
        for y in (-51., 51.):
            yield move(rail if sign > 0 else rail.mirror("YZ"), y=y)


def sleeve(*, fitted=False):
    """A continuous TPU band captures both the screen and the rigid back.

    Retain the split button diaphragms, upper mic and front returns of the
    earlier flexible Pixel shell. Replace the entire back and USB end web.
    """
    blank = shell.with_keys(skin=.76, air=.22, split=True, bore=None, dock=lambda p: p)
    old = move(invert(port_support.pointed(blank)), z=shell.BACK)
    old = old.intersect(block(-44, 44, -90, 90, -11, -.12))
    rim = shell.rounded(shell.GAP+shell.WALL, -.20, TOP+.20).edges(">Z").chamfer(.82)
    rim = rim.cut(shell.rounded(shell.GAP, -1, BACK+1))
    # The TPU face wraps continuously over the shoulders, including the
    # lens surround. The deck, flange and camera cannot change sides.
    aperture = rounded(2*WINDOW, -78, 35., 1, 8, 11)
    port = rounded(32, -80.6, -64, 1, 8, 4)
    rim = rim.cut(aperture.union(port))
    rim = rim.cut(camera(1.75, 1, 8))
    lens = cq.selectors.NearestToPointSelector((0, phone.BAR_Y-14.80, TOP))
    rim = rim.edges(lens).chamfer(.76)
    for land in bearings(0. if fitted else SQUEEZE):
        rim = rim.union(land)
    # Cut the cable and both grilles to the screen side. No TPU roof over
    # the plug and no tear-away material between small acoustic ports.
    half = [(9., 1.2), (13., -.85), (25.4, -.85), (30.4, -10.4), (30.4, -12)]
    outline = [(-x,z) for x,z in reversed(half)]+half
    cutter = (cq.Workplane("XZ", origin=(0, -79.65, 0)).polyline(outline)
              .close().extrude(6).edges("|Y").filter(lambda e: e.Center().z>-4).fillet(2.6))
    band = old.union(rim).cut(cutter)
    for ramp in screen_seats(fitted=fitted):
        band = band.union(ramp)
    return band


def installed():
    return dict(plate=plate(), rotor=rotor(), ring=loop(), shield=shield(),
                sleeve=sleeve(fitted=True), dummy=dummy())
