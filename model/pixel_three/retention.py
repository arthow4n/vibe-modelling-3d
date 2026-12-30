"""Glide R3. A rigid PETG tray, structural shield and removable screen rim.

Installed mm. Origin on rear glass, +Z out, +Y camera. Names and locations
are shared by the assembly, the service check, the coupon and the print beds.
Production uses the unchanged R2 swivel. The pin and M2 hardware are gauges,
excluded from every print job.
"""
from math import cos, radians, sin

import cadquery as cq

from model.pixel_three import assembly, beds, casework as c, steel

S, SEAT = c.s, c.TRACK
X, Y = S.W/2-S.CORNER, S.H/2-S.CORNER
SIDE, END = 40.30, 83.40
FRONT, SPLIT = -10., -2.20
GLASS_ROOM, SIDE_ROOM = .30, .25
SHEET, BED, REGISTER = 1.20, 2.40, 4.1
SHROUD = 2.85
WELL = SEAT.flange+c.RADIAL
STOP = WELL+1.05
REST_GAP = .18
REST_TOP = SHEET+.8
# DIN 562 thin square nut. The corner nuts enter sideways and are fenced
# in by four raised tabs on the shield, even with the rim completely off.
NUT, THICK, SLOT = 4., 1.20, 4.44
THREAD, HEAD, CAP = 1., 2., 1.72
HOLE, HEAD_ROOM = 1.24, 2.28
BACK_SEAT, RIM_SEAT = 1.60, -8.
CORNER_R, CORNER_SEAT = 14.95, .60
PORTAL, STOP_END = 13.08, 12.68
FAR = CORNER_R + SLOT/2
FASTENERS = {'bl':(-31.8,-44.), 'br':(31.8,-44.),
             'ml':(-31.8,7.), 'mr':(31.8,7.),
             'tl':(-22.95,76.), 'tr':(22.95,76.)}
CORNERS = {'bl':225, 'br':315, 'tl':135, 'tr':45}


def at_corner(obj, key):
    """Corner local X is radial, Y is tangential."""
    a = CORNERS[key]
    return c.xy(c.turn(obj, a), X if key[1]=='r' else -X, Y if key[0]=='t' else -Y)


def corner_axis(key):
    a = radians(CORNERS[key])
    return cos(a), sin(a)


def outside(lo, hi):
    return c.rounded(2*SIDE,-END,END,lo,hi,4.15)


def opening(gap, lo, hi):
    return S.rounded(gap,lo,hi-lo)


def key_window(y, length):
    """Flare the outer opening vertically. Keep a bridge between the two keys."""
    knee = 39.05

    def profile(x, t):
        wire = (cq.Workplane("YZ", origin=(x,y,-3.725))
                .rect(length+4.30+t,6.15+4*t).wires().val())
        return wire.fillet2D(.78,wire.Vertices())

    far = (42-knee)/(SIDE-knee)
    sections = [profile(-37.4,0),profile(-knee,0),profile(-42,far)]
    return cq.Workplane("XY").newObject([cq.Solid.makeLoft(sections,ruled=True)])


def reliefs(obj):
    """Open to the split line on both halves. No roof spanning the USB plug."""
    # Keep two webs between USB and the grilles. Leave the screen lip at
    # the front. X of the upper mic and buttons is negative from behind.
    holes = [c.block(-25.5,-10.20,-86,-80.6,-7.10,-.95),
             c.block(10.20,25.5,-86,-80.6,-7.10,-.95),
             c.block(-8.8,8.8,-86,-80.6,-8.92,1.10),
             c.block(-28.45,-21.55,80.6,86,-7.95,-.30)]
    for hole in holes:
        obj = obj.cut(hole.edges("|Y").fillet(.78))
    for y, length in S.KEYS:
        obj = obj.cut(key_window(y,length))
    return obj


def socket():
    """Only the outside tray locates the flange. The shield clears this skirt."""
    collar = c.disc(STOP,.60,1.30)
    pocket = c.disc(WELL,-1,c.SHOULDER).edges('>Z').fillet(.22)
    mouth = c.disc(SEAT.land+c.MOUTH,-1,5)
    trough = c.rounded(c.TROUGH,-55.2,-28.7,-1,5,c.CORNER)
    return (c.on_phone(SEAT,collar),c.on_phone(SEAT,pocket.union(mouth)),c.on_phone(SEAT,trough))


