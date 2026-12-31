"""Whole-case fit and motion screens for the captive push button."""
from math import asin, cos, degrees, hypot, radians, sin, sqrt, tan
from pathlib import Path
from itertools import combinations

import cadquery as cq

from model.pixel_bridge import fit as common
from model.pixel_key import key as b

HERE = Path(__file__).resolve().parent


def stack(parts, loose):
    # Keep the exact original six-body test. Measure all six new pairs
    # independently and require contact with the cranks at rest.
    bodies = dict(parts)
    button = bodies.pop('key')
    result = common.stack(bodies, loose)
    assert button.isValid() and len(button.Solids()) == 1
    for name,p in bodies.items():
        common.clear(button, p)
        result['gaps_mm']['key_'+name] = button.distance(p)
    assert result['gaps_mm']['key_ring'] < .00001
    return result


def guards(parts):
    """Use the unchanged fixed cone tests and bound Key over both axes."""
    result = common.faces(parts)
    result['earlier_grip_bound_mm'] = result.pop('grip_to_cone_mm')
    box = parts['ring'].BoundingBox()
    def span(i, origin):
        return max(abs(getattr(box,i+end)-origin) for end in ('min','max'))
    radius = hypot(span('x',0),span('y',b.AXIS),span('z',b.HEIGHT))
    # One sphere about the real pivot contains every fold. One coaxial
    # cylinder contains the wheel and button at any point of the press.
    hub = b.wheel(b.BEAD,0,b.CROWN+.001).val()
    for name in ('rotor','key'):
        common.filled(parts[name],hub)
    far = {}
    for lens,x,r,fov in (('wide',-23,3.9,82), ('ultra',-7.4,6.3,123)):
        slope = tan(radians(fov/2))
        separation = hypot(x,55.5-b.Y)
        hoop = abs(b.OFFSET)+radius*hypot(1,slope)+(b.HEIGHT-3.4)*slope
        wheel = b.BEAD+(b.CROWN-3.4)*slope
        far[lens] = (separation-r-1.2-max(hoop,wheel))/hypot(1,slope)
        assert far[lens] > 0
    result.update(grip_to_cone_mm=far, pivot_radius_mm=radius)
    return result


def bulk(parts):
    boxes = [p.BoundingBox() for p in parts.values()]
    height = max(q.zmax for q in boxes)-min(q.zmin for q in boxes)
    region = b.block(-46.,46.,-86.,86.,3.4,35.).val()
    volume = {n:p.intersect(region).Volume() for n,p in parts.items()
              if n not in ('dummy','sleeve')}
    # The guide intrudes into the base of the opening. Include the
    # button and rotor, in the actual upright pose, in the gauge test.
    gauge = b.move(b.disc(11.5,-4,10),y=b.AXIS+13.15).val()
    ring = b.lift(parts['ring'],90)
    key = b.move(parts['key'],z=-b.stroke(90))
    probe = b.lift(gauge,90)
    gaps = {n:probe.distance(p) for n,p in dict(parts,ring=ring,key=key).items()}
    cuts = {n:probe.intersect(p).Volume() for n,p in dict(parts,ring=ring,key=key).items()
            if gaps[n] < 1.e-5}
    return dict(total_mm=height, added_mm3=volume, total_cm3=sum(volume.values())/1000,
                opening_gauge_mm=23, upright_gaps_mm=gaps, gauge_intrusions_mm3=cuts,
                bow_alone_mm=parts['ring'].distance(gauge))


def play(parts):
    """Separate adverse excursions from the nominal mechanism.

    The rotor has half a 0.20 course of upward freedom. Two opposing
    guide returns cap the *level* button 0.30 above the pin tops. Also
    charge a full lateral 0.25 slide against a 45 degree shoulder, plus
    0.06 beyond that line. These are screens, not a tolerance proof for
    a jammed button, an unparked arm or a warped wheel.
    """
    rise = b.FREE/2 + .001
    # Lowest nominal shaft centre. Allow one independent course on
    # the stops, 0.02 projection reserve and 8 degrees maximum roll.
    bottom = b.COVER+b.RADIUS-.02
    rest = b.BODY+rise+.2
    # Both folded arms touch the wheel here, well inside the far bend.
    for sign in (-1,1):
        point = cq.Vertex.makeVertex(sign*14, b.AXIS+14, b.BODY)
        for name in ('rotor','ring'):
            assert point.distance(parts[name]) < 1e-5
    slope = (rest-bottom+.8/cos(radians(8)))/(14-b.SLOT-.1)
    assert slope < tan(radians(8))
    top = bottom+hypot(b.LENGTH,b.CAP)*slope+b.CAP/cos(radians(8))
    return dict(rotor=rise, ring=top-parts['ring'].BoundingBox().zmax, key=rise+.30+.25+.06)


