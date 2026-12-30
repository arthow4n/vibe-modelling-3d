"""Local witnesses for the two centred plates. Supply retained Orca reports."""
from collections import defaultdict
import json
from pathlib import Path
from execution.print_mesh import artifact_bytes
import sys

from physical_analysis.manufacturing import orca_linear_paths

ROOT = Path(__file__).parent


def read(report, stem):
    job = json.loads(Path(report).read_text())["slice"]
    assert job["ok"] and job["placement"] == "center"
    run = Path(job["kept_run_directory"])
    assert (run/"input.stl").read_bytes() == artifact_bytes(ROOT/(stem+".stl"))
    paths = list(orca_linear_paths(run/"plate_1.gcode"))
    assert not any("Support" in r for *_, r in paths)
    return paths


def separation(paths, index, boundary):
    low, high = defaultdict(list), defaultdict(list)
    for x, y, u, v, z, w, role in paths:
        a, b = sorted(((x,y)[index], (u,v)[index]))
        assert not a <= boundary <= b, (z, role)
        if b < boundary:
            low[z].append(b+w/2)
        else:
            high[z].append(a-w/2)
    assert min(low) == min(high) == .2
    gap = min(min(high[z])-max(low[z]) for z in high)
    assert gap > 2, gap
    print("Common layers, nominal stroke gap", len(high), gap)


def section(paths, y, left, right, layers):
    counts, widths = [], []
    for i in layers:
        hits = [w for x,a,u,b,z,w,_ in paths if z == i/100 and w >= .38 and min(a,b) <= y < max(a,b)
                and left < x+(u-x)*(y-a)/(b-a) < right]
        assert len(hits) >= 2, (i, y, hits)
        counts.append(len(hits))
        widths.extend(hits)
    print("Y, min/max strokes, widths", y, min(counts), max(counts), min(widths), max(widths))


def roofs(paths, x0, y0):
    """Longest X move Orca marks as an overhang wall at each lower opening."""
    for dx, limit in ((-17.5, 4), (0, 7), (17.5, 4)):
        span = max(abs(u-x) for x,y,u,v,z,w,r in paths if r == "Overhang wall"
                   and abs((x+u)/2-x0-dx) < 7 and abs(y-y0) < 3 and z > 9)
        print("Lower opening, longest X move", dx, span)
        assert span < limit


def review(flex, rigid, trial):
    tpu = read(flex, "pixel_11_pro_xl_case")
    petg = read(rigid, "ring")
    roofs(tpu, 134.8, 33)
    roofs(read(trial, "trial"), 128.8, 68)
    separation(tpu, 1, 201)
    separation(petg, 0, 154)
    # Fixed plate datums from the V4 bed arrangements. Check every key and
    # the narrow ends of the camera neck, including the first layer.
    for y in (28.95, 10.4, .4):
        section(tpu, 115.2+y, 173, 176, range(564, 901, 16))
    for left in (95.7, 170):
        section(tpu, 221.2, left, left+4, range(20, 401, 16))
    for left in (156, 187):
        section(petg, 127, left, left+6, range(20, 401, 20))
    # Limit the step to about half a line along the +X retaining ramp.
    # Earlier stepped lead jumped .506 mm in one .2 layer at this section.
    edge = []
    for i in range(13, 20):
        edge.append(max(a+(b-a)*(135-y)/(v-y) for a,y,b,v,z,w,r in petg
                        if z == i/5 and min(y,v) <= 135 < max(y,v) and 128 < a < 135))
    step = max(b-a for a,b in zip(edge, edge[1:]))
    assert step < .25, step
    print("Largest outward step at rim witness", step)
    # Both pin tips need bed strokes and material up the barrel. At the
    # opposite sockets check the central void at axis height, including widths.
    for x in (163.4, 186.1, 101.9, 125.6):
        sections = defaultdict(list)
        for a,y,b,v,z,w,_ in petg:
            if min(a,b) <= x < max(a,b):
                point = y+(v-y)*(x-a)/(b-a)
                sections[z].append((point-w/2, point+w/2))
        if x > 150:
            for i in range(1,21):
                assert sum(116.5 < a < 122 for a,b in sections[i/5]) >= 2
        else:
            for z in (7.8, 8.0):
                span = sections[z]
                gap = min(a for a,b in span if a > 135) - max(b for a,b in span if a < 135)
                assert gap > 4.7, (x,z,gap)
                print("Socket X, Z, nominal open span", x,z,gap)


if __name__ == "__main__":
    review(*sys.argv[1:])
