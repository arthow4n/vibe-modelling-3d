"""Round the hips around the two bearings. Keep the trial on the same datum."""
import cadquery as cq

from model.squirrel.skin import vertical
from model.squirrel_lookout.joint import FIT, receive


def haunch(fit=FIT):
    return receive(vertical([
        (0, 1.62, 24.36, 9.42), (1, .53, 25.38, 10), (6, -6, 28, 12),
        (12, -9, 29.3, 14), (18, -12, 29.8, 15.7), (24, -13, 28, 15.8),
        (29, -12, 23.5, 14), (33, -10, 19, 10.5), (35, -4, 14, 7),
        (36, 3, 8, 2)
    ]), fit)


def trial_parts(fit=FIT):
    """Both local cuts keep the print direction and first-layer surfaces."""
    from model.squirrel_lookout.plume import tail

    saddle = haunch(fit).intersect(cq.Solid.makeBox(20, 15, 33, (12, -7.5, 0)))
    tab = tail(fit).intersect(cq.Solid.makeBox(46, 34, 24, (-12, -17, 0)))
    return saddle, tab