def rest(*, cutter=False):
    """Keep the original exposed rest. Its foot sits ON the new sheet."""
    f = REST_GAP if cutter else 0
    foot = c.rounded(38+2*f,14.5-f,28+f,0 if cutter else SHEET,REST_TOP,6.65+f)
    crest = c.rounded(34+2*f,16.5-f,26+f,1.8,SEAT.rest,4.65+f)
    if not cutter:
        foot = foot.edges('<Z').chamfer(.18)
        crest = crest.edges('>Z').fillet(1.15)
    return foot.union(crest)


def corner_slot():
    # A drop well opens into a lower slot. The square nut moves along
    # the diagonal. The shorter tab on the shield closes the drop well.
    w = SLOT/2
    well = c.block(6.,PORTAL,-w,w,-8,2.2)
    tunnel = c.block(6.,FAR,-w,w,CORNER_SEAT,2.2)
    pilot = c.xy(c.disc(HOLE,-9,2.6),CORNER_R,0)
    # First bridge across the width, then across the narrower slot.
    bridge = c.block(CORNER_R-HOLE,CORNER_R+HOLE,-w,w,.40,.65)
    square = c.block(CORNER_R-HOLE,CORNER_R+HOLE,-HOLE,HOLE,.20,.45)
    return well.union(tunnel).union(pilot).union(bridge).union(square)


def tray():
    shell = outside(SPLIT,c.BACK).edges('>Z').chamfer(.85)
    shell = reliefs(shell.cut(opening(SIDE_ROOM,-6,SHEET)))
    skirt,pocket,trough = socket()
    shell = shell.union(skirt).cut(pocket).cut(trough).cut(rest(cutter=True))
    shell = shell.edges().filter(lambda e: e.geomType()=="CIRCLE" and
            abs(e.radius()-SEAT.land-c.MOUTH)<.001 and abs(e.Center().z-c.BACK)<.001).chamfer(.23)
    sel = cq.selectors.BoxSelector((-27,SEAT.y-56,c.BACK-.01),(27,SEAT.y-28,c.BACK+.01))
    shell = shell.edges(sel).chamfer(.75)
    shell = shell.cut(S.capsule(SHROUD+.26,0,5))
    # One round pilot and one oblong pilot locate the shield. The other
    # recesses allow some differential shrink over the length of the back.
    for key,(x,y) in FASTENERS.items():
        r = REGISTER + (.22 if key in ('ml','mr') else .42)
        loc = (cq.Workplane("XY").slot2D(2*r+.50,2*r).extrude(BED)
               if key=='mr' else c.disc(r,0,BED))
        shell = shell.cut(c.xy(loc.union(c.disc(HOLE,0,5)),x,y))
    cut = corner_slot()
    for key in CORNERS:
        shell = shell.cut(at_corner(cut,key))
    return shell


def rim():
    """The entire rim lifts away from the screen. No PETG peeling step."""
    lip = opening(-1.85,FRONT-1,SPLIT+1)
    space = opening(SIDE_ROOM,-S.D-GLASS_ROOM,SPLIT+1)
    part = outside(FRONT,SPLIT).cut(lip).cut(space)
    part = part.edges('<Z').chamfer(.38)
    part = reliefs(part)
    # A plain round counterbore started an unsupported loop in Orca.
    # Make the seat on two chords, then close across the slot.
    wide = c.disc(HEAD_ROOM,-11,RIM_SEAT)
    cap = c.block(-HOLE,HOLE,-HEAD_ROOM,HEAD_ROOM,RIM_SEAT-.1,RIM_SEAT+.2)
    neck = c.block(-HOLE,HOLE,-HOLE,HOLE,RIM_SEAT+.1,RIM_SEAT+.4).edges("|Z").fillet(.48)
    tool = c.xy(wide.union(cap).union(neck).union(c.disc(HOLE,-10,SPLIT+1)),CORNER_R,0)
    for key in CORNERS:
        part = part.cut(at_corner(tool,key))
    return part


def rear_register():
    # Glass side down. Bridge the square nut trap as two successive
    # 0.20 mm strips. Land each end beyond the square before rounding.
    r = REGISTER
    boss = c.disc(r,1.,BED).edges('>Z').chamfer(.20)
    w = SLOT/2
    pocket = c.block(-w,w,-w,w,-1,BACK_SEAT)
    step = c.block(-HOLE,HOLE,-w-.32,w+.32,1.5,1.8)
    neck = c.block(-HOLE,HOLE,-HOLE,HOLE,1.7,2.).edges("|Z").fillet(.48)
    tool = pocket.union(step).union(neck).union(c.disc(HOLE,1.9,3))
    return boss,tool


