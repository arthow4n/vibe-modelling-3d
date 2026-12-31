"""Stroke, reset and capture bounds for an arch and an edge pull.

All dimensions in mm. Positive Z out of case, positive Y toward camera.
No pad friction, nails or secondary contacts in the edge calculation.
"""
from math import acos, asin, cos, degrees, radians, sin, sqrt


def extension(radius, angle, edge=1.8, centre=4.2):
    # Near lip centre is q beyond the end of the handset at Y=0, Z<=0.
    # Useful contact from inside the loop points towards USB and out of
    # the case. Compute how much extension avoids the top corner.
    a=radians(angle)
    gap=radius+edge
    height=centre-gap*sin(a)
    inside=gap*cos(a)
    clearance=sqrt(max(0.,radius**2-max(0.,height)**2))
    return inside+clearance+edge


def ramp(radius,stroke,mu):
    # A two-way single-home cosine cam has a flat derivative at 180.
    # Even granting axial compression, Coulomb friction prevents centring
    # wherever the tangential gradient is <= mu.
    ratio=2*radius*mu/stroke
    if ratio>=1:return 180.
    return degrees(asin(ratio))


def entry():
    # 28 mm opening, 3.8 mm treadle stroke across 87 degrees at a
    # 3 g arch mass. Worst gravity torque is at a horizontal moment arm.
    torque=.003*9.81*16.
    print("ideal treadle worst input N",torque*radians(87)/3.8)
    # Minimum projected length of the inside face of the crosspiece
    # in the treadle height interval. Explicitly try a reversed arch.
    for yaw in (0,90,180):
        # At zero lift, rear member is X +/-14 and Y in [23,27].
        # Clip its rectangle to the depressed plate in the horizontal plane.
        x0,x1,y0,y1={0:(-14,14,23,27),90:(-27,-23,-14,14),
                     180:(-14,14,-27,-23)}[yaw]
        dx=max(0.,min(x1,12.5)-max(x0,-12.5))
        dy=max(0.,min(y1,21.5)-max(y0,-35.))
        print("initial arch yaw, plate interference mm3, crown only",yaw,dx*dy*1.3)
    print("return cam: radius, stroke, guide friction, jam range each side of reversal")
    for radius in (4.,8.,14.):
        for mu in (.15,.3,.45):
            print(radius,3.8,mu,round(ramp(radius,3.8,mu),2))
    print("edge pull: pad R, upwards normal angle, minimum extension, 3 N normal load, side load")
    for radius in (7.5,9.,10.):
        for angle in (5,20,45,65):
            finger=3/cos(radians(angle))
            print(radius,angle,round(extension(radius,angle),2),round(finger,2),
                  round(finger*sin(radians(angle)),2))
    # Exterior edge. A turning circle tangent to a fixed hinge is
    # exposed only while R (1 + cos(yaw)) plus the tube exceeds the setback.
    radius, setback, tube=15.8,27.6,1.8
    print("outside edge: maximum yaw",degrees(acos((setback-tube)/radius-1)))
    print("exposed angles",sum(radius*(1+cos(radians(d)))+tube>setback
          for d in range(0,360,5)),"of 72")
    # Temporarily FIX the folded grip and permit withdrawal against its
    # closed inner slope. Stationary pressing surface, no tangential force.
    # Normal measured in the 24 degree lane sweep at the start of the pull.
    ny,nz=.33,.94
    print("closed pull: slope, finger N, required backing N",
          round(nz/ny,3),round(3*sqrt(ny**2+nz**2)/ny,2),round(3*nz/ny,2))
    print("minimum span of a circular eye for an oblique rigid finger")
    for d in (16.,18.,20.):
        print(d,"minimum angle above back at 28 bore",degrees(asin(d/28.)))
    # Offset of a single contact creates a moment about the case back
    # normal. Even a generous couple needs a second contact in free space.
    print("side pickup at X 35, torque N mm, balancing force at 60 mm",35*3,35*3/60)


if __name__=="__main__":
    entry()
