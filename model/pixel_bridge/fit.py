"""Bridge fitted checks. Units mm, mm³ and degrees.

Use shape inclusion and inequalities over intervals for the continuous
motion, then try two actual intersections beyond it. Nominal rigid geometry
cannot predict friction, curling, creep, breakage or the feel of a press.
"""
from itertools import combinations
from math import asin, cos, degrees, hypot, radians, sin, sqrt, tan

import cadquery as cq

from model.pixel_arc import fit as legacy
from model.pixel_bridge import bridge as b


def clear(a, c):
    overlap = a.intersect(c).Volume()
    assert abs(overlap) < 1.e-5, overlap


def filled(a, c):
    missing = a.cut(c).Volume()
    assert abs(missing) < 1.e-5, missing


def stack(parts, loose):
    assert set(parts) == {'plate', 'shield', 'rotor', 'ring', 'dummy', 'sleeve'}
    pairs = {}
    for key, obj in parts.items():
        assert obj.isValid() and len(obj.Solids()) == 1, key
    for (i, one), (j, other) in combinations(parts.items(), 2):
        gap = one.distance(other)
        if gap < 1.e-6:
            clear(one, other)
        pairs['_'.join(sorted((i, j)))] = gap
    # A two-sheet back needs registration on both sides of their joint.
    contacts = {}
    for key in ('plate', 'shield'):
        contact = loose.intersect(parts[key])
        assert len(contact.Solids()) == 8
        lands = []
        for obj in contact.Solids():
            box = obj.BoundingBox()
            width = min(box.xlen, box.ylen)
            assert abs(width-b.SQUEEZE) < 1.e-5 and box.zlen > .25
            lands.append(box.zlen)
        contacts[key] = dict(count=len(lands), least_height_mm=min(lands),
                             interference_mm=b.SQUEEZE, overlap_mm3=contact.Volume())
    seats = loose.intersect(parts['dummy'])
    assert len(seats.Solids()) == 4 and 0 < seats.Volume() < 1
    assert all(abs(abs(s.BoundingBox().center.y)-51) < .001 for s in seats.Solids())
    assert max(pairs[k] for k in ('plate_shield', 'dummy_shield', 'dummy_sleeve')) < .00001
    bite = parts['sleeve'].intersect(parts['dummy'].translate((0, 0, -.01))).Volume()
    assert bite > .03
    # Ideal tangent sensitivity to edge roll. A negative value warns of
    # possible rattle, as does a pair of receding side lands.
    bias = {str(r): b.EDGE_PRESS+(2-2**.5)*(b.phone.ROLL-r) for r in (1.25, 1.50, 1.75)}
    return dict(gaps_mm=pairs, fitted=contacts, front_seat_mm3=seats.Volume(),
                first_001_lift_mm3=bite, front_bias_mm=bias,
                lateral_slack_at_020_mm=max(0., 2*(.20-b.SQUEEZE)))


def bulk(parts):
    lo = min(obj.BoundingBox().zmin for obj in parts.values())
    hi = max(obj.BoundingBox().zmax for obj in parts.values())
    excess = b.block(-46., 46., -86., 86., 3.40, 35.).val()
    raised = {k: parts[k].intersect(excess).Volume() for k in ('plate','shield','ring','rotor')}
    # A full circular finger gauge through the actual opening, normal to
    # the flat loop. A width at one point would miss the inside bends.
    flat = b.lift(parts['ring'], -b.PITCH)
    gauge = b.move(b.disc(11.5, -2, 10), y=b.AXIS-12.15).val()
    assert flat.distance(gauge) > 0
    assert hi-lo <= 17.60001 and sum(raised.values()) <= 5110
    return dict(total_mm=hi-lo, added_mm3=raised, total_cm3=sum(raised.values())/1000,
                opening_gauge_mm=23, opening_gap_mm=flat.distance(gauge))


