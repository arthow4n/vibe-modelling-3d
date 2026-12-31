"""Loaded checks on measured boxes and real parts. Dimensions in mm."""
from functools import cache
from hashlib import sha256
from math import hypot
import json
from pathlib import Path

import cadquery as cq

from model.dental_duo import contents as ref, design as d, fit, layouts
from product_verification import Evidence, Status

ROOT = Path(__file__).resolve().parent
EPS = .001  # mm³, the same Boolean noise allowance used in the assembly


def result(plan, target, text, rows, reference='checks.py'):
    status = (Status.FAIL if any(r['status'] == Status.FAIL for r in rows) else
              Status.PASS if rows and all(r['status'] == Status.PASS for r in rows)
              else Status.INCONCLUSIVE)
    return Evidence(target[1], (target,), status, text, 'model/dental_duo/'+reference,
                    plan.scope, tuple(rows))


def row(test, **values):
    return dict(status=Status.PASS if test else Status.FAIL, **values)


def overlap(a, b):
    return abs(a.intersect(b).Volume())


@cache
def actuated(variant):
    tray = (d.cove_tray if variant == 'cove' else d.rail_tray)(pressed=True).val()
    if not tray.isValid():
        raise ValueError('Invalid displaced solid')
    return tray


def brush(plan, target):
    variant = plan.variant
    tray, lid = d.body(variant, 'tray'), d.body(variant, 'lid')
    rows = []
    for diameter in (27., 30.):
        handle, head = ref.brush_gauge(diameter)
        h, b = handle.BoundingBox(), head.BoundingBox()
        fixture = dict(length=round(b.xmax-h.xmin, 4), diameter=round(h.ylen, 4),
                       handle=round(h.xlen, 4), neck_and_head=round(b.xlen, 4),
                       width=round(b.ylen, 4), thickness=round(b.zlen, 4))
        # Account for the intended interference at all four jaws. Even one
        # extra contact outside these must fail the rigid envelope screen.
        clips = cq.Compound.makeCompound([jaw.val() for x in d.CLIPS for jaw in d.nest(x)[1:]])
        extra = overlap(tray, handle)-overlap(clips, handle)
        head_gap = min(tray.distance(head), lid.distance(head))
        axis = handle.Center().z
        # Only the X band is based on the tentative button location.
        # The 2 mm raised button envelope is a design assumption.
        button = d.extent(h.xmin+105., h.xmin+125., d.BRUSH_Y-7., d.BRUSH_Y+7.,
                          axis+diameter/2., axis+diameter/2.+2.).val()
        band_gap = min(tray.distance(button), lid.distance(button))
        room = lid.distance(handle)
        rows.append(row(abs(extra) <= EPS and min(room, head_gap, band_gap) > .1
                        and overlap(lid, handle) <= EPS and overlap(tray, head) <= EPS
                        and overlap(lid, head) <= EPS, fixture=fixture, extra_mm3=extra,
                        head_gap=head_gap, handle_to_cover=room, button_gap=band_gap))
    return result(plan, target, 'Whole 255 mm brush in the seated pose. The head box is centred. '
                  'Only the four jaw contacts are excluded from the handle volume test.', rows)


def jaws(plan, target):
    rows = []
    for diameter in (27., 30.):
        a = fit.jaw_test(diameter)
        ok = (a['throat_mm'] < diameter and a['seat_gap_mm'] < .001
              and min(a['divider_margin_mm'], a['rear_margin_mm']) > .2
              and min(a['seat_drop_control_mm3'], a['lift_blocked_mm3']) > EPS
              and a['relaxed_jaw_overlap_mm3'] <= EPS and a['relaxed_gap_mm'] > .1)
        rows.append(row(ok, **a))
    return result(plan, target, 'V contact, blocked rigid lift, 0.25 mm seat drop control and '
                  'lateral room for a prescribed opening. No spring force inferred.', rows, 'fit.py')


