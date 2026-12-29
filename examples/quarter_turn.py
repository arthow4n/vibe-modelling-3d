"""Can a T-key get under the plate? Inspection example only, in mm."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections

plate = cq.Workplane().box(36, 28, 4).cut(cq.Workplane().box(20, 7, 10))
key = (cq.Workplane().box(6, 18, 2).translate((0, 0, -4))
       .union(cq.Workplane('XY', origin=(0, 0, -4)).circle(2.5).extrude(9))
       .union(cq.Workplane().box(6, 18, 4).translate((0, 0, 6))))
result = cq.Assembly(name='latch').add(plate, name='plate').add(key, name='key')
locked = Configuration.explicit(result, name='locked')
view = View(Camera((1, -2, 1)), colors=(('plate', '#427375'), ('key', '#de8728')))
drop = Move((0, 0, -18), intervals=12)
turn = Move((0, 0, 0), intervals=6, turn_deg=90, axis=(0, 0, 1), pivot_mm=(0, 0, 0))


def guide(straight):
    moves = (drop,) if straight else (drop, turn)
    step = AssemblyStep(Join('key', 'plate', moves), view,
                        'Crosswise entry' if straight else 'Insert and turn',
                        'The crossbar hits the plate even though it fits underneath.' if straight else
                        'Line the crossbar up with the slot. Lower it all the way through, then turn 90°.',
                        cues=() if straight else ('Line up the crossbar and lower it through the slot.',
                                                  'Turn 90° once the crossbar is below the plate.'),
                        fade='fixed')
    return assembly_inspections(locked, {'key': step}, title='Quarter-turn latch',
        overview='The crossbar catches under the plate. Leave room underneath for it to turn.',
        assumptions='Hold the plate clear of the bench. This example tests entry only.',
        requirement=PairRequirement('Allow touch at the slot', max_overlap_mm3=0),
        trial_of='key' if straight else None, finish_camera=Camera((1, -2, -1.6)),
        finish_note='The crossbar now spans the slot underneath the plate.')


inspections = {**guide(False), **guide(True)}
