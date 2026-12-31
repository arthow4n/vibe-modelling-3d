"""Form a pair of ear tufts, recessed orbits and a short raised nose."""
import cadquery as cq
import numpy as np
from scipy.spatial.transform import Rotation

ORIGIN = np.array([-16., -6.8, 75.])
TURN = Rotation.from_euler('ZYX', [32, 12, -7], degrees=True)


def tufts(net):
    # Quad layout blunts the two tufts. Recover height and lean them back.
    x, y, z = TURN.inv().apply(net - ORIGIN).T
    t = np.clip((z-14)/10, 0, 1.15)**2
    x += t*(3.4 - .42*(x-6))
    y += t*(np.sign(y)*3.1 - .38*(y-np.sign(y)*10))
    z += t*10.4
    return TURN.apply(np.column_stack([x, y, z])) + ORIGIN


def oval(centre, radii, angles=(0, 0, 0), *, side_poles=False):
    # Only the unit sphere is scaled. The rest of the body keeps its
    # native surfaces and the B-spline cuts remain curved in STEP.
    tr = np.eye(4)
    turns = TURN * Rotation.from_euler('ZYX', angles, degrees=True)
    tr[:3, :3] = turns.as_matrix() @ np.diag(radii)
    # Keep both parameter poles outside the exposed part of each oval.
    if side_poles:
        tr[:3, :3] = tr[:3, :3][:, [2, 0, 1]]
    tr[:3, 3] = TURN.apply(centre) + ORIGIN
    sphere = cq.Solid.makeSphere(1, angleDegrees1=-90, angleDegrees2=90)
    return sphere.transformGeometry(cq.Matrix(tr.tolist()))


def details(body):
    grooves = []
    lids = []
    for side in (-1, 1):
        grooves.append(oval([2.35, 10.7*side, 19.5], [3.3, 4.65, 10.1],
                            [-side*17, 15, -side*15], side_poles=True))
        centre = np.array([-9.1, side*12.3, 2.85])
        angles = [side*26, -6, side*20]
        outward = Rotation.from_euler('ZYX', angles, degrees=True).apply([0, side, 0])
        grooves.append(oval(centre + .35*outward, [4.95, 2.54, 3.78], angles))
        lids.append(oval(centre - 2.47*outward, [4.23, 2.91, 3.14], angles))
    nose = oval([-21.65, 0, -3.95], [3.7, 4.15, 2.39], side_poles=True)
    return body.cut(*grooves).fuse(*lids, nose)
