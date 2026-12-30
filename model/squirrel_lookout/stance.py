"""Low chest, reaching forefeet and folded hind legs."""
from math import exp, tau

from model.squirrel.skin import oval
from model.squirrel_lookout.face import head
from model.squirrel_lookout.haunch import haunch


def trunk():
    # Tuck the back end completely inside the hips. Extending to X=18
    # filled 28.66 cubic millimetres of the socket at the raised stop.
    rows = [
        (-37, 16, 23, 3), (-32, 12.6, 28.5, 6), (-27, 9.91, 32, 10),
        (-24, 8.86, 33, 11.2), (-21, 8.32, 33.6, 12.5),
        (-17, 9.73, 33.4, 13.3), (-14, 11.6, 33.7, 13.6),
        (-12, 12.66, 34.2, 14), (-9.8, 11.29, 34.5, 14.3),
        (-6, 8.15, 35.6, 14.8), (2, 5.3, 35.5, 15.4),
        (8, 5.1, 32.5, 14.0), (10.7, 8, 27, 10), (11.8, 8, 24, 6)]
    return oval([(x, 0, (a+b)/2, y, (b-a)/2) for x, a, b, y in rows], axis='x', n=20)


def coat(rows, tufts):
    """Short tapered partings in the fur on the outside of each limb."""
    def relief(i, u, x, y):
        if y >= 0:
            return x, y
        z = rows[i][0]
        wave = 0.
        for start, centre, length, drift, depth in tufts:
            t = (z-centre)/length
            if abs(t) < 1:
                a = u - 3*tau/4 - start - drift*t + .075*t*t
                wave += depth*(1-t*t)*(exp(-(a/.223)**2) - 2*exp(-(a/.132)**2))
        return x, y + y*wave/rows[i][4]

    return oval(rows, n=48, contour=relief)


def shoulder():
    # At wrist height the two inner edges approach one another under
    # the chin. Above this the outer edge kicks back into the elbow.
    rows = [
        (0, -26.6, -10, 5.3, 3.8), (1, -25.94, -9.6, 6.1, 4.4),
        (3.3, -24.12, -9, 6.55, 5.41), (5.8, -22.68, -7.71, 7.04, 7.65),
        (7.4, -21.01, -7.65, 8.04, 9.04), (10.1, -19.58, -8.4, 8.44, 9.3),
        (12.9, -18.48, -9.22, 8.74, 8.3), (16, -18.49, -10.07, 8.41, 7.6),
        (19.8, -19.02, -9.56, 7.66, 6.73), (23.1, -19.81, -9.12, 7.42, 6.32),
        (27.14, -20.2, -7.54, 7.19, 4.77), (30, -20.63, -6.25, 4.42, 3.53),
        (31.7, -20.87, -5.7, 1.3, 1.18)]
    return coat(rows, [
        (-.54, 16.8, 7.8, -.21, 1.37),
        (-.09, 14.5, 7.8, -.19, 1.36),
        (.31, 16.1, 7.7, -.19, 1.14)])


def knee():
    # The near knee bulges forward of the long narrow ankle.
    rows = [
        (0, 16.42, -13.1, 6.29, 3.92), (1.6, 15.7, -13.6, 7.65, 4.91),
        (5.8, 12.84, -14.3, 9.34, 5.89), (10.5, 10.6, -14, 13.63, 7.53),
        (16.6, 9.25, -13.3, 15.48, 8.48), (20.8, 8.55, -12, 16.3, 9.04),
        (25.8, 8.98, -10.65, 15.78, 8.73), (30, 9.78, -9.5, 13.47, 7.82),
        (33.4, 10.83, -8.1, 9.15, 5.98), (35.2, 10.25, -6.5, 4.24, 2.8),
        (35.23, 9.53, -6.7, 1.4, 1.09)]
    return coat(rows, [
        (-.61, 19.1, 10.1, -.17, 1.11),
        (-.23, 18.5, 11.6, -.21, 1.12),
        (.16, 21.1, 11.1, -.22, 1.45),
        (.56, 23.2, 9.31, -.22, 1.36)])


def foot(back):
    if back:
        pad = oval([(0, 7.63, -13.49, 11.91, 5.01), (1.18, 7.31, -13.52, 12.3, 5.21),
                  (2.65, 8.14, -13.66, 11.77, 5.16), (3.75, 10, -13.5, 10.98, 4.45),
                  (5.5, 14, -13.6, 6.73, 3.3), (6.1, 15, -13.5, 3.5, 1.3)])
        x, y, reach, pitch = 2.74, -13.39, [7.81, 10.44, 11.65, 10.43, 7.22], 2.42
    else:
        pad = oval([(0, -29.18, -10.9, 6.86, 5.04), (1.06, -29.3, -10.9, 7.27, 5.2),
                  (2.27, -29, -10.84, 6.74, 5.26), (3.51, -28.3, -10.6, 5.9, 4.84),
                  (4.72, -27.21, -10.38, 4.1, 3.6), (5.75, -26, -10.46, 2, 1.9)])
        x, y, reach, pitch = -31.64, -11.27, [6.15, 8.81, 8.24, 5.76], 2.78
    fingers = []
    for i, depth in enumerate(reach):
        d = (i-(len(reach)-1)/2)*pitch
        toe = oval([(0, -depth*.46, 0, depth*.59, 1.24), (.65, -depth*.46, 0, .62*depth, 1.36),
                  (1.33, -depth*.48, 0, .6*depth, 1.54), (2.28, -depth*.48, 0, .52*depth, 1.37),
                  (3.48, -depth*.31, 0, .42*depth, 1.04), (3.92, -depth*.11, 0, .24*depth, .51),
                  (3.95, 0, 0, .08*depth, .25)], n=12)
        fingers.append(toe.rotate((0, 0, 0), (0, 0, 1), 2.6-2.22*d).translate((x, y+.8*d, 0)))
    return pad.fuse(*fingers).clean()


def body():
    fore = foot(False).fuse(shoulder()).clean()
    hind = foot(True).fuse(knee()).clean()
    # Read the profile continuously through the chest before joining
    # the hips. The new socket only cuts the central haunch.
    neck = trunk().fuse(head()).clean()
    stance = neck.fuse(fore).clean().fuse(fore.mirror('XZ')).clean()
    torso = stance.fuse(haunch()).clean()
    return torso.fuse(hind, hind.mirror('XZ')).clean()
