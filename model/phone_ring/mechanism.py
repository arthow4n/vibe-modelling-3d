"""P4. Millimetres, outside +Z, fold about X, swivel about Z."""
import cadquery as cq

PLATE = (77, 163, 3)
WINDOW, PLUG, FLANGE = 60, 59.4, 70
KEY_Y, KEY_X, KEY_DEPTH, KEY_CLEAR = 26.4, 14, 6.4, .3
JOURNAL, FOOT, RADIAL = 38, 45, .30
LIP, TRACK, FOOT_T = 2.8, 4.8, 3.2
SEAT = 0
BACK = 2.8
TAB_Y, TAB_W, TAB_END = 32.5, 2.4, 24
ROOT_X, PUSH_X, STROKE = -33, 21, 6
DOG_Y, DOG_X, DOG_TIP = TAB_Y-.3, 14, TAB_Y+1.4
DOG_Z = PLATE[2]+.3
SHOULDER = SEAT + TRACK
DECK = SHOULDER + LIP + .6
AXIS = DECK + 7.6
PIN, PIN_PLAY = 6, .3
EYE, BAND, GAUGE, OFFSET = 25, 4.8, 4.8, 24
GAP, EAR, THRUST = 18, 6, 1.2
BARREL = GAP - 2 * THRUST
ROOT = GAP/2 + EAR
CLIP_T, SLOT_T, SLOT_W = 2.4, 2.8, 3.4
SLOT_X = ROOT + .4 + SLOT_T/2
X, Z, O = (1, 0, 0), (0, 0, 1), (0, 0, 0)


def disk(d, bottom, height, bore=None):
    face = cq.Workplane('XY', origin=(0, 0, bottom)).circle(d/2)
    if bore:
        face = face.circle(bore/2)
    return face.extrude(height)


def block(x, y, low, high):
    return cq.Workplane('XY').box(x, y, high-low).translate((0, 0, (low+high)/2))


def keyed(part):
    for side in (-1, 1):
        cut = block(KEY_X+2*KEY_CLEAR, KEY_DEPTH+2*KEY_CLEAR, -4, 4)
        part = part.cut(cut.translate((0, side*KEY_Y, 0)))
    return part


def relief():
    # Keep solid key guides on both sides. A separate finger opening reaches
    # the free end. Round the two slit ends at the cantilever root.
    guide = DOG_X/2 + KEY_CLEAR
    shape = cq.Workplane("XY").polyline([
        (ROOT_X,TAB_Y-2), (-guide,TAB_Y-2), (-guide,26), (guide,26),
        (guide,TAB_Y-2), (16,TAB_Y-2), (16,28.5), (25,28.5), (25,42),
        (ROOT_X,42)]).close().extrude(PLATE[2])
    for y in (TAB_Y-1, TAB_Y+TAB_W+1):
        shape = shape.union(disk(2,0,PLATE[2]).translate((ROOT_X,y,0)))
    return shape


def tongue(travel):
    # Prescribed cantilever envelope, not a force or recovery prediction.
    def edge(x):
        t = (x-ROOT_X)/(PUSH_X-ROOT_X)
        return TAB_Y + travel*(t*t*(3-t)/2 if t <= 1 else 1+1.5*(t-1))
    xs = list(range(ROOT_X,TAB_END+1,3))
    points = [(x,edge(x)) for x in xs] + [(x,edge(x)+TAB_W) for x in reversed(xs)]
    return (cq.Workplane('XY').polyline(points).close().extrude(PLATE[2])
            .edges('|Z').edges('>X').fillet(.6))


def frame(north=0, south=0):
    blank = block(*PLATE[:2], 0, PLATE[2]).edges('|Z').fillet(9)
    blank = blank.cut(disk(WINDOW, -1, PLATE[2]+2))
    for angle,travel in [(0,north),(180,south)]:
        blank = blank.cut(relief().rotate(O,Z,angle))
        blank = blank.union(tongue(travel).rotate(O,Z,angle))
    return blank


def flange():
    # Flats leave both sliding tongues clear of the flange.
    base = disk(FLANGE, -BACK, BACK).edges('<Z').chamfer(.6)
    return keyed(base.intersect(block(72,63.2,-BACK,0))).union(disk(27, SEAT, 1))


def slot_profile():
    # Local U spans the opening, V points up in the print.
    w = SLOT_W/2
    return [(-w, 0), (w, 0), (w, SLOT_T), (.45, SLOT_T+w-.45),
            (-.45, SLOT_T+w-.45), (-w, SLOT_T)]


def bezel():
    rim = disk(PLUG, SEAT, TRACK, FOOT+2*RADIAL)
    rim = rim.union(disk(PLUG, SHOULDER, LIP, JOURNAL+2*RADIAL))
    for side in (-1, 1):
        stem = block(DOG_X, DOG_Y-27, SEAT, TRACK+LIP).translate((0,(DOG_Y+27)/2,0))
        cap = block(10, DOG_TIP-28, DOG_Z, TRACK+LIP).translate((0,(DOG_TIP+28)/2,0))
        rim = rim.union(stem.union(cap).rotate(O,Z,90*(1-side)))
        tenon = block(KEY_X, KEY_DEPTH, -8.6, SEAT).edges('<Z').chamfer(.45)
        slot = cq.Workplane('YZ', origin=(-KEY_X/2-1, 0, -BACK+.2)).polyline(
            [(u,-v) for u,v in slot_profile()]).close().extrude(KEY_X+2)
        rim = rim.union(tenon.cut(slot).translate((0, side*KEY_Y, 0)))
    return rim.edges('>Z').chamfer(.4)


