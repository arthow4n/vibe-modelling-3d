"""Glide on the combined Q2C plate. Can the two staircases pass each other?

Use the layer footprints from the actual commands, squared off vertically.
At the nominal slide and angle, find the least upward shift of the loop
that clears the carrier. Compare with pin float, without bending anything.
"""
from math import cos, hypot, radians, sin
import sys

from model.pixel_three import hoops
from model.pixel_three.paths import read, sections, window

DZ = .20
# Hinge axis above bed on the inverted loop and on the upright carrier.
LOOP = hoops.GLIDE.top-hoops.HEIGHT
HUB = hoops.HEIGHT-hoops.c.FILM


def section(layers, x, y, lo, hi):
    return [(a-y,b-y,z) for z,lines in layers.items()
            for a,b in sections(lines,x,(y+lo,y+hi))]


def space(rows, y, z):
    """Minimum filament clearance in a sliced transverse section."""
    return min(hypot(max(a-y,y-b,0), max(h-DZ-z,z-h,0))
               for a,b,h in rows)-hoops.c.PIN


def lift(heel, hill, angle):
    # For each loop bead the leading lower corner is lowest after folding.
    # Outside the carrier strip use the crossing of the nearest sloping edge.
    c,s = cos(radians(angle)),sin(radians(angle))
    dy = hoops.travel(angle)
    rise = -5
    for a,b,z in heel:
        y0 = dy+c*b+s*(LOOP-z)
        z0 = c*(LOOP-z)-s*b
        for d,e,h in hill:
            if y0<d:
                if y0+s*DZ<d:
                    continue
                floor = z0+(d-y0)*c/s
            elif y0>e:
                if y0+c*(a-b)>e:
                    continue
                floor = z0+(y0-e)*s/c
            else:
                floor = z0
            rise = max(rise,h-HUB-floor)
    return rise


def free(limit, ok):
    assert ok(0)
    lo,hi = 0,limit
    for _ in range(18):
        mid = (lo+hi)/2
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def check(layers):
    # Inversion about Y exchanges left and right. Include the flats under
    # the outer arms. The origin of each section follows its hinge axis.
    def arm(x):
        return (section(layers,-48.5-x,114.23,-16,-2),
                section(layers,-.5+x,92.6,-16,-2))
    stations = [arm(s*x) for x in (13.1,13.7,14.4,16) for s in (-1,1)]
    bore = sum([section(layers,x,114.23,-3,3) for x in (-62.5,-48.5,-34.5)],[])
    slot = sum([section(layers,x,92.6,-3,6.6) for x in (-19.5,18.5)],[])
    results = []
    for i in range(101):
        angle = hoops.limit()*i/100
        c,s = cos(radians(angle)),sin(radians(angle))
        d = hoops.travel(angle)
        up = max(lift(a,b,angle) for a,b in stations)
        # Pin moves straight up in the slot. The rest of the shift moves
        # the loop relative to the pin. Rotate into inverted bed coordinates.
        slot_room = free(.7,lambda u: space(slot,d,HUB+u)>=0)
        loop_room = free(.7,lambda u: space(bore,s*u,LOOP+c*u)>=0)
        results.append((angle,up,slot_room,loop_room,slot_room+loop_room-up))

    print("Degrees, rise needed, slot room, bore room, spare, mm")
    for row in (results[0],max(results,key=lambda r:r[1]),results[-1],min(results,key=lambda r:r[-1])):
        print(*(round(v,3) for v in row))
    assert min(row[-1] for row in results)>0
    for sign in (-1,1):
        window(layers,"Glide heel",-48.5+sign*14.5,106.8,7,10,1.6,5.0)

    def highest(x,y):
        return max(z for _,_,z in section(layers,x,y,-.09,.09))
    print("Folded planes from glass, mm. Rest, hub, hoop on flat land")
    print(highest(-60,55),highest(-.5,85)+hoops.c.FILM,
          highest(13.2,79.6)+hoops.c.FILM+highest(-62.2,101.23))


if __name__=="__main__":
    check(read(sys.argv[1]))