def shield():
    """One smooth face including the two-layer floor, apron and camera rim."""
    plate = opening(0.,0,SHEET).edges('<Z').chamfer(.20)
    dip = c.disc(STOP+.40,c.FILM,3)
    well = c.rounded(c.TROUGH,-55.2,-28.7,c.FILM,3,c.CORNER)
    panel = plate.cut(c.on_phone(SEAT,dip.union(well))).union(c.on_phone(SEAT,c.skin(SEAT)))
    # Grow the rim from the same sheet. No separate bead or need to
    # deform a rigid window. Keep the 0.85 mm island margin at its root.
    rim_blank = S.capsule(SHROUD,1.,4.9).edges('>Z').fillet(.22)
    panel = panel.union(rim_blank).cut(S.capsule(.85,-1,6))
    inside = cq.selectors.NearestToPointSelector((0,S.BAR_Y-12.3-.85,4.9))
    panel = panel.edges(inside).chamfer(1.35)
    # The rim is integral. Keep the tongue short of the cable sill.
    panel = panel.cut(c.block(-26.1,26.1,-86,-80.35,-1,2).edges('|Z').fillet(.65))
    post,cut = rear_register()
    for x,y in FASTENERS.values():
        panel = panel.union(c.xy(post,x,y)).cut(c.xy(cut,x,y))
    gate = c.block(6.32,STOP_END,-1.90,1.90,0.,2.0).edges('|Z').fillet(.22)
    gate = gate.edges('<Z').chamfer(.20)
    for key in CORNERS:
        panel = panel.union(at_corner(gate,key))
    return panel


def case():
    return dict(tray=tray(),shield=shield(),rest=rest(),rim=rim())


def nut(z):
    h = NUT/2
    return c.block(-h,h,-h,h,z,z+THICK).cut(c.disc(THREAD,z-.1,z+THICK+.1))


def screw(length):
    head = c.disc(HEAD,0,CAP).edges('>Z').fillet(.56)
    cross = c.block(-1.2,1.2,-.26,.26,CAP-.6,CAP+.2)
    head = head.cut(cross.union(c.turn(cross,90)))
    return head.union(c.disc(THREAD,-length,.1))


def hardware():
    """Envelope gauges. The touching major diameters stand in for M2 threads."""
    parts = {}
    back = c.shift(screw(3),c.BACK)
    front = c.shift(c.invert(screw(10)),RIM_SEAT)
    small = nut(BACK_SEAT-THICK)
    long = nut(CORNER_SEAT)
    for key,(x,y) in FASTENERS.items():
        parts['nut_'+key] = c.xy(small,x,y)
        parts['back_'+key] = c.xy(back,x,y)
    for key in CORNERS:
        parts['trap_'+key] = at_corner(c.xy(long,CORNER_R,0),key)
        parts['front_'+key] = at_corner(c.xy(front,CORNER_R,0),key)
    return parts


def kit(parts, name):
    job = cq.Assembly(name=name)
    for key,part in parts.items():
        color = dict(assembly.TINTS,tray='#405965',rim='#4b6374',keeper='#a23950',
                     axle='#c57936').get(key,'#999d98')
        job.add(part,name=key,color=cq.Color(color))
    return job


def installed():
    return kit({**case(),**hardware(),**steel.pose(steel.swivel())},'glide_r3_assembled')


def coupon(parts):
    """Upper right with one of each fastening. Same positions and orientations."""
    sample = c.block(17.,44.,67.7,87.,-12,7)
    return {k:parts[k].intersect(sample) for k in ('tray','rim','shield')}


def plate(job):
    if job not in ('case','full','coupon'):
        raise ValueError(job)
    parts = case()
    layout = dict(tray=(-86,0),shield=(0,0),rim=(86,0),rest=(0,105))
    if job=='coupon':
        parts = coupon(parts)
        layout = dict(tray=(-28,0),shield=(0,0),rim=(28,0))
    bed = {k:beds.centred(c.invert(v) if k=='tray' else v) for k,v in parts.items()}
    if job=='full':
        # The original hinge fits inside the screen rim on the bed.
        bed.update(hub=beds.centred(steel.hub()),ring=beds.centred(c.invert(steel.ring())),
                   keeper=beds.centred(steel.gate(tool=False,formed=False)))
        layout.update(hub=(86,-18),ring=(86,36),keeper=(111,36))
    name = "glide_r3_"+job
    return beds.group(cq.Assembly(name=name),name,bed,layout)
