"""Planar drive with a free swivel. N, mm and degrees.

A frictionless finger pushing straight down needs no yaw restraint.
Check that direction against the measured pad normal on *each* hand.
At the sliding cam a force along the normal alone would be optimistic.
"""
from math import copysign, cos, hypot, radians, sin

from model.pixel_key import key as k


def guide(yf, a, cam, wall):
    """Minimum downward effort for 1 N upward total roller reaction.

    The two fore/aft walls can each react at either end of the actual
    height of engagement. No preload. We allow any non-negative mix
    across those ends, even if clearance would prevent it. This is an
    optimistic bound for a real loose guide. Enumerating the active pairs
    solves this three-row linear program including the unknown pad force.
    """
    y, z = k.pin(a)
    h = z+k.PIN
    slide = copysign(cam, h-k.HEIGHT)
    dz = k.stroke(a)
    lo, hi = max(.70,2.65-dz), min(5.25, k.ROOF-dz)
    assert hi > lo
    # Finger F = 1 + wall*(A+B). Net Y gives A-B = slide.
    # Substitute both into the pitch moment around the wheel centre.
    # Each extra opposing pair contributes a moment in [lo-hi, hi-lo].
    pitch = (y-k.Y)+slide*h-yf*(1+wall*abs(slide))
    residual = [pitch-slide*(location+wall*4.85) for location in (lo,hi)]
    missing = max(0.,min(residual),-max(residual))
    pair = missing/(hi-lo)
    return 1+wall*(abs(slide)+2*pair)


def evaluate(ring, source):
    mass_force = 9.81*1.30e-6*ring.Volume()
    centre = ring.Center()
    report = {}
    for name,direction,final in [('0',1,94.), ('reverse',-1,94.),
                                 ('pinch',1,114.62846604863307)]:
        result = {}
        for hand in ('skin','rigid'):
            down = source[name]['first'][0][hand]
            x,y,z = down['point']
            u,v,w = down['force']
            assert w < 0 and abs(z-k.ROOF) < .05
            friction = hypot(u,v)/-w
            profiles = {}
            # Include actual terminal angle. Both normals were measured
            # at the same point of the button throughout the stroke.
            samples = [i*.25 for i in range(int(4*final)+1) if i*.25 < final]+[final]
            for mu, wall, drag in ((0.,0.,0.),(.25,.20,.05),(.5,.35,.05),(.5,.5,.05)):
                rows = []
                for a in samples:
                    theta = radians(k.LEAD-a)
                    tangent = k.PIN+k.CRANK*sin(theta)
                    arm = k.CRANK*cos(theta)-mu*abs(tangent)
                    effort = guide(y-k.Y,a,mu,wall)
                    net = arm-drag*hypot(1.,mu)
                    zcg = ((centre.y-k.AXIS)*sin(radians(a))+
                           (centre.z-k.HEIGHT)*cos(radians(a)))
                    resistance = direction*mass_force*zcg
                    torque = 12*net/effort-resistance
                    rows.append(dict(angle_deg=a, lever_mm=arm, net_mm=net,
                                     required_ratio=effort, gravity_Nmm=resistance,
                                     reserve_Nmm=torque))
                profiles[f'{mu}_{wall}_{drag}'] = dict(
                    count=len(rows), min_at_12N=min(rows,key=lambda r:r['reserve_Nmm']),
                    stalls=sum(r['reserve_Nmm'] <= 0 for r in rows),
                    overrun=sum(r['gravity_Nmm'] < 0 for r in rows),
                    negative_lever=sum(r['net_mm'] <= 0 for r in rows))
            result[hand] = dict(site_mm=[x,y,z], minimum_mu=friction,
                                axial_yaw_Nmm=0., normal_only_yaw_per_N=x*v-(y-k.Y)*u,
                                trials=profiles)
        report[name] = result
    return dict(ring_weight_N=mass_force, centre_mm=centre.toTuple(), tests=report)


def pitch_balance(plate, loads, brace):
    """Independent pitch check on the assembly below the free hinge.

    Isolate case, wheel and unloaded button as one. The bearing cannot
    carry a moment about X, and swivel reactions are internal here.
    Even an arbitrarily strong push inside the sleeve contact cone
    cannot help if its smallest signed pitch has the sign of gravity.
    """
    import cadquery as cq
    from model.pixel_arc.handling import solve

    gravity = 2.943*(k.HEIGHT+3.)
    trace = {}
    point = brace['point']
    assert point == [-18,-21,k.LAND]
    site = cq.Vertex.makeVertex(*point)
    assert site.distance(plate)<.00001 and plate.isInside((*point[:2],k.LAND-.10))
    finger = brace['samples']
    assert len(finger)==92 and all(row['near'] for row in finger)
    assert not finger[0]['blocked']
    assert all(abs(row['bend']-radians(i))<1e-8 for i,row in enumerate(finger[1:]))
    for surface, row in loads.items():
        crown, left, right, corner = row['sites']
        _,y,z = corner['point']
        u,v,w = corner['force']
        assert abs(hypot(u,v,w)-1.)<1e-5
        # Mx = dy Fz - dz Fy. Minimise this linear form over the
        # Coulomb disc at unit compression, with no facet approximation.
        dy,dz = y-k.AXIS,z-k.HEIGHT
        normal = dy*w-dz*v
        tangent = (dy*dy+dz*dz-normal*normal)**.5
        ratios = {str(mu):normal-mu*tangent for mu in (.25,.45,.5,.8)}
        # Counterfactual support. Keep this out of the actual load list.
        extra = dict(key='plate',point=point,force=(0,0,-1))
        grip = dict(hit=dict(point=crown['point'],force=crown['force']),
                    pads=[left,right,corner,extra])
        study = dict(bearing=k.Y,pivot=[0,k.AXIS,k.HEIGHT])
        control = {str(mu):solve(study,grip,mu) for mu in (.45,.50)}
        trace[surface] = dict(normal_mm=normal, tangent_mm=tangent,
                              minimum_Nmm_per_N=ratios, change_sign_mu=normal/tangent,
                              with_hypothetical_extra_contact=control)
    return dict(weight_pitch_Nmm=gravity, signed=trace,
                hypothetical_plate_site_mm=point, index_dip_samples=len(finger),
                best_index_to_site_mm=min(row['skin_to_site_mm'] for row in finger),
                clear_trials=sum(not row['blocked'] for row in finger),
                skin_travel_among_clear_mm=min(row['travel'] for row in finger if not row['blocked']))
