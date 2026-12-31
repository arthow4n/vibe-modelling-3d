"""Look for force-free shortcuts before constructing a new mechanism.

This is a best-case screen. Length in mm, angles in degrees. No component
dimensions here have been qualified as a printed joint or a fit for skin.
"""
from math import asin, atan, cos, degrees, hypot, radians, sin, sqrt, tan

import numpy as np


def slide(radius, slope, guide_mu, diagonal):
    """First touch of a pad moving towards the camera against a guided gate.

    Gate rises slope mm per mm of travel. For a frictionless pad the unit
    normal is (cos tilt, -sin tilt). Allow the ideal guide to resist travel.
    Diagonals face a cylindrical gate normal to the case's length.
    """
    roll = .8
    tilt = asin((radius+.7-5.3)/(radius+roll))
    tangent = tilt+atan(slope)
    drive = cos(tangent)-guide_mu*sin(tangent)
    # Work with a prescribed finger velocity. Loss of longitudinal motion
    # reduces rate, it cannot turn a nonpositive drive into a positive one.
    rate = cos(radians(diagonal))
    # To get the centre of contact level with the pad and then to get over
    # the whole cap. This assumes a round cap all the way around.
    at_level = (radius+.7-5.3)/slope
    above = (2*radius+.7+roll-5.3)/slope
    return degrees(tilt), drive, at_level/rate, above/rate


def jaws(opening, finger, offset):
    """Best possible two straight folding wings from the sides.

    Axes spaced opening. Each returns a half-opening past vertical to meet
    the other above the finger. Use a ROUND finger, with its lowest point
    2 mm below the axes. Ignore thickness except for a rounded edge.
    """
    half = opening/2
    radius = finger/2
    rise = radius-2
    edge = 2.
    # Tangency from each hinge to a circle offset by the closing edge.
    # The tips must meet above that line. Sweep toward the midline, so
    # the closest point of the last closed straight link controls.
    base = half-abs(offset)
    if base<=radius+edge:
        return None
    angle = np.arctan2(rise,base)+asin((radius+edge)/hypot(base,rise))
    top = half*tan(angle)
    wing = hypot(half,top)
    return top, wing, 2*(wing+half+edge), degrees(angle)


def rim(section, reach, height, radius, opening=28., roll=1.8):
    """Gap of a rising hoop relative to a capsule in an axial section.

    The tip centre is at y=reach. Shaft extends toward USB and away from the
    phone, at section degrees to its back. Height is bar above tip centre.
    The two entry edges are round. Positive gap is clearance.
    """
    axis = np.array([-cos(radians(section)),sin(radians(section))])
    edges = np.stack([np.stack(np.broadcast_arrays(y-reach,height),axis=-1)
                      for y in (-opening/2-roll,opening/2+roll)])
    along = np.maximum(0,edges@axis)
    return np.linalg.norm(edges-along[...,None]*axis,axis=-1)-radius-roll


def window(section, rise, radius, opening=28., slide=0.):
    # Floor falls 4.2 under the finger from flush. Pad and ring stay
    # frictionless. Search all constant pad offsets. Extremes over 201 times.
    offsets = np.arange(-12,12.001,.05)
    t = np.linspace(0,1,201)[:,None]
    bar_above = -radius-1.8 + (4.2+rise)*t
    gaps = rim(section,offsets+slide*t,bar_above,radius,opening)
    margin = gaps.min(axis=(0,1))
    ok = offsets[margin>=-1e-8]
    return (None if not len(ok) else (round(float(ok[0]),2),round(float(ok[-1]),2)),
            round(float(margin.max()),2),round(float(offsets[margin.argmax()]),2))


def fixed_margin(radius, centre, shift, r=20., load=5.):
    """Complete disc, supported on the entire fixed area outside a round well."""
    gap=centre-shift
    if radius>=gap+r:return None
    if gap>=radius+r:return r-load
    return min(r,(r*r+gap*gap-radius*radius)/(2*gap))-load


def main():
    for radius in (7.5,13.2,18.7):
        for slope in (.3,.6,1.0):
            print("slide R slope, tilt drive(0.30) to-level overhead at diagonal 24°",
                  radius,slope,*(round(n,3) for n in slide(radius,slope,.3,24)))
    for aperture in (25.2,28,30):
        for finger in (16,18,20):
            for error in (0,2):
                result=jaws(aperture,finger,error)
                print("jaws bore finger offset, height wing width angle",aperture,finger,error,
                      [round(float(x),1) for x in result] if result else "no room")
    for radius in (7.5,9.,10.):
        for angle in (30,45,60,75):
            for rise in (6,10,14):
                print("rim R angle rise, safe offsets / best margin / offset",
                      radius,angle,rise,*window(angle,rise,radius))
    for aperture in (20,22,24,26,28):
        print("disc R20 load shift 5, aperture R",aperture,
              "centres",[(c,round(x,2) if x is not None else "no contact") for c in (34,40,44,48,52)
                         for x in [fixed_margin(aperture,c,20)]])


if __name__=="__main__":
    main()
