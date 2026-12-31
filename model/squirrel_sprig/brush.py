"""One continuous TPU part. XZ is the gesture plane, dimensions in mm."""
import cadquery as cq
import numpy as np
from scipy.interpolate import CubicSpline

from skin import patch, sew

ANGLE = 34.
C, S = np.cos(np.deg2rad(ANGLE)), np.sin(np.deg2rad(ANGLE))
DIRECTION = np.array([C, 0., S])
BASE = np.array([10., 0., 9.1])
BED = 6.2
ROOM = .25
GUIDE = 24.2
SOLE = .8
# Cross-section in the sweep plane and height from the flat back.
# The shallow eaves leave inclined roofs in the PETG recess.
KEY = np.array([[-4.3, 0], [.62, 0], [1.45, .65], [6.8, 5.25], [6.8, 7.15],
                [1.45, 11.75], [.62, 12.4], [-4.3, 12.4], [-5.5, 11.2], [-5.5, 1.2]])
# X, Z, tangent angle, half breadth in profile, thickness. The slender,
# nearly straight stem bears most of the flex, ahead of the wider curl.
LAYERS = np.array([
    [34.5, 25.2, 27, 4.4, 12.9],
    [40., 27.9, 28, 3.75, 12.4],
    [45., 31.3, 43, 4.6, 13.4],
    [50., 40., 76, 9.35, 18.5],
    [50.5, 50., 96, 13.5, 22.8],
    [46.9, 60., 121, 15.25, 24.7],
    [39., 70., 133, 16., 25.6],
    [30.5, 80., 125, 14.7, 24.1],
    [25.7, 90., 104, 12., 20.5],
    [25.1, 99., 82, 8.3, 15.6],
    [27., 106., 67, 5., 10.2],
    [30.4, 111.5, 51, 2.45, 5.7],
    [32., 113.1, 43, 1.1, 2.9],
])


def section(x, z, angle, shape):
    n, h = shape.T
    rad = np.deg2rad(angle)
    return np.column_stack([x - np.sin(rad)*n, BED - h, z + np.cos(rad)*n])


def key(u, scale=1):
    x, _, z = BASE + DIRECTION*u
    return section(x, z, ANGLE, (KEY-[0., BED])*scale+[0., BED])


def socket():
    plane = cq.Plane(tuple(BASE), (0, 1, 0), tuple(DIRECTION))
    outline = [(BED-h, t) for t, h in KEY]
    return (cq.Workplane(plane).polyline(outline).close()
            .offset2D(ROOM, kind='intersection').extrude(34).val())


def end(net):
    edges = [cq.Edge.makeBezier([cq.Vector(*p) for p in span]) for span in net]
    return cq.Face.makeFromWires(cq.Wire.assembleEdges(edges)).wrapped


def linear(points):
    other = np.roll(points, -1, axis=0)
    return np.stack([points, (2*points+other)/3, (points+2*other)/3, other], axis=1)


def plume(x, z, theta, r, h):
    # The first edge stays flat against the plate. The two sides leave
    # the plate on a slope, then round to a full crown. Use directional
    # handles to keep specular lines free of corners above the chamfer.
    knots = np.array([
        [-.38, 0], [.38, 0], [.84, .30], [1, .49], [.84, .765],
        [.47, .945], [0, 1], [-.65, .879], [-.985, .57], [-.842, .31]])
    tangent = np.array([
        [-.46, .315], [.46, .315], [.31, .21], [0, .28], [-.35, .23],
        [-.46, .11], [-.55, 0], [-.51, -.211], [-.08, -.314], [.28, -.24]])
    net = np.stack([knots, knots+tangent/3, np.roll(knots-tangent/3, -1, axis=0),
                    np.roll(knots, -1, axis=0)], axis=1)
    net[0] = linear(knots)[0]
    net[-1, 2] = knots[0]+tangent[0]/3
    return section(x, z, theta, net.reshape(-1, 2)*[r, h]).reshape(-1, 4, 3)


def nets():
    # A straight bearing and lead-in followed by a cubic sweep in arc
    # length. Each pair of stations shares the same axial derivative.
    start, straight, neck = (linear(key(0, .87)), linear(key(.85)), linear(key(GUIDE)))
    for a, b in ((start, straight), (straight, neck)):
        yield np.stack([a, (2*a+b)/3, (a+2*b)/3, b], axis=1)
    stations = np.stack([neck, *[plume(*row) for row in LAYERS]])
    xy = np.vstack([(BASE + DIRECTION*GUIDE)[[0, 2]], LAYERS[:, :2]])
    lengths = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(lengths)]
    tangent = np.broadcast_to(DIRECTION, neck.shape)
    slope = CubicSpline(arc, stations, bc_type=((1, tangent), 'natural'))(arc, 1)
    for i, length in enumerate(lengths):
        a, b = stations[i:i+2]
        yield np.stack([a, a+slope[i]*length/3, b-slope[i+1]*length/3, b], axis=1)


def brush():
    blocks = list(nets())
    faces = [patch(net) for row in blocks for net in row]
    faces += [end(blocks[0][:, 0]), end(blocks[-1][:, -1])]
    return sew(faces)


def printing(shape):
    return shape.rotate((0, 0, 0), (1, 0, 0), -90).translate((-36, -62, BED))
