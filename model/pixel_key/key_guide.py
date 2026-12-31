"""Key, from six loose parts to a protected inert handset. Nothing is glued."""
from dataclasses import replace

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_grip.openings import gauge
from model.pixel_key import key as r


def build():
    colours = dict(r.COLORS, cable='#856d95')
    parts = dict(r.installed(), cable=r.invert(r.move(
        cq.Workplane(obj=gauge(0, 8, 14, 8, 1.4)), z=-4)))

    def group(pieces, name):
        kit = cq.Assembly(name=name)
        for key, part in pieces.items():
            kit.add(part, name=key, color=cq.Color(colours[key]))
        return kit

    parts['ring'] = r.lift(parts['ring'], 90.)
    parts['key'] = r.move(parts['key'], z=-r.stroke(90.))
    upright = group(parts, 'key_case')
    # Same prescribed opening as the earlier sleeve. Neither conservation
    # of TPU volume nor force at the four corners follows from this pose.
    axes = cq.Matrix([[1.06, 0, 0, 0], [0, 1.028, 0, 0], [0, 0, 1, 0]])
    open_rim = cq.Workplane(obj=r.sleeve().val().transformGeometry(axes))
    expanded = group(dict(parts, sleeve=open_rim), 'stretched')

    def look(eye, up=(0, 1, 0)):
        return View(Camera(eye, up=up), colors=tuple((k, colours[k]) for k in parts))

    back = look((.39, -.40, -1))
    front = look((.49, -.74, 1))
    route = dict(
        button=AssemblyStep(
            Join('key', 'ring', (Move((0, -20, 0), 12), Move((0, 0, -4), 8))),
            look((.94, -.34, .55)), 'Join the button and loop',
            'Stand the loop upright. Pass the key through the opening, feet down. Rest it on both short pins.',
            cues=('Pass the button through.', 'Lower the centre bar onto the two pins.')),
        hoop=AssemblyStep(
            Join('ring', 'rotor', (Move((0, 0, 36), 24),)),
            look((.77, -.24, -.55)), 'Insert both together',
            'Keep the button against the pins. Feed the loop through the wheel from inside. '
            'Align the four feet with the guide slots. Seat both journals in the arches.',
            fade='fixed', fit_note='The loop must stand upright to clear the narrow slot.'),
        wheel=AssemblyStep(
            Join('rotor', 'plate', (Move((0, 0, 41), 24),)), back, 'Seat the wheel',
            'Support the loose parts with one hand. Pass the open loop through the round bore and seat the flange.'),
        cover=AssemblyStep(
            Join('shield', 'plate', (Move((0, 0, 17), 10),)), back, 'Close both bearings',
            'Cup the flange with the inner plate. Its smooth face goes against the handset. Keep the stack together.'),
        dummy=AssemblyStep(
            Join('dummy', 'plate', (Move((0, 0, 21), 14),)), back, 'Fit a dummy',
            'Use padding. Seat the inert phone camera end first and hold it against the back. No real phone.',
            fade='moving'),
        wrap=AssemblyStep(
            Join('sleeve', 'plate', (Move((0, 0, -43), 27),)), front, 'Fit the rim',
            'Keep pressure on the dummy. Ease the TPU around the corners. Stop for gaps or whitening.',
            as_inserted=Configuration.explicit(expanded, name='stretched'),
            forming='Let the rim close around the back plates. Check eight side pads and four front seats.'),
        port=AssemblyStep(
            Join('cable', 'plate', (Move((0, 18, 0), 9),)),
            look((.50, -1, .34), up=(0, 0, 1)), 'Check the port',
            'The purple block represents a 14 × 8 mm plug housing. Check the edge stays clear.'))

    def poses(steps, control=None):
        return assembly_inspections(
            Configuration.explicit(upright, name='key_case'), steps, title='Key · Pixel 11 Pro XL',
            requirement=PairRequirement('Touch only', max_overlap_mm3=1e-5), trial_of=control,
            overview='Study only. Five PETG parts, a TPU rim and an inert dummy.',
            assumptions='Unprinted. Support the stack until fitted. TPU opening and compression are assumed.',
            finish_camera=front.camera,
            finish_note='Remove the gauge. Support the dummy. Check the lip, controls and camera.')

    checks = poses(route)
    tilted = Join('ring', 'rotor', (Move((0, 0, 36), 24),
                  Move((0, 0, 0), 12, turn_deg=30, axis=(1, 0, 0),
                       pivot_mm=(0, r.AXIS, r.HEIGHT))))
    wrong = replace(route['hoop'], join=tilted, title='Why upright?',
                    instruction='At 30° from upright the loop fouls the wheel. Withdraw both parts.')
    checks.update(poses(dict(route, hoop=wrong), 'hoop'))
    return upright, checks


result, inspections = build()
