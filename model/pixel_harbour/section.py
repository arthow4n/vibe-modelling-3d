"""Can a single chord swing inside a round bearing with no carrier?

A sharp, oversized blank is a one-way interference test. Check the actual
rounded CAD afterwards. All axes here are local to the circular pocket.
"""
from math import hypot, sqrt
import numpy as np


def envelope(width, height, center, axis, half, high, angle_stop):
    # For each Y sample use the outer X. The radial extremum at fixed Y,Z
    # occurs there. Allow true Z anywhere between the underside and roof.
    y=np.linspace(center-height,axis,500)
    x=width*np.sqrt(np.maximum(0,1-((y-center)/height)**2))
    roof=np.full_like(x,high)

    result=[]
    for angle in np.linspace(0,angle_stop,round(angle_stop*4)+1):
        c,s=np.cos(np.radians(angle)),np.sin(np.radians(angle))
        # Clip the moving section against the deck. A corner that has
        # risen past the back is allowed to overhang the well.
        bottom=np.full_like(y,-half)
        top=roof.copy()
        if c>1e-8:top=np.minimum(top,(7.-3.2+(y-axis)*s)/c)
        if c<-1e-8:bottom=np.maximum(bottom,(7.-3.2+(y-axis)*s)/c)
        valid=bottom<=top
        if abs(c)<=1e-8:valid &= (3.2-(y-axis)*s<=7.)
        for z in [bottom,top]:
            after=axis+(y-axis)*c+z*s
            r=np.where(valid,np.hypot(x,after),0.)
            i=np.argmax(r)
            result.append((r[i],angle,x[i],y[i],z[i]))
    return max(result)


def bearing():
    # A flat under each printed roller. Use a smaller inscribed circle
    # to screen escape and the circumscribed circle to screen spinning.
    for r in [2.2,2.4]:
        for jaw in [1.8,1.9,2,2.1]:
            if jaw>=r:
                print("possible loss of shoulder",r,jaw)
                continue
            reach=sqrt(r*r-jaw*jaw)
            inside=hypot(20.0,10.5-reach)
            outside=hypot(22.8,10.5+r)
            print("head, half throat, inner r, outer r",r,jaw,round(inside,3),round(outside,3))
    # Bound Y lost to total radial clearance at both ends.
    for movement in [0,.10,.20]:
        inner=21.65-movement
        outer=26.4+movement
        height=1.8+movement
        r=2.2-movement
        if r<=height:
            print("wear per surface, positive radial capture not established",movement)
            continue
        ymin=sqrt(inner**2-(20.0+movement)**2)+sqrt(r*r-height*height)
        ymax=sqrt(outer**2-(22.8-movement)**2)-r
        print("wear per surface, possible Y span",movement,round(ymin,3),round(ymax,3))


if __name__=="__main__":
    for shape in ((17.4,17.4,0.,13.4),(16.7,15.7,-2.4,10.5),(16.3,15.15,-3.,10.4),(16.3,15.4,-2.8,10.4)):
        for end in (60,80,90,95,100):
            row=envelope(*shape,2.2,2.9,end)
            print("blank, fold",shape,end,"max radial, angle, xyz", np.round(row,3))
    bearing()
