"""Planar silhouette study of the first lift in Squirrel squealing.ogv.

Coordinates are visual estimates in the eight 286 by 270 crops. The first
station is a guessed low root. Only the outlines are visible. Equally
spaced stations are shape samples, not tracked bits of tissue.
"""
from math import atan2, cos, degrees, radians, sin

import numpy as np


TRACES = {
    1070: [(165, 232), (178, 217), (184, 193), (177, 173), (156, 160),
           (128, 154), (97, 155), (67, 156)],
    1072: [(165, 232), (178, 215), (184, 194), (177, 168), (159, 148),
           (133, 133), (105, 127), (67, 133)],
    1074: [(166, 232), (181, 212), (185, 190), (178, 168), (162, 150),
           (146, 133), (134, 114), (121, 71)],
    1076: [(166, 232), (181, 212), (185, 190), (178, 168), (162, 150),
           (148, 132), (145, 104), (166, 63)],
}


def stations(pixels):
    """Align the first station in the side projection. Up is positive."""
    trace = (np.array(pixels) - pixels[0]) * [1, -1]
    distances = np.linalg.norm(np.diff(trace, axis=0), axis=1)
    along = np.r_[0, np.cumsum(distances)]
    sample = np.linspace(0, along[-1], 11)[1:]
    return np.column_stack([np.interp(sample, along, u) for u in trace.T])


def pitch(original, angle):
    t = radians(angle)
    return original @ np.array([[cos(t), -sin(t)], [sin(t), cos(t)]])


def fit(start, finish):
    """Least squares rotation about a specified centre with no rescaling."""
    x, z = start.T
    u, v = finish.T
    return degrees(atan2(z @ u - x @ v, x @ u + z @ v))


def miss(start, finish, angle):
    distances = np.linalg.norm(pitch(start, angle) - finish, axis=1)
    return np.sqrt(np.mean(distances**2)), distances[[1, 4, 9]]


if __name__ == '__main__':
    rest = stations(TRACES[1070])
    for frame, pixels in TRACES.items():
        end = stations(pixels)
        print(f'{frame/25:.2f} s, tip relative to first frame {end[-1]-rest[-1]} px')
        for centre in [(0, 0), (-10, 10), (-6, 18), (0, 20)]:
            start, finish = rest-centre, end-centre
            print(f'  {centre}: {fit(start, finish):.1f} degrees')
        start, finish = rest-(-6, 18), end-(-6, 18)
        for angle in (0, 8, 28, 36):
            rms, detail = miss(start, finish, angle)
            print(f'  {angle:2d} degrees: {rms:.1f} px RMS, '
                  f'20%, 50%, tip {detail.round(1)} px')
        # A purely vertical swivel leaves every height unchanged.
        print(f'  yaw height error alone {np.sqrt(np.mean((rest[:, 1]-end[:, 1])**2)):.1f} px RMS')
