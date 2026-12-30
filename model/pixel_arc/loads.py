"""Arc capture and first-order section screens. Units N, mm, MPa.

Use a 300 g total dummy assembly as a static scale. The table intentionally
changes lever, load split, width and jam condition. These are comparison
calculations. None is a working load or a substitute for a physical catch.
"""
import json
from math import asin, degrees, hypot, pi, sqrt
from pathlib import Path
import sys

import cadquery as cq

from model.pixel_arc import arc as a
from model.pixel_three.steel_load import cut, modulus


WEIGHT = .300*9.81
MODULUS = 1700.  # Conditional printed PETG stiffness. See notes/checks.md.


def capture(parts):
    """Bound the first lost journal without treating the U as a closed bar."""
    # Verify material for the two pairs of witness balls. An outward-end
    # ball would have to pass the inner wall of its arch before it could
    # leave sideways. It cannot pass the roof or the installed cover.
    far, near, core = 19.50, 14.75, 1.90
    for side in (-1, 1):
        for x in (far, near):
            ball = cq.Workplane("XY", origin=(x*side, a.AXIS, a.HEIGHT)).sphere(core)
            assert ball.cut(parts["ring"]).val().Volume() < 1.e-6
    # Check that a full annular strip of the flange is trapped between
    # full strips in the back and the shield, including across the scoop.
    bottom = a.COVER+a.FREE/2
    for key, lo, hi in (("plate", a.THRUST, 2.45),
                        ("rotor", bottom, bottom+a.FOOT), ("shield", 0., a.COVER)):
        annulus = a.wheel(26.5, lo, hi).cut(a.wheel(25.5, -1, 8))
        assert annulus.cut(parts[key]).val().Volume() < 1.e-6
    rows = []
    for error in (0., .10, .20):
        # Open each opposing wall independently and reduce ball radii.
        # Floor can also be 0.10 lower as the rotor itself rises.
        radius = core-error
        play = a.RADIUS+a.SLOT+error-radius
        side = a.OUTER+a.SIDE+error
        tip = a.END+a.TIP+error-radius
        dx = sqrt((2*far)**2-(2*play)**2-(2*play+.10)**2)
        rigid = dx-side-tip
        # A separate inward collapse of a single arm can defeat the
        # fixed-distance bound. Translate that heel straight in instead.
        # Let both balls rise as far as the outer roof permits. The inner
        # ball still hits the centre web well before the outer one clears.
        above = max(0, a.HEIGHT+play-(a.BODY-error))
        chord = sqrt(radius**2-above**2)
        squeeze = near-(a.OUTER-a.BAND-a.SIDE-error+chord)
        inward = far-side
        assert rigid > 0 and 0 < squeeze < inward
        # Assume this much total axial wear at each side of the race.
        space = a.FREE+2*error
        # Rising side of a 52 mm span. Drop the width projection by the
        # maximum thickness loss at 1 degree, then check the bound.
        bound = degrees(asin((space+.001)/52))
        assert bound < 1 and a.FOOT*(1-.99984) < .001
        rows.append(dict(error=error, rigid_span_spare=rigid, inward_touch=squeeze,
                         inward_needed=inward, tilt_deg=bound))
    return rows


def band(parts, a=a):
    flat = a.move(a.lift(parts["ring"], -a.PITCH), y=-a.AXIS)
    tip, = cut(flat, 0, 0)
    journal, = cut(flat, 0, 18)
    # Both transverse bending directions at a journal. The cropped
    # profile is symmetric about Y=0 in local coordinates.
    z_tip = modulus(tip, 2, 1)
    z_journal = min(modulus(journal, 1, 2), modulus(journal, 2, 1))
    arm = a.OUTER-a.BAND/2
    clear = 2*arm
    reach = a.LENGTH-a.BAND/2
    stations = []
    for i in range(8, 77):
        # Mid-courses avoid cutting exactly along the root end at 11.
        d = (i+.5)*.20
        face, = [f for f in cut(flat, 1, -d) if f.Center().x > 0]
        area = face.Area()
        in_plane = modulus(face, 2, 0)
        across = modulus(face, 0, 2)
        # One arm sees all the load. In-plane eccentricity acts between
        # the leg centre and the bearing. Jamming adds a long lever out
        # of the plane of the hoop, calculated as a separate case.
        direct = WEIGHT/area+WEIGHT*(19.5-arm)/in_plane
        jammed = WEIGHT*(reach-d)/across
        stations.append((direct, jammed, d, area))
    span = a.END-arm
    inertia = min(cq.Shape.matrixOfInertia(journal)[i][i] for i in (1, 2))
    solid = pi*1.75**3/32
    return dict(crown_area=tip.Area(), crown_Z=z_tip, crown_MPa=WEIGHT*clear/4/z_tip,
                journal_area=journal.Area(), journal_Z=z_journal,
                round_175_Z=solid, journal_Z_ratio=z_journal/solid,
                journal_shear_MPa=WEIGHT/journal.Area(),
                normal_journal_MPa=WEIGHT*.5*(19.5-arm)/z_journal,
                tip_loaded_journal_MPa=WEIGHT*span/z_journal,
                journal_flex_mm=WEIGHT*span**3/(3*MODULUS*inertia),
                least_arm_area=min(s[-1] for s in stations),
                biased_arm_MPa=max(t[0] for t in stations),
                jammed_arm_MPa=max(t[1] for t in stations),
                worst_jam_at=max(stations, key=lambda x: x[1])[2])


