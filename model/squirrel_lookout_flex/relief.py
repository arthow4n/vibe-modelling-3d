"""Measure the recessed tufts at the plate face and inspect support under the eye."""
import json

import cadquery as cq
import numpy as np
from scipy.spatial import cKDTree

from cad_inspection.sliced import retained_plate
from model.squirrel_flick.bands import radial
from model.squirrel_lookout_flex.bed import retained
from model.squirrel_lookout_flex.brush import CREASES, brush, parting, tongue
from model.squirrel_lookout_flex.motion import chain, installed, motion
from model.squirrel_lookout_flex.parts import components
from physical_analysis.manufacturing import orca_linear_paths


def reliefs():
    """Leave the full spindle envelope plus its lower running gap untouched."""
    pivots = list(chain(motion.PRINT))
    radius = brush.SPINDLE[0][0]+brush.GAP
    guards = [cq.Solid.makeCylinder(radius, 2., (x, y, -.2)) for (x, y), _ in pivots]
    key = tongue()
    for ((x, y), angle), cuts in zip([((0., 0.), 0.), *pivots], CREASES, strict=True):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        for u, v, *params in cuts:
            cutter = motion.turn(parting(u, v, *params), angle).translate((x, y, 0.))
            guard = min(cutter.distance(part) for part in guards)
            clear = cutter.distance(key)
            if min(guard, clear) <= 0. or cutter.BoundingBox().zmax >= .9:
                raise ValueError('Relief reaches a bearing, key or deep section')
            yield (x+u*c-v*s, y+u*s+v*c), guard, clear


def webs():
    """Continuous solid sections in the reopened lower ledge and tongue."""
    stem = installed(components('tail')[0])
    sizes = {}
    for label, x, y, z, end, high in [('ledge', 23.4, 1.6, 13.9, 27.5, 15.65),
                                      ('shank', 26.3, 1.78, 15.1, 37., 21.5)]:
        core = cq.Solid.makeBox(end-x, 2*y, high-z, (x, -y, z))
        if core.cut(stem).Solids():
            raise ValueError(f'Interrupted {label}')
        sizes[label] = dict(x_mm=[x, end], width_mm=2*y, z_mm=[z, high],
                            section_mm2=round(2*y*(high-z), 4))
    return sizes


def samples(lines):
    out = []
    for x, y, u, v, _, w in lines:
        n = int(np.ceil(np.hypot(u-x, v-y)/.08))+1
        out.extend(np.linspace([x, y, w], [u, v, w], n))
    return np.array(out)


def check():
    _, stl, code = retained_plate(retained('tail'))
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1']
    lo, hi = xyz.min((0, 1)), xyz.max((0, 1))
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    base, brim, roof, overhang = [], [], [], []
    for x, y, u, v, z, w, role in orca_linear_paths(code):
        line = x-dx, y-dy, u-dx, v-dy, z, w
        if z <= 3.:
            (brim if role.startswith('Brim') else base).append(line)
        if z == 8.4 and role == 'Support interface':
            roof.append(line)
        if z == 8.8 and role in ('Bridge', 'Outer wall', 'Overhang wall', 'Inner wall'):
            overhang.append(line)
    layers = np.array(base)
    grooves = []
    for p, guard, key_gap in reliefs():
        distance, _ = radial(layers, p)
        brim_gap = radial(np.array(brim), p)[0].min()
        clear = distance[layers[:, 4]==.2].min()
        bottom = layers[distance <= 0, 4].min()-.2
        grooves.append(dict(xy_mm=np.round(p, 4).tolist(), extra_guard_mm=round(guard, 4),
                            to_key_mm=round(key_gap, 4), edge_mm=round(float(clear), 4),
                            brim_gap_mm=round(float(brim_gap), 4), first_coverage_mm=round(float(bottom), 4)))
    interface, underside = samples(roof), samples(overhang)
    # The slender key projects towards -X. Stay clear of the sculpted stem.
    key = underside[(underside[:, 0]<32) & (underside[:, 1]<29)]
    distance, index = cKDTree(interface[:, :2]).query(key[:, :2])
    gaps = distance-.5*(key[:, 2]+interface[index, 2])
    return dict(grooves=grooves, webs=webs(), interface_samples=len(key),
                nearest_interface_edge_mm=np.percentile(gaps, [50, 95, 99, 100]).round(4).tolist(),
                worst_xy_mm=key[gaps.argmax(), :2].round(4).tolist())


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
