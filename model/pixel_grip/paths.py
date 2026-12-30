"""Stroke witnesses in retained, centred Pixel slices. Millimetres.

One stroke is one extrusion command. Neither width metadata nor a strand
over a support shoe establishes how hot PETG will actually bridge.
"""

import json
import sys
from collections import defaultdict
from hashlib import sha256
from math import atan2, degrees, hypot
from pathlib import Path
from execution.print_mesh import artifact_bytes

import numpy as np

from physical_analysis.manufacturing import orca_linear_paths, section_coverage


def origin(run):
    plate = run / "input.stl"
    faces = np.fromfile(
        plate, dtype=[("normal", "<3f4"), ("points", "<9f4"), ("tag", "<u2")], offset=84
    )
    vertices = faces["points"].reshape((-1, 3)).astype(float)[:, :2]
    x, y = 135 - (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    print("Print origin", x, y)
    return x, y


def collect(run):
    x, y = origin(run)
    layers = defaultdict(list)
    for a, b, c, d, z, w, t in orca_linear_paths(run / "plate_1.gcode"):
        assert not t.startswith(("Support", "Brim"))
        assert abs(z * 5 - round(z * 5)) < 1e-5
        layers[round(5 * z)].append((a - x, b - y, c - x, d - y, z, w, t))
    return layers, x, y


def start_margin(x, y, lower):
    """Best single preceding line, using its commanded width and rounded ends."""

    def margin(a, b, c, d, z, width, material):
        u, v = c - a, d - b
        t = ((x - a) * u + (y - b) * v) / max(u * u + v * v, 1e-12)
        t = max(0, min(1, t))
        return width / 2 - hypot(x - a - t * u, y - b - t * v)

    return max(margin(*p) for p in lower)


def axle(layers):
    def row(n, at, reverse=False):
        lines = [(a, b - 41, c, d - 41, z, w, t) for a, b, c, d, z, w, t in layers[n] if b > 5]
        if reverse:
            lines = [(b, a, d, c, z, w, t) for a, b, c, d, z, w, t in lines]
        return section_coverage(lines, x_mm=at, z_mm=n / 5, span_mm=(-18, 18))["intervals_mm"]

    for sign in (-1, 1):
        x = sign * 7.40
        feet = row(23, x)
        assert any(lo < -8 and hi > -7.5 for lo, hi in feet)
        assert any(lo < 0.6 and hi > 1.2 for lo, hi in feet)
        a, b, *_, role = next(
            p for p in layers[24] if 6.85 < sign * p[0] < 8.04 and -3.60 < p[1] - 36 < 6.45
        )
        back = start_margin(a, b, layers[23])
        print("Handle first line", a, b - 36, role, back)
        assert back > 0.15
        for n in range(24, 33):
            assert any(a < -1.3 and b > 1.3 for a, b in row(n, x))
    a, b, *_, role = next(p for p in layers[33] if abs(p[0]) < 12 and abs(p[1] - 41) < 1.6)
    margin = start_margin(a, b, layers[32])
    print("First axle strand, local XY, role and margin", a, b - 41, role, margin)
    assert margin > 0.15 and role == "Inner wall"
    for n in (33, 205):
        print(
            "Z and longest X overhang command",
            n / 5,
            max(abs(p[0] - p[2]) for p in layers[n] if p[-1] == "Overhang wall"),
        )
    radial, ends = [], []
    for n in range(33, 54):
        for x in (-5.85, -4.35, -2.8, 2.8, 4.35, 5.85):
            spans = row(n, x)
            a, b = next((lo, hi) for lo, hi in spans if lo < 0 < hi)
            radial.extend(
                [a - max(q for p, q in spans if q < a), min(p for p, q in spans if p > b) - b]
            )
    for n in range(56, 62):
        for y in (-1, 0, 1):
            spans = row(n, y, True)
            for k in (-1, 1):
                intervals = [sorted((k * a, k * b)) for a, b in spans]
                ends.append(
                    min(a for a, b in intervals if b > 7)
                    - max(b for a, b in intervals if 2.2 < b < 6.6)
                )
    print("Least transverse gap in eyes and gap at ends", min(radial), min(ends))
    assert min(radial) > 0.31 and min(ends) > 0.30


def skirts(layers):
    """Where the first line above each break point starts.

    Use a lower bound for the distance inside the preceding material,
    counting only the single best covering line at the previous height.
    """
    for n, inner, outer in [(9, 24.4, 26.8), (18, 16.54, 23.84)]:
        x, y, *_, role = next(
            row
            for row in layers[n]
            if inner < hypot(row[0], row[1] - 36) < outer
            # The higher support shoe can reach the same radius on
            # this layer. Only the guard spans 14° to 206° on the bed.
            and (n == 9 or 14 < degrees(atan2(row[1] - 36, row[0])) % 360 < 206)
        )

        back = start_margin(x, y, layers[n - 1])
        print("First rim or cover line Z, XY, role, margin", n / 5, x, y - 36, role, back)
        assert back > 0.15 and role == "Inner wall"


def clear_span(stroke, lower):
    # Project all nearby paths under this one bridge onto its centreline.
    a, b, c, d, *_ = stroke
    length = hypot(c - a, d - b)
    ux, uy = (c - a) / length, (d - b) / length
    xlo, xhi = min(a, c) - 0.6, max(a, c) + 0.6
    ylo, yhi = min(b, d) - 0.6, max(b, d) + 0.6

    def aligned():
        for px, py, qx, qy, _, w, t in lower:
            if min(px, qx) > xhi or max(px, qx) < xlo or min(py, qy) > yhi or max(py, qy) < ylo:
                continue
            x, y, u, v = px - a, py - b, qx - a, qy - b
            yield x * uy - y * ux, x * ux + y * uy, u * uy - v * ux, u * ux + v * uy, 0, w, t

    filled = section_coverage(aligned(), x_mm=0, z_mm=0, span_mm=(0, length))["intervals_mm"]
    previous = 0
    worst = 0
    for start, end in filled:
        worst = max(worst, start - previous)
        previous = end
    return max(worst, length - previous)


def bridges(layers):
    for n in (8, 10, 15, 18, 20, 21, 22, 23):
        paths = [p for p in layers[n] if (p[1] > 2) == (n != 10) and p[-1] == "Bridge"]
        if not paths:
            print("No Bridge role at", n / 5)
            continue

        def largest(count, n=n, paths=paths):
            lower = layers[n - 1] + (layers[n - 2] if count == 2 else [])
            span = 0
            for p in paths:
                if hypot(p[0] - p[2], p[1] - p[3]) > span:
                    span = max(span, clear_span(p, lower))
            return span

        print(
            "Bridge Z, longest without a path one and up to two layers below",
            n / 5,
            largest(1),
            largest(2),
            flush=True,
        )


def retained(report, stem):
    result = json.loads(Path(report).read_text())["slice"]
    assert result["ok"] and result["placement"] == "center"
    root = Path(result["kept_run_directory"])
    stl = artifact_bytes(Path(__file__).with_name(stem + ".stl"))
    assert (root / "input.stl").read_bytes() == stl and sha256(stl).hexdigest() == result[
        "input_sha256"
    ]
    assert (
        sha256((root / "plate_1.gcode").read_bytes()).hexdigest()
        == result["primary_gcode_sha256"]["plate_1.gcode"]
    )
    return root


def soft_seat(report, stem):
    # A common annulus even at the flats. Sample installed X and Y in
    # rear view (the case was turned about Y to put it on the plate).
    run = retained(report, stem)
    x, y = origin(run)
    a, b, c, d, z, w = np.array(
        [
            (x - a, b - y, x - c, d - y, z, w)
            for a, b, c, d, z, w, t in orca_linear_paths(run / "plate_1.gcode")
            if z <= 1.8001 and not t.startswith(("Support", "Brim", "Skirt"))
        ]
    ).T
    levels = np.unique(z)
    assert np.allclose(levels, 0.2 + np.arange(11) * 0.16)
    filled = []
    longest = 0.0
    for deg in range(0, 360, 2):
        u, v = np.cos(np.deg2rad(deg)), np.sin(np.deg2rad(deg))
        x0, y0 = -a * v + b * u, a * u + b * v
        x1, y1 = -c * v + d * u, c * u + d * v
        near = (np.minimum(x0, x1) < w * 0.5) & (np.maximum(x0, x1) > -w * 0.5)
        near &= (np.minimum(y0, y1) < 36) & (np.maximum(y0, y1) > 26)
        line = [(*p, "body") for p in np.array([x0, y0, x1, y1, z, w])[:, near].T]
        row = []
        for n, h in enumerate(levels):
            layer = section_coverage(line, x_mm=0, z_mm=h, span_mm=(27.55, 30.50))
            row.append(layer["filled_width_mm"])
            if n >= 3:
                edge = 27.55
                for lo, hi in layer["intervals_mm"]:
                    longest = max(longest, lo - edge)
                    edge = hi
                longest = max(longest, 30.50 - edge)
        filled.append(row)
    area = np.asarray(filled)
    equivalent = area @ np.diff(levels, prepend=0) / 2.95
    print(
        stem,
        "mean width at layer 4, minimum width from 4, thinnest angle, least and median equivalent thickness",
        area[:, 3].mean(),
        area[:, 3:].min(),
        np.argmin(equivalent) * 2,
        equivalent.min(),
        np.median(equivalent),
    )
    print("Largest individual gap from layer 4", longest)
    # A sparse fourth layer can hide under the top skin. Watch the
    # largest single void and the mean of each layer independently.
    assert longest < 0.50 and np.min(area[:, 3:].mean(0)) > 0.95 * 2.95


def check(report):
    root = retained(report, "grip_trial")
    layers, x, y = collect(root)
    axle(layers)
    skirts(layers)
    bridges(layers)
    probe = [
        (a - x, b - y, z)
        for a, b, c, d, z, w, t in orca_linear_paths(root / "support_probe/plate_1.gcode")
        if t == "Support interface"
    ]
    print("Probe interface start coordinates", [(min(i), max(i)) for i in zip(*probe)])


if __name__ == "__main__":
    if len(sys.argv) == 3:
        soft_seat(sys.argv[1], "seat_trial")
        soft_seat(sys.argv[2], "pixel_case")
    else:
        check(sys.argv[1])
