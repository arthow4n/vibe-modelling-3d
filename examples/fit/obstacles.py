"""Collision costs during pose finding, independently checked on the meshes.

An obstacle function accepts an N by 3 array in mm. It returns N signed
distances (positive outside) and the corresponding outward unit gradients.
Use the actual product, or state the approximations. The discrete samples
here are a search aid. They cannot exclude a triangle crossing.
"""
from functools import cache
import json
from pathlib import Path
import subprocess

import mujoco as mj
import numpy as np
from scipy.sparse import csr_array


def box(points, lower, upper):
    """Signed distance to a solid, axis-aligned box and outward direction."""
    if not np.all(np.asarray(upper) > lower):
        raise ValueError('Specify increasing box limits')
    p = points - .5 * (np.asarray(upper) + lower)
    g = np.abs(p) - .5 * (np.asarray(upper) - lower)
    outside = np.maximum(0., g)
    distance = np.linalg.norm(outside, axis=1)
    near = outside / np.maximum(distance, 1.e-12)[:, None]
    inside = distance == 0.
    near[inside, np.argmax(g[inside], axis=1)] = 1.
    distance[inside] = g[inside].max(axis=1)
    return distance, np.where(p < 0., -near, near)


def union(*fields):
    """Take the closest exterior boundary. Interior distance may be approximate."""
    d, n = fields[0]
    for distance, normal in fields[1:]:
        nearer = distance < d
        d, n = np.minimum(d, distance), np.where(nearer[:, None], normal, n)
    return d, n


@cache
def bindings(segments=1):
    # Use the same WebXR bindings and anatomical pairs as the browser.
    if not isinstance(segments, int) or segments < 1:
        raise ValueError('Specify a positive number of segments per skin edge')
    src = """
      import {vertices,triangles} from './docs/objects/webxr-hand.mjs'
      import {skinPoint} from './docs/objects/palm.mjs'
      import {selfPairs} from './examples/fit/hand-clearance.mjs'
      const points=vertices.map((_,i)=>skinPoint([i],[1],true))
      const count=Number(process.argv[1])
      // Sample each edge once regardless of winding. A long facet across
      // a rounded corner can cut into it while both vertices stay clear.
      if(count>1)for(const face of triangles)for(let j=0;j<3;j++){
        const a=face[j],b=face[(j+1)%3]
        if(a<b)for(let i=1;i<count;i++)points.push(skinPoint([a,b],[1-i/count,i/count],true))
      }
      console.log(JSON.stringify({points,selfPairs}))
    """
    data = json.loads(subprocess.check_output(
        ['node', '--input-type=module', '-e', src, str(segments)],
        cwd=Path(__file__).resolve().parents[2]
    ))
    weights = np.zeros((len(data['points']), 28, 4))
    for row, terms in zip(weights, data['points'], strict=True):
        for t in terms:
            row[t['j']] += t['w'] * np.r_[1., t['p']]
    return data['points'], data['selfPairs'], csr_array(weights.reshape(len(weights), -1))


