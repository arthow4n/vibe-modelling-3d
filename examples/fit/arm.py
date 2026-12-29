"""Replay a browser reach against the locked native MyoSim model.

World coordinates in mm, angles in radians. A setup describes one torso.
The native right chain also supplies a sagittal reflection for the left.
No time integration, muscle forces, posture preference or comfort estimate.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import mujoco as mj
import myo_sim
import numpy as np
from scipy.optimize import least_squares


CHAIN = '450d18b874caea0fae789cfa62540bbdb3ee5301d09253b5fd09b320680e993a'


@dataclass(frozen=True)
class Setup:
    """Neutral midpoint of the humeral heads. Facing +Y at zero yaw."""

    centre: tuple[float, float, float]
    yaw: float

    def __post_init__(self):
        if len(self.centre) != 3 or not np.isfinite((*self.centre, self.yaw)).all():
            raise ValueError('Specify a finite shoulder reference and yaw')

    def frame(self, side):
        if side not in ('r', 'l'):
            raise ValueError('Specify r or l')
        c, s = np.cos(self.yaw), np.sin(self.yaw)
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.diag(
            [-1 if side == 'r' else 1, -1, 1]
        )


class NativeArm:
    """Use one compiled chain for both sides and all poses of a study."""

    def __init__(self):
        source = Path(myo_sim.__file__).parent / 'models/arm/assets/myoarm_r_chain.xml'
        if myo_sim.__version__ != '0.2.3' or sha256(source.read_bytes()).hexdigest() != CHAIN:
            raise ValueError('Qualify changed MyoSim source before replay')
        m = self.model = myo_sim.load_spec('myoarm_r').compile()
        m.opt.disableflags |= mj.mjtDisableBit.mjDSBL_ACTUATION
        d = self.data = mj.MjData(m)
        mj.mj_kinematics(m, d)
        self.midpoint = d.body('humerus_r').xpos * 1000
        self.midpoint[0] = 0.
        self.radius = m.body('radius_r').id
        if (m.nq != 38 or m.njnt != 38 or m.neq != 11 or np.any(m.qpos0)
                or np.any(m.jnt_type != mj.mjtJoint.mjJNT_HINGE)
                or not m.eq_active0.all() or np.any(m.eq_type != mj.mjtEq.mjEQ_JOINT)
                or np.any(m.eq_data[:, [0, 2, 3, 4]]) or np.any(m.eq_data[:, 1] == 0)):
            raise ValueError('Expected 38 hinges with 11 active linear equalities')
        dependent = set(m.eq_obj1id)
        if len(dependent) != m.neq or any(j < 0 or j in dependent for j in m.eq_obj2id):
            raise ValueError('Unexpected dependent coordinates')
        self.free = [j for j in range(m.njnt) if j not in dependent]
        # Expand independent angles, then check every native range. Forward
        # kinematics alone would allow both joint and equality violations.
        self.expand = np.eye(m.njnt)[:, self.free]
        self.expand[m.eq_obj1id] = self.expand[m.eq_obj2id] * m.eq_data[:, 1, None]
        self.bounds = m.jnt_range[self.free].copy()
        for dep, master in zip(m.eq_obj1id, m.eq_obj2id, strict=True):
            i = self.free.index(master)
            low, high = sorted(m.jnt_range[dep] / self.expand[dep, i])
            self.bounds[i] = max(low, self.bounds[i, 0]), min(high, self.bounds[i, 1])
        self.pairs = self._body_pairs()
        self.shapes = np.flatnonzero((m.geom_bodyid >= self.radius) &
                                     ((m.geom_contype != 0) | (m.geom_conaffinity != 0)))
        if len(self.shapes) != 27:
            raise ValueError('Expected all 27 radius and hand contact shapes')

    def _body_pairs(self):
        m = self.model
        skin = [g for g in range(m.ngeom) if m.geom_bodyid[g]
                and (m.geom_contype[g] or m.geom_conaffinity[g])]
        upper = m.geom('humerus_coll_r').id
        torso = [g for g in skin if m.geom_bodyid[g] < m.body('clavicle_r').id]
        distal = [g for g in skin if m.geom_bodyid[g] >= m.body('ulna_r').id]
        hand = [g for g in distal if m.geom_bodyid[g] > self.radius]
        # Native masks omit many pairs. Query directly. The joined shoulder
        # overlaps the upper chest capsules by design. Retain the imported
        # upper arm / thorax_coll1 test and screen all distal skin instead.
        native = set(zip(m.pair_geom1, m.pair_geom2, strict=True))
        return sorted(native | {(a, b) for a in torso for b in distal}
                      | {(upper, b) for b in hand})

    def pose(self, setup, side, q):
        m, d = self.model, self.data
        angles = np.asarray(q, dtype=float)
        if angles.shape != (len(self.free),) or not np.isfinite(angles).all():
            raise ValueError('Expected 27 finite MyoArm coordinates')
        d.qpos[:] = self.expand @ angles
        if (np.any(d.qpos < m.jnt_range[:, 0] - 1e-8)
                or np.any(d.qpos > m.jnt_range[:, 1] + 1e-8)):
            raise ValueError('MyoArm range including dependent joints')
        mj.mj_fwdPosition(m, d)
        frame = setup.frame(side)
        xyz = (d.xpos * 1000 - self.midpoint) @ frame.T + setup.centre
        axes = frame @ d.xmat.reshape(-1, 3, 3)
        return xyz, axes

    def body_gap(self):
        """Minimum separation of declared pairs for the last pose, capped at 100 mm."""
        m, d = self.model, self.data
        distance, a, b = min(
            (mj.mj_geomDistance(m, d, i, j, .1, None) * 1000, i, j)
            for i, j in self.pairs
        )
        return distance, (m.geom(a).name or str(a), m.geom(b).name or str(b))

    def translate(self, setup, side, q, delta, *, posture, weights,
                  new_setup=None, clearance=None):
        """Try to carry an established grip by delta mm in the world frame.

        Keep the digits and wrist frame fixed relative to the moving object.
        Choose among redundant arm poses by distance from seven reference
        angles, weighted per radian. To compare work heights or facing,
        supply new_setup and a minimum native body clearance in mm. Both
        hands must use the same new setup. Still check the complete scene
        and actual surface contacts at every displayed pose.
        """
        delta = np.asarray(delta, dtype=float)
        if delta.shape != (3,) or not np.isfinite(delta).all():
            raise ValueError('Specify a finite translation')
        xyz, axes = self.pose(setup, side, q)
        wrist = self.model.body('lunate_r').id
        if new_setup is not None:
            setup = new_setup
            if clearance is None:
                raise ValueError('Specify body clearance when changing the setup')
        return self.fit_wrist(setup, side, q, xyz[wrist] + delta, axes[wrist],
                              posture=posture, weights=weights, clearance=clearance)

    def fit_wrist(self, setup, side, q, target, basis, *, posture, weights, clearance):
        """Fit the whole arm to a world lunate frame while retaining the digits.

        Use this for turns and for recovering an old wrist-only grip. Supply
        P[1] and the transpose of M[1] from myohand.mjs. The left basis
        includes the reflection. q[:7] seeds a local solve. Prefer a nearby
        branch by setting posture (radians) and seven positive weights.
        Failure of one solve doesn't establish that a grip is impossible.
        """
        target, basis, posture, weights = [np.asarray(v, dtype=float)
                                            for v in (target, basis, posture, weights)]
        if (posture.shape != (7,) or weights.shape != (7,) or np.any(weights <= 0)
                or not np.isfinite(np.r_[posture, weights]).all()):
            raise ValueError('Specify arm posture and positive weights')
        if (target.shape != (3,) or basis.shape != (3, 3)
                or not np.isfinite(np.r_[target, basis.ravel()]).all()
                or not np.allclose(basis.T @ basis, np.eye(3), atol=1e-6, rtol=0)
                or np.linalg.det(basis) * np.linalg.det(setup.frame(side)) < 0):
            raise ValueError('Expected wrist position and orthonormal basis for '+side)
        self.pose(setup, side, q)
        wrist = self.model.body('lunate_r').id
        if clearance is not None and not 0 <= clearance < 100:
            raise ValueError('Expected native body clearance in [0, 100) mm')
        frame = setup.frame(side)
        position, spin = np.empty((2, 3, self.model.nv))
        hand = np.asarray(q[7:])
        bounds = self.bounds[:7].T
        rate = self.expand[:, :7]
        segment = np.empty(6)

        def violation():
            # The two points lie on native body geometries. Differentiate
            # their relative motion along the signed separation direction.
            m, d = self.model, self.data
            worst, pair = clearance, None
            for i, j in self.pairs:
                gap = 1000 * mj.mj_geomDistance(m, d, i, j, (clearance+.1)*.001, segment)
                if gap < worst:
                    worst, pair = gap, (i, j, segment.copy())
            if pair is None or abs(worst) < 1e-10:
                return worst-clearance, np.zeros(7)
            i, j, points = pair
            a, b = points.reshape(2, 3)
            mj.mj_jac(m, d, position, None, a, m.geom_bodyid[i])
            mj.mj_jac(m, d, spin, None, b, m.geom_bodyid[j])
            return worst-clearance, ((b-a) * 1e6 / worst) @ (spin-position) @ rate

        def residual(arm):
            p, r = self.pose(setup, side, np.r_[arm, hand])
            # Compare a triad of 60 mm vectors, so orientation has a
            # comparable numerical scale to the wrist position.
            difference = np.r_[p[wrist] - target, 60 * (r[wrist] - basis).ravel(),
                               penalty * weights * (arm - posture)]
            return difference if clearance is None else np.r_[difference, violation()[0]]

        def jacobian(arm):
            _, r = self.pose(setup, side, np.r_[arm, hand])
            mj.mj_jacBody(self.model, self.data, position, spin, wrist)
            omega = np.linalg.det(frame) * frame @ spin @ rate
            dr = np.cross(omega.T[:, None], r[wrist].T).transpose(0, 2, 1)
            jac = np.vstack([1000 * frame @ position @ rate,
                             60 * dr.reshape(7, 9).T, np.diag(penalty * weights)])
            return jac if clearance is None else np.vstack([jac, violation()[1]])

        # Find the branch near the selected posture, then remove the
        # regularizer's bias. A solver stop is no evidence of contact.
        x = np.asarray(q[:7])
        for penalty in (1., .001):
            x = least_squares(residual, x, jac=jacobian, bounds=bounds).x
        error = np.linalg.norm(residual(x)[:12])
        if not error <= .0001:
            raise ValueError(f'Unresolved wrist target, combined error {error:.6g} mm')
        if clearance is not None and self.body_gap()[0] < clearance - .0001:
            raise ValueError('Unresolved native body clearance')
        return np.r_[x, hand]

    def _hand_geometry(self, setup, h):
        """Check the inputs to the pad and clearance screens, including nail orientation."""
        m, d = self.model, self.data
        side = h['side']
        frame = setup.frame(side)
        # A reflected hinge axis is an axial vector. A point or offset is polar.
        joint = self.free[4:]
        axis = np.linalg.det(frame) * d.xaxis[joint] @ frame.T
        anchor = (1000 * d.xanchor[joint] - self.midpoint) @ frame.T + setup.centre
        np.testing.assert_allclose([j['axis'] for j in h['J']], axis, rtol=0, atol=1e-7)
        np.testing.assert_allclose([j['pos'] for j in h['J']], anchor, rtol=0, atol=2e-5)
        names = [m.geom(g).name[:-1] + side for g in self.shapes]
        if names != [s['name'] for s in h['shapes']]:
            raise ValueError('Wrong hand contact shapes')
        centres = (1000 * d.geom_xpos[self.shapes] - self.midpoint) @ frame.T + setup.centre
        sizes = 1000 * m.geom_size[self.shapes]
        basis = frame @ d.geom_xmat[self.shapes].reshape(-1, 3, 3)
        # fromto capsules list the proximal end first. The remaining finger
        # capsules use local -Z first. Both conventions affect pad axes.
        capsules = m.geom_type[self.shapes] == mj.mjtGeom.mjGEOM_CAPSULE
        offset = basis[:, :, 2] * sizes[:, 1, None]
        offset[7:] *= -1
        caps = [s for s in h['shapes'] if 'a' in s]
        nails = [s for s in h['shapes'] if 'c' in s]
        for key, xyz in [('a', centres + offset), ('b', centres - offset),
                         ('r', sizes[:, 0])]:
            np.testing.assert_allclose([s[key] for s in caps], xyz[capsules],
                                       rtol=0, atol=2e-5)
        if side == 'l':
            basis[:, :, 2] *= -1
        for key, x in [('c', centres), ('R', basis.transpose(0, 2, 1)), ('size', sizes)]:
            np.testing.assert_allclose([s[key] for s in nails], x[~capsules],
                                       rtol=0, atol=1e-7 if key == 'R' else 2e-5)

    def replay(self, setup, h):
        """Reject a detached or rotated displayed limb even at valid joint angles."""
        arm = h['arm']
        if tuple(arm['centre']) != setup.centre or arm['yaw'] != setup.yaw:
            raise ValueError('Torso moved relative to the setup')
        xyz, axes = self.pose(setup, h['side'], arm['q'])
        chunk = slice(self.radius, self.radius + 28)
        np.testing.assert_allclose(h['P'], xyz[chunk], rtol=0, atol=2e-5)
        np.testing.assert_allclose(h['M'], axes[chunk].transpose(0, 2, 1), rtol=0, atol=1e-7)
        self._hand_geometry(setup, h)
        for point, body in [('clavicle', 'clavicle_r'), ('shoulder', 'humerus_r'),
                            ('elbow', 'ulna_r')]:
            np.testing.assert_allclose(arm[point], xyz[self.model.body(body).id],
                                       rtol=0, atol=2e-5)
        for name in ('upper', 'ulna'):
            shell = arm[name]
            if shell['name'] != ('humerus_coll_r' if name == 'upper' else 'ulna_coll_r'):
                raise ValueError('Wrong arm contact shape')
            g = self.model.geom(shell['name']).id
            frame = setup.frame(h['side'])
            centre = frame @ (1000 * self.data.geom_xpos[g] - self.midpoint) + setup.centre
            r, half, _ = 1000 * self.model.geom_size[g]
            offset = frame @ self.data.geom_xmat[g].reshape(3, 3)[:, 2] * half
            # Give the upper arm shoulder-to-elbow order in the viewer.
            if name == 'upper':
                offset = -offset
            np.testing.assert_allclose([shell['a'], shell['b']],
                                       [centre + offset, centre - offset], rtol=0, atol=2e-5)
            np.testing.assert_allclose(shell['r'], r, rtol=0, atol=1e-7)
        return self.body_gap()
