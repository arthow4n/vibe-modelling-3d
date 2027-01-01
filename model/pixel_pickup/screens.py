"""Small discriminators evaluated before detailing a carrier. Units mm, N and degrees."""

from math import acos, asin, atan, cos, degrees, hypot, pi, radians, sin, sqrt

from model.pixel_pickup.rocker import sweep
from model.pixel_pickup.rig import FLOOR, G, MASS, PIVOT_Z, RADIUS, TUBE


def rocker(tail, gap):
    """Timage-like rocker. Press the short end down to lift the long end.

    The hinge cuts a chord across the hoop. Only the arc beyond that chord
    has a positive arm under an inward, normal press. The long end rises
    until the short end hits the sheet or the ring reaches vertical.
    """
    if not 0 < tail <= RADIUS or gap < 0:
        raise ValueError('Rocker needs two arms and room underneath')
    angle = asin(min(1., gap/tail))
    fraction = acos(1.-tail/RADIUS)/pi
    return dict(tail=tail, gap=gap, yaw_fraction=fraction, tilt_deg=degrees(angle),
                rise_mm=(2*RADIUS-tail)*sin(angle), underside_mm=gap+(2*RADIUS-tail)*sin(angle),
                through_vertical=gap >= tail)


def strap(radius, half=13.):
    """Shortest 2D strip over a rigid disc tangent to the sheet.

    Each straight tangent is exactly half the original span. The additional
    length is the upper arc. Ignore strip thickness, anchors and gaps.
    """
    sweep = 4*atan(radius/half)
    paid = radius*sweep
    return dict(diameter=2*radius, span_mm=2*half, payout_mm=paid,
                stretch_percent=100*paid/(2*half), wrap_deg=degrees(sweep))


def toggle(height, length=26.):
    """One ideal diagonal link in a guided X, driven by end shortening."""
    run = sqrt(length**2-height**2)
    return dict(height=height, run_mm=run, closure_mm=length-run,
                input_per_output_N=run/height)


def screen():
    # 6.50 fixed face, 0.20 errors on each part and 0.20 upward play.
    # This clearance is a best-case ceiling before any local surface error.
    max_gap = round(6.50-.60-FLOOR-2*TUBE, 6)
    # Compare circular probes at a flat rim, and an overhanging edge.
    # Floor tangency puts the ball centre at F+r. Even perfect lateral
    # reach needs the rim to be at least that high to push it outward.
    tip = []
    for r in (6., 6.75, 7.5, 9.):
        z = (PIVOT_Z-FLOOR-r)/(r+TUBE)
        tip.append(dict(radius=r, normal_z_max=z,
                        edge_normal_arm_mm=2*RADIUS*z,
                        friction_for_positive_z=-z/sqrt(1-z*z),
                        extra_height_to_level_mm=r+FLOOR-PIVOT_Z))
    # A horizontal in-plane approach to a one-way input cannot drive it
    # through a half-turn. The mirrored input still loses both quadratures.
    projections = [cos(radians(yaw)) for yaw in range(0, 360, 5)]
    # Narrow cap over a sloped or unhooked patch, with no second contact.
    # For pure friction take the pressure into the phone from the probe.
    # A second contact must react it when the article is free.
    return dict(rocker=[dict(**rocker(t,g), press=sweep(t,g)) for g in (.20,max_gap) for t in (RADIUS,4.,1.,.50,.20)],
                strap=[strap(d/2) for d in (12.,13.5,15.,18.,23.)],
                toggle=[toggle(h) for h in (1.,4.,12.,18.,23.)],
                smooth=tip,
                slider=dict(angles=len(projections),
                            forward=sum(p>1e-8 for p in projections),
                            reversible=sum(abs(p)>1e-8 for p in projections)),
                pressure_N={str(mu):MASS*G/mu for mu in (.3,.4,.5)})
