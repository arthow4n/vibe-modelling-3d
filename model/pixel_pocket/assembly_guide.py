"""First assembly of the PETG bench trial. Inspection only, mm."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_pocket import cover as c, pivot as p
from model.pixel_pocket.fit import PIN_FIT, PIN_RUN

# Same outward Z as fit.py. Turn the ring towards USB as in the pocket review.
result = (cq.Assembly(name='trial')
          .add(p.rotor(), name='carrier')
          .add(p.ring(), name='ring')
          .add(p.pin(), name='pin')
          .add(p.rocker(), name='plate')
          .add(p.foot(), name='support')
          .add(p.turn(c.old.invert(c.witness()), 180), name='frame', loc=cq.Location((0, 0, p.BACK-p.SHEET)))
          .add(c.sheet(), name='shield', loc=cq.Location((0, 0, -p.SHEET))))
trial = Configuration.explicit(result, name='backed_trial')
colors = (('carrier', '#327877'), ('ring', '#ef9d39'), ('pin', '#ae345b'),
          ('frame', '#435976'), ('plate', '#eb8d40'), ('support', '#e3b24d'), ('shield', '#6b92b3'))
outside = View(Camera((.42, -1, .7)), colors=colors)
behind = View(Camera((.48, .85, -.73), up=(0, 0, -1)), colors=colors)


def guide(*, wrong_side):
    ring = AssemblyStep(Join('ring', 'carrier', (Move((0, 0, -16), 12),)), outside,
        'Seat the ring', 'Lay the carrier wide flange down. Flip the printed ring smooth face up. '
        'Lower its straight end between the bearings, curve toward the open end.')
    pin = AssemblyStep(Join('pin', 'ring', (Move((-PIN_RUN, 0, 0), 24),), PIN_FIT),
        View(Camera((.12, -1, .88)), colors=colors),
        'Thread the pin', 'Hold the ring flat. Feed 58 mm of straight, smooth-ended 1.75 mm PETG filament '
        'through both bearings and the ring. Centre it with both ends recessed.')
    frame = AssemblyStep(Join('carrier', 'frame', (Move((0, 0, -14 if wrong_side else 14), 40),)), behind,
        'From the wrong side' if wrong_side else 'Fit the frame',
        'The wide flange cannot pass through the small opening. Do not press it through.' if wrong_side else
        'Support the edges, large recess up. Leave space under the hole. '
        'Flip the carrier and lower it ring first. The three brake pads overlap in rigid CAD. Stop if it binds.')
    plate = AssemblyStep(Join('plate', 'carrier', (Move((0, 0, 14), 10),)), behind,
        'Lower the lifting plate', 'Keep the back facing up. Drop in the plate flat side up. '
        'The curved edge goes beyond the ring, the tabs in the slots nearest that edge.')
    support = AssemblyStep(Join('support', 'plate', (Move((0, 0, 13), 10),)), behind,
        'Add the support', 'Set the thin support in the second pair of slots, long end toward the pin. '
        'Check it sits flush. Keep these loose parts facing up.')
    shield = AssemblyStep(Join('shield', 'frame', (Move((0, 0, 12), 10),)), behind,
        'Cover the joint', 'Lay the round shield across the flange. Hold a smooth, rigid board against it '
        'before turning the trial over to test the lift.')
    steps = dict(ring=ring, pin=pin, frame=frame, plate=plate, support=support, shield=shield)
    if wrong_side:
        steps = dict(ring=ring, pin=pin, plate=plate, support=support, frame=frame, shield=shield)
    return assembly_inspections(trial, steps, title='Pixel folding ring · PETG trial',
        assumptions='Unprinted. Use plates 1 and 2. Clear the bores and slots first. The design relies on '
        '0.10 mm of give at three pads. Ease just those spots if needed. Leave the lip intact. '
        'The backing board and phone are absent.',
        requirement=PairRequirement('Rigid insertion with contact allowed', max_overlap_mm3=1e-5),
        trial_of='frame' if wrong_side else None)


inspections = {**guide(wrong_side=False), **guide(wrong_side=True)}
