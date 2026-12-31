"""Prepare temporary studio meshes from the same STEP pair as the browser."""
import argparse
import json
from pathlib import Path

import numpy as np

from bending import DIRECTION, mapped
from clear import mesh, pair
from paths import digest

HERE = Path(__file__).resolve().parent


def gallery(out):
    evidence = json.loads((HERE/'notes/evidence.json').read_text())
    for name in ('body', 'tail'):
        if evidence['plates'][name]['exchange']['step_sha256'] != digest(HERE/f'{name}.step'):
            raise ValueError(f'Update measurements before rendering {name}')
    body, tail = pair(HERE)
    p, f = mesh(body, .095)
    q, g = mesh(tail, .085)
    faces = np.vstack([f, len(p)+g])

    def save(name, brush):
        points, inv = np.unique(np.vstack([p, brush]).round(6), axis=0, return_inverse=True)
        triangles = inv.ravel()[faces]
        with (out / f'{name}.ply').open('w') as stream:
            print('ply\nformat ascii 1.0', file=stream)
            print(f'element vertex {len(points)}\nproperty float x\nproperty float y\nproperty float z',
                  file=stream)
            print(f'element face {len(faces)}\nproperty list uchar int vertex_indices\nend_header',
                  file=stream)
            np.savetxt(stream, points, fmt='%.6f')
            np.savetxt(stream, triangles, fmt='3 %d %d %d')

    out.mkdir(parents=True, exist_ok=True)
    save('chosen', q)
    for name in ('tuck', 'open'):
        save(name, mapped(q, np.array(evidence['states'][name]['curvature'])))
    save('free', q+36*DIRECTION)
    save('piloted', q+14*DIRECTION)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    gallery(parser.parse_args().out)
