"""Reopen the Bramble body and the actual four-part Flex reference bed."""
from pathlib import Path

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.squirrel_lookout.joint import AXLE, FIT
from model.squirrel_lookout_flex.motion import PIVOT_LINE, UNLOCK, installed
from model.squirrel_lookout_flex.parts import components


def guide(assembly):
    # The print bends leave the folded tip out of the ear sweep.
    moves = (
        Move(FIT.pull(-36), intervals=4),
        Move(FIT.pull(-6), intervals=5),
        Move(FIT.pull(-4), intervals=6),
        Move((0., 0., 0.), intervals=7, turn_deg=UNLOCK, axis=AXLE, pivot_mm=PIVOT_LINE))
    cues = (
        'Face left. The four gold parts move as a group. Keep the end clear of the ears.',
        'Follow the two flats down towards the nose, 21° from vertical.',
        'Watch the opening pass over the pivots. The stem stays tilted towards the ears.',
        'Rock the stem back to its seat. Watch where the heel touches the body.')
    step = AssemblyStep(
        Join('tail', 'body', moves),
        View(Camera((.59, -1, .34)), colors=(('body', '#955336'), ('tail', '#dda14c'))),
        'Seat the open brush', 'Study the stem between the hips. Hands are omitted.',
        cues=cues, fade='moving')
    return assembly_inspections(
        Configuration.explicit(assembly, name='seat'), {'seat': step},
        title='Bramble · Fit study',
        overview='Study only. Do not print. The open tail and its socket use the reference Flex design.',
        assumptions='Unprinted PETG. The shorter attachment remains unverified on this body.',
        requirement=PairRequirement('Seat contact allowed. No overlap.', max_overlap_mm3=0),
        finish_camera=Camera((-.56, -1, .23)),
        finish_note='To reverse this motion, open the brush before leaning the stem towards the ears.')


body, = cq.importers.importStep(str(Path(__file__).with_name('body.step'))).solids().vals()
brush = cq.Compound.makeCompound([installed(s) for s in components('tail')])
result = cq.Assembly(name='bramble').add(body, name='body').add(brush, name='tail')
inspections = guide(result)
