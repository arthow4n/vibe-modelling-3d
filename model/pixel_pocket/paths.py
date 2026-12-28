"""Inspect the actual statements Orca wrote for the three centred Q2C layouts.

Run with the three retained evaluator reports in order (see README). Distances
use the preceding layer's rounded nominal line footprints. A path is neither
a polymer measurement nor evidence of bonding.
"""

from collections import defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys

import numpy as np

from model.pixel_grip.paths import clear_span, origin, start_margin
from model.pixel_pocket import pivot as p
from physical_analysis.manufacturing import orca_linear_paths, section_coverage

HERE = Path(__file__).parent


def read(name, report):
    info = json.loads(Path(report).read_text())["slice"]
    assert info["ok"] and info["placement"] == "center"
    root = Path(info["kept_run_directory"])
    mesh = HERE.joinpath(name + ".stl").read_bytes()
    assert mesh == (root / "input.stl").read_bytes()
    assert sha256(mesh).hexdigest() == info["input_sha256"]
    path = root / "plate_1.gcode"
    assert sha256(path.read_bytes()).hexdigest() == info["primary_gcode_sha256"][path.name]
    print(name)
    x, y = origin(root)
    layers = defaultdict(list)
    for a, b, c, d, z, w, role in orca_linear_paths(path):
        assert not role.startswith("Support")
        if role != "Brim":
            layers[round(z, 3)].append((a-x, b-y, c-x, d-y, z, w, role))
    return layers


def sections(lines, x, limits):
    return section_coverage(lines, x_mm=x, z_mm=lines[0][4], span_mm=limits)["intervals_mm"]


def bridge(layers, top):
    # A bridge can be split into commands in midair. Find the start
    # of each continuous extrusion containing a bridge or overhang.
    chains = []
    for line in layers[top]:
        if not chains or hypot(line[0]-chains[-1][-1][2], line[1]-chains[-1][-1][3]) > .001:
            chains.append([])
        chains[-1].append(line)
    roles = ("Bridge", "Overhang wall")
    runs = [row for row in chains if any(s[-1] in roles for s in row)]
    lower = layers[round(top - .2, 2)]
    start = min(start_margin(*row[0][:2], lower) for row in runs)
    span = max(clear_span(s, lower) for row in runs for s in row if s[-1] in roles)
    print(f"Z {top:g} · {len(runs)} chains, longest uncovered command interval "
          f"{span:.3f}, least margin at a chain start {start:.3f}")


def petg(layers):
    # Axle centre, then one arm across its shallowest section.
    for z in (.2, .4, 1.2, 1.8, 2.2):
        pin = sections(layers[z], 37, (2, 10))
        print(f"Pin at Z {z:g}", [(round(float(a), 3), round(float(b), 3)) for a, b in pin])
    for z in (.2, 1.2, 1.4, 2):
        rotated = [(b, a, d, c, z, w, t) for a,b,c,d,_,w,t in layers[z]]
        rail = sections(rotated, 17.0, (48, 56))
        assert rail[0][0] > 48.5
        print(f"Leg at Z {z:g}", [(round(float(a-37), 3), round(float(b-37), 3)) for a, b in rail])
    for z, lines in layers.items():
        spans = [s for s in lines if s[-1] in ("Bridge", "Overhang wall")]
        if not spans:
            continue
        bridge(layers, z)
        assert all(s[0] < 13 for s in spans if s[-1] == "Bridge")
    for x in (-31, -13):
        for z in (10.4, 10.6, 10.8):
            roof = sections(layers[z], x, (-16.4, -8.2))
            print(f"Journal at X {x}, Z {z:g}", [(round(float(a), 3), round(float(b), 3))
                                                  for a,b in roof])


def ledge(layers, cy):
    """Is there sparse infill hiding between the TPU skins near a brake?"""
    band = (28.0, p.RIM-.5)
    levels = sorted(z for z in layers if z <= p.LEDGE)
    assert len(levels) == 9
    a,b,c,d,z,w = np.array([s[:6] for h in levels for s in layers[h]]).T
    b -= cy
    d -= cy
    thickness = []
    for angle in range(0, 360, 3):
        u, v = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        lo, hi = b*u-a*v, d*u-c*v
        x, y = a*u+b*v, c*u+d*v
        mask = (np.minimum(lo,hi) < w/2) & (np.maximum(lo,hi) > -w/2)
        mask &= (np.minimum(x,y) < band[1]+.5) & (np.maximum(x,y) > band[0]-.5)
        rows = [(*s, "body") for s in np.array([lo,x,hi,y,z,w])[:,mask].T]
        widths = [section_coverage(rows, x_mm=0, z_mm=h, span_mm=band)["filled_width_mm"]
                  for h in levels]
        thickness.append(np.dot(widths, np.diff(levels, prepend=0))/(band[1]-band[0]))
    print(f"Outer band {band} · equivalent fill min {min(thickness):.3f}, "
          f"median {np.median(thickness):.3f} of {p.LEDGE} mm")


def soft(layers, y):
    for z in (.2, .36):
        sect = sections(layers[z], 86, (-36, 36))
        print(f"Sheet Z {z:g} · {sum(b-a for a,b in sect):.3f} at centre")
    for z in (.2, .84, 1.32, 1.48, 1.64):
        seat = sections(layers[z], 0, (y-36, y-24))
        print(f"Brake Z {z:g}", [(round(float(a-y), 2), round(float(b-y), 2)) for a,b in seat])
    ledge(layers, y)


def controls(layers):
    # Follow the printed walls. Bridge labels alone miss the converging
    # mic and the narrow unfilled strip inside the rocker rib.
    def across(z, y, window):
        swapped = [(b,a,d,c,z,w,t) for a,b,c,d,_,w,t in layers[z]]
        return [(round(float(lo),3), round(float(hi),3))
                for lo,hi in sections(swapped, y, window)]

    for z in (5.48, 7.24, 10.44):
        print(f"Keys Z {z:g} · power, web, rocker ends, rib edges and centre")
        for y in (28.95, 23.8, .4, 10.4, 4.5, 6.1, 5.4):
            print(f"Y {y:g}", across(z, y, (37.5,42)))
    for z in (10.92, 11.08, 11.24, 11.40):
        print(f"Mic Z {z:g}", across(z, 82.3, (19,31)))


if __name__ == "__main__":
    swivel, trial, case = sys.argv[1:]
    petg(read("swivel", swivel))
    soft(read("trial", trial), 0)
    shell = read("case", case)
    soft(shell, p.Y)
    controls(shell)
