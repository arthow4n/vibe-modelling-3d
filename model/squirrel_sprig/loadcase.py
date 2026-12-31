"""Static and flexible checks of the whole deposited brush, in N and mm."""
import numpy as np
from scipy.spatial import ConvexHull
from physical_analysis.statics import PointLoad, PointContact, equilibrium
from bending import DIRECTION, ROOT, N, Y, PRESS, PUSH
from brush import BED, KEY, ROOM

GRAVITY = 9.80665 / 1000
BEARINGS = (.85, 17.5)


def contacts():
    # Nominal line reactions after taking up play. Ignore friction, replace
    # the longer mouth by the same, shorter bearing length on all sides.
    for u in BEARINGS:
        for i, p in enumerate(KEY):
            a, b = KEY[(i+1) % len(KEY)] - p
            inward = (-b*N-a*Y) / np.hypot(a,b)
            for x, h in (p, KEY[(i+1) % len(KEY)]):
                yield PointContact('brush',tuple(ROOT+u*DIRECTION+x*N+(BED-h)*Y),
                                   tuple(inward),0.,other='body')
    for x,h in KEY:
        yield PointContact('brush',tuple(ROOT + .87*(x*N+(BED-h)*Y)),
                           tuple(DIRECTION),0.,other='body')


def edge_clearance(point,foot):
    hull = ConvexHull(foot)
    distances = -(hull.equations[:,:2] @ point[:2] + hull.equations[:,2])
    return float(min(distances))


def balance(body,brush,foot):
    wb, cb = body
    wt, ct = brush
    combined = (cb*wb+ct*wt)/(wb+wt)
    fixed = [PointContact('body',(x,y,0.),(0.,0.,1.),0.) for x,y in foot]
    loads = [PointLoad(name,tuple(p),(0.,0.,-w*GRAVITY))
             for name,(w,p) in [('body',body),('brush',brush)]]
    bearings = list(contacts())
    actual = equilibrium(loads,fixed+bearings)
    # Withdraw the basal stop, leaving transverse reactions only. The
    # clamp-free version must have no equilibrium under the same weight.
    control = equilibrium(loads,fixed+bearings[:-len(KEY)])
    no_guide = equilibrium(loads,fixed+bearings[-len(KEY):])
    info = dict(centre_mm=combined, min_edge_mm=edge_clearance(combined,foot),
                moment_Nmm=(ct[0]-ROOT[0])*wt*GRAVITY,
                seating_N=wt*GRAVITY*DIRECTION[2],
                angular_play_deg=np.rad2deg(np.arctan(2*ROOM/np.ptp(BEARINGS))),
                equilibrium=actual.status, without_seat=control.status, without_sides=no_guide.status)
    if actual.forces_N:
        f=np.asarray(actual.forces_N[len(fixed):])
        info['high_reaction_N']=np.linalg.norm(f,axis=1).max()
        info['total_reaction_N']=np.linalg.norm(f,axis=1).sum()
    return info


def unbraced(body,brush,foot,key,force):
    """Where the vertical table reaction would have to be. Ignore sliding."""
    wb, cb = body
    wt, ct = brush
    load = PRESS[key] * force
    z_reaction = (wb+wt)*GRAVITY-load[2]
    cg = (wb*cb+wt*ct)*GRAVITY
    reaction = (cg[:2] + PUSH[2]*load[:2]-load[2]*PUSH[:2])/z_reaction
    return edge_clearance(reaction,foot)