def paste(plan, target):
    rows = []
    variant = plan.variant
    for length in (160, 200):
        box = ref.tube_gauge(length)
        b = box.BoundingBox()
        fixture = dict(length=round(b.xlen, 4), width=round(b.ylen, 4), height=round(b.zlen, 4))
        parts = ['tray', 'lid'] + (['spacer'] if length == 160 else [])
        volumes = {name:overlap(d.body(variant, name), box) for name in parts}
        volumes['pressed'] = overlap(actuated(variant), box)
        drop = overlap(d.body(variant, 'tray'), box.translate((0., 0., -.2)))
        wrong = overlap(d.spacer().val(), box)
        rows.append(row(max(volumes.values()) < EPS and drop > 1. and (wrong > EPS) == (length == 200),
                        fixture=fixture, intrusions_mm3=volumes, drop_mm3=drop, with_spacer_mm3=wrong))
    return result(plan, target, 'Separate full boxes resting on the floor, loaded and pressed. '
                  'The large box must fail if the short-tube spacer stays in.', rows)


def path(plan, target):
    v = plan.variant
    # Include the cap and shoulder as complete boxes. For separate placements
    # the 160 mm box lies inside the larger one. Check its spacer separately.
    load = cq.Compound.makeCompound([*ref.brush_gauge(30.), ref.tube_gauge(200)])
    offset = d.body(v, 'spacer')
    poses = ([(0, a) for a in (0, .5, 1, 2, 3, 4, 5, 6, 7, *range(10, 181, 10))]
             if v == 'cove' else [(s, 0) for s in (0, 1, 2, 3, 5, 10, 15, 20, 25, 30)]
             + [(30, h) for h in (1, 3, 6, 10, 13, 16, 20, 25, 31, 40, 62)])
    rows = []
    for slide, rise in poses:
        lid = d.lid_pose(v, slide, rise)
        held = rise <= (7. if v == 'cove' else 31.)
        tray = actuated(v) if held else d.body(v, 'tray')
        inside = overlap(lid, load)
        base = overlap(lid, tray)
        spare = overlap(lid, offset)
        rows.append(row(max(inside, base, spare) <= EPS, slide_mm=slide,
                        **({'angle_deg':rise} if v=='cove' else {'rise_mm':rise}),
                        bent=held, load_mm3=inside, tray_mm3=base, spacer_mm3=spare))
    return result(plan, target, 'Separate rigid samples. The initial deflection is imposed. '
                  'In-between travel and the transfer onto the passing rim remain unverified.', rows)


def latch(plan, target):
    v = plan.variant
    base = d.body(v, 'tray')
    attempts = ([(0, 1), (0, 3)] if v == 'cove' else [(1, 0), (5, 0), (0, 1.25)])
    rows = []
    for a, b in attempts:
        lid = d.lid_pose(v, a, b)
        witness = lid.intersect(base)
        count = len(witness.Solids())
        volume = witness.Volume()
        expected = 6 if v == 'rail' and b else 1
        rows.append(row(volume > .01 and count >= expected, slide_mm=a,
                        **({'angle_deg':b} if v=='cove' else {'rise_mm':b}),
                        contacts=count, intrusion_mm3=volume))
    if v == 'cove':
        pin = fit.pin_test()
        rows.append(row(pin['relaxed_outside_mm3'] > .01 and pin['round_control_mm3'] > .01
                        and pin['squeezed_outside_mm3'] < EPS and pin['slit_after_mm'] > 0., **pin))
        for name in ('pin_left', 'pin_right'):
            joint = d.body(v, name)
            collision = overlap(joint, base)+overlap(joint, d.body(v, 'lid'))
            escape = overlap(joint.translate((1. if name=='pin_right' else -1., 0., 0.)), base)
            rows.append(row(collision < EPS and escape > EPS, pin=name,
                            installed_mm3=collision, withdrawal_mm3=escape))
    return result(plan, target, 'Attempt opening without pressing. Count all six stops on direct Rail lift. '
                  'On Cove also try to withdraw the installed pins by 1 mm.', rows)


