"""Reproduce the R2 bearing, assembly, capture, handling and misuse checks.

No deformations, friction, print error or lifetime are predicted. The hand
and accessory studies in the same folder use the matching browser meshes.
"""
from math import hypot

from model.pixel_three import assembly, casework as c, hoops, steel as s
from model.pixel_three.fit import separate

EPS = 1e-5   # geometric roundoff, mm / mm³


def interference(a, b):
    common = a.val().intersect(b.val())
    assert common.isValid()
    return common.Volume()


def clearance(a, b, goal):
    d = a.val().distance(b.val())
    assert d > goal-EPS, (d, goal)
    return d


def path(parts):
    hub, ring, pin, keeper = [parts[k] for k in ("hub", "ring", "axle", "keeper")]
    raw = s.gate(tool=False, formed=False)
    assert abs(raw.val().Volume()-keeper.val().Volume()) < EPS
    # Cover the full entry translation with one cylinder, through the
    # upright band, from a clear start 54 mm to the right of nominal.
    start = s.AXIS_X-s.LENGTH/2
    length = s.LENGTH+54
    feed = c.xy(c.crossbar(s.RADIUS, length, s.Y, s.Z), start+length/2, 0)
    upright = hoops.fold(s.BAND, ring, 90, 0)
    print("Continuously swept insertion, hub / ring gaps",
          clearance(feed,hub,.2),clearance(feed,upright,.15))
    # Reverse order, walking out and omitted key. The latter clears the
    # whole rightward sweep, including the point the left bearing is lost.
    assert interference(feed, keeper) > 1
    assert clearance(feed,hub,.2) > 0
    assert interference(c.shift(keeper,-.35),hub) > .3
    assert interference(c.xy(keeper,.45,0),hub) > .3
    assert interference(c.shift(raw,-.35),hub) < EPS
    # Approach the two projected posts with a flat 2.45 mm end, then
    # a wider shank. Heat flow, tool wobble and forming are unmodelled.
    danger = []
    for sign in (-1, 1):
        tip = c.disc(1.225,s.COUNTER+s.HEAD_H,12).union(c.disc(4,11.9,42))
        tool = c.xy(tip,s.STUD_X,s.MID+sign*s.PITCH)
        print("Forming tip to hub, ring, pin",*(round(clearance(tool,body,.1),3)
              for body in (hub,ring,pin)))
        separate(tool,keeper)
        danger.append(interference(tool,upright))
    print("Hot shank to upright hoop, mm³",danger)
    assert max(danger)>EPS
    # Both ends are closed with the carrier alone. Sweep the entire
    # translating pin, not a few endpoints, then challenge both stops.
    bottom = s.Y
    top = bottom+s.BAND.slide
    sweep = (pin.union(c.xy(pin,0,s.BAND.slide))
             .union(c.block(start,start+s.LENGTH,bottom,top,s.Z-s.RADIUS,s.Z+s.RADIUS)))
    print("Moving dowel gaps to carrier and keeper",
          clearance(sweep,hub,.2),clearance(sweep,keeper,.2))
    for sign,stop in ((-1,hub),(1,keeper)):
        for y in (0,.9,1.8,2.7,3.6):
            at = c.xy(pin,0,y)
            separate(c.xy(at,sign*.25,0),stop)
            vol = interference(c.xy(at,sign*.55,0),stop)
            assert vol > .7, (sign, y, vol)
        print("Side",sign,"obstructed 0.30 beyond nominal end of float")
    # Full entry would not detect a missing stop.
    old = hoops.ax(s.BAND)
    old_hub, old_ring = hoops.hub(s.BAND), hoops.band(s.BAND)
    for x in (-5,5):
        for obj in (old_hub,old_ring):
            clearance(c.xy(old,x,0),obj,.19)
    print("R1 negative control clears with one end of the pin out of its cheek")


def motion(parts):
    hub, ring, pin, keeper = [parts[k] for k in ("hub", "ring", "axle", "keeper")]
    end = hoops.limit()
    # Same geometry in reverse when guided back onto both ramps.
    samples = [i/2 for i in range(35)]+[end]+list(range(18,111,2))
    tests = 0
    for fold in samples:
        slide = hoops.travel(fold) if fold<=end else s.BAND.slide
        band = hoops.fold(s.BAND,ring,fold,slide)
        separate(band,hub)
        clearance(band,keeper,.77)
        clearance(band,c.xy(pin,0,slide),.15)
        assert band.val().BoundingBox().zmin>c.FILM
        tests += 1
        if fold <= end:
            assert band.val().distance(hub.val()) < EPS
        if fold in (0,5,10,15,end,20,30,40,60,90,100,104,110):
            for x in (-s.PLAY+.001,s.PLAY-.001):
                separate(c.xy(band,x,0),hub)
                tests += 1
        if fold>end:
            for travel in (0,1.8):
                separate(hoops.fold(s.BAND,ring,fold,travel),hub)
                tests += 1
    for fold,travel in ((-1,0),(125,s.BAND.slide),(0,s.BAND.slide)):
        assert interference(hoops.fold(s.BAND,ring,fold,travel),hub)>.1
    print(tests,"fold poses including alternative travels and lateral play. Peak on ramp",end)


def mounts(parts):
    case = assembly.case("glide")
    frame = c.on_phone(c.TRACK,c.installed(c.frame(c.TRACK,trial=True)))
    closed = s.pose(parts)
    phone = assembly.phone()
    for name,obj in {**case, **closed}.items():
        assert obj.val().isValid() and len(obj.val().Solids())==1, name
        separate(obj,phone)
    # A second check outside the upright assembly sequence. Inspect
    # installed extremes with the flange against each shoulder.
    for rise in (0,c.FLOAT):
        for name,obj in closed.items():
            body = c.shift(obj,rise)
            separate(body,case["shield"])
            separate(body,case["rest"])
            separate(body,frame)
            if name != "hub":
                separate(body,case["shell"])
            else:
                pads = body.val().intersect(case["shell"].val()).Solids()
                assert len(pads)==3
                print("Rise",rise,"three soft pads, mm³",[round(p.Volume(),4) for p in pads])
                for pad in pads:
                    centre = pad.Center()
                    assert hypot(centre.x,centre.y-c.TRACK.y)>c.TRACK.flange-.11
    # At every angle the keeper stays within the bearing cylinder.
    envelope = c.disc(c.TRACK.land, c.FILM, s.BAND.top)
    assert parts["keeper"].val().cut(envelope.val()).Volume() < EPS
    # No changes to the flange bearing faces in the annulus that takes
    # thrust, the height or the external finger loop away from the pin.
    before = hoops.hub(s.BAND)
    thrust = c.disc(28,0,c.FILM+c.RIM).cut(c.disc(c.TRACK.land, -1, 4))
    leg = c.block(-18,18,-34,s.Y-2,0,8)
    for name, old, crop in (("hub",before,thrust),("ring",hoops.band(s.BAND),leg)):
        first = old.intersect(crop).val()
        second = parts[name].intersect(crop).val()
        change = first.cut(second).Volume()+second.cut(first).Volume()
        print(name,"interface difference mm³",change)
        assert change<EPS


if __name__=="__main__":
    parts = s.swivel()
    path(parts)
    motion(parts)
    mounts(parts)
