"""Roll, from five loose parts to a protected inert handset. Nothing is glued."""
from dataclasses import replace

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_grip.openings import gauge
from model.pixel_roll import roll as r


def build():
    colours = dict(r.COLORS, cable='#856d95')
    parts = dict(r.installed(), cable=r.invert(r.move(
        cq.Workplane(obj=gauge(0, 8, 14, 8, 1.4)), z=-4)))

    def group(pieces, name):
        kit = cq.Assembly(name=name)
        for key, part in pieces.items():
            kit.add(part, name=key, color=cq.Color(colours[key]))
        return kit

    folded = group(parts, 'roll_case')
    # Same prescribed opening as the earlier sleeve. Neither conservation
    # of TPU volume nor force at the four corners follows from this pose.
    axes = cq.Matrix([[1.06, 0, 0, 0], [0, 1.028, 0, 0], [0, 0, 1, 0]])
    open_rim = cq.Workplane(obj=r.sleeve().val().transformGeometry(axes))
    expanded = group(dict(parts, sleeve=open_rim), 'stretched')

    def look(eye, up=(0, 1, 0)):
        return View(Camera(eye, up=up), colors=tuple((k, colours[k]) for k in parts))

    def feed(angle):
        return Join('ring', 'rotor', (Move((0, 0, 36), 24),
                    Move((0, 0, 0), 30, turn_deg=-angle, axis=(1, 0, 0),
                         pivot_mm=(0, r.AXIS, r.HEIGHT))))

    back = look((.39, -.40, -1))
    front = look((.49, -.74, 1))
    enter = 'Stand the ring upright. Feed the rounded end through the window from inside.'
    lower = 'Seat both pivots. Hold them in the arches and fold the bow towards the camera.'
    route = dict(
        wheel=AssemblyStep(
            Join('rotor', 'plate', (Move((0, 0, 20), 12),)), back, 'Seat the wheel',
            'Inside up over a gap. Put the two engraved lines together. Lower the flange into the circular seat.'),
        hoop=AssemblyStep(
            feed(r.INSERT), look((.94, -.24, -.55)), 'Insert the loop',
            enter+' '+lower, cues=(enter, lower), fade='fixed',
            fit_note='Keep it square. An angled push jams the far edge.'),
        cover=AssemblyStep(
            Join('shield', 'plate', (Move((0, 0, 17), 10),)), back, 'Close both bearings',
            'Cup the flange with the inner plate. Its smooth face goes against the handset. Keep the stack together.'),
        dummy=AssemblyStep(
            Join('dummy', 'plate', (Move((0, 0, 21), 14),)), back, 'Fit a dummy',
            'Use padding. Seat the inert phone camera end first and hold it against the back. No real phone.',
            fade='moving'),
        wrap=AssemblyStep(
            Join('sleeve', 'plate', (Move((0, 0, -32), 20),)), front, 'Fit the rim',
            'Keep pressure on the dummy. Ease the TPU around the corners. Stop for gaps or whitening.',
            as_inserted=Configuration.explicit(expanded, name='stretched'),
            forming='Let the rim close around the back plates. Check eight side pads and four front seats.'),
        port=AssemblyStep(
            Join('cable', 'plate', (Move((0, 18, 0), 9),)),
            look((.50, -1, .34), up=(0, 0, 1)), 'Check the port',
            'The purple block represents a 14 × 8 mm plug housing. Check the edge stays clear.'))

    def poses(steps, control=None):
        return assembly_inspections(
            Configuration.explicit(folded, name='roll_case'), steps, title='Roll · Pixel 11 Pro XL',
            requirement=PairRequirement('Touch only', max_overlap_mm3=1e-5), trial_of=control,
            overview='Study only. Four PETG parts, a TPU rim and an inert dummy.',
            assumptions='Unprinted. Support the stack until fitted. TPU opening and compression are assumed.',
            finish_camera=front.camera,
            finish_note='Remove the gauge. Support the dummy. Check the lip, controls and camera.')

    checks = poses(route)
    wrong = replace(route['hoop'], join=feed(30.), title='Why upright?',
                    instruction='Tilted at 30°, the bow catches the wheel. Withdraw it and stand it upright.')
    checks.update(poses(dict(route, hoop=wrong), 'hoop'))
    return folded, checks


result, inspections = build()