def press(plan, target):
    v = plan.variant
    lid = d.body(v, 'lid')
    ball, at, clearance = fit.thumb(v, pressed=True)
    relaxed, start, before = fit.thumb(v, pressed=False)
    initial = min(lid.distance(relaxed), lid.distance(ball))
    steps = [(0., .45), (0., .75), (0., 1.)] if v=='cove' else [(1., 0.), (2., 0.), (3., 0.)]
    free = [ball.distance(d.lid_pose(v, a, b)) for a, b in steps]
    misaligned = overlap(lid, ball.translate((8., 0., 0.)))
    data = row(max(before, clearance) < .001 and misaligned > EPS and min([initial, *free]) > .05,
               radius=8.5, tip_motion=at-start, tangent_error=max(before, clearance),
               initial_gap=initial, steps=steps, gaps=free, off_centre_mm3=misaligned)
    return result(plan, target, 'An 8.5 mm radius pad touches the actual boss at rest and pressed. '
                  'Screen the first movement and an 8 mm lateral miss.', [data], 'fit.py')


def stops(plan, target):
    """Can the handle rise vertically far enough to pass the narrowest jaws?"""
    v = plan.variant
    lid = d.body(v, 'lid')
    plain = (d.cove_lid if v == 'cove' else d.rail_lid)(stops=False).val()
    rows = []
    height = min(fit.profile())[1]
    for diameter in (27., 30.):
        h, _ = ref.brush_gauge(diameter)
        lift = height-h.Center().z
        # Nearest surface in 3D can be the end wall. Measure the vertical
        # gap to the two stops, then bracket actual contact on the lid.
        room = d.STOP_Z-h.BoundingBox().zmax
        before = overlap(lid, h.translate((0., 0., room-.05)))
        after = lid.intersect(h.translate((0., 0., room+.05)))
        raised = h.translate((0., 0., lift))
        hits = lid.intersect(raised)
        blank = overlap(plain, raised)
        # On the higher-jaw revision even a bare roof now blocks the
        # throat pose. Keep that test. Isolate both pads at first contact.
        control = overlap(plain, h.translate((0., 0., room+.05)))
        positions = sorted(p.Center().x for p in after.Solids())
        ok = (0. < room < lift and max(control, before) <= EPS and after.Volume() > EPS
              and EPS < blank < hits.Volume() and len(positions) == len(d.CLIPS)
              and all(abs(x-y) < .05 for x, y in zip(positions, d.CLIPS)))
        rows.append(row(ok, diameter=diameter, available_lift_mm=room,
                        lift_to_throat_mm=lift, blocked_at_x=positions,
                        before_mm3=before, after_mm3=after.Volume(), bare_after_mm3=control,
                        stopped_mm3=hits.Volume(), bare_lid_mm3=blank))
    return result(plan, target, 'Bracket first contact by 0.05 mm each way. Suppress both pads and '
                  'require a clear first contact pose, then verify the bare roof still blocks the '
                  'high throat. This excludes tilt and case flex.', rows)


def transfer(plan, target):
    """The passing rim must take over from the thumb before the pad is trapped."""
    v = plan.variant
    s, h = (0., 1.) if v == 'cove' else (2., 0.)
    lid = d.lid_pose(v, s, h)
    relaxed = d.leaf(v).val()
    pressed = d.leaf(v, pressed=True).val()
    ball = fit.thumb(v, pressed=True)[0]
    values = dict(slide_mm=s, angle_deg=h, relaxed_mm3=overlap(lid, relaxed),
                  held_mm3=overlap(lid, pressed), thumb_clearance_mm=lid.distance(ball))
    ok = values['relaxed_mm3'] > EPS and values['held_mm3'] <= EPS and values['thumb_clearance_mm'] > .05
    return result(plan, target, 'At first thumb withdrawal, a relaxed boss must still be blocked '
                  'by the moving rim, and the prescribed pressed boss and pad must clear it. '
                  'This tests positions only. It cannot settle drag or the hand change.', [row(ok, **values)])


