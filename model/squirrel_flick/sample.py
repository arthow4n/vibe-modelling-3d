"""Check the real slot, lift, captive bearing and two stops on one bed."""
import cadquery as cq

from model.squirrel_flick.animal import CENTRE, rump
from model.squirrel_flick.brush import base, link
from model.squirrel_flick.motion import PRINT, chain, turn

SHIFT = (-38., 24., 0.)


def sample():
    # Keep the actual floor, ledge, peaked roof and mouth on the body.
    block = rump().intersect(cq.Solid.makeBox(22, 12.6, 25.6, (11.8, CENTRE-6.3, 0)))
    # Cut just before the second joint, beyond both working shoulders.
    tip = link(0).intersect(cq.Solid.makeBox(32., 40, 35, (-20, -20, -1)))
    (origin, angle) = next(chain(PRINT))
    return block.translate(SHIFT), base(), turn(tip, angle).translate((*origin, 0))
