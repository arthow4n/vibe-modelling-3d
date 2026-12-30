"""Loose PETG parts to the backed trial or complete TPU shell, in rear-glass coordinates.

Run the evaluator on glide_r2_guide.py or a legacy *_guide.py. These are
inspection assemblies only. No phone, mounting tape, hands or forming tool.
"""
from dataclasses import replace
from math import atan2, degrees

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_three import arch, assembly, beds, casework as c, steel

NO_CLASH = PairRequirement('Allow contact but no solid interference', max_overlap_mm3=1e-5)
PIN_FIT = PairRequirement('Clear a straight 1.75 mm pin', min_gap_mm=.18)
COLORS = dict(hub='#347875', ring='#ee9e36', axle='#b22e5e', keeper='#7a51ae', inner='#dda536', inner_l='#dda536',
              outer='#8c73b7', outer_l='#8c73b7', roller='#ef7644', frame='#415a78',
              shell='#415a78', guard='#efac46', shield='#7cbaba', rest='#e68d4a', dummy='#c4b8a7')


def kit(parts, name):
    result = cq.Assembly(name=name)
    for key, part in parts.items():
        result.add(part, name=key)
    return result


def view(parts, direction, up=(0, 0, 1)):
    colors = dict(COLORS, ring='#c3dba7', axle='#da7c30', keeper='#b83860') if 'keeper' in parts else COLORS
    return View(Camera(direction, up=up), colors=tuple((key, colors[key]) for key in parts))


def hoops(parts, model):
    # Pin with the loop already raised. It then fits through the mouth as a
    # rigid unit. The flat alignment option and full fold are checked in fit.py.
    glide = model == 'glide'
    return dict(
        hoop=AssemblyStep(Join('ring', 'hub', (Move((0, 0, -17), 14),)),
            view(parts, (.54, -1, .63)), 'Stand the hoop upright',
            'Rest the carrier on its wide flange. ' +
            ('Face the ramps towards you. Line up the bore at the near end of the slots. The hoop should fold towards you.'
             if glide else 'Face the short side of the opening towards you. Lower the hinge between the cheeks so the hoop folds towards you.'),
            cues=(('Ramps towards you. Align the raised hoop at the near end of both slots.'
                   if glide else 'Set the flange down. The hoop should fold towards the short side of the opening.'),)),
        pin=AssemblyStep(Join('axle', 'hub', (Move((-54, 0, 0), 27),), PIN_FIT),
            view(parts, (.25, -1, .53)), 'Centre the 42 mm pin',
            'Hold the bores level. Feed straight 1.75 mm PETG filament through both cheeks and the hoop. '
            'Keep the pin centred and the hoop upright until the frame or case captures the ends.',
            cues=('Feed 42 mm of straight 1.75 mm PETG through both cheeks and the hoop. Centre the ends.',),
            fade='fixed'))


def glide_r2(parts):
    """Keep the loop at the near end. Insert the pin before closing its only exit."""
    entry = dict(parts, keeper=c.on_phone(c.TRACK, steel.gate(tool=False, formed=False)))
    raw = Configuration.explicit(kit(entry, 'unstaked'), name='unformed_posts')
    return dict(
        hoop=AssemblyStep(Join('ring', 'hub', (Move((0, 0, -17), 14),)),
            view(parts, (.54, -1, .63)), 'Stand the R2 hoop upright',
            'Keep phones away. Rest the flange on the bench, ramps towards you. Align the bore with the near end of the slots.',
            cues=('Face the ramps. Lower the upright loop at the near end of both slots.',)),
        pin=AssemblyStep(Join('axle', 'hub', (Move((-54, 0, 0), 27),),
                             PairRequirement('Straight 2 mm dowel', min_gap_mm=.15)),
            view(parts, (.25, -1, .53)), 'Insert the smooth steel pin',
            'Feed a deburred 2 × 40 mm stainless dowel from the open right cheek into the blind left pocket. Never force it.',
            cues=('Feed the 2 × 40 mm stainless dowel from the right. Leave the keeper socket clear.',), fade='fixed'),
        keeper=AssemblyStep(Join('keeper', 'hub', (Move((0, 0, 14), 28),)),
            view(parts, (1, .40, -.68), up=(0, 1, 0)), 'Close the right end from behind',
            'Support the flange over a gap. Push both straight posts through from the back. Hold the keeper and dry cycle first.',
            cues=('Push the keeper in from behind, posts first. Hold it seated for a dry run.',),
            fade='fixed', as_inserted=raw,
            forming='Off the case, support the key. Fold flat before heat staking. Recess both heads. Cool and raise again. Tool and folds omitted.'))