def faces(parts):
    fixed = dict(parts, plate=cq.Compound.makeCompound([parts['plate'], parts['shield']]))
    gaps = legacy.light(fixed)
    for x in (-38.15, 38.15):
        for y in (-62., 62.):
            assert parts['sleeve'].isInside((x, y, -9.999))
    screen = parts['dummy'].BoundingBox().zmin-parts['sleeve'].BoundingBox().zmin
    assert screen >= 1.2 and b.TOP-4.60 >= .5
    # Bound radial distance + slope times height using the support
    # function of a sphere around the hinge. Use the same cone origins
    # and field as the fixed CAD checks. All yaw and all fold angles.
    radius = hypot(b.END,b.LENGTH,b.RADIUS)
    moving = {}
    for key,x,r,fov in (('wide',-23,3.9,82), ('ultra',-7.4,6.3,123)):
        slope = tan(radians(fov/2))
        separation = hypot(x,55.5-b.Y)
        hoop = abs(b.OFFSET)+radius*hypot(1,slope)+(b.HEIGHT-3.4)*slope
        disc = b.BEAD+(b.CROWN-3.4)*slope
        moving[key] = (separation-r-1.2-max(hoop,disc))/hypot(1,slope)
        assert moving[key] > 0
    return dict(screen_lip_mm=screen, lens_clearance_mm=gaps, grip_to_cone_mm=moving,
                guard_over_46_mm=b.TOP-4.60)


def controls(parts):
    fixed = dict(parts, plate=cq.Compound.makeCompound([parts['plate'], parts['shield']]))
    gauges = legacy.ends(fixed)
    z = b.phone.KEY_Z-b.phone.D
    result = {}
    centres = [('power',28.95,7.), ('volume_up',10.4,5.), ('volume_down',.4,5.)]
    for name,y,length in centres:
        # Strike through the contact land, in the intended travel direction.
        # This is geometric lost motion. Real switch travel is unknown.
        def interval(key, offset):
            line = cq.Edge.makeLine((-42.,y+offset,z),(-37.,y+offset,z))
            hit, = line.intersect(parts[key]).Edges()
            box = hit.BoundingBox()
            return box.xmin, box.xmax
        air = []
        for dy in (0,-length/2+1.25,length/2-1.25):
            face, inner = interval('sleeve', dy)
            key, _ = interval('dummy', dy)
            assert inner-face > 1 and abs(key-inner-.22) < .001
            air.append(key-inner)
        near = min(abs(y-v)-(length+w)/2 for k,v,w in centres if k != name)
        assert near > 3
        # Translate just the central pad interface out and back. The
        # enclosing TPU membrane stays continuous, its flex is assumed.
        pad = (cq.Workplane('YZ',origin=(inner-.25,y,z))
               .slot2D(length-1.2,1.20).extrude(.25).val())
        filled(pad,parts['sleeve'])
        for t in (0.,.11,.22,.11,0.):
            assert abs(pad.translate((t,0,0)).distance(parts['dummy'])-(.22-t)) < .001
        assert pad.translate((.24,0,0)).intersect(parts['dummy']).Volume() > .01
        result[name] = dict(return_mm=min(air), pad_spacing_mm=near)
    return dict(ports_and_island_mm=gauges, buttons=result)


