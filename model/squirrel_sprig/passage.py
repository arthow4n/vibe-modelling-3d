"""Conservative transverse fit screen of two actual Orca deposition programs."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

from bending import ROOT, N, DIRECTION, C, S, installed
from brush import BED, KEY
from paths import EXCLUDE, digest, model_points, resample

HERE = Path(__file__).resolve().parent
PITCH = .055
CORNERS = np.column_stack([BED - KEY[:, 1], KEY[:, 0]])
PLANES = ConvexHull(CORNERS).equations[:, :2]


def beads(report, part, expected):
    run = Path(json.loads((report / f'{part}.json').read_text())['slice']['kept_run_directory'])
    if digest(run / 'plate_1.gcode') != expected:
        raise ValueError(f'G-code changed for {part}')
    rows, tags, *_ = model_points(run)
    model = np.array([s not in EXCLUDE for s in tags])
    use = rows[model[rows[:, 8].astype(int)]]
    p, i, length = resample(use, PITCH)
    xyz = np.column_stack([p, use[i, 4] - use[i, 5] / 2])
    if part == 'tail':
        xyz = installed(xyz)
    q = xyz - ROOT
    along = q @ DIRECTION
    chosen = (along > -1.) & (along < 28.) & (abs(q @ N) < 11.) & (abs(q[:, 1]) < 11.)
    return (along[chosen], np.column_stack([q[chosen, 1], q[chosen] @ N]),
            use[i[chosen], 6], use[i[chosen], 5], length[chosen])


def check(body, tail, box=False, bias=0.):
    """Treat the stem as straight. The 2D envelope includes earlier sections
    during insertion and all later outward translations during removal.
    """
    u, transverse, width, height, ds = body
    a, yz, w, h, arc = tail
    py, pn = PLANES.T

    def extent(width, height, length, layer_projection, normal):
        if box:
            radius = np.outer(width / 2, layer_projection) + np.outer(height / 2, abs(normal))
        else:
            # Bound a narrower line by a circle of the larger diameter.
            radius = np.outer(np.maximum(0., width - height) / 2, layer_projection) + height[:, None] / 2
        # A sampled centre stands for the entire small segment.
        return radius + length[:, None] / 2

    outer = extent(w, h, arc, abs(pn), py)
    inner = extent(width, height, ds, np.hypot(py, S * pn), C * pn)
    tpu = (yz + [bias, 0]) @ PLANES.T + outer
    petg = transverse @ PLANES.T - inner
    start = a - (arc + np.maximum(w, h)) / 2
    end = u + (ds + width + height) / 2
    order = np.argsort(start)
    last = np.searchsorted(start[order], end, side='right') - 1
    limit = np.maximum.accumulate(tpu[order], axis=0)
    # A positive separating projection suffices. Failure to find one does
    # not establish an interference or an amount of material to remove.
    clearance = (petg - limit[last]).max(axis=1)
    result = []
    for lo, hi in [(0., .9), (.9, 18.), (18., 25.2)]:
        region = (u >= lo) & (u < hi) & (last >= 0)
        where = np.flatnonzero(region)[np.argmin(clearance[region])]
        result.append(dict(band=[lo, hi], min_bound_mm=clearance[where],
                           at_mm=[u[where], *transverse[where]],
                           unresolved_path_mm=ds[region & (clearance <= 0.)].sum()))
    return result


def screen(report):
    evidence = json.loads((HERE / 'notes/evidence.json').read_text())
    hashes = {k: v['exchange']['orca']['primary_gcode_sha256']['plate_1.gcode']
              for k, v in evidence['plates'].items()}
    b = beads(report, 'body', hashes['body'])
    t = beads(report, 'tail', hashes['tail'])
    return dict(narrow_segments=[int(np.count_nonzero(v[2] < v[3])) for v in (b, t)],
                gcode=hashes, pitch_mm=PITCH, rounded=check(b, t), box=check(b, t, box=True),
                shifted_mm=.55, shifted=check(b, t, bias=.55))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports', type=Path)
    args = parser.parse_args()
    print(json.dumps(screen(args.reports), indent=2, allow_nan=False))
