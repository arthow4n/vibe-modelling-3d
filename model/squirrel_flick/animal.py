"""Flick in a deep crouch, reaching forwards and looking to one side."""
import cadquery as cq

from model.squirrel.skin import vertical
from model.squirrel_lookout.face import face
from model.squirrel_lookout.stance import coat, foot
from model.squirrel_flick.brush import SIDE_TAB
from model.squirrel_flick.motion import SIDE, LIFT

CENTRE = SIDE - SIDE_TAB/2
PLAY = .26


def recess():
    """Open from the back into a lower pocket. The spine stays continuous."""
    half = SIDE_TAB/2 + PLAY
    roof = 14.8 + LIFT + .4
    section = [(-half, 10), (half, 10), (half, roof),
               (.22, roof+3.99), (-.22, roof+3.99), (-half, roof)]
    passage = cq.Workplane('YZ', origin=(15.2-PLAY, CENTRE, 0)).polyline(
        section).close().extrude(24).val()
    # Chamfer the leading edge of the ledge to miss the inside heel fillet.
    pocket = [(15.2-PLAY, 6.4), (19.5+PLAY, 6.4),
              (19.5+PLAY, 9.5), (20.26, 10), (20.26, 11), (15.2-PLAY, 11)]
    lower = cq.Workplane('XZ', origin=(0, CENTRE+half, 0)).polyline(
        pocket).close().extrude(2*half).val()
    return passage.fuse(lower).clean()


def round_back():
    return vertical([
        (0, -6.8, 24.7, 9.), (1.5, -8.7, 26.1, 10.1), (6, -12, 28.9, 12.6),
        (11, -14., 30.25, 14.3), (16, -14.6, 30.5, 15.9),
        (21, -16.3, 29.5, 16.8), (26, -17.8, 27.1, 16.6),
        (31, -18.3, 24., 14.9), (34., -17.7, 21.3, 13.2),
        (37.7, -13.1, 17.5, 11.2), (40.4, -7, 12.3, 7.4),
        (41.3, -1.8, 8.1, 3.9), (41.35, 1.8, 4.9, 1.25)])


def socket(stock):
    shape = stock.cut(recess())
    rim = [edge for edge in shape.Edges() if edge.BoundingBox().xmin > 27
           and edge.BoundingBox().zmin > 9.9 and edge.BoundingBox().zmax < 24.]
    if not rim:
        raise ValueError('Check the rim of the tail opening')
    return shape.fillet(.86, rim)


def chest():
    return vertical([
        (5.6, -26., -22.5, 3), (6.4, -28., -18., 7.4),
        (9, -31, -11.2, 10), (12, -32.5, -6., 11.7),
        (16.7, -34.2, 2.8, 13.5), (22, -34.7, 7.3, 14.1),
        (26.4, -34.3, 9.6, 13.9), (30, -32.6, 10.4, 12.3),
        (33.4, -29., 11., 11.2), (36.2, -22.3, 10., 9.4),
        (38., -17.1, 8.1, 6.5), (39.5, -10., 4.5, 4.9),
        (40., -7., 2.6, 2.1)])


def elbow():
    return coat([
        (0, -25.4, -10.2, 4.5, 3.2), (1.4, -24.4, -10.2, 5.3, 4.1),
        (5, -22.3, -9.3, 6.3, 5.6), (9., -21.2, -9.5, 7.2, 8.7),
        (13.5, -19.3, -10.4, 8., 7.65), (16.6, -18.9, -10.6, 7.8, 7.4),
        (19.5, -19.5, -10.4, 7.6, 7.2), (23.7, -21.5, -9.7, 7.3, 6.4),
        (27.8, -23.2, -8.1, 5.7, 4.8), (29.6, -22.5, -8., 2., 2.2)], [
            (-.52, 17., 8., -.31, 1.4), (-.12, 13., 7., -.26, 1.45),
            (.31, 16., 8., -.28, 1.31)])


def thigh():
    return coat([
        (0, 15., -13., 8.8, 4.4), (1., 14., -13., 9.8, 5.3),
        (5., 10.8, -13.5, 12.6, 6.6), (8.5, 8., -13.3, 14.7, 7.65),
        (14., 6.7, -12.9, 16.9, 9.5), (18., 6.5, -12.8, 17.7, 9.7),
        (24., 6.7, -12., 17.5, 9.7), (29., 7.8, -11., 15.5, 9.3),
        (33., 8.6, -9.7, 12.5, 7.9), (36., 8.8, -8., 9., 5.9),
        (38.2, 8.3, -6.3, 4., 3.9), (38.5, 8., -6.3, 1., 1.)], [
            (-.65, 20., 12., -.19, 1.6), (-.38, 21., 13., -.22, 1.6),
            (-.04, 22., 14., -.21, 1.54), (.30, 25., 11., -.23, 1.44),
            (.64, 21.5, 10., -.26, 1.32)])


def body():
    # Keep the detailed eye rims, ears, toes and muzzle of the same species.
    nose = face().rotate((-25, 0, 20), (-25, 1, 20), -6).rotate(
        (-22, 0, 0), (-22, 0, 1), 14).translate((1.1, 0, -.45))
    front = foot(False).fuse(elbow()).clean()
    other = front.mirror('XZ').translate((-2.5, 0, 0))
    haunch = foot(True).translate((-1.4, 0, 0)).fuse(thigh()).clean()
    neck = chest().fuse(nose).clean()
    body = neck.fuse(front, other).clean().fuse(rump()).clean()
    # Sculpt the cavity last. Adding the thigh afterwards would fill part
    # of the deep pocket even though the bare rump admits the tab.
    return body.fuse(haunch, haunch.mirror('XZ')).clean().cut(recess()).clean()


def rump():
    return socket(round_back())