class Obstacles:
    """Resist hand intrusions while solving for contacts.

    Include native arm/body pairs and finger pairs as well as the product.
    The skin samples cover WebXR to the wrist. The native shapes continue
    through the radius, ulna and upper arm. Validate the drawn cuff separately.
    """

    def __init__(self, arm, field, *, gap, self_gap, edge_segments=1):
        if not (np.isfinite([gap, self_gap]).all() and gap >= 0 and self_gap >= 0):
            raise ValueError('Specify nonnegative search clearances')
        self.arm, self.field, self.gap, self.self_gap = arm, field, gap, self_gap
        self.points, pairs, self.weights = bindings(edge_segments)
        self.pairs = sorted(set(arm.pairs) | {(arm.shapes[i], arm.shapes[j]) for i, j in pairs})
        m = arm.model
        geoms = np.r_[arm.shapes, m.geom('ulna_coll_r').id, m.geom('humerus_coll_r').id]
        self.nails = geoms[m.geom_type[geoms] == mj.mjtGeom.mjGEOM_ELLIPSOID]
        self.caps = geoms[m.geom_type[geoms] == mj.mjtGeom.mjGEOM_CAPSULE]
        if len(self.nails) + len(self.caps) != len(geoms):
            raise ValueError('Unsupported native contact geometry')
        self.steps = np.linspace(-1., 1., 9)[:, None, None]
        # selfClear conservatively encloses each nail in a ball. Include
        # the same envelope during fitting. Keep the true ellipsoid at a
        # product surface, where a few mm can matter for access.
        envelope = []
        for i, j in pairs:
            a, b = arm.shapes[i], arm.shapes[j]
            if a in self.nails:
                envelope.append((a, b))
            elif b in self.nails:
                envelope.append((b, a))
        self.balls, self.neighbours = np.array(envelope).T
        self.ball_distance = 1000 * (m.geom_size[self.balls].max(axis=1) +
            np.where(np.isin(self.neighbours, self.nails),
                     m.geom_size[self.neighbours].max(axis=1), m.geom_size[self.neighbours, 0]))
        self.length = 1000 * np.where(np.isin(self.neighbours, self.nails),
                                      0., m.geom_size[self.neighbours, 1])

    def evaluate(self, setup, side, xyz, basis, rates):
        m, d = self.arm.model, self.arm.data
        frame = setup.frame(side)
        start = self.arm.radius
        # The bind matrix combines translations and rotations of all 28 bodies.
        blocks = np.concatenate((xyz[:, None, :], basis.transpose(0, 2, 1)), axis=1)
        skin = self.weights @ blocks[start:start+28].reshape(-1, 3)
        centres = (1000 * d.geom_xpos - self.arm.midpoint) @ frame.T + setup.centre
        sizes = 1000 * m.geom_size
        rot = frame @ d.geom_xmat.reshape(-1, 3, 3)
        offset = rot[self.caps, :, 2] * sizes[self.caps, 1, None]
        caps = (centres[self.caps] + self.steps * offset).reshape(-1, 3)
        probes = np.vstack([skin, caps, centres[self.nails]])
        distance, normal = self.field(probes)
        if (distance.shape != (len(probes),) or normal.shape != probes.shape or
                not np.isfinite(distance).all() or not np.isfinite(normal).all()
                or not np.allclose(np.linalg.norm(normal, axis=1), 1., rtol=0, atol=1e-6)):
            raise ValueError('Expected finite distances and unit gradients')
        # Support of a sphere or oriented nail against the nearest tangent
        # plane. At a corner the plane can change between iterations.
        shapes = np.r_[np.tile(self.caps, len(self.steps)), self.nails]
        distance = distance - self.gap
        distance[len(skin):len(skin)+len(caps)] -= sizes[shapes[:-len(self.nails)], 0]
        j = slice(-len(self.nails), None)
        axes = rot[self.nails] * sizes[self.nails, None, :]
        local = np.einsum('ijk,ij->ik', axes, normal[j])
        support = np.linalg.norm(local, axis=1)
        distance[j] -= support
        probes[j] -= np.einsum('ijk,ik->ij', axes, local / np.maximum(1e-10, support[:, None]))
        pos = np.empty((3, m.nv))

        def jac(p, body):
            local = (frame.T @ (p - setup.centre) + self.arm.midpoint) * .001
            mj.mj_jac(m, d, pos, None, local, body)
            return 1000 * frame @ pos @ rates

        # Use the worst penetrations, with a fixed residual length even if
        # the active set changes. No negative sample can hide behind a pass.
        count = 32
        errors = np.zeros(count + len(self.pairs) + len(self.balls))
        derivative = np.zeros((len(errors), rates.shape[1]))
        for row, i in enumerate(np.argsort(distance)[:count]):
            if distance[i] >= 0:
                break
            if i < len(skin):
                dp = 0.
                for term in self.points[i]:
                    body = start + term['j']
                    p = xyz[body] + basis[body] @ term['p']
                    dp += term['w'] * jac(p, body)
            else:
                dp = jac(probes[i], m.geom_bodyid[shapes[i-len(skin)]])
            errors[row] = distance[i]
            derivative[row] = normal[i] @ dp
        segment = np.empty(6)
        for row, (a, b) in enumerate(self.pairs, start=count):
            dist = 1000 * mj.mj_geomDistance(m, d, a, b, (self.self_gap + .1)*.001, segment)
            if dist >= self.self_gap:
                continue
            errors[row] = dist - self.self_gap
            if abs(dist) <= 1e-10:
                continue
            p, q = (1000 * segment.reshape(2, 3) - self.arm.midpoint) @ frame.T + setup.centre
            derivative[row] = ((q-p) / dist) @ (jac(q, m.geom_bodyid[b]) - jac(p, m.geom_bodyid[a]))
        p = centres[self.balls]
        axis = rot[self.neighbours, :, 2]
        c = centres[self.neighbours]
        t = np.clip(np.sum((p-c)*axis, axis=1), -self.length, self.length)
        q = c + t[:, None] * axis
        length = np.linalg.norm(q-p, axis=1)
        gap = length - self.ball_distance - self.self_gap
        for i in np.flatnonzero(gap < 0):
            row = count + len(self.pairs) + i
            errors[row] = gap[i]
            if length[i] > 1e-10:
                dp = jac(p[i], m.geom_bodyid[self.balls[i]])
                dq = jac(q[i], m.geom_bodyid[self.neighbours[i]])
                derivative[row] = ((q[i]-p[i])/length[i]) @ (dq-dp)
        return errors, derivative
