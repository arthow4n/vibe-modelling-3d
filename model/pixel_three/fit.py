"""Solid checks, in millimetres. Does not simulate fabric, friction or TPU strain."""
from math import atan2, degrees, hypot
import sys

from model.pixel_grip.openings import openings
from model.pixel_three import arch, assembly as a, beds, casework as c, hoops


def separate(x,y):
    # Allow exact seating, including the two circular cam tangencies.
    i,j = x.val(),y.val()
    if i.distance(j)<.00001:
        cut = i.intersect(j)
        assert cut.Volume()<1.e-5, [(u.Volume(),u.Center().toTuple()) for u in cut.Solids()]


def pin_walk(model):
    """Rigid circular mouth. Include carrier float, decentring and pin skew.

    At X = ±18.5 the two cheeks surround the full pin. Each transverse
    section contains at least a circle of pin radius. Bound the height
    even on Bow by granting the whole width of the pointed bore its
    maximum height. Ignore any help from the hoop between the cheeks.
    """
    wall = beds.SEATS[model.name].land + 2*c.MOUTH
    station = 18.5
    gap = c.BORE-c.PIN
    up = gap if model.slide else 1.48-c.PIN
    yaw = (model.slide+2*gap)/(2*station)
    pitch = (up+gap)/(2*station)
    # A tilted end can put its lowest point just behind the end centre.
    stop = wall+c.PIN*pitch
    end = hoops.LENGTH/hypot(1,yaw,pitch)-stop
    assert end>station+c.PIN
    high = hoops.HEIGHT+c.FLOAT+up+(stop-station)*pitch
    low = hoops.HEIGHT-gap-(stop-station)*pitch
    # The straight wall extends from the shoulder up to the chamfer.
    overlap = c.BACK-.23-(high-c.PIN/hypot(1,pitch))
    assert overlap>0 and low>c.SHOULDER
    print(model.name,"with tilt, opposite engagement and vertical overlap",
          round(end-hoops.OUTER-hoops.PLAY,3),round(overlap,3),flush=True)


def hoop(model, parts):
    m = beds.LOOPS[model]
    ring, hub, pin = (parts[n] for n in ("ring","hub","axle"))
    # Align on the closed seats first, feed the pin before installing the hub.
    for z in (5,1,.1):
        separate(c.shift(ring,z),hub)
    for x in (43,24,17,5,0):
        for obj in (hub,ring):
            assert c.xy(pin,x,0).val().distance(obj.val())>.18
    end = hoops.limit()
    for b in (0,.5,2,4,8,12,16,end,20,25,30,40,60,75,90,100,105,110):
        travel = min(m.slide,hoops.travel(min(b,end)))
        moved = hoops.fold(m, ring,b,travel)
        separate(moved,hub)
        if b in (0,8,end,40,90,105):
            # A displaced side beam must pass beside its ramp.
            for x in (-hoops.PLAY+.001,hoops.PLAY-.001):
                separate(c.xy(moved,x,0),hub)
        if b<=end and m.slide:
            assert moved.val().distance(hub.val())<1.e-5
        assert moved.val().BoundingBox().zmin>c.FILM
        if b>end and m.slide:
            # If it lifts clear, either branch of the long slot is possible.
            for s in (0,1.8):
                separate(hoops.fold(m, ring,b,s),hub)
    for b,travel in ((-1,0),(125,m.slide)):
        assert hoops.fold(m,ring,b,travel).val().intersect(hub.val()).Volume()>.1
    # Bound axial travel against a rigid mouth. TPU displacement isn't included.
    seat=beds.SEATS[model]
    to_wall=seat.land+c.MOUTH
    retained=hoops.LENGTH-to_wall-hoops.OUTER-hoops.PLAY
    print("Opposite cheek engagement after pin walk",round(retained,2),flush=True)
    assert retained>2.5
    pin_walk(m)