def sweep(parts):
    """Certify the entire nominal fold inside a stationary circular aperture."""
    rotor, ring = parts['rotor'], parts['ring']
    flat = b.move(b.lift(ring, -b.PITCH), y=-b.AXIS, z=-b.HEIGHT)
    # Account for every point of the actual loop with three enclosing sets.
    heel = b.cylinder(b.RADIUS,b.END,0,0).cut(b.block(-12.6,12.6,-4,4,-4,4))
    arm = b.block(12.6,17,-14,0,-1.8,1.8)
    bow = b.block(-17,17,-28.8,-14,-.8,1.6).edges('|Z and <Y').fillet(12.4)
    allowed = heel.union(arm).union(arm.mirror('YZ')).union(bow)
    filled(flat,allowed.val())
    pin = b.move(heel,y=b.AXIS,z=b.HEIGHT).val()
    clear(pin,rotor)
    assert b.HEIGHT-b.RADIUS > b.COVER
    # Above the body there is only one possible interference within
    # +/-17 mm of centre, the two stops. Below, both arm slots are empty.
    stop = b.block(-17,17,b.AXIS-23,b.AXIS-b.PARK,b.BODY,b.REST)
    headroom = b.block(-17,17,-66,-1,b.BODY,8).cut(stop)
    clear(headroom.val(),rotor)
    opening = b.block(12.6,17,b.AXIS-14.2,b.AXIS+3,.8,b.BODY)
    for obj in (opening,opening.mirror('YZ')):
        clear(obj.val(),rotor)
    lo, hi = radians(b.PITCH),radians(b.PITCH+130)
    assert 0 < lo < 1 and 2 < hi < 2.4
    # y' = y cos(t) + z sin(t), z' = -y sin(t) + z cos(t).
    # If an arm passes y'=3 on the camera side, cos(t) is negative.
    ahead = b.HEIGHT+(3*sin(hi)-1.8)/-cos(hi)
    assert hypot(14,1.8) < 14.2 and ahead > b.BODY
    bow_low = b.HEIGHT+14*sin(lo)-.8*cos(lo)
    raised = b.HEIGHT+14*sin(hi)+1.6*cos(hi)
    assert bow_low > b.BODY and raised > b.LAND+.20
    # At y' <= -PARK the bottom is H + PARK tan(t) - .8 / cos(t).
    # Its derivative is positive up to 90°. After that y' > -PARK.
    stop_z = b.HEIGHT+(b.PARK*sin(lo)-.8)/cos(lo)
    assert abs(stop_z-b.REST) < 1.e-6 and ring.distance(rotor) < 1.e-6
    # For t <= 90° the rear extreme of the rounded U can move at most
    # .8 further USB-ward. For t > 90° the entire bow is above the back.
    rear = hypot(4.6,16.4-b.OFFSET+.8)+12.4
    # For a low arm point after 90°, eliminate y from the transform.
    # y' = (z - z' cos(t))/sin(t) limits forward reach at land height.
    forward = (1.8-(b.LAND+.20-b.HEIGHT)*cos(hi))/sin(hi)
    low_radius = max(rear,hypot(17,forward+b.OFFSET),
                     hypot(b.END,b.RADIUS+b.OFFSET))
    bore = b.RACE+b.RUNNING
    assert low_radius+.50 < bore
    for key in ('plate','sleeve','shield','dummy'):
        clear(b.wheel(bore, b.COVER+.001, b.LAND+1).val(),parts[key])
    # The entire flange is trapped behind this aperture, in a deeper
    # cylindrical pocket. Check rotation of its complete swept volume.
    cavity = b.wheel(b.BEAD+b.REGISTER,b.COVER,b.THRUST)
    for key in ('shield','plate','sleeve'):
        clear(cavity.val(),parts[key])
    keep = b.wheel(b.BEAD,b.COVER+b.FREE/2,b.THRUST-b.FREE/2)
    keep = keep.union(b.wheel(b.RACE,b.COVER+b.FREE/2,b.CROWN))
    filled(rotor,keep.val())
    wrong = {str(angle):b.lift(ring,angle).intersect(parts[key]).Volume()
             for angle,key in ((-2,'rotor'),(160,'plate'))}
    assert min(wrong.values()) > .01
    return dict(fold_deg=[0,130], yaw_deg=[0,360], stop_mm=stop_z,
                arm_ahead_mm=ahead-b.BODY, minimum_bow_mm=bow_low-b.BODY,
                raised_mm=raised-b.LAND, ring_to_bore_mm=bore-low_radius,
                boss_to_bore_mm=b.RUNNING, flange_to_wall_mm=b.REGISTER,
                overtravel_mm3=wrong)