def capture(parts):
    """Material at both journal ends, above, beside and below the journals."""
    far, core = 19.7, 1.53
    for sign in (-1,1):
        ball = cq.Workplane('XY',origin=(sign*far,b.AXIS,b.HEIGHT)).sphere(core)
        common.filled(ball.val(),parts['ring'])
        for y0,y1,z0,z1,x0,x1 in (
                (-2.5,2.5,1.30,5.8,b.END+b.TIP,22.90),
                (-3.4,3.4,b.HEIGHT+b.RADIUS+b.SLOT,5.95,17.2,21.92),
                (2.42,3.4,1.,5.,17.2,21.92),(-3.4,-2.42,1.,5.,17.2,21.92)):
            block = b.block(x0,x1,b.AXIS+y0,b.AXIS+y1,z0,z1)
            common.filled((block if sign>0 else block.mirror('YZ')).val(),parts['rotor'])
    for name,r1,r2,z0,z1 in (('rotor',30.55,31.05,.7,1.9), ('rotor',32.1,32.35,1.1,1.5),
                              ('plate',29.53,32.2,2.,2.8), ('shield',0.,32.59,0.,.6),
                              ('shield',32.59,33.,.6,2.)):
        strip = b.wheel(r2,z0,z1)
        if r1:
            strip = strip.cut(b.wheel(r1,-1,8))
        common.filled(strip.val(),parts[name])
    records = []
    for error in (0.,.10,.20):
        r = core-error
        travel = b.RADIUS+b.SLOT+error-r
        dx = sqrt((2*far)**2-(2*travel)**2-(2*travel+.10+error)**2)
        spare = dx-(b.OUTER+b.SIDE+error)-(b.END+b.TIP+error-r)
        radius = 30.8
        shift = b.REGISTER+2*error+.01
        tilt = asin((b.FREE+2*error+.001)/(2*radius))
        assert tilt < radians(1) and b.FOOT*(1-cos(tilt)) < .001
        assert radius-shift-.04 > b.RACE+b.RUNNING and radius+shift+.04 < 32.2
        assert shift-b.BEAD*(1-cos(tilt)) > b.REGISTER+2*error
        records.append(dict(error_mm=error, rigid_spare_mm=spare,
                            pinch_strain_percent=100*spare/(2*far), arc_deg=360,
                            lateral_bound_mm=shift, tilt_deg=degrees(tilt)))
    return records


def motion(parts):
    """Rotate the rigid parts through the clocked bore. Test the actual
    drive every five degrees and at each change of contact regime. A
    sample on a moving assembly does not prove the interval between it
    and the next one, nor that load cannot pinch the two separate arms.
    """
    rotor, ring = parts['rotor'], parts['ring']
    bore = b.RACE+b.RUNNING
    cavity = b.wheel(bore, b.COVER+.001, b.LAND+1).val()
    for name in ('plate','sleeve','shield','dummy'):
        common.clear(cavity,parts[name])
    flange = b.wheel(b.BEAD+b.REGISTER,b.COVER,b.THRUST).val()
    for name in ('shield','plate','sleeve'):
        common.clear(flange,parts[name])
    keep = b.wheel(b.BEAD,b.COVER+b.FREE/2,b.THRUST-b.FREE/2)
    keep = keep.union(b.wheel(b.RACE,b.COVER+b.FREE/2,b.CROWN))
    common.filled(rotor,keep.val())
    samples = [*range(0,121,5), 94., 114.62846604863307]
    trials = []
    tunnel = b.wheel(bore,b.COVER,40.).val()
    for a in sorted(samples):
        hoop = b.lift(ring,a)
        key = b.move(parts['key'],z=-b.stroke(a))
        for p in (hoop,key):
            common.filled(p,tunnel)
        row = dict(angle_deg=a, tangency_mm=key.distance(hoop),
                   pin_y_mm=b.pin(a)[0]-b.Y)
        for (left,p),(right,q) in combinations([('ring',hoop),('key',key),('rotor',rotor)],2):
            row[left+'_'+right] = p.intersect(q).Volume()
        trials.append(row)
    controls = dict(through_stop_mm3=b.lift(ring,-2).intersect(rotor).Volume(),
                    through_latch_mm3=b.move(parts['key'],z=.60).intersect(rotor).Volume(),
                    through_floor_mm3=b.move(ring,z=-.4).intersect(parts['shield']).Volume())
    # Reapply the original unchecked end strips. Neither a zero
    # swivel check nor an endpoint-only check catches the overlap.
    pretrim = cq.Compound.makeCompound([pad.val() for pad in b.pads()])
    controls['uncut_land_mm3'] = {str(t):b.turn(ring,t).intersect(pretrim).Volume()
                                  for t in (0,15,30,60,90)}
    return dict(yaw_deg=[0,360], running_mm=b.RUNNING, flange_gap_mm=b.REGISTER,
                samples=trials, controls=controls, capture=capture(parts))


def kit(parts, loose):
    """One solid in each expected bed location, in its actual print state."""
    from model.pixel_key import prints
    jobs = {'full': ('plate', 'shield', 'rotor', 'ring', 'key'), 'rim': ('sleeve',)}
    assert set(parts)-{'dummy'} == set(sum(jobs.values(), ()))
    result = {}
    for job, names in jobs.items():
        stock = cq.importers.importStep(str(HERE/('key_'+job+'.step'))).solids().vals()
        assert len(stock) == len(names)
        for name in names:
            material = 'TPU 95A' if name == 'sleeve' else 'PETG'
            source = loose if name == 'sleeve' else parts[name]
            exact = prints.placed(name, cq.Workplane(obj=source)).val()
            centre = exact.Center()
            i = min(range(len(stock)), key=lambda j:(stock[j].Center()-centre).Length)
            actual = stock.pop(i)
            assert actual.isValid() and len(actual.Solids()) == 1
            assert (actual.Center()-centre).Length < .001
            lo, hi = actual.BoundingBox(), exact.BoundingBox()
            error = max(abs(getattr(lo, k)-getattr(hi, k)) for k in (
                'xmin','xmax','ymin','ymax','zmin','zmax'))
            delta = abs(actual.Volume()-exact.Volume()) / exact.Volume()
            assert error < .005 and abs(lo.zmin) < .005 and delta < .0001
            result[name] = dict(stock=material, job=job, volume_mm3=actual.Volume(),
                                extents_error_mm=error, relative_error=delta)
        assert not stock
    return result
