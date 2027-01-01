"""Press the USB side of a flush rocker, with a braced back and fixed swivel.

A frictionless spherical plunger moves straight into the sheet. The passive
angle comes from the first separating configuration. Stop at a zero driving
arm, the sheet or vertical. No latching or subsequent lift is assumed.
"""
from math import asin, cos, degrees, hypot, pi, radians, sin

from scipy.optimize import brentq

from model.pixel_pickup.rig import G, RADIUS as R, TUBE


def press(tail, gap, yaw, travel, radius=6.75):
    """Fixed aim above the folded rim. Yaw zero puts the tail at USB.

    Distances in mm and angles in degrees. The signed upward projection and
    moment refer to a unit compressive force on the actual contact normal.
    """
    s = radius + TUBE
    if not (0 < tail <= R and 0 <= gap <= .6 and 0 <= travel <= .8 and 6 <= radius <= 9):
        raise ValueError('Outside the rocker comparison')
    limit = asin(min(1., gap/tail))
    a = R-tail
    u, v = sin(radians(yaw)), cos(radians(yaw))
    x, y = R*u, R*v-a

    def contact(angle, stroke):
        # Resolve the tip centre in the moving ring frame. Its projection
        # on the centreline circle is the closest point of the whole hoop.
        z = s-stroke
        across = a+y*cos(angle)-z*sin(angle)
        normal = y*sin(angle)+z*cos(angle)
        rho = hypot(x, across)
        if rho <= 1.e-10:
            raise ValueError('Ambiguous nearest point')
        length = R*across/rho-a
        distance = hypot(rho-R, normal)
        arm = length*normal/distance
        up = ((R*x/rho-x)*u + (length*cos(angle)-y)*v)/distance
        return distance-s, arm, up

    def best(stroke):
        # For a positive start the normal coordinate stays positive to 90°.
        # The projected lever length can only decrease until it reaches zero.
        # Thus a zero of the gap derivative gives the first loss of drive.
        if contact(limit, stroke)[1] >= 0.:
            angle = limit
        else:
            angle = brentq(lambda b: contact(b, stroke)[1], 0., limit)
        return angle, contact(angle, stroke)[0]

    if y <= 1.e-10:
        angle = stroke = 0.
        state = 'blocked'
    else:
        bound, margin = best(travel)
        if margin <= 1.e-10:
            stroke = brentq(lambda d: best(d)[1], 0., travel) if margin < 0. else travel
            angle = best(stroke)[0]
            state = ('zero arm' if angle < limit-1.e-7 else
                     'vertical' if limit == pi/2 else 'sheet')
        else:
            stroke = travel
            angle = brentq(lambda b: contact(b, stroke)[0], 0., bound)
            state = 'press'
    clearance, arm, up = contact(angle, stroke)
    if abs(clearance)>1.e-7 or tail*sin(angle)>gap+1.e-8 or (y>1.e-10 and arm < -1.e-7):
        raise ValueError('Invalid rocker contact')
    # Static torque of a uniform circular hoop per gram of its own mass.
    # This is the least force needed to approach the endpoint without other
    # resistance. A zero arm cannot balance even that load away from flat.
    closing = G*.001*a*sin(angle)*v
    need = closing/arm if arm>1.e-7 else (None if closing>1.e-10 else 0.)
    return dict(yaw=yaw, requested_mm=travel, input_mm=stroke, angle_deg=degrees(angle),
                rise_mm=(2*R-tail)*sin(angle), start_arm_mm=y, arm_mm=arm,
                upward_per_N=up, normal_N_per_g=need, stop=state)


def sweep(tail, gap):
    fine = []
    for radius in (6., 6.75, 7.5, 9.):
        repeat = [press(tail, gap, yaw, .8, radius) for yaw in range(360)]
        if any(row['upward_per_N'] > 1.e-7 for row in repeat):
            raise ValueError('Check projection of the push towards USB')
        fine.append(dict(diameter_mm=2*radius,
                         positive=sum(row['start_arm_mm'] > 1.e-7 for row in repeat),
                         vertical=sum(row['stop']=='vertical' for row in repeat)))
    # Show selected yaw values in the viewer. Negative yaw mirrors positive.
    rows = [press(tail, gap, yaw, .8) for yaw in range(0, 360, 5)]
    selected = (0, 5, 10, 15, 30, 45, 90, 180)
    samples = [[press(tail, gap, yaw, d) for d in (0., .1, .2, .4, .8)] for yaw in selected]
    return dict(one_degree=fine, positive=sum(row['start_arm_mm'] > 1.e-7 for row in rows),
                vertical=sum(row['stop']=='vertical' for row in rows),
                stops=sum(row['stop']=='zero arm' for row in rows), samples=samples)