def assembly(plan, target):
    v = plan.variant
    entry = json.loads((ROOT/'notes/assembly.json').read_text())[v]
    required = {'brush', 'paste', 'spacer', 'gauge'}
    required.update({'eyes', 'left', 'right', 'test-eyes', 'test-pin'}
                    if v == 'cove' else {'slide', 'test-slide'})
    review = ROOT.parents[1]/entry['file']
    source = ROOT/(v+'_guide.py')
    rows = [row(sha256(review.read_bytes()).hexdigest() == entry['sha256']
                and sha256(source.read_bytes()).hexdigest() == entry['guide']
                and set(entry['steps']) == required, file=entry['file'])]
    for name, a in entry['steps'].items():
        flexure = name in ('brush', 'gauge', 'left', 'right', 'test-pin', 'slide', 'test-slide')
        peak = a['maximum_sampled_overlap']['overlap_mm3']
        ok = (a['calculation_completed'] and a['separated_start'] and a['samples'] > 1
              and (a['status'] == 'failed' and peak > EPS if flexure else
                   a['status'] == 'passed' and peak <= EPS))
        status = Status.INCONCLUSIVE if ok and flexure else Status.PASS if ok else Status.FAIL
        rows.append(dict(status=status, name=name, rigid=a['status'], peak_mm3=peak,
                         samples=a['samples'], separated=a['separated_start']))
    return result(plan, target, 'Rigid insertions from separate parts. Contact at the pins, '
                  'brush, gauge and sliding button still needs actual compliance. '
                  'Unexplained collisions or missing paths fail.', rows, 'notes/assembly.json')


def peel(plan, target):
    """Rigid off-centre attempts and a detached local wall spread control."""
    v = plan.variant
    lid, tray = d.body(v, 'lid'), d.body(v, 'tray')
    rows = []
    seam = 25. if v == 'cove' else 11.6
    base = tray
    if v == 'cove':
        base = cq.Compound.makeCompound([tray, d.body(v, 'pin_left'), d.body(v, 'pin_right')])
    for sign in (-1, 1):
        # Raise one short end by 4.61 mm while keeping the other down.
        tip = sign*132.
        tilted = lid.rotate((tip, 0., seam), (tip, 1., seam), sign*1.)
        hits = tilted.intersect(base)
        rows.append(row(hits.Volume() > EPS, pivot_x=tip, pitch_deg=sign,
                        collision_mm3=hits.Volume(), contacts=len(hits.Solids())))
    sides = [-1] if v == 'cove' else [-1, 1]
    for sign in sides:
        # Separate the local front catch wall (or either rail edge) from
        # the rest of the lid to ask how far it would need to bow out.
        if v == 'cove':
            local = lid.intersect(d.extent(-28., 4., -58., -52., 24., 44.).val())
            stages = [(a, d.swung(local, a)) for a in (1., 3., 5.)]
        else:
            local = lid.intersect(d.extent(-100., 116., sign*55.-3., sign*55.+3., 11., 26.).val())
            stages = [(z, local.translate((0., 0., z))) for z in (1.25, 4., 7.)]
        for travel, wall in stages:
            at = [overlap(wall.translate((0., sign*mm, 0.)), tray) for mm in (0., 1., 1.5, 2., 2.5)]
            rows.append(row(at[0] > EPS and at[-1] < EPS, edge=sign,
                            **({'angle_deg':travel} if v=='cove' else {'rise_mm':travel}),
                            detached_wall_spread_mm=[0., 1., 1.5, 2., 2.5], collisions_mm3=at))
    return result(plan, target, 'Whole rigid pitch about each end must hit. Slice away one catch '
                  'wall and move it outwards as a bypass control. This imposes displacement, '
                  'so it cannot establish resistance to peel, twist or accidental opening.', rows)


