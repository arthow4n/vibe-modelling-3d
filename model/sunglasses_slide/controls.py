"""Sensitivity of the two releases. See notes/handling.md for limits.

Run ./execute.py model/sunglasses_slide/controls.py at the repository root.
N, mm and radians. None of the material parameters is measured on a print.
"""
import json
import subprocess
from math import degrees, hypot, pi
from pathlib import Path

import numpy as np

from model.sunglasses_slide import slide
from model.sunglasses_wrap import roll, wrap


def peak(c, rise, flank, radius, mu):
    # At the shoulder the ramp rounds into a flat. The spring extension
    # falls as the local tangent steepens. Use both sides of the case.
    def force(m):
        delta = max(0, rise - radius*(1-1/hypot(1,m)))
        return 2*delta/c * (m+mu)/(1-mu*m)
    return max(force(flank*i/500) for i in range(501))


def bar_arm(y, z, lift=0):
    # Virtual work in the direction of thumb force as front bend relaxes.
    def at(angle):
        p = roll.curled(90, 90-angle*180/pi)['face'].val()
        # A rotation of -angle about X takes the straight front with it.
        return p.Center().toTuple()

    a = at(0)
    b = at(1.e-4)
    dy = (b[1]-a[1])/1.e-4 + z-a[2]
    dz = (b[2]-a[2])/1.e-4 - (y-a[1])
    return -dy + lift*dz


def rail_ratio(k, mu, *, y=131.7, z=69.17, opening=False):
    # Open end, pitch in the side view. Ignore weight for the incremental
    # effect of pushing harder. Downward force k for every 1 N horizontally.
    # About the rear bearing, normal reactions at the front guide bevels
    # resist pitch. Use their vertical component and one horizontal land.
    lever = y-47
    height = (z-64.4) * (1 if opening else -1)
    span = 47-(slide.LEAD+slide.TRAVEL)
    couple = max(0, (k*lever+height)/span)
    return mu*(k+(1+hypot(1,1))*couple)


def gravity(weights):
    """Conservative rigid links pivoting at the start of each flexible band."""
    weight = sum(w for p, w in weights['slide'])
    moment = sum((p[1]-47)*w for p, w in weights['slide'])
    couple = moment / (47 - slide.LEAD - slide.TRAVEL)
    print('Open slide weight, moment at rear and .30 drag at zero push',
          round(weight, 3), round(moment, 2), round(.30*(weight+(1+hypot(1,1))*couple), 2))
    # Small changes from upright. For the upper link, the front band
    # turns with the roof and the visor turns with the sum of both angles.
    bottom = wrap.BEND
    top = bottom + wrap.EDGE - wrap.START
    axis = wrap.SKIN + wrap.OFFSET
    a = weights['wrap']['roof']
    b = weights['wrap']['front']
    gradient = np.array([sum((p[1]-axis)*w for p, w in group) for group in (a+b, b)])
    rear = sum((p[2]-bottom)*w for p, w in a+b)
    front = sum((p[2]-top)*w for p, w in b)
    print('Upright gravity gradient and stiffness lost at the two bands',
          gradient.round(2), round(rear, 2), round(front, 2))
    return gradient, np.array([[rear, front], [front, front]])


def run():
    data = json.loads((Path(__file__).parent/'notes'/'compliance.json').read_text())
    c = {key:min((r for r in data if r['name']==key),key=lambda r:r['mesh_mm'])['mm_per_N']
         for key in ('leg','wall','loop')}
    opening, closing = 2.75/2.74, 2.75/4.4
    rise = slide.RIDGE-slide.NOSE
    for modulus, mu, extra in [(900,.15,-.15),(1500,.15,0),(1500,.30,0),(2100,.45,.15)]:
        compliance = (c['leg']+c['wall'])*1500/modulus
        forces = [peak(compliance,rise+extra,m,.68,mu) for m in (opening,closing)]
        print('Slide',modulus,mu,extra,'N at the front bumps',*[round(f,2) for f in forces],
              'stored energy mJ',round((rise+extra)**2/compliance,2))
    print('Drag per N of push, 5% or 50% downward',
          *[round(rail_ratio(k,.30),2) for k in (.05,.50)])
    for k, y, z in [(.8, -34.55, 70.4), (.45, -34.55, 70.4), (.35, -51.93, 69.69)]:
        print('Opening near full extension, y and down ratio', y, k,
              'drag per N for rail friction .15, .30, .45',
              *[round(rail_ratio(k, mu, y=slide.TRAVEL+y, z=z, opening=True), 3)
                for mu in (.15, .30, .45)])

    weights = json.loads(subprocess.check_output(
        ['node', Path(__file__).with_name('sites.mjs'), '--weights']))
    gradient, loss = gravity(weights)
    ear = bar_arm(-43,24.65)
    thumb = bar_arm(-54,1,.50)
    press = bar_arm(-54,3.3)
    print('Levers',*[round(l,2) for l in (ear,thumb,press)])
    for modulus, mu, extra in [(20,.15,-.1),(40,.15,0),(40,.30,0),(80,.45,.1)]:
        compliance = c['loop']*40/modulus
        front = modulus*2*wrap.SHEET*1.2**3/(12*wrap.LENGTH)
        rear = modulus*2*wrap.SHEET*1.6**3/(12*wrap.LENGTH)
        torque = front*pi/2
        # Button on the loop, resisting the direction of travel.
        release = peak(compliance,.75+extra,2.10/2.08,.5,mu)
        seat = peak(compliance,.75+extra,2.05/2.08,.5,mu)
        print('Wrap',modulus,mu,extra,'N at the bar',
              round((release*ear-torque)/thumb,2),round((seat*ear+torque)/press,2),
              'rear stiffness N mm/rad',round(rear,2))
        stiffness = np.diag([rear, front]) - loss
        low = np.linalg.eigvalsh(stiffness)[0]
        if low > 0:
            lean = np.linalg.solve(stiffness, -gradient)
            print('Smallest upright stiffness and lean angles in degrees',
                  round(low, 2), *(round(degrees(angle), 2) for angle in lean))
        else:
            print('Upright unstable in this approximation', round(low, 2))


if __name__ == '__main__':
    run()
