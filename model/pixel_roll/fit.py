"""Fitted Roll. All lengths in mm, angles in degrees and loads in N."""
from math import asin, cos, degrees, hypot, radians, sin, sqrt, tan
from pathlib import Path

import cadquery as cq

from model.pixel_bridge.fit import clear, filled
from model.pixel_roll import roll as b

HERE = Path(__file__).resolve().parent


def bulk(parts):
    lo = min(obj.BoundingBox().zmin for obj in parts.values())
    hi = max(obj.BoundingBox().zmax for obj in parts.values())
    excess = b.block(-46., 46., -86., 86., 3.40, 35.).val()
    raised = {k: parts[k].intersect(excess).Volume() for k in ('plate','shield','ring','rotor')}
    # A full circular finger gauge through the actual opening, normal to
    # the flat loop. A width at one point would miss the inside bends.
    flat = b.lift(parts['ring'], -b.PITCH)
    gauge = b.move(b.disc(11.5, -2, 10), y=b.AXIS+12.55).val()
    assert flat.distance(gauge) > 0
    assert hi-lo <= 17.60001 and sum(raised.values()) <= 5110
    return dict(total_mm=hi-lo, added_mm3=raised, total_cm3=sum(raised.values())/1000,
                opening_gauge_mm=23, opening_gap_mm=flat.distance(gauge))


def sweep(parts):
    """The full moving set throughout the fold, in the circular bore."""
    rotor, ring = parts['rotor'], parts['ring']
    flat = b.move(b.lift(ring,-b.PITCH),y=-b.AXIS,z=-b.HEIGHT)
    # The cam and journals fit a common cylinder along X. The forward
    # parts use the same axial limits as the two sides of the bow.
    axis = b.cylinder(b.RADIUS,b.END,0,0)
    root = b.block(-17,17,0,14,-1.8,1.8)
    bow = b.block(-17,17,14,28.8,-.8,1.6).edges('|Z and >Y').fillet(12.4)
    filled(flat,axis.union(root).union(bow).val())
    clear(b.move(axis,y=b.AXIS,z=b.HEIGHT).val(),rotor)
    assert b.HEIGHT-b.RADIUS > b.COVER
    stop = b.block(-17,17,b.AXIS+b.PARK,b.AXIS+23,b.BODY,b.REST)
    clear(b.block(-17,17,-76,-9,b.BODY,8).cut(stop).val(),rotor)
    clear(b.block(-17,17,b.AXIS-5,b.AXIS+17.4,.8,b.BODY).val(),rotor)
    lo, hi = radians(b.PITCH),radians(b.PITCH+130)
    assert 0 < lo < 1 and 2 < hi < 2.4
    # y' = y cos(t) - z sin(t), z' = y sin(t) + z cos(t).
    # At y' below -5 cos(t) is negative. At y' above +17.4 the
    # only possible low material is the bow before it stands up.
    ahead = b.HEIGHT+(5*sin(hi)-1.8)/-cos(hi)
    assert hypot(14,1.8) < 17.4 and ahead > b.BODY
    bow_low = b.HEIGHT+(17.4*sin(lo)-.8)/cos(lo)
    raised = b.HEIGHT+14*sin(hi)+1.6*cos(hi)
    assert bow_low > b.BODY and raised > b.LAND+.20
    # Along the flat underside the height at fixed +Y increases
    # monotonically with t. Both stops touch at the folded pose.
    stop_z = b.HEIGHT+(b.PARK*sin(lo)-.8)/cos(lo)
    assert abs(stop_z-b.REST) < 1.e-6 and ring.distance(rotor) < 1.e-6
    # Only the curved far end needs the full radius when below the
    # rails. Account for radial overhang of the whole rounded outline.
    far = hypot(4.6,16.4+b.OFFSET+.8)+12.4
    # Past 90°, the low root can only reach the following distance
    # towards USB. The higher part clears every stationary land.
    forward = (1.8-(b.LAND+.20-b.HEIGHT)*cos(hi))/sin(hi)
    low_radius = max(far,hypot(17,forward-b.OFFSET),hypot(b.END,b.RADIUS-b.OFFSET))
    bore = b.RACE+b.RUNNING
    assert low_radius+.50 < bore
    for key in ('plate','sleeve','shield','dummy'):
        clear(b.wheel(bore, b.COVER+.001, b.LAND+1).val(),parts[key])
    # Check the CAD enclosure used for the continuous supported turn
    # in arms.mjs. Every surface stays inside these annular cylinders.
    envelope = b.wheel(124.,-10.,5.20).union(b.wheel(74.,-1.,7.60))
    envelope = envelope.cut(b.wheel(25.30,.60,9)).val()
    for key in ('plate','sleeve','shield','dummy'):
        filled(parts[key],envelope)
    cavity = b.wheel(b.BEAD+b.REGISTER,b.COVER,b.THRUST)
    for key in ('shield','plate','sleeve'):
        clear(cavity.val(),parts[key])
    keep = b.wheel(b.BEAD,b.COVER+b.FREE/2,b.THRUST-b.FREE/2)
    keep = keep.union(b.wheel(b.RACE,b.COVER+b.FREE/2,b.CROWN))
    filled(rotor,keep.val())
    wrong = {str(a):b.lift(ring,a).intersect(parts[k]).Volume()
             for a,k in ((-2,'rotor'),(180,'plate'))}
    assert min(wrong.values()) > .01, wrong
    return dict(fold_deg=[0,130], yaw_deg=[0,360], stop_mm=stop_z,
                arm_ahead_mm=ahead-b.BODY, minimum_bow_mm=bow_low-b.BODY,
                raised_mm=raised-b.LAND, ring_to_bore_mm=bore-low_radius,
                boss_to_bore_mm=b.RUNNING, flange_to_wall_mm=b.REGISTER,
                overtravel_mm3=wrong)


