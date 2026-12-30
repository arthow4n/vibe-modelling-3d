"""Rocking and withdrawal sections from the actual support-free toolpaths.

Represent each sliced line interval as a full rectangular layer band.
An oriented rectangle pair is separate iff at least one of the four face
normals separates them. The largest signed gap across those axes is a
lower bound on distance when positive, a penetration when negative.
Sample the working portions of both studs, not the entire joint.
"""
import json
from pathlib import Path

import numpy as np
from cad_inspection.sliced import slice_section
from model.squirrel_lookout.joint import FIT, PIVOT


def intervals(data, x, z, aux=False):
    for row in data['bands']:
        if (row['kind'] == 'auxiliary') != aux:
            continue
        lo, hi = row['z_mm']
        for left, right in row['intervals_mm']:
            yield left+x, lo-z, right+x, hi-z


def draw(part, y, x1, x2, z1, z2):
    run = Path('.execution')/f'look-{part}.json'
    folder = json.loads(run.read_text())['slice']['kept_run_directory']
    _, data = slice_section(folder, start_mm=(x1, y), end_mm=(x2, y), z_mm=(z1, z2))
    return data


def cut(trial, y):
    x, _, z = PIVOT
    x -= 39 if trial else 0
    pins = draw('trial' if trial else 'body', y, x-3.1, x+3.1, z-2.7, z+2.7)
    eye = draw('trial' if trial else 'tail', y, -8, 7, 0, 10.8)
    if trial and pins['gcode_sha256'] != eye['gcode_sha256']:
        raise ValueError('Mismatched section')
    key = np.array(list(intervals(pins, -3.1, z)))
    tab = np.array(list(intervals(eye, -8, FIT.heel)))
    brim = np.array(list(intervals(eye, -8, FIT.heel, True)))
    return key, tab, brim


def bounds(boxes, rotation, axes):
    centre = (boxes[:, 2:]+boxes[:, :2])/2
    radius = (boxes[:, 2:]-boxes[:, :2])/2
    projection = rotation @ axes.T
    return centre @ projection, radius @ np.abs(projection)


def geometry(key, tab, angle):
    a = np.radians(angle-FIT.arc)
    s, c = np.sin(a), np.cos(a)
    rotation = np.array([[c, -s], [s, c]])
    axes = np.vstack([np.eye(2), rotation])
    k, kw = bounds(key, np.eye(2), axes)
    t, tw = bounds(tab, rotation, axes)
    return t-k[:, None], kw[:, None]+tw, axes


def rock(key, tab):
    angles = np.linspace(0, FIT.arc, 113)
    gaps = []
    for angle in angles:
        d, width, _ = geometry(key, tab, angle)
        gaps.append(np.max(np.abs(d)-width, axis=2).min())
    return dict(gap_mm=round(float(min(gaps)), 4), angle_deg=float(angles[np.argmin(gaps)]))


def test(key, tab, angle=FIT.release, slope=FIT.incline):
    d, width, axes = geometry(key, tab, angle)
    u = np.radians(slope)
    v = np.array([np.cos(u), np.sin(u)]) @ axes.T
    # The worst case missed between samples can be at most 0.01 mm
    # because projection onto a unit vector changes by at most the step.
    step = .02
    gaps = []
    for i in range(501):
        gaps.append(np.max(np.abs(d+(i*step)*v)-width, axis=2).min())
    return dict(gap_mm=round(float(min(gaps)), 4), draw_mm=round(float(np.argmin(gaps))*step, 3))


def analyse(trial, y):
    key, tab, brim = cut(trial, y)
    # Sensitivity only. Add material to every side of each rectangular
    # band in its own print axes, not a compensation recommendation.
    extra = np.array([-.05, -.05, .05, .05])
    return {
        'rock': rock(key, tab),
        'clear': test(key, tab),
        'one_degree_low': test(key, tab, FIT.release-1),
        'one_degree_high': test(key, tab, FIT.release+1),
        'extra': test(key+extra, tab+extra),
        'brim': test(key, brim),
        'folded': test(key, tab, 0, FIT.incline+FIT.release),
        'raised': test(key, tab, FIT.arc, FIT.entry),
    }


if __name__ == '__main__':
    for trial in (True, False):
        for y in (1.4, -1.4, 1.8, -1.8, 1., -1.):
            print('Trial' if trial else 'Whole', y, analyse(trial, y), flush=True)