def archway(parts):
    hub=parts["hub"]
    # Thread one link up from the open back. Keep the lug below its rail.
    # Rotate about the heel with the heel already on the shield plane.
    vertical = degrees(atan2(arch.FOOT,arch.DROP))
    for name,direction in (("inner",1),("outer",-1)):
        link = parts[name]
        def stand(swing):
            x = link.rotate((0,direction*arch.FOOT,arch.TOE),
                            (1,direction*arch.FOOT,arch.TOE),-direction*swing)
            return c.xy(x,0,-direction*arch.SHIFT)
        for depth in (21,12,6,2,0):
            separate(c.xy(c.shift(stand(vertical),-depth),0,direction*4.8),hub)
        for travel in (3,1,0):
            separate(c.xy(stand(vertical),0,direction*travel),hub)
        for swing in (vertical-3,vertical-7,arch.position(arch.SHIFT,arch.SHIFT)[2]):
            separate(stand(swing),hub)
    print("Feet through from the back and upright",flush=True)
    vault = hub.intersect(c.block(18.181,21.919,-24,-20.30,5.49,8))
    for u,v in [(0,0),(.1,0),(0,.1),(.25,0),(.5,0),(1,0),(2,0),(3,0),(6,0),(9,0),(13,0),
                (arch.SHIFT,0),(arch.SHIFT,7),(arch.SHIFT,arch.SHIFT),
                (0,arch.SHIFT),(0,8),(0,12),(.5,arch.SHIFT),(10,10)]:
        objs=[hub]
        for n in ("inner","outer","roller","axle"):
            item=arch.move(parts[n],n,u,v)
            assert item.val().BoundingBox().zmin>=c.FILM-1.e-5
            if n=="outer" and u<=6:
                # The parked foot passes under the little guide roof.
                tip = item.intersect(c.block(18.48,21.62,-25,-20.30,1,7))
                if tip.val().Solids():
                    space = tip.val().distance(vault.val())
                    print("Foot travel",u,v,"to roof",round(space,3),flush=True)
                    assert space>.28
            for other in objs:
                separate(item,other)
            objs.append(item)
        if u==v==arch.SHIFT:
            for x in (42,23,10,0):
                for obj in objs[:-1]:
                    bare=arch.move(arch.pin(headed=False),"axle",u,v)
                    separate(c.xy(bare,x,0),obj)
    print("Both ends and the centre fold without solid overlap",flush=True)


def mount(model, blank, phone):
    print(model,flush=True)
    seat=beds.SEATS[model]
    shell=a.case(model,blank)
    trial=c.on_phone(seat,c.installed(c.frame(seat,trial=True)))
    grip=a.swivel(model)
    separate(shell["guard"],phone)
    separate(shell["guard"],shell["shell"])
    separate(shell["shell"],phone)
    separate(shell["shield"],phone)
    for name in ("shield","rest"):
        if name in shell:
            for body in (trial,shell["shell"]):
                separate(body,shell[name])
    # Pass the open mechanism through the throat from the phone side.
    open_pose=a.pose(model,grip,fold=90,usb=arch.SHIFT,camera=arch.SHIFT)
    case=shell["shell"]
    for key,item in open_pose.items():
        if key=="hub":
            for up in (0,c.FLOAT):
                loaded=c.shift(item,up)
                separate(loaded,trial)
                overlap=loaded.val().intersect(case.val()).Solids()
                print("Rise",up,"pad overlaps (mm³)",[round(w.Volume(),4) for w in overlap],flush=True)
                if seat.pad_gap>0:
                    assert not overlap
                    for y in (.07,.19):
                        cut = c.xy(loaded,0,y).val().intersect(case.val())
                        assert len(cut.Solids())==int(y>seat.pad_gap)
                else:
                    assert len(overlap)==3
                for cut in overlap:
                    p=cut.Center()
                    assert p.x**2+(p.y-seat.y)**2 > (seat.flange-.11)**2
            separate(item,shell["shield"])
        else:
            for back in (28,15,4,0):
                separate(c.shift(item,-back),case)
    print("Capture",seat.flange-seat.land-c.MOUTH,"camera gap",shell["guard"].val().distance(phone.val()),flush=True)
    if model=="span":
        archway(grip)
    else:
        hoop(model,grip)


if __name__=="__main__":
    blank=c.shell_blank()
    phone=a.phone()
    openings(c.shift(blank,c.reference.old.g.REAR-c.BACK).val())
    for name in sys.argv[1:] or beds.SEATS:
        mount(name,blank,phone)
