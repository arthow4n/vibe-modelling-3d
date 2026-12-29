"""A necessary test for old floating forearms with known radius frames.

The original forearm orientation leaves just one hinge angle between it
and the shoulder. Place a shoulder for every allowed elbow bend. Compare
the resulting separation with the motion available to one native torso.
A mismatch rules out that drawing on this body. An overlap proves nothing
about reach, collisions, effort or comfort. Use NativeArm for positive fits.
"""
import numpy as np
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

from examples.fit.arm import Setup


def separation(arm, first, second, *, steps=360):
    """Return a lower bound on required and an upper bound on available mm.

    Supply two myohand.mjs hands, each with its actual pronation in
    radians. Compare opposite sides at one instant, or the same side at
    two instants with fixed torso and object coordinates.
    """
    if not isinstance(steps, int) or steps < 1:
        raise ValueError('Specify positive subdivisions')
    m = arm.model
    upper = 1000 * m.body('ulna_r').pos
    offset = 1000 * m.body('radius_r').pos
    bends = np.linspace(*arm.bounds[3], steps+1)
    hinge = m.joint('elbow_flexion_r').axis
    local = -offset - Rotation.from_rotvec(-bends[:, None]*hinge).apply(upper)

    def arc(pair):
        h, pronation = pair
        p = np.asarray(h['P'][0])
        basis = np.asarray(h['M'][0]).T
        axis = m.joint('pro_sup_r').axis
        # Undo pronation locally so this also works on the mirrored side.
        radius = basis @ Rotation.from_rotvec(-axis*pronation).as_matrix()
        if (not np.isfinite(pronation) or not np.isfinite(p).all()
                or not np.allclose(radius.T @ radius, np.eye(3), rtol=0, atol=1e-6)
                or np.sign(np.linalg.det(radius)) != {'r': 1, 'l': -1}[h['side']]):
            raise ValueError('Check the original forearm frame')
        return p + local @ radius.T

    def locus(side):
        setup = Setup((0., 0., 0.), 0.)
        q = np.zeros(27)
        shoulder = m.body('humerus_r').id
        points = []
        for elevation in np.linspace(*arm.bounds[1], steps+1):
            q[1] = elevation
            points.append(arm.pose(setup, side, q)[0][shoulder])
        return np.asarray(points)

    # Nearest sample is at most half a step away on EACH curve. Bound
    # the chord by arc length. Before each translation in this chain
    # the preceding group of rotations is undone. Only elevation moves
    # the shoulder. Rotation rates come from its affine dependents.
    def speed(bone, joints):
        length = 1000 * np.linalg.norm(m.body(bone).pos)
        return length * sum(abs(arm.expand[m.joint(j).id, 1]) for j in joints)

    rate = speed('clavphant_r', ['sternoclavicular_r2_r', 'sternoclavicular_r3_r'])
    rate += speed('scapphant_r', [f'acromioclavicular_r{i}_r' for i in (1, 2, 3)])
    required = cdist(arc(first), arc(second)).min()
    available = cdist(locus(first[0]['side']), locus(second[0]['side'])).max()
    # Allow another 0.01 mm for the rounded axes and placements in the viewer.
    return (required - np.linalg.norm(upper)*np.ptp(arm.bounds[3])/steps - .01,
            available + rate*np.ptp(arm.bounds[1])/steps + .01)