def carrier(parts):
    def span(p, q):
        edges = cq.Edge.makeLine(p, q).intersect(parts["rotor"].val()).Edges()
        assert len(edges) == 1
        return edges[0].Length()

    cap = span((19.5, a.AXIS, 0), (19.5, a.AXIS, 10))
    stop = span((18., a.AXIS, 3.1), (29., a.AXIS, 3.1))
    feet = span((26., a.Y, 0), (26., a.Y, 10))
    assert cap > 1.89 and stop > 2.2 and abs(feet-a.FOOT) < .001
    assert 0 < a.CROWN-parts["ring"].val().BoundingBox().zmax < .10

    def bend(moment, width, thickness):
        return 6*moment/(width*thickness**2)

    chair = 2*(a.RADIUS+a.SLOT)
    # A simply supported cap on two posts. One side takes the entire
    # reaction. Then change the footprint and lost courses separately.
    arch = bend(WEIGHT*chair/4, 4., cap)
    # Check eight full courses, then lose one. See the commanded cuts.
    short = bend(WEIGHT*chair/4, 1., 1.60)
    poor = bend(WEIGHT*chair/4, 1., 1.40)
    old = bend(WEIGHT*chair/4, 1., 1.40-.20)
    assert short < .6*old
    # A small sector acting as a cantilever. Not uniform pressure on
    # the entire circumference. Reverse the lever for the plate lip.
    flange = bend(WEIGHT*2., 6., feet)
    lip = bend(WEIGHT*2., 6., a.BACK-a.THRUST)
    biased = bend(WEIGHT*3., 3., feet-.2)
    return dict(cap_mm=cap, end_wall_mm=stop, foot_mm=feet,
                cap_MPa=arch, narrow_cap_MPa=short, poor_bridge_MPa=poor,
                previous_narrow_cap_MPa=old,
                flange_MPa=flange, lip_MPa=lip, edge_flange_MPa=biased)


def rim(parts, a=a):
    """Can four local returns oppose a perpendicular pull on the hinge?

    A separate load case from weight through the centre of the dummy.
    The dummy is restrained and the finger pulls the bow straight away.
    Smooth 45 degree shoulders push the band outward as well as forward.
    """
    station = 51.
    side = a.phone.W/2
    contact = a.phone.ROLL*(1-2**-.5)
    rear = []
    for xsign in (-1, 1):
        for y in (-station, station):
            x = xsign*(side-contact)
            p = (x, y, -a.phone.D+contact)
            for name in ("sleeve", "dummy"):
                assert parts[name].val().distance(cq.Vertex.makeVertex(*p)) < 1.e-5
            # Intersect two lines just inside the mating surfaces at the
            # two stations. Use the actual 0.25 edge chamfer on the back.
            def radial(key, z):
                line = cq.Edge.makeLine((0., y, z), (xsign*42, y, z))
                intervals = []
                for item in line.intersect(parts[key].val()).Edges():
                    box = item.BoundingBox()
                    intervals.append(sorted((abs(box.xmin), abs(box.xmax))))
                return max(intervals, key=lambda a: a[1])

            top = radial("sleeve", a.BACK+.001)
            base = radial("plate", a.BACK-.001)
            rear.append(min(top[1], base[1])-max(top[0], base[0]))
    assert min(rear) > 1.99 and max(rear) > 3.09
    # Divide the line of pull between the two stations and both sides.
    lower = WEIGHT*(station-a.AXIS)/(4*station)
    upper = WEIGHT*(station+a.AXIS)/(4*station)
    assert abs(2*(lower+upper)-WEIGHT) < 1.e-6
    assert abs(2*station*(upper-lower)-WEIGHT*a.AXIS) < 1.e-6
    return dict(rear_contact_mm=rear, spread_each_USB_N=lower,
                spread_each_camera_N=upper, peak_normal_N=lower*sqrt(2),
                peak_if_single_station_N=WEIGHT*sqrt(2))


def run():
    parts = a.installed()
    volumes = {name: part.val().Volume()/1000 for name, part in parts.items() if name != "dummy"}
    # A deliberately simple mass envelope, 1.30 g/cm³ even for the sleeve.
    estimated = 226+sum(volumes.values())*1.30
    assert estimated < 300
    # Gravity can turn a folded bow when held on the long edge. Estimate
    # peak moment and the minimum effective friction coefficient if only
    # the cylindrical wall carries the rotating parts' own weight.
    weights = {k: volumes[k]*.00130*9.81 for k in ("rotor", "ring")}
    peak = abs(sum(w*(parts[k].val().Center().y-a.Y) for k, w in weights.items()))
    park = dict(weight_N=sum(weights.values()), peak_Nmm=peak,
                wall_only_mu=peak/(sum(weights.values())*a.RACE))
    return dict(park=park, solid_cm3=volumes, total_g=estimated, weight_N=WEIGHT,
                capture=capture(parts), band=band(parts), carrier=carrier(parts), rim=rim(parts))


if __name__ == "__main__":
    result = json.dumps(run(), indent=2)+"\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(result)
    print(result, end="")
