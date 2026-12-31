"""Small, independent tests before building a case. Lengths in mm, forces in N."""
from math import acos, asin, atan, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan


def arch(span, rise):
    # Shortest path around a circular finger tangent to the wall on one side,
    # with anchors at +/−span/2 on the wall. A triangle is a strict lower bound.
    length = hypot(span, 2 * rise)
    r = rise/2
    half = span/2
    tangent = acos(r/hypot(half,r))
    covered = pi + 2*atan2(r, half) - 2*tangent
    return length, 2*half + r*covered


def pad(r, height, corner, sink):
    # Circle to rounded inner edge. Tilt below horizontal of the force applied
    # to the loop. The cylindrical roll-off is more favourable than a bevel.
    offset = r - sink - height + corner
    if offset > r+corner:
        raise ValueError("No corner contact")
    return degrees(asin(max(0, offset)/(r+corner)))


def pinch(radius, sink, yaw, mu, top, knee):
    # Apply one pad to a circular rim. At the crown the pressure pulls
    # toward USB. In the hinge frame the motion rotates with initial yaw.
    # At equal radial pull, the best possible outward component is the
    # side of the friction cone closest to +Z. Positive torque opens.
    tilt = radians(pad(radius, top-.7, knee, sink))
    slide = atan(mu) - tilt
    if abs(slide) >= pi/2:
        raise ValueError("Force outside forward model")
    rad = 12.5 + knee*(1-cos(tilt))
    height = top - knee + knee*sin(tilt)
    moment = (13.4 + rad*cos(radians(yaw)))*tan(slide)
    moment -= (height-3.2)*cos(radians(yaw))
    return moment


def print_results():
    print("Flat 26 mm strip around a round finger")
    for diameter in (16,18,20,22):
        triangle, tangent = arch(26,diameter)
        print(diameter, "minimum triangle, tangential route, extra length, extension %",
              *(round(v,2) for v in (triangle, tangent,tangent-26,100*(tangent/26-1))))
    # Pure bend outer fibre at a prescribed rotation, t times curvature / 2.
    for length in (4,8,16,24,32):
        print("90 degree bend in .8 thick / L",length,"strain %",
              round(100*.8*pi/4/length,2))
    print("Weak spring under partial accessory contact")
    for force in (.015,.03,.06):
        print("Force at 28 mm / lever to face touches at 2, 5, 15, 28",
              force, [round(force*28/lever,3) for lever in (2,5,15,28)])
    print("Pad / sink / tilt / min mu for horizontal only / min-max opening arm per N / closed yaws of 72")
    for top in (4.4,6.1):
        for r in (7.5, 13.2, 18.7):
            for sink in (0,1.5,3):
                angle=pad(r,top-.7,.8,sink)
                arms=[pinch(r,sink,a,.5,top,.8) for a in range(0,360,5)]
                print(top,r,sink,round(angle,2),round(tan(radians(angle)),2),
                      round(min(arms),2),round(max(arms),2),sum(x<=0 for x in arms))
    print("Disc centre on USB shift of 15, plus another 5 toward grip.")
    for aperture in (17.5,18.75,20,22,25):
        for centre in (22,28,34):
            d=centre-20
            # Intersection chord of the full contact disc with the moving aperture.
            # The available bearing segment is on the other side of the chord.
            if aperture>=d+20:
                print("hole R, Y below mid, disc over opening",aperture,centre)
                continue
            chord=(20**2+d**2-aperture**2)/(2*d)
            print("hole R, Y below mid, margin, after 5 load shift",aperture,centre,
                  round(min(20,chord),2),round(min(20,chord)-5,2))
    print("Chording the well, axis at 13.4. No collars means the axle can slide across centre.")
    for x_end in (18,21.5,25):
        print("End half span, max Y with 26.8 wall and 2.35 end radius",
              x_end, round(sqrt(26.8**2-x_end**2)-2.35,2))
    print("Bearing root, full side load on 8 mm circular cantilever at 3 and 10 N")
    for neck in (2.6,3,3.2,3.6):
        print(neck, [round(32*load*8/(pi*neck**3),2) for load in (3,10)])


if __name__ == "__main__":
    print_results()
