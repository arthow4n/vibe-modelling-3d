"""Fit upper tail shapes to visible fur. No skeleton data or rescaling by frame."""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from model.squirrel_flick.motion import ROOT, TRAVEL, POSES, locations
from model.squirrel_lookout.notes.field.motion import TRACES

FRAMES = {
    **TRACES,
    1071: [(165, 232), (179, 216), (184, 193), (177, 170), (158, 152),
           (128, 142), (97, 141), (63, 142)],
    1075: [(166, 232), (181, 212), (185, 190), (178, 168), (161, 149),
           (148, 130), (145, 96), (155, 62)],
    1077: [(166, 232), (181, 212), (185, 190), (177, 168), (160, 147),
           (143, 130), (148, 105), (184, 75)],
    1078: [(166, 232), (183, 212), (186, 190), (175, 169), (149, 151),
           (129, 136), (134, 112), (152, 101), (172, 110), (191, 135)],
    1081: [(166, 232), (183, 212), (187, 189), (177, 166), (151, 147),
           (128, 131), (132, 106), (156, 100), (176, 106), (192, 122)],
    1083: [(166, 232), (190, 210), (195, 187), (184, 161), (151, 141),
           (132, 121), (136, 97), (154, 85), (180, 80)],
    1086: [(166, 232), (193, 215), (193, 188), (176, 161), (143, 143),
           (126, 128), (136, 109), (158, 95), (190, 106)]
}
FRAMES[1073] = FRAMES[1072]
FRAMES[1080] = FRAMES[1079] = FRAMES[1078]
FRAMES[1082] = FRAMES[1081]
FRAMES[1085] = FRAMES[1084] = FRAMES[1083]
SCALE = .60


def stations(path, n=13):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return np.array([np.interp(np.linspace(0, d[-1], n), d, a) for a in path.T]).T


def compare(target, pose, scale=SCALE):
    projected = stations(target[3:])*scale

    def error(values):
        points = locations([*values, *([0]*(3-len(values)))])
        return (stations(np.array(points)-ROOT)-projected).ravel()

    def rms(values):
        return np.linalg.norm(error(values))/np.sqrt(len(projected))

    def best(n):
        # Give the first bend extra range on the one-pivot rival.
        limits = (90.,) if n == 1 else TRAVEL[:n]
        solve = least_squares(error, [10.]*n, bounds=(np.zeros(n), limits))
        if not solve.success:
            raise ValueError(solve.message)
        return rms(solve.x)

    return [best(1), best(2), best(3), rms(pose)]


def plot():
    """Keep fur stations and link centres in the same fixed frame."""
    green, orange, ink = '#155744', '#b55012', '#162f30'
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="684" height="486" viewBox="0 0 342 243">',
        '<title>The first turn, drop and next lift</title>',
        '<desc>Green dots follow the fur. Orange rings show the three pivots. '
        'The final orange segment stays too open during the drop.</desc>',
        '<rect width="342" height="243" rx="9" fill="#faf7ef"/>',
        f'<g font-family="system-ui,sans-serif" font-weight="600" font-size="12" fill="{ink}">',
    ]

    def path(points, color, size):
        coords = ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)
        lines.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                     f'stroke-width="{size}" stroke-linecap="round" stroke-linejoin="round"/>')

    def dot(p, color, radius, ring=False):
        fill = '#fff' if ring else color
        lines.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{radius}" '
                     f'stroke="{color}" stroke-width="1.7" fill="{fill}"/>')

    path([(33, 17), (56, 17)], green, 1.8)
    dot((44, 17), green, 1.6)
    path([(172, 17), (195, 17)], orange, 2.5)
    dot((183, 17), orange, 3.1, True)
    lines += ['<text x="64" y="21">Fur estimate</text>',
              '<text x="203" y="21">Flick links</text>']
    for i, frame in enumerate([1077, 1078, 1083]):
        base = np.array([57+114*i, 213])
        px = np.array(FRAMES[frame])
        field = base+(px-px[0])*SCALE*1.77
        toy = base+(np.array(locations(dict(POSES)[frame]))-ROOT)*[1.77, -1.77]
        if i:
            path([(114*i, 41), (114*i, 215)], '#ddd7c9', 1)
        path(field, green, 1.6)
        for p in field:
            dot(p, green, 1.4)
        path(toy, orange, 2.7)
        for p in toy[:-1]:
            dot(p, orange, 3.2, True)
        dot(toy[-1], orange, 1.8)
        lines.append(f'<text x="{base[0]}" y="234" text-anchor="middle">{frame/25:.2f} s</text>')
    lines.extend(['</g>', '</svg>'])
    Path('docs/images/flick/turn.svg').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plot', action='store_true', help='replace the three-frame comparison')
    if parser.parse_args().plot:
        plot()
    print('Frame, time, low bend / tip / last chord (px), RMS for 1, 2, 3, replay (mm)')
    for frame, bends in POSES:
        pixels = np.array(FRAMES[frame])
        trace = (pixels-pixels[0])*[1, -1]
        print(frame, f'{frame/25:.2f}', trace[2], trace[-1], trace[-1]-trace[-2],
              np.round(compare(trace, bends), 2), 'tip', np.round(locations(bends)[-1], 2))
        if frame in (1076, 1077, 1078):
            for factor in (.9, 1.1):
                print(f'  scale ×{factor:g}', np.round(compare(trace, bends, factor*SCALE), 2))