def one_head():
    # Match the released pin's trailing head and the plain leading tip in
    # three-build.mjs. Roughly 1.62 mm of 1.75 mm stock forms each head.
    shaft = arch.pin(headed=False).val().BoundingBox().xmax
    tip = -23.5
    rod = c.xy(c.crossbar(c.PIN, shaft-tip, 0, arch.AXIS), (shaft+tip)/2, 0)
    head = arch.pin().intersect(c.block(shaft, 24, -2, 2, 0, 10))
    return c.on_phone(c.LARGE, arch.move(rod.union(head), 'axle', arch.SHIFT, arch.SHIFT))


def tunnel(parts):
    steps = {}
    upright = degrees(atan2(arch.FOOT, arch.DROP))
    lean = upright - arch.position(arch.SHIFT, arch.SHIFT)[2]
    # Reverse the actual open pose to find the start. Each stud finishes
    # its slide first. Then tilt about its heel, never through the rail.
    for name in ('inner_l', 'inner', 'outer_l', 'outer'):
        inner = name.startswith('inner')
        side = 1 if inner else -1
        left = name.endswith('_l')
        axis = (0, c.LARGE.y + side*arch.MIN, arch.TOE)
        moves = (Move((0, 0, 32), 16), Move((0, -side*4.8, 0), 8),
                 Move((0, 0, 0), 7, turn_deg=side*lean, axis=(1, 0, 0), pivot_mm=axis))
        feed = ('Narrow pair. Feed the eye from below with the stud pointing out.' if inner else
                'Wide pair. Feed the eye from below with the stud pointing in.')
        slide = 'Support the foot. Slide it inward under the sloping rail.'
        tilt = 'Lean the eye towards the centre. Hold the link here.'
        steps[name] = AssemblyStep(Join(name, 'hub', moves),
            view(parts, ((-.62 if left else .62), -side, .41)),
            ('Inner' if inner else 'Outer') + ' link · ' + ('left' if left else 'right'),
            ' '.join((feed, slide, tilt)), cues=(feed, slide, tilt), fade='fixed')
    steps['sleeve'] = AssemblyStep(Join('roller', 'hub', (Move((0, 0, -14), 10),)),
        view(parts, (.24, -1, .46)), 'Align the sleeve',
        'Hold the feet in and centre the sleeve between the inner eyes. Sight through all five bores.')
    # The 3.1 mm head cannot be driven through a 2.15 mm eye. Only the
    # trailing head exists during entry. Carry both heads after forming.
    entry = Configuration.explicit(kit(dict(parts, axle=one_head()), 'before_forming'), name='one_head')
    steps['pin'] = AssemblyStep(Join('axle', 'hub', (Move((-64, 0, 0), 32),), PIN_FIT),
        view(parts, (-.21, -1, .28)), 'Thread the plain end',
        'Start with 47 mm of 1.75 mm PETG. Form one head off the assembly. Feed the plain end through all four eyes and the sleeve.',
        cues=('Use 47 mm of 1.75 mm PETG. Form one head first. Thread the plain end through the eyes and sleeve.',),
        fade='fixed', as_inserted=entry,
        forming='Shield the eye with a shim. Form the second head. Leave about 0.5 mm total play. Let it cool and check the sleeve turns.')
    return steps


