"""Check the entire nominal ring gap, including the adjoining layers."""
import json

import numpy as np

from cad_inspection.sliced import retained_plate, slice_section
from model.squirrel_flick.animal import CENTRE
from model.squirrel_flick.bed import retained
from model.squirrel_flick.brush import FLARE, GAP, LAND, SPINDLE, WAIST
from model.squirrel_flick.motion import LIFT, PRINT, SIDE, chain
from model.squirrel_flick.sample import SHIFT
from physical_analysis.manufacturing import orca_linear_paths


def radial(lines, axis):
    # A straight move sweeps a disk of half the nominal width. Its
    # smallest radius occurs on the segment, its largest at an endpoint.
    a, b = lines[:, :2]-axis, lines[:, 2:4]-axis
    d = b-a
    t = np.clip(-np.sum(a*d, axis=1)/np.sum(d*d, axis=1), 0., 1.)
    lo = np.linalg.norm(a+t[:, None]*d, axis=1) - lines[:, 5]/2
    hi = np.maximum(np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)) + lines[:, 5]/2
    return lo, hi


def check(lines, point):
    lo, hi = radial(lines, point)
    profile = [*SPINDLE, (WAIST+FLARE*(LAND-4), LAND)]
    radii, heights = np.array(profile).T
    edges = []
    layers = np.unique(lines[:, 4])
    if len(layers) != 53 or not np.allclose(layers, np.arange(1, 54)*.2):
        raise ValueError('Check layer spacing')
    for z in layers:
        centre = np.interp(z-.1, heights, radii)+GAP/2
        # A line crossing the intended gap counts on both sides, even
        # if it is only a single string of brim.
        here = lines[:, 4] == z
        outer = max(hi[here & (lo < centre)])
        inner = min(lo[here & (hi > centre)])
        if not (0 < inner-outer < 1.2):
            raise ValueError(f'Check radial gap at {point} Z{z}, {outer}, {inner}')
        edges.append((outer, inner))
    closest = {'same': [], 'adjoining': []}
    for i, (outer, _) in enumerate(edges):
        for j in range(max(0, i-1), min(len(edges), i+2)):
            closest['same' if i == j else 'adjoining'].append((edges[j][1]-outer, layers[i], layers[j]))
    return {k: np.round(min(v), 4).tolist() for k, v in closest.items()}


def bands(name):
    run = retained(name)
    _, _, code = retained_plate(run)
    _, section = slice_section(run, start_mm=(17., 4.), end_mm=(17., 17.), z_mm=(0., 8.))
    dx, dy, dz = section['bed_translation_mm']
    if abs(dz) > 1e-4:
        raise ValueError('Expected no vertical shift')
    paths = [(x-dx, y-dy, u-dx, v-dy, z, width) for x, y, u, v, z, width, _ in
             orca_linear_paths(code) if z <= LAND+.001]
    lines = np.array(paths)
    axes = [centre for centre, _ in chain(PRINT)]
    return [check(lines, p) for p in (axes[:1] if name == 'trial' else axes)]


def interface(receiver, brush, shift):
    """Compare nominal paths in sections of the slot and the tip of the key.

    Receiver cuts run along Y in its upright print. Key cuts run along bed Y
    (= world Z). All shifts below are between the two print orientations.
    """
    base, tail = retained(receiver), retained(brush)
    x, y, _ = shift

    def rows(run, start, end, limits):
        _, data = slice_section(run, start_mm=start, end_mm=end, z_mm=limits)
        return [r for r in data['bands'] if r['kind'] == 'part']

    def extents(bands):
        values = [p for row in bands for p in row['intervals_mm']]
        return min(a for a, _ in values), max(b for _, b in values)

    def passage(bands, section, bottom, top):
        # Conservative opening projected over the full vertical interval.
        # Require a printed wall on each side.
        layers = [row for row in bands if bottom-.001 <= row['z_mm'][0]
                  and row['z_mm'][1] <= top+.001]
        if len({r['z_mm'][0] for r in layers}) != round((top-bottom)/.2):
            raise ValueError(f'Missing layer of {receiver} section')
        values = [p for row in layers for p in row['intervals_mm']]
        return max(b for a, b in values if a < section), min(a for a, b in values if b > section)

    seat = rows(base, (13+x, CENTRE+y), (31+x, CENTRE+y), (4.8, 24.6))
    pocket = passage(seat, 4., 6.4, 10.)
    toe = extents(rows(tail, (13., 8.), (31., 8.), (0., 8.)))
    front, back = toe[0]-pocket[0], pocket[1]-toe[1]
    if min(front, back) < .20:
        raise ValueError('Check that the toe fits in the pocket')
    report = dict(pocket_end_gaps_mm=np.round([front, back], 4).tolist(), cross_sections=[])
    for station in [17., 22., 27.]:
        slot = rows(base, (station+x, CENTRE+y-6), (station+x, CENTRE+y+6), (4.8, 23.6))
        low, high = passage(slot, 6., 6.4 if station == 17 else 10., 19.4)
        key = rows(tail, (station, 4.), (station, 17.), (0., 8.))
        bottom, top = extents(key)
        width = max(r['z_mm'][1] for r in key)
        gaps = [6+SIDE-CENTRE-width-low, high-(6+SIDE-CENTRE)]
        if min(gaps) < .20 or bottom+4+LIFT <= 10 or top+4+LIFT >= 19.4:
            raise ValueError(f'Check the raised key at {station}')
        report['cross_sections'].append(dict(x=station, side_gaps_mm=np.round(gaps, 4).tolist(),
            seated_z_mm=np.round([bottom+4, top+4], 4).tolist()))
    return report


if __name__ == '__main__':
    print(json.dumps({job: dict(bearings=bands(job), key=interface(
        'body' if job == 'tail' else 'trial', job, (0., 0., 0.) if job == 'tail' else SHIFT))
        for job in ['trial', 'tail']}, indent=2))
