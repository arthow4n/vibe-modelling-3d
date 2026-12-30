"""Look for path closures on all three bearings and across both receivers."""
from collections import defaultdict
import json

import numpy as np

from cad_inspection.sliced import slice_section
from model.squirrel_flick.animal import CENTRE
from model.squirrel_flick.bed import DIR, retained
from model.squirrel_flick.brush import FLARE, GAP, LAND, SPINDLE, WAIST
from model.squirrel_flick.motion import PRINT, chain
from model.squirrel_flick.sample import SHIFT


def section(name, label, start, end, limits):
    svg, data = slice_section(retained(name), start_mm=start, end_mm=end, z_mm=limits)
    path = DIR/'notes'/'paths'
    path.mkdir(exist_ok=True)
    (path/f'{name}-{label}.svg').write_bytes(svg)
    return data['bands']


def bearing(name, i, p):
    """Measure open radial bands normal to X travel, at the two sides.

    Nominal rectangular beads, including first-layer brims. Take the
    gap across the expected interface at each layer, disregarding holes
    within the infill. A closed section or lost wall merits inspection.
    """
    half = 11.
    rows = section(name, f'pin-{i+1}', p-[half, 0], p+[half, 0], (0., 15.))
    profile = [*SPINDLE, (WAIST+FLARE*(LAND-4), LAND)]
    radii, heights = np.array(profile).T
    edges = defaultdict(list)
    for row in rows:
        top = row['z_mm'][1]
        if top <= LAND+.001:
            edges[top].extend((a-half, b-half) for a, b in row['intervals_mm'])
    if len(edges) != 53:
        raise ValueError(f'Check layers on {name} {i+1}')
    gaps = []
    for z, spans in sorted(edges.items()):
        r = np.interp(z-.1, heights, radii)+GAP/2
        for direction in [-1, 1]:
            xy = [sorted([direction*a, direction*b]) for a, b in spans]
            left = max((b for a, b in xy if a < r), default=0.)
            right = min((a for a, b in xy if b > r), default=half)
            if not (0 < right-left < 1.2):
                raise ValueError(f'Check {name} pin {i+1} layer {z} side {direction} at {r}: {xy}')
            gaps.append((right-left, z, direction))
    return dict(count=len(gaps), min_gap_top_z_side=np.round(min(gaps), 4).tolist(),
                max_gap_mm=round(float(max(gaps)[0]), 4))


def receiver(name, offset):
    x, y, _ = offset
    section(name, 'sill', (13+x, CENTRE+y), (31+x, CENTRE+y), (4.8, 24.6))
    section(name, 'roof', (22+x, CENTRE-6+y), (22+x, CENTRE+6+y), (8., 24.6))


if __name__ == '__main__':
    receiver('body', (0., 0., 0.))
    receiver('trial', SHIFT)
    section('body', 'chest', (-34, -.4), (-6, -.4), (0., 15.))
    section('body', 'nose', (-49, -5.), (-31., -5.), (0., 25.))
    section('trial', 'key', (17., 4.), (17., 17.), (0., 8.))
    section('tail', 'key', (17., 4.), (17., 17.), (0., 8.))
    results = {}
    for i, (xy, _) in enumerate(chain(PRINT)):
        results[f'pin_{i+1}'] = bearing('tail', i, np.array(xy))
        if i == 0:
            results['trial'] = bearing('trial', i, np.array(xy))
    print(json.dumps(results, indent=2))