def dressed(hub):
    """Bench preparation only. Preserve the released print and the circular bearing.

    Two thin ears on the USB end of the fixed pad extend beyond the 21.80 mm
    boss. Simulate filing them to within .05 mm of its cylindrical surface.
    """
    corners = c.block(-10, 10, -22, -16, c.BACK, 6.8)
    tool = corners.cut(c.disc(c.TRACK.land+.05, 3, 7))
    return hub.cut(c.on_phone(c.TRACK, tool))


def guide(model, parts, *, trial, other_hub=None):
    span = model == 'span'
    revised = model == 'glide_r2'
    target = 'frame' if trial else 'shell'
    back = view(parts, (.45, .72, -1), up=(0, 1, 0))
    outside = view(parts, (.52, -.65, 1), up=(0, 1, 0))
    steps = tunnel(parts) if span else glide_r2(parts) if revised else hoops(parts, model)
    if not trial:
        # Roll about the outer end of the capture bead. Both the screen
        # return and the camera window still need to deform in this model.
        roll = Move((0, 0, 0), 30, turn_deg=10, axis=(0, 1, 0), pivot_mm=(38.3, c.s.BAR_Y, c.BACK))
        tip = 'Hold the case inside up. Ease the TPU lip aside. Start one curved end of the guard.'
        seat = 'Roll the bead through the window. Stop if the wide foot will not sit flat in its recess.'
        steps['trim'] = AssemblyStep(Join('guard', 'shell', (Move((0, 0, 23), 23), roll)), back,
            'Seat the camera guard', tip+' '+seat, cues=(tip, seat), fade='fixed',
            fit_note='The TPU lip and window must flex. The bead projects 0.55 mm. Do not force it.')
    face = 'dotted side' if trial else 'inside'
    pads = '' if trial or span else ' Three brake pads need 0.10 mm of give. Stop if the swivel binds.'
    orient = 'Wide pair towards USB.' if span else 'Hoop upright, pin centred. Aim the fold towards the large well.'
    if revised:
        orient = 'Check both cold heads. Raise the hoop and aim the fold towards the large well.'
    feed = f'From the {face}, pass the raised grip through the opening. Leave room underneath.'
    snag = 'The fixed pad corners catch. Check the overhangs.' if model == 'glide' else ''
    prep = 'Dry fit first. If it catches, file only the two thin corners of the fixed pad flush with the round boss.'
    if trial and model == 'glide':
        step = steps['hoop']
        steps['hoop'] = replace(step, instruction=prep+' '+step.instruction,
                                cues=('Dry fit first. File only the overhangs if needed. Face the ramps and align the hoop at the near end.',))
        snag = ''
    steps['mount'] = AssemblyStep(Join('hub', target, (Move((0, 0, 50), 25), Move((0, 0, 2), 16))),
        view(parts, (.78, .65, -.55), up=(0, 0, -1)), 'Lower the grip into the ' + ('frame' if trial else 'case'),
        ' '.join(filter(None, (orient, feed, snag, 'Seat the flange in the recess.')))+pads,
        cues=(orient + ' ' + feed, (snag or 'Seat the wide flange in the recess.') + pads),
        fit_note=(snag+pads).strip(), fade='fixed')
    if model == 'glide' or revised:
        steps['rest'] = AssemblyStep(Join('rest', target, (Move((0, 0, 23), 12),)), back,
            'Add the oblong rest', 'Use the smaller opening towards the camera. Seat the wide foot on the inside.')
    steps['shield'] = AssemblyStep(Join('shield', target, (Move((0, 0, 21), 14),)), back,
        'Cover the swivel', ('Support the feet as you cover the tracks with the round sheet.' if span else
            'Fit the apron into the finger well. Cover the flange.') + ' Keep the smooth face towards the dummy.')
    if trial:
        gap = 16 if span else 4
        steps['dummy'] = AssemblyStep(Join('dummy', target, (Move((0, 0, 21), 10),)), back,
            'Back the trial', f'Use a smooth 81 × 167 × 10 mm dummy. Start the straight edge about {gap} mm from USB. '
            'Tape the sides and fill the step with 3.4 mm of card. Keep clear of the swivel.',
            cues=(f'Back with a rigid dummy. Leave {gap} mm at USB. Fill the step with 3.4 mm card and tape the sides.',))
        steps = {'trial-'+key: step for key, step in steps.items()}
    job = 'trial' if trial else 'case'
    test = dict(bow='Check the hoop swings past upright.', glide='Check that both heels climb and the pin slides back.',
                glide_r2='Hold the dummy. Lift the loop, then guide it towards USB to fold flat. Stop if the keeper moves.',
                span='Check the sleeve turns and both pairs of feet slide.')[model]
    assumptions = ('Unprinted. Clear strings and test the bores with scrap first. ' +
        ('Tape and card omitted. The rigid frame has no brake pads.' if trial else
         'TPU flex is untested. Support the inserts and try a dummy before fitting any phone.') +
        (' Forming and heat are untested. Support the feet until backed.' if span else pads))
    overview = 'PETG frame and grip. Use a rigid dummy only.' if trial else 'PETG grip and TPU case. Keep the phone out.'
    if revised:
        overview = 'Glide R2 · PETG and a 2 × 40 mm stainless pin. Dummy only.'
        assumptions = ('Unprinted. No strength or heat test. Read the R2 bench guide before forming. ' +
                       ('Tape and packing omitted. No brake pads on the frame.' if trial else
                        'The TPU must flex. Case retention remains unresolved.' + pads))
    if model == 'glide':
        assumptions += (' Trial playback shows dressed corners.' if trial else ' Case playback shows the original corners.')+' '+prep
        if trial:
            overview = 'Use a dummy only. This trial assumes the two thin pad corners are filed flush.'

    def inspect(items, plan, compare=None):
        name = model+'_'+job
        config = Configuration.explicit(kit(items, name), name=name)
        title = 'Glide R2' if revised else model.title()
        return assembly_inspections(config, plan, title=f'{title} {job} · Pixel 11 Pro XL',
            overview=overview, assumptions=assumptions, requirement=NO_CLASH, trial_of=compare,
            finish_camera=outside.camera, finish_note=test +
            (' Test over a cushion. No real phone.' if trial or revised else ' Support the shield. Try a dummy first.'))

    checks = inspect(parts, steps)
    if not trial:
        straight = replace(steps['trim'], join=Join('guard', 'shell', (Move((0, 0, 24), 24),)),
            title='Guard pushed straight in', instruction='Compare both ends entering together. Do not force the bead.',
            cues=())
        checks.update(inspect(parts, dict(steps, trim=straight), 'trim'))
    if other_hub is not None:
        key = 'trial-mount' if trial else 'mount'
        other = replace(steps[key], title='Original pad corners' if trial else 'Dressed pad corners',
            instruction=('The two thin corners catch on the rigid frame before seating. '+prep if trial else
                         'Same approach with just the two pad corners dressed.'+pads),
            cues=(), fit_note='Stop. Dress only the overhang on the carrier.' if trial else pads.strip())
        checks.update(inspect(dict(parts, hub=other_hub), {**steps, key: other}, key))
    return checks


def build(model):
    original = 'glide' if model == 'glide_r2' else model
    seat = beds.SEATS[original]
    if model == 'glide_r2':
        grip = steel.pose(steel.swivel(), fold=90, slide=0)
    else:
        grip = assembly.pose(model, assembly.swivel(model), fold=90, slide=0, usb=arch.SHIFT, camera=arch.SHIFT)
    case = {**grip, **assembly.case(original)}
    trial = dict(grip, frame=c.on_phone(seat, c.installed(c.frame(seat, trial=True))),
                 shield=case['shield'], dummy=c.rounded(81, -83.5, 83.5, -10, 0, 12))
    if seat.rest:
        trial['rest'] = case['rest']
    if model == 'glide':
        trial['hub'] = dressed(grip['hub'])
    case_checks = guide(model, case, trial=False, other_hub=trial['hub'] if model=='glide' else None)
    trial_checks = guide(model, trial, trial=True, other_hub=case['hub'] if model=='glide' else None)
    return kit(case, model+'_case'), {**case_checks, **trial_checks}
