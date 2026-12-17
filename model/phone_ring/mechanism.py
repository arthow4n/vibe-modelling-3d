"""P5 in mm. Outside +Z, hinge about X, swivel about Z."""
import cadquery as cq

PLATE = (77,163,3)
WINDOW, LONG = 60,68
PILOT_PLAY, BEAD, LAND = .25,1.5,5.5
BACK, FACE = -6,7.6
JOURNAL, FOOT, PLAY = 38,45,.30
RAMP = (FOOT-JOURNAL)/2
DECK, AXIS = 8,15.8
EYE, BAND, OFFSET = 25,4,24
HALF, ROOT, END = 5.4,9,16.4
EAR_GAP, CONE_GAP, PIVOT = .6,.7,3.6
SLOT, SIDE = 16.85,.3
HEEL, HEEL_T = 19.6,1.6
X, Z, O = (1,0,0), (0,0,1), (0,0,0)


def block(x,y,low,high):
    return cq.Workplane('XY').box(x,y,high-low).translate((0,0,(low+high)/2))


def turned(points):
    return cq.Workplane('XZ').polyline(points).close().revolve(360,(0,0),(0,1))


def oval(stations):
    # Constant axis increments, not a normal offset of the ellipse.
    wires = [cq.Workplane("XY",origin=(0,0,z)).ellipse(
        WINDOW/2+extra,LONG/2+extra).val() for z,extra in stations]
    return cq.Workplane(obj=cq.Solid.makeLoft(wires,ruled=True))


def frame(stretch=0):
    blank = block(*PLATE[:2],0,PLATE[2]).edges('|Z').fillet(9)
    blank = blank.edges('not |Z').chamfer(.5)
    return blank.cut(oval([(-1,stretch),(4,stretch)]))


def bezel():
    # Broad load land faces out. The compliant rim rides over the smaller bead.
    base = oval([(BACK,LAND-.8),(BACK+.8,LAND),(-.6,LAND),(0,LAND-.6)])
    neck = -PILOT_PLAY
    outside = oval([(0,neck),(3.2,neck),(4.7,neck+BEAD),
                    (5.1,neck+BEAD),(6.6,neck),(FACE,neck-.8)])
    bore = turned([(0,BACK-1),(23.4,BACK-1),(23.4,BACK),(22.8,-5.4),
                   (22.8,-4.8),(24.3,-3.3),(24.3,-2.7),(22.8,-1.2),
                   (22.8,2.2),(JOURNAL/2+PLAY,2.2+RAMP),
                   (JOURNAL/2+PLAY,FACE+1),(0,FACE+1)])
    return base.union(outside).cut(bore)


def cap(compress=0):
    # Prescribed inward skirt motion at the bead for the passage check only.
    return turned([(0,BACK),(22.1,BACK),(22.5,-5.6),(22.5,-4.6),
                   (23.8-compress,-3.3),(23.8-compress,-2.7),(22.5-compress,-1.4),
                   (20.5-compress,-1.4),(20.5-compress,-3),(20.5,-4.4),
                   (16,-4.4),(16,-.4),(0,-.4)])


def rail(width,foot,height,top,half):
    outline = [(-foot,0),(foot,0),(foot,height),(width,height+foot-width),
               (width,top),(-width,top),(-width,height+foot-width),(-foot,height)]
    return cq.Workplane('XZ',origin=(0,half,0)).polyline(outline).close().extrude(2*half)


def swivel():
    disk = turned([(0,0),(FOOT/2,0),(FOOT/2,2),(JOURNAL/2,2+RAMP),
                   (JOURNAL/2,DECK),(0,DECK)])
    return disk.cut(rail(SLOT,HEEL+SIDE,HEEL_T+.2,DECK+1,HALF+SIDE))


def cone(side,extra):
    r = PIVOT+extra
    return cq.Workplane(obj=cq.Solid.makeCone(r,.2,r-.2,
        cq.Vector(side*ROOT,0,AXIS),cq.Vector(-side,0,0)))


def yoke():
    body = rail(END,HEEL,HEEL_T,DECK,HALF)
    for side in (-1,1):
        ear = block(END-ROOT,2*HALF,DECK,AXIS+HALF).edges('|Y and >Z').fillet(2)
        body = body.union(ear.translate((side*(END+ROOT)/2,0,0))).union(cone(side,0))
    return body


def loop():
    hub = block(2*(ROOT-EAR_GAP),2*HALF,AXIS-HALF,AXIS+HALF).edges('|X').chamfer(1.5)
    for side in (-1,1):
        hub = hub.cut(cone(side,CONE_GAP))
    neck = block(12,BAND,AXIS,AXIS+11).translate((0,-HALF+BAND/2,0))
    hoop = (cq.Workplane('XZ',origin=(0,-HALF+BAND,AXIS+OFFSET))
            .circle(EYE/2+BAND).circle(EYE/2).extrude(BAND).edges('%CIRCLE').fillet(.8))
    return hub.union(neck).union(hoop)


def parts():
    return dict(frame=frame(),bezel=bezel(),cap=cap(),swivel=swivel(),yoke=yoke(),ring=loop())


def pose(pieces,fold,spin):
    out = pieces.copy()
    out['ring'] = out['ring'].rotate((0,0,AXIS),(1,0,AXIS),fold-90)
    for name in ('ring','yoke','swivel'):
        out[name] = out[name].rotate(O,Z,spin)
    return out


def removal(pieces,distance):
    return {name: (frame(BEAD) if name == 'frame' else part.translate((0,0,-distance)))
            for name,part in pieces.items()}


def rigid_plate():
    plate = cq.Assembly(name='P5_PETG')
    plate.add(bezel().translate((-52,0,-BACK)),name='bezel')
    plate.add(swivel().translate((22,0,0)),name='swivel')
    for name,part in [('ring',loop()),('yoke',yoke())]:
        plate.add(part.rotate(O,X,90).translate((83,28,HALF)),name=name)
    return plate


def friction_plate():
    plate = cq.Assembly(name='P5_TPU')
    plate.add(frame().translate((-34,0,0)),name='frame')
    plate.add(cap().translate((43,0,-BACK)),name='cap')
    return plate