def axial(plan, target):
    """Shorten the handle from its butt, or shorten only the head envelope.

    Both are subsets of the 255 mm envelope. Keep the 90 mm shoulder to
    tip distance for the worst head-end excursion. No neck offset is known.
    """
    base = d.body(plan.variant, 'tray')
    lid = d.body(plan.variant, 'lid')
    rows = []
    for diameter in (27., 30.):
        handle, head = ref.brush_gauge(diameter)
        front = handle.intersect(d.extent(27., 40., 10., 50., 0., 48.).val())
        for length in (255., 250.):
            short = 255.-length
            heel = handle.intersect(d.extent(-127.5+short, -118., 10., 50., 0., 48.).val())
            # At the two end limits the location of the button shifts.
            # Extend the tentative location by the length uncertainty.
            hi = handle.BoundingBox().zmax
            band = d.extent(-22.5-.8, -2.5+short+.95, d.BRUSH_Y-7., d.BRUSH_Y+7., hi, hi+2.).val()
            button_gap = min(lid.distance(band), base.distance(band))
            forward = overlap(base, front.translate((2., 0., 0.)))
            backward = overlap(base, heel.translate((-short-2., 0., 0.)))
            allowed = head.translate((.95, 0., 0.))
            head_gap = min(base.distance(allowed), lid.distance(allowed))
            rows.append(row(min(forward, backward) > EPS and min(head_gap, button_gap) > .1,
                            length=length, diameter=diameter, end_control_mm3=backward,
                            shoulder_control_mm3=forward, head_gap=head_gap, button_gap=button_gap))
    return result(plan, target, 'End stops must intercept the straight cylinder if driven 2 mm '
                  'beyond the long handle position. Use a further 5 mm of travel for a shortened '
                  'butt. A tapered shoulder could pass farther. That shape remains unknown.', rows)


def roll(plan, target):
    """Sweep the centred head box past the posts, and the switch about the axis.

    Each circumscribed cylinder contains every angle of its rectangle.
    Positions include forward travel of 0.95 mm and the button location
    uncertainty from the shorter butt. Keep possible neck contact separate.
    """
    parts = [d.body(plan.variant, p) for p in ('tray', 'lid')]
    rows = []
    for diameter in (27., 30.):
        handle, _ = ref.brush_gauge(diameter)
        z = handle.Center().z
        for item, x0, x1, radius in [
                ('button', -23.3, 3.45, hypot(7., diameter*.5+2.)),
                ('head beyond posts', 43., 128.45, hypot(7.5, 12.5))]:
            sweep = cq.Solid.makeCylinder(radius, x1-x0, (x0, d.BRUSH_Y, z), d.X)
            gaps = [p.distance(sweep) for p in parts]
            volumes = [overlap(p, sweep) for p in parts]
            rows.append(row(min(gaps) > .1 and max(volumes) < EPS, diameter=diameter,
                            zone=item, axial_mm=[x0, x1], radius_mm=radius,
                            tray_lid_gaps_mm=gaps, tray_lid_overlap_mm3=volumes))
    return result(plan, target, 'Roll through a full turn at the seated axis. Centre the assumed '
                  'switch and head sections. The intervening neck and any lateral shift or tilt '
                  'are outside this test. See retention for the shoulder control.', rows)


def retention(plan, target):
    tray = d.body(plan.variant, 'tray')
    rows = []
    for diameter in (27., 30.):
        trial = fit.jaw_test(diameter)
        # No measured neck transition. Apply the full head diagonal at
        # the posts as an adverse control, never as a neck measurement.
        neck = cq.Solid.makeCylinder(hypot(7.5, 12.5), 11.3,
                                     (31.7, d.BRUSH_Y, trial['centre_z_mm']), d.X)
        hits = tray.intersect(neck)
        zones = sorted([s.BoundingBox().xmin, s.BoundingBox().xmax] for s in hits.Solids())
        rows.append(dict(status=Status.INCONCLUSIVE, diameter_mm=diameter,
                         seated_spread_mm=trial['seated_spread_mm'],
                         rigid_arm_intrusion_mm3=trial['relaxed_jaw_overlap_mm3'],
                         rolled_neck_control_mm3=hits.Volume(), contact_x_mm=zones))
    return result(plan, target, 'A full head section sweeping through an unknown neck can hit '
                  'the shoulder stops. Neck shape, effort, spring recovery, both hand transfers, '
                  'impact, rolling off axis and loaded corner peel remain unqualified.', rows)