def capture(parts):
    """A closed heel between two blind ends, and a complete annular race."""
    far, core = 19.70, 1.53
    for sign in (-1,1):
        ball = cq.Workplane("XY",origin=(far*sign,b.AXIS,b.HEIGHT)).sphere(core)
        filled(ball.val(),parts['ring'])
        for y0,y1,z0,z1,x0,x1 in (
                (-2.4,2.4,1.3,5.6,b.END+b.TIP,22.90),
                (-3.4,3.4,b.HEIGHT+b.RADIUS+b.SLOT,5.9,17.2,21.92),
                (2.02,3.4,1.,5.,17.2,21.92),(-3.4,-2.02,1.,5.,17.2,21.92)):
            block = b.block(x0,x1,b.AXIS+y0,b.AXIS+y1,z0,z1)
            filled((block if sign>0 else block.mirror('YZ')).val(),parts['rotor'])
    # The same piece now runs all the way between the two ends. Check
    # actual material across the former pinch path, including both roots.
    tie = b.block(-far,far,b.AXIS-.80,b.AXIS+.15,b.HEIGHT-.25,b.HEIGHT+.4)
    filled(b.lift(tie,b.PITCH).val(),parts['ring'])
    for k,r1,r2,z0,z1 in (('rotor',27.,27.5,.7,1.9), ('rotor',29.1,29.3,1.1,1.5),
                           ('plate',25.48,29.2,2.,2.8), ('shield',0.,29.54,0.,.6),
                           ('shield',29.54,30.5,.6,2.)):
        strip = b.wheel(r2,z0,z1)
        if r1:
            strip = strip.cut(b.wheel(r1,-1,8))
        filled(strip.val(),parts[k])
    rows = []
    for error in (0.,.10,.20):
        # Bilateral ball travel across the saddle and vertically.
        # The bottom can also recede as the rotor rises.
        r = core-error
        play = b.RADIUS+b.SLOT+error-r
        dx = sqrt((2*far)**2-(2*play)**2-(2*play+.10+error)**2)
        spare = dx-(b.OUTER+b.SIDE+error)-(b.END+b.TIP+error-r)
        assert spare > 0
        # At least this much axial shortening or loss of contact
        # geometry is necessary to pinch one outer ball out.
        shorten = spare/(2*far)
        radius = 27.25
        shift = b.REGISTER+2*error+.01
        tilt = asin((b.FREE+2*error+.001)/(2*radius))
        assert tilt < radians(1) and b.FOOT*(1-cos(tilt)) < .001
        assert radius-shift-.04 > b.RACE+b.RUNNING and radius+shift+.04 < 29.2
        assert shift-b.BEAD*(1-cos(tilt)) > b.REGISTER+2*error
        rows.append(dict(error_mm=error, rigid_spare_mm=spare,
                         pinch_strain_percent=100*shorten, arc_deg=360,
                         lateral_bound_mm=shift, least_span_mm=2*radius,
                         tilt_deg=degrees(tilt), rise_mm=b.FREE/2+error+.001))
    return rows