def axial(d, x, length):
    return cq.Workplane('YZ', origin=(x, 0, AXIS)).circle(d/2).extrude(length)


def drilled(part):
    # Short, flat crown tangent to the round bore via 45 degree transitions.
    r = PIN/2 + PIN_PLAY
    a = r/2**.5
    b = 2*a-r-.3
    crown = cq.Workplane('YZ', origin=(-20, 0, AXIS)).polyline(
        [(-a, a), (-b, r+.3), (b, r+.3), (a, a)]).close().extrude(40)
    return part.cut(axial(2*r, -20, 40).union(crown))


def swivel():
    turn = disk(FOOT, SHOULDER-FOOT_T, FOOT_T).union(disk(JOURNAL, SHOULDER, DECK-SHOULDER))
    for side in (-1, 1):
        cheek = block(EAR, 12, DECK, AXIS+6).edges('|X and >Z').fillet(3)
        turn = turn.union(cheek.translate((side*(GAP+EAR)/2, 0, 0)))
    return drilled(turn)


def loop():
    base = AXIS-5.4
    barrel = block(BARREL, 10.8, base, AXIS+5.4).edges('|X').chamfer(2)
    bridge = block(12, 9, base, base+GAUGE).translate((0, 5.5, 0))
    hoop = disk(EYE+2*BAND, base, GAUGE, EYE).translate((0, OFFSET, 0))
    body = barrel.union(bridge).union(hoop)
    # Round both finger rims, keeping the full throat at mid-height.
    return drilled(body.edges('%CIRCLE').fillet(.8))


def axle():
    rod = axial(PIN, -ROOT-.3, SLOT_X+5+ROOT+.3)
    head = axial(10, -ROOT-2.7, 2.4)
    slot = cq.Workplane('XZ', origin=(SLOT_X-SLOT_T/2, 6, AXIS)).polyline(
        [(v,u) for u,v in slot_profile()]).close().extrude(12)
    return rod.union(head).cut(slot)


def keeper(span, squeeze=0):
    """Head on left. Squeeze is a clearance proxy at the barb, per side."""
    a = span/2+.3
    # Two 0.9 mm beams, 1.2 mm split. Shoulder behind each ramp.
    upper = [(-a-3, 0), (-a-3, 3.4), (-a, 3.4), (-a, 1.5),
             (a, 1.5-squeeze), (a, 2.1-squeeze), (a+3, 1.45-squeeze),
             (a+3, .6-squeeze), (a, .6-squeeze), (-a-1, .6), (-a-1, 0)]
    return cq.Workplane('XY').polyline(upper+[(x,-y) for x,y in upper[-2:0:-1]]).close().extrude(CLIP_T)


def rear_clip(y, squeeze=0):
    return keeper(KEY_X, squeeze).translate((0, y, -BACK-CLIP_T))


def lock_clip(squeeze=0):
    # Local X -> Y, Y -> Z, Z -> X
    clip = keeper(PIN, squeeze).rotate(O, X, 90).rotate(O, Z, 90)
    return clip.translate((SLOT_X-CLIP_T/2, 0, AXIS))


def washer(kind, height):
    if kind == 'base':
        return disk(32, 0, height, 28)
    if kind == 'ear':
        return disk(10, 0, height, 6.8)
    raise ValueError(kind)


def parts():
    pieces = dict(frame=frame(), flange=flange(), bezel=bezel(), swivel=swivel(),
                  ring=loop(), axle=axle(), latch=lock_clip(), south=rear_clip(-KEY_Y),
                  north=rear_clip(KEY_Y), pad=washer('base', TRACK-FOOT_T).translate((0,0,SEAT)))
    for name, start in [('left', -GAP/2), ('right', BARREL/2)]:
        pieces[name] = washer('ear', THRUST).rotate(O, (0,1,0), 90).translate((start,0,AXIS))
    return pieces


def pose(pieces, fold, spin):
    out = pieces.copy()
    out['ring'] = out['ring'].rotate((0,0,AXIS), (1,0,AXIS), fold)
    for name in ('ring', 'axle', 'latch', 'swivel', 'left', 'right'):
        out[name] = out[name].rotate(O, Z, spin)
    return out


def removal(pieces, distance):
    """Both integral tabs spread. All other bodies move as one toward -Z."""
    return {key: (frame(STROKE,STROKE) if key == 'frame' else part.translate((0,0,-distance)))
            for key,part in pose(pieces,90,0).items()}


def lay(assembly, name, part, x, y):
    b = part.val().BoundingBox()
    assembly.add(part.translate((x-b.center.x, y-b.center.y, -b.zmin)), name=name)


def rigid_plate():
    pieces = parts()
    pieces['bezel'] = pieces['bezel'].rotate(O, X, 180)
    pieces['axle'] = pieces['axle'].rotate(O, (0,1,0), -90)
    pieces['latch'] = keeper(PIN)
    plate = cq.Assembly(name='P4_PETG')
    for name,x,y in [('frame',-72,0), ('bezel',10,41), ('flange',10,-41),
                     ('swivel',76,53), ('ring',76,-6), ('axle',61,-48),
                     ('latch',85,-48), ('south',67,-65), ('north',97,-65)]:
        lay(plate, name, pieces[name], x, y)
    return plate


def friction_plate():
    plate = cq.Assembly(name='P4_TPU')
    for x, shift in [(-42,-.2), (0,0), (42,.2)]:
        for kind, y, h in [('base',0,TRACK-FOOT_T), ('ear',28,THRUST), ('ear',44,THRUST)]:
            height = h+shift if kind == "ear" or shift <= 0 else h+.4
            lay(plate, f'{kind}_{round(height*10)}_{y}', washer(kind,height), x, y)
    return plate
