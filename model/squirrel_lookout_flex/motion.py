"""Lookout Flex. Dimensions in mm, nose to −X and +Z up.

The three moving axes, print pose and photographed arc come straight
from Flick. The pin on the body is for installation and removal.
"""
from pathlib import Path

from model.squirrel_flick import motion
from model.squirrel_lookout.joint import FIT, PIVOT

DIR = Path(__file__).resolve().parent
# Shift the entire sculpted brush off the haunch and back over the tongue.
OFFSET = (11.00, -3.2)
SIDE = 10.5
FIRST = tuple(a+b for a, b in zip(motion.FIRST, OFFSET, strict=True))
UNLOCK = 21.
# Rock off the rear of the foot before drawing. The offset lets both
# sloping ledges separate from the pin undersides straight away.
ROCK = 1.05
PIVOT_LINE = (PIVOT[0]+ROCK, 0., PIVOT[2])
DRAW = 32.


def chain(bends):
    for (x, z), heading in motion.chain(bends):
        yield (x+OFFSET[0], z+OFFSET[1]), heading


def from_bed(parts, bends):
    """The stem carries the first ring. Repose each follower from its own pin."""
    yield parts[0]
    for part, ((x, z), a), (q, b) in zip(parts[1:], chain(motion.PRINT), chain(bends), strict=True):
        yield motion.turn(part.translate((-x, -z, 0)), b-a).translate((*q, 0))


def installed(part, angle=0., draw=0.):
    """From bed to toy, then lean towards the ears and draw along both flats."""
    x, _, z = PIVOT_LINE
    up = part.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, SIDE, 0))
    return up.rotate(PIVOT_LINE, (x, 1, z), -angle).translate(FIT.pull(draw))