def capture(parts):
    """First-escape tests for a rigid backed assembly with interrupted races."""
    # The outer witness spheres must both stay behind their inner walls.
    # An inner pair reaches the web if someone pinches the arms together.
    far, near, core = 19.70, 14.45, 1.53
    for side in (-1, 1):
        for x in (far, near):
            ball = cq.Workplane("XY", origin=(x*side, b.AXIS, b.HEIGHT)).sphere(core)
            filled(ball.val(),parts['ring'])
    # Verify both end walls, side walls, roofs, the central stop and floor.
    for sign in (-1,1):
        for y0,y1,z0,z1,x0,x1 in (
                (-2.4,2.4,1.3,5.6,b.END+b.TIP,22.90),
                (-3.4,3.4,b.HEIGHT+b.RADIUS+b.SLOT,5.9,17.2,21.92),
                (2.02,3.4,1.,5.,17.2,21.92),(-3.4,-2.02,1.,5.,17.2,21.92),
                (-3.6,3.6,1.,b.BODY,10.,12.40)):
            block = b.block(x0,x1,b.AXIS+y0,b.AXIS+y1,z0,z1)
            filled((block if sign>0 else block.mirror('YZ')).val(),parts['rotor'])
    for k,r1,r2,z0,z1,gap in (('rotor',27.,27.5,.7,1.9,13.),
                               ('rotor',29.1,29.3,1.1,1.5,13.),
                               ('plate',25.48,29.2,2.,2.8,14.5),
                               ('shield',0.,29.54,0.,.6,0.),
                               ('shield',29.54,30.5,.6,2.,15.)):
        strip = b.wheel(r2,z0,z1)
        if r1:
            strip = strip.cut(b.wheel(r1,-1,8))
        if gap:
            strip = strip.cut(b.block(-gap,gap,-80,b.Y,-1,8))
        filled(strip.val(),parts[k])
    rows = []
    for error in (0.,.10,.20):
        r = core-error
        play = b.RADIUS+b.SLOT+error-r
        dx = sqrt((2*far)**2-(2*play)**2-(2*play+.10)**2)
        spare = dx-(b.OUTER+b.SIDE+error)-(b.END+b.TIP+error-r)
        above = max(0,b.HEIGHT+play-b.BODY+error)
        squeeze = near-(b.OUTER-b.BAND-b.SIDE-error+sqrt(r*r-above*above))
        needed = far-b.OUTER-b.SIDE-error
        assert spare > 0 and 0 < squeeze < needed
        # At radius 27.25 the USB slot in each part removes at most
        # a known sector. Expand for lateral play and projection loss.
        radius = 27.25
        shift = .55+.5*error
        half = asin((13+error)/radius)+asin((14.5+shift+.04)/radius)
        # A subset missing <= 2*half of the circle has projected width
        # >= r (1 + cos(half)). Worst case cuts off just one extreme.
        edge = radius*cos(half)
        lever = radius+edge
        tilt = asin((b.FREE+2*error+.001)/lever)
        assert tilt < radians(1) and b.FOOT*(1-cos(tilt)) < .001
        assert radius-shift-.04 > b.RACE+b.RUNNING and radius+shift+.04 < 29.2
        # At the outer edge, no translation of 'shift' fits the pocket
        # even if both slots remove the most useful portion of the arc.
        # Hold radial print clearance fixed in the axial-wear sweep.
        cut = asin(13/b.BEAD)+asin((15+shift+.04)/b.BEAD)
        projection = shift*cos(cut)-b.BEAD*(1-cos(tilt))
        assert projection > b.REGISTER
        rows.append(dict(error_mm=error, rigid_spare_mm=spare, pinch_stop_mm=squeeze,
                         pinch_needed_mm=needed, arc_deg=360-2*degrees(half),
                         lateral_bound_mm=shift, least_span_mm=lever, tilt_deg=degrees(tilt),
                         rise_mm=b.FREE/2+error+(b.RACE-edge)*sin(tilt)))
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
    hoop = loads.band(q,b)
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
    from model.pixel_bridge import prints
    from model.pixel_bridge.contract import HERE
    jobs = {'full': ('plate', 'shield', 'rotor', 'ring'), 'rim': ('sleeve',)}
    assert set(parts)-{'dummy'} == set(sum(jobs.values(), ()))
    result = {}
    for job, names in jobs.items():
        stock = cq.importers.importStep(str(HERE/('bridge_'+job+'.step'))).solids().vals()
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