def folded_play(parts, capture_rows):
    """Map free play to obstruction height, without assuming a locked hinge.

    Credit the nominal race, then add a full course of print bias on the
    stops themselves, independent of the +0.20 obstacle term in seating.
    The two stops limit the folded bow. A partially raised grip is outside
    the folded condition. Do not mount over a jammed or loose assembly.
    """
    rise = capture_rows[0]['rise_mm']
    # Stop contacts lie on the two straight, flat portions of the arm.
    # The smallest hinge height is on the backed floor. Extra 0.02 mm
    # covers projection at 1 degree and a short sample reserve.
    bottom = b.COVER+b.RADIUS-.02
    stop = b.REST+rise+.20
    length = b.PARK-b.SLOT-.1
    slope = (stop-bottom+(b.DEPTH-b.CAP)/cos(radians(8)))/length
    assert slope < tan(radians(8))
    # Bound Y overhang in the horizontal projection under the 8° cap.
    top = bottom+hypot(b.LENGTH,b.CAP)*slope+b.CAP/cos(radians(8))
    actual = parts['ring'].BoundingBox().zmax
    assert top > actual
    return {'rotor':rise, 'ring':top-actual}


def sections(parts):
    """Actual cuts plus a biased 300 g static load. No strength rating."""
    from model.pixel_arc import loads
    q = {k:cq.Workplane(obj=p) for k,p in parts.items()}
    # Prove the old load path is present, then measure its sections.
    # Credit no extra stiffness to the cam until its own check below.
    hoop_part = b.b.loop()
    actual = b.lift(b.revolve(b.b.lift(hoop_part,-b.b.PITCH),180),b.PITCH)
    filled(actual.val(),parts["ring"])
    hoop = loads.band(dict(q,ring=hoop_part),b.b)
    from model.pixel_three.steel_load import cut, modulus
    flat = b.lift(q["ring"],-b.PITCH)
    heel, crown = sorted(cut(flat,0,0),key=lambda f:f.Center().y)
    assert abs(crown.Area()-hoop["crown_area"]) < .001
    z = min(modulus(heel,2,1),modulus(heel,1,2))
    hoop.update(cam_area_mm2=heel.Area(), cam_modulus_mm3=z,
                cam_3N_MPa=3*(b.OUTER-b.BAND/2)*2/4/z,
                pinch_12N_MPa=12/heel.Area())
    retention = loads.rim(q,b)
    assert hoop['journal_Z_ratio'] > 5 and hoop['least_arm_area'] > 5
    def span(p,q):
        edge, = cq.Edge.makeLine(p,q).intersect(parts['rotor']).Edges()
        return edge.Length()

    roof = span((19.5,b.AXIS,0),(19.5,b.AXIS,10))
    stop = span((18.,b.AXIS,b.HEIGHT),(29.,b.AXIS,b.HEIGHT))
    feet = span((26.,b.Y,0),(26.,b.Y,10))
    assert roof > 1.8 and stop > 1.9 and abs(feet-b.FOOT) < .001

    def bend(arm,width,t):
        return 6*loads.WEIGHT*arm/(width*t*t)

    arch = 2*(b.RADIUS+b.SLOT)/4
    return dict(hoop=hoop, rim=retention, roof_mm=roof, stop_mm=stop, foot_mm=feet,
                roof_MPa=bend(arch,4.,roof), eight_courses_1mm_strip_MPa=bend(arch,1.,1.60),
                lost_course_MPa=bend(arch,1.,1.40), flange_MPa=bend(2.,6.,feet),
                lip_MPa=bend(2.,6.,b.BACK-b.THRUST), biased_flange_MPa=bend(3.,3.,feet-.20))


def kit(parts, loose):
    """One solid in each expected bed location, in its actual print state."""
    from model.pixel_roll import prints
    jobs = {'full': ('plate', 'shield', 'rotor', 'ring'), 'rim': ('sleeve',)}
    assert set(parts)-{'dummy'} == set(sum(jobs.values(), ()))
    result = {}
    for job, names in jobs.items():
        stock = cq.importers.importStep(str(HERE/('roll_'+job+'.step'))).solids().vals()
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
