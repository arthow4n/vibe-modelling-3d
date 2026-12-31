"""Flick's original sculpt with the twin-journal socket in place of its hook pocket."""
from model.squirrel_flick.animal import chest, elbow, face, foot, round_back, thigh
from model.squirrel_lookout.joint import receive


def body():
    # Keep Flick's face turn, staggered forepaws and deep squat.
    nose = face().rotate((-25, 0, 20), (-25, 1, 20), -6).rotate(
        (-22, 0, 0), (-22, 0, 1), 14).translate((1.1, 0, -.45))
    front = foot(False).fuse(elbow()).clean()
    other = front.mirror('XZ').translate((-2.5, 0, 0))
    haunch = foot(True).translate((-1.4, 0, 0)).fuse(thigh()).clean()
    neck = chest().fuse(nose).clean()
    stock = neck.fuse(front, other).clean().fuse(round_back()).clean()
    return receive(stock.fuse(haunch, haunch.mirror('XZ')).clean()).clean()