def flex(plan, target):
    v = plan.variant
    values = dict(jaw=fit.jaw_test(30.)['ideal_strain_percent'],
                  latch=fit.strain(1.6, d.TRAVEL[v], d.LOAD[v]-d.FLOOR))
    if v == 'cove':
        values['pin'] = fit.strain(1.25, .42, 30.05-18.)
    return result(plan, target, 'Ideal point-loaded beams only. Compare percent outer-fibre strain '
                  'with a provisional 1 percent screen, not a PETG rating.',
                  [row(max(values.values()) < 1., percent=values)], 'fit.py')


def beds(plan, target):
    rows = []
    jobs = json.loads((ROOT/'notes/beds.json').read_text())
    for name in (plan.variant+'_case', plan.variant+'_trial', 'spacer'):
        job, = (b for b in jobs if b['name']==name)
        source = ROOT/(name+'.py')
        step = ROOT/(name+'.step')
        slicer = job['orca']
        cad = slicer['cad']
        probe = slicer['support_probe']
        hashes = (sha256(source.read_bytes()).hexdigest()==cad['source_sha256']
                  and sha256(step.read_bytes()).hexdigest()==cad['step_sha256']==job['step_sha256']
                  and cad['stl_sha256']==job['stl_sha256']
                  and all(sha256((ROOT.parents[1]/p['file']).read_bytes()).hexdigest()==p['sha256']
                          for p in slicer['profiles'].values()))
        commands, settings = job['commands'], job['settings']
        walls = commands['walls']
        expected = 1 if name == 'spacer' else 3 if name.endswith('_trial') else 5
        ok = (len(walls) == expected
              and all(w['maximum_gap_mm'] == 0. and w['minimum_filled_mm'] >= w['width_mm']-.04
                      for w in walls)
              and min(commands['plate_margin_mm'], commands['excluded_corner_margin_mm']) > 0.
              and commands['misses'] == 0 and settings['filament_type'] == ['PETG']
              and settings['printer_model'] == 'Qidi Q2C' and settings['layer_height'] == '0.2'
              and settings['nozzle_diameter'] == ['0.4'] and hashes and probe['ok'] and not probe['generated'] and not slicer['review_required']
              and not slicer['notice_count'] and job['max_coordinate_error_mm'] <= .04
              and job['max_relative_volume_error'] <= .002 and slicer['placement']=='center'
              and slicer['temperatures']['q2c_starts'][0]['verified'] and slicer['primary_gcode_sha256'])
        rows.append(row(bool(ok), bed=name, identity=hashes, support=probe['generated'],
                        misses=commands['misses'], solids=job['solids'], grams=slicer['plate_estimates'][0]['filament_g']))
    return result(plan, target, 'Compare current STEP and settings with the matched STL and Q2C '
                  'Orca receipts. This checks the recorded mesh run only.', rows, 'notes/beds.json')


def sections(plan, target):
    v = plan.variant
    lower, upper = [layouts.sample(v, name) for name in ('tray', 'lid')]
    lifted = d.swung(upper, 1.) if v=='cove' else upper.translate((-1., 0., 0.))
    clearance = lower.distance(upper)
    intrude = overlap(lower, lifted)
    grip = layouts.sample(v, 'grip')
    cut = grip.cut(d.body(v, 'tray')).Volume()
    records = json.loads((ROOT/'notes/beds.json').read_text())
    grams = {j['name']:j['orca']['plate_estimates'][0]['filament_g'] for j in records}
    fraction = grams[v+'_trial']/grams[v+'_case']
    small = row(intrude > EPS and clearance > .1 and abs(cut) < EPS and fraction < .2,
                locked_mm3=intrude, installed_gap=clearance, grip_outside_tray_mm3=cut,
                trial_mass_fraction=fraction)
    return result(plan, target, 'Lock the short pair in its full orientation, try the same forced '
                  'opening, check the exact grip cut and compare filament with the long pair.', [small])


PROVIDERS = dict(room=brush, capture=jaws, boxes=paste, opening=path, closure=latch,
                 approach=press, transfer=transfer, stops=stops, assembly=assembly, peel=peel, axial=axial,
                 roll=roll, retention=retention, compliance=flex, plates=beds, sections=sections)
