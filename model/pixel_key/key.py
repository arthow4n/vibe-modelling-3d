"""Key study. A guided centre button drives two eccentric pins on the bow.

Glass Z=0, camera +Y. Sliding and rotation are relative to the wheel.
"""
from math import cos, sin, radians, sqrt
import cadquery as cq
from model.pixel_bridge.bridge import (BACK, COVER, THRUST, FOOT, FREE,
    cylinder, dummy, invert, move, rounded, sleeve, block, disc, outlines,
    RUNNING, REGISTER, END, SLOT, SIDE, TIP, LAND)
from model.pixel_bridge import bridge

Y = -46.5
RACE, BEAD, BODY = 29.35, 32.35, 2.2
CROWN = 6.5
HEIGHT, RADIUS = 3.00, 2.20
OUTER, INSIDE, LENGTH, BEND = 17.,12.6,27.60,15.40
CRANK, LEAD, PIN = 1.20,30.,1.0
OFFSET = 1.15
AXIS = Y+OFFSET
CAP = CRANK*sin(radians(LEAD))+PIN
ACTIVE = 94.
ROOF = HEIGHT+CAP+1.60
COLORS = dict(bridge.COLORS, key='#edb847', ring='#d57744', rotor='#367579', plate='#cfdfdc')

def wheel(r,z,t):
    return move(disc(r,z,t),y=Y)

def lift(q,angle):
    return q.rotate((0,AXIS,HEIGHT),(1,AXIS,HEIGHT),angle)

def turn(q,angle):
    return q.rotate((0,Y,0),(0,Y,1),angle)

def pin(angle):
    a = radians(LEAD-angle)
    return AXIS-CRANK*cos(a), HEIGHT+CRANK*sin(a)

def stroke(angle):
    return pin(0)[1]-pin(angle)[1]

def ring():
    def limb(w,l,r,b,t):
        return block(-w,w,0,l,b,t).edges('|Z and >Y').fillet(r)
    bow=limb(OUTER,LENGTH,BEND,-.8,CAP)
    bow=bow.cut(limb(INSIDE,LENGTH-2.85,BEND-4.4,-3,3))
    bow=bow.edges('>Z and not <Y').fillet(.42)
    bow=bow.edges('<Z and not <Y').fillet(.55)
    stub=cylinder(RADIUS,END,0,0).edges('%CIRCLE').chamfer(.15)
    # Lay the top face on the bed with a bevel into the first tracks.
    clip=(cq.Workplane('YZ',origin=(-24,0,0))
          .polyline([(-4,-3),(4,-3),(4,-1),(1.40,CAP),(-1.40,CAP),(-4,-1)]).close().extrude(48))
    stub=stub.intersect(clip).cut(block(-INSIDE,INSIDE,-4,4,-4,4))
    foot=(cq.Workplane('YZ',origin=(INSIDE,0,0))
        .polyline([(0,-RADIUS),(2,-RADIUS),(8,-.8),(10,-.8),(10,CAP),(0,CAP)])
        .close().extrude(OUTER-INSIDE).edges('|Y and >Z').fillet(.42))
    body=bow.union(foot).union(foot.mirror('YZ')).union(stub)
    y,z=pin(0)
    peg=(cylinder(PIN,13.75,y-AXIS,z-HEIGHT)
         .cut(block(-9.3,9.3,-4,4,-4,4)))
    return move(body.union(peg),y=AXIS,z=HEIGHT)

def key():
    # Keep the central load line directly over both short pins.
    plank = rounded(23.6,Y-1.60,Y+1.60,HEIGHT+CAP,ROOF,.4)
    cheek = move(rounded(2.5,Y-4.85,Y+4.85,HEIGHT+CAP,ROOF,.35),x=8.95)
    # The button prints face down. A sloping return grows out
    # one layer at a time and bears on a matching pair of ledges.
    for j in (-1,1):
        foot=(cq.Workplane("XZ",origin=(0,Y+3.75*j+1.10,0))
              .polyline([(7.70,2.65),(11.60,2.65),(11.60,3.55),
                         (10.20,4.95),(7.70,4.95)]).close().extrude(2.20))
        cheek=cheek.union(foot)
    return plank.union(cheek).union(cheek.mirror('YZ')).edges('>Z').fillet(.24)

def rotor():
    bottom=COVER+FREE/2
    flange=(wheel(BEAD,bottom,bottom+FOOT).edges('<Z').chamfer(.18).edges('>Z').fillet(.20))
    base=flange.union(wheel(RACE,bottom+FOOT-.2,BODY).edges('>Z').fillet(.2))
    cheeks=rounded(50.,AXIS-4.90,AXIS+4.90,BODY-.3,CROWN,1.5).edges('>Z').fillet(.75)
    dy=RADIUS+SLOT
    knee=dy*(sqrt(2)-1)+.10
    arch=(cq.Workplane('YZ',origin=(-END-TIP,AXIS,HEIGHT))
         .polyline([(-dy,-4),(dy,-4),(dy,knee),(knee,dy),(-knee,dy),(-dy,knee)])
         .close().extrude(2*(END+TIP)))
    wall=OUTER+SIDE
    opening=block(-wall,wall,Y-10.,AXIS+10.,-1,8)
    base=base.union(cheeks).cut(arch.union(opening))
    base=base.cut(rounded(21.,Y-24,Y+24,-1,4,2.4))
    # Four straight lands react the key. A shoulder across each outer
    # return keeps the button captive should the swivel be inverted.
    guide=move(rounded(5.0,-12.9,12.9,bottom,5.25,.50),x=9.70,y=Y)
    guide=guide.union(block(10.45,12.20,Y-6.4,Y+6.4,5.0,5.85))
    cavity=(cq.Workplane("XZ",origin=(0,Y+5.10,0))
            .polyline([(7.45,-1),(11.85,-1),(11.85,3.60),
                       (10.45,5.0),(10.45,7.),(7.45,7.)]).close().extrude(10.20))
    guide=guide.cut(cavity)
    guide=guide.cut(block(5,13,Y-2.35,Y+2.35,-1,8))
    return base.union(guide).union(guide.mirror('YZ'))

def shield():
    sheet = outlines().intersect(block(-45,45,-88,88,0,THRUST))
    return sheet.cut(wheel(BEAD+REGISTER,COVER,5))

def pads():
    r,w=31.05,1.25
    def bar(x0,x1,y0,y1):
        return block(x0,x1,y0,y1,BACK-.25,LAND)
    arc=wheel(r+w,BACK-.25,LAND).cut(wheel(r-w,3.,8.))
    arc=arc.intersect(bar(11,35,Y-20.,0))
    stub=bar(8,20,8.5,11.5)
    branch=bar(10.,12.5,8.5,16.)
    side=arc.union(bar(18.-w,18.+w,-24.,33.8))
    side=side.union(bar(8.,20.,-11.5,-8.5)).union(bar(10.,12.5,-16.,-8.5))
    side=side.union(stub).union(branch).union(bar(11,24,31.8,34.4))
    return side, side.mirror('YZ')

def plate():
    sheet = outlines().intersect(block(-45,45,-88,88,THRUST,BACK))
    plate=sheet
    for pad in pads():
        plate=plate.union(pad)
    # Cut last. A radial strip at the USB end of a straight land can
    # clear the folded arm at zero and still obstruct a partial swivel.
    return plate.cut(wheel(RACE+RUNNING,0,LAND+1))

def installed():
    return dict(plate=plate(), rotor=rotor(),ring=ring(),key=key(),shield=shield(),
                sleeve=sleeve(fitted=True),dummy=dummy())
