"""Inspect the actual Q2C commands from the retained Arc runs.

./execute.py model/pixel_arc/paths.py .execution/fold
The arguments are the directory of evaluator reports (trial.json, full.json,
back.json and rim.json). This reads an Orca run and its STEP exchange check.
It does not infer a bead's deposited shape, sag, friction or bond strength.
"""
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys

import numpy as np

from cad_inspection.exchange import compare
from model.pixel_arc import arc as a, prints
from model.pixel_grip.paths import collect
from model.pixel_three.retention_paths import bridge, projected, starts
from physical_analysis.manufacturing import section_coverage

HERE = Path("model/pixel_arc")
DZ = .20


def strips(layers, x, y, lo, hi, *, across=False):
    """Intersect the actual line capsules. Clip to a local interval."""
    for n, strokes in layers.items():
        if across:
            strokes = ((v, u, s, r, h, w, t) for u, v, r, s, h, w, t in strokes)
        cut = section_coverage(strokes, x_mm=x, z_mm=n*DZ, span_mm=(y+lo, y+hi))
        for low, high in cut["intervals_mm"]:
            yield n, low-y, high-y


def covers(layers, x, y):
    return {n for n, lo, hi in strips(layers, x, y, -.2, .2) if lo <= 0 <= hi}


def housing(layers, job):
    # The crop is centred independently, with its lowest edge at USB.
    dx = 0 if job == "back" else prints.CENTRES["plate"][0]
    centre = 0.
    if job == "trial":
        dx, dy = prints.TRIAL_FRAME
        centre = prints.FRAME_MID-dy
    cy = a.Y-centre
    # Inversion about Y exchanges the long edges and reverses the layers.
    support = covers(layers, dx+26., cy)
    assert support == set(range(1, 8))
    limits = {"thrust_lip_mm": len(support)*DZ,
              "index_mark_bridge_mm": bridge(layers, (dx, .65-centre), 2, 4)}
    assert limits["index_mark_bridge_mm"] < 1.6
    if job != "trial":
        walls = []
        for s in (-1, 1):
            cut = strips({7: layers[7]}, a.phone.BAR_Y, dx+s*37.25, -2, 2, across=True)
            walls.append(sum(hi-lo for _, lo, hi in cut))
        assert min(walls) > 1.4
        limits["camera_rail_fill_mm"] = min(walls)
    if job == "back":
        return limits

    rx, ry = prints.CENTRES["rotor"]
    sx, sy = prints.CENTRES["shield"]
    assert covers(layers, rx+26., ry) == set(range(1, 7))
    assert covers(layers, sx, sy) == {1, 2, 3}
    limits["axial_room_mm"] = (17-len(support)-6-3)*DZ
    # Bed placements do not overlap. Transform each stroke to its installed
    # XY, retain the upper layer number, and follow the shield all the way in.
    raw = np.array([(u, v, r, s, w/2, n) for n, rows in layers.items()
                    for u, v, r, s, _, w, _ in rows])
    x, y = (raw[:, 0]+raw[:, 2])/2, (raw[:, 1]+raw[:, 3])/2
    plate = raw[x < -24].copy()
    plate[:, [0, 2, 5]] *= -1
    plate += [dx, centre, dx, centre, 0, 18]
    sheet = raw[(x > -24) & (x < 42)].copy()
    centre_y = (a.ENTRY+a.Y+a.BEAD+a.REGISTER-a.LEAD)/2
    sheet += [-sx, centre_y, -sx, centre_y, 0, 0]
    limits["cover_entry_mm"] = projected(sheet, plate)
    assert limits["cover_entry_mm"] > 0
    rotor = raw[(x > 42) & (y > -9)].copy()
    rotor += [-rx, a.Y-ry, -rx, a.Y-ry, 0, 0]
    # Inner radius to the nearest point of any line. Outer radius to the
    # furthest endpoint expanded by half its width. All swivel angles.
    def radial(rows, inner):
        u, v, r, s, radius, _ = rows.T
        v, s = v-a.Y, s-a.Y
        if not inner:
            return np.max(np.maximum(np.hypot(u, v), np.hypot(r, s))+radius)
        m, n = r-u, s-v
        t = np.clip(-(u*m+v*n)/np.maximum(m*m+n*n, 1.e-16), 0, 1)
        return np.min(np.hypot(u+t*m, v+t*n)-radius)

    for name, fixed, moving in (
            ("boss", plate[plate[:, 5] > 10], rotor[rotor[:, 5] > 6]),
            ("flange", plate[plate[:, 5] <= 10], rotor[rotor[:, 5] <= 6])):
        limits[name+"_running_mm"] = radial(fixed, True) - radial(moving, False)
        assert limits[name+"_running_mm"] > 0
    return limits


def roofs(layers, x, y):
    """Count commanded layers, including local gaps, along each crown line."""
    counts = []
    centres = []
    for side in (-1, 1):
        a0, a1 = sorted((side*17.50, side*21.50))
        grid = np.linspace(a0, a1, 161)
        covered = np.zeros((max(layers), 161), dtype=bool)
        for n, u, v in strips(layers, y, x, a0-.1, a1+.1, across=True):
            covered[n-1] |= (u <= grid) & (grid <= v)
        widths = covered.sum(axis=0)
        counts.extend(widths)
        centres.append(widths[80])
    assert min(counts) >= 8 and min(centres) >= 9
    return dict(roof_layers_min=min(counts), roof_layers_max=max(counts),
                roof_stations=len(counts), roof_centre_layers=min(centres),
                roof_below_nine=sum(n < 9 for n in counts))


def pivots(layers):
    rx, ry = prints.CENTRES["rotor"]
    hx, hy = prints.CENTRES["ring"]
    ry += a.OFFSET
    hy += (a.LENGTH-a.RADIUS)/2
    on_plate = a.COVER+a.FREE/2
    # Project each commanded journal course to its outermost corner, each
    # arch course to its closest point. This bounds arbitrary arm rotation
    # at these stations, even if the facing stair corners happen to coincide.
    r, hole = 0., 100.
    widths = []
    for sign in (-1, 1):
        for dx in sign*np.linspace(17.5, 21.75, 18):
            uppers = set()
            for n, u, v in strips(layers, hx-dx, hy, -3, 3):
                z = a.CAP-n*DZ
                r = max(r, hypot(max(abs(u), abs(v)), max(abs(z), abs(z+DZ))))
                uppers.add(n)
            assert uppers == set(range(1, 23))
            for n, u, v in strips(layers, rx+dx, ry, -4.5, 4.5):
                z = on_plate-a.HEIGHT+n*DZ
                hole = min(hole, hypot(max(u, -v, 0), max(z-DZ, -z, 0)))
        # X sections along the two arm tracks. The interior spine only
        # extends 4.1 towards USB. Read the outside and inside separately.
        for station in (-.6, -1.65, -2.80):
            def along(x, y, start, end):
                return [(lo, hi) for _, lo, hi in strips(
                    layers, y+station, x, start, end, across=True)]

            right = sign > 0
            edges = along(rx, ry, 11 if right else -18, 18 if right else -11)
            room = [((lo, hi) if right else (-hi, -lo)) for lo, hi in edges]
            low = max(b for u, b in room if u < 11.8)
            high = min(u for u, b in room if b > 17.5)
            widths.append(high-low)
    aperture = min(hole, a.HEIGHT-a.COVER)
    # Minimum projected opening width less nominal arm width. The measured
    # track and the journal screen do not certify every 3D arm surface.
    early = max(bridge(layers, (hx+dx, hy), 2, 6) for dx in (-19.5, 19.5))
    arches = max(bridge(layers, (rx+dx, ry), 23, 27) for dx in (-19.5, 19.5))
    assert aperture > r and min(widths) > a.BAND and early < .35 and arches < 2.5
    return dict(journal_radius_mm=r, seat_radius_mm=hole,
                journal_room_mm=aperture-r, track_width_mm=min(widths),
                pivot_start_span_mm=early, arch_span_mm=arches, **roofs(layers, rx, ry))


def bumper(layers):
    # The taper lies at deck height, away from the screen and controls.
    # The raised keys displace the print bbox centre by 0.20 in X.
    lands = []
    for side in (-1, 1):
        for other in (-1, 1):
            for x, y, d, transposed in ((other*51, -.2, 38.25, True),
                                        (other*19-.2, 0., 81.35, False)):
                cut = strips({18: layers[18]}, x, y+side*d, -.45, 1.7, across=transposed)
                lands.append(max(max(-side*lo, -side*hi) for _, lo, hi in cut))
    # Reconstruct the x-z intercept at layer midplanes on all four
    # short return slopes. The roll on a real handset is still unknown.
    bias = []
    slopes = []
    tangent = a.phone.W/2+a.phone.D-(2-2**.5)*a.phone.ROLL
    above = {n: layers[n] for n in range(65, 71)}
    for side in (-1, 1):
        for y in (-51., 51.):
            front = {}
            for n, lo, hi in strips(above, y, -.2, side*38-2, side*38+2, across=True):
                x = min(lo*side, hi*side)
                front[n] = min(front.get(n, 100.), x)
            assert len(front) == 6
            bias.extend(tangent-(x+n*DZ-DZ/2-a.TOP) for n, x in front.items())
            slopes.append(bridge(layers, (-.2+side*38, y), 62, 74))
    assert min(bias) > .07 and max(bias) < .09
    assert max(slopes) < .20
    diaphragms = []
    for y in (28.95-4.5, 28.95+4.5, 5.4-9, 5.4+9):
        key = strips({45: layers[45]}, y, -.2, 39., 41., across=True)
        diaphragms.append(sum(hi-lo for _, lo, hi in key))
    span = bridge(layers, (24.8, 82.4), 63, 68)
    assert min(lands) > 0 and min(diaphragms) > .5 and span < 1.6
    return dict(land_min_mm=min(lands), land_max_mm=max(lands),
                key_web_min_mm=min(diaphragms), mic_span_mm=span,
                front_bias_min_mm=min(bias), front_bias_max_mm=max(bias),
                front_span_mm=max(slopes))


def margin(layers, x, y):
    rows = np.array([s[:6] for layer in layers.values() for s in layer])
    lo = np.minimum(rows[:, :2], rows[:, 2:4])-rows[:, 5:6]/2+[x, y]
    hi = np.maximum(rows[:, :2], rows[:, 2:4])+rows[:, 5:6]/2+[x, y]
    assert np.all((lo[:, 0] > 11) | (lo[:, 1] > 16))
    edge = min(lo.min(), 270-hi.max())
    assert edge > 5
    return edge


def check(reports, job):
    report = json.loads((reports/(job+".json")).read_text())
    run = report["slice"]
    root = Path(run["kept_run_directory"])
    name = "arc_"+job
    assert report["ok"] and run["ok"] and not run["review_required"]
    assert run["support_probe"]["ok"] and not run["support_probe"]["generated"]
    assert run["placement"] == "center" and not run["log_notices"]
    out = compare(HERE/(name+".step"), mm=.005, fraction=.001,
                  sliced_sha256=run["input_sha256"], slice_run=root)
    assert out["solids"] == (4 if job in ("trial", "full") else 1)
    assert out["orca"]["cad"]["source_sha256"] == sha256((HERE/(name+".py")).read_bytes()).hexdigest()
    layers, x, y = collect(root)
    assert set(layers) == set(range(1, max(layers)+1))
    value = dict(layers=max(layers), edge_mm=margin(layers, x, y), **starts(layers))
    if job == "rim":
        value.update(bumper(layers))
    else:
        value.update(housing(layers, job))
        if job != "back":
            rx, ry = prints.CENTRES["rotor"]
            value.update(rotor_x_mm=x+rx, rotor_y_mm=y+ry, **pivots(layers))
    out["commands"] = {k: round(float(v), 5) for k, v in value.items()}
    print(job, out["commands"], flush=True)
    return out, run["effective_settings"]


def record(reports):
    beds, settings = {}, {}
    for job in ("trial", "full", "back", "rim"):
        material = "TPU" if job == "rim" else "PETG"
        beds[job], process = check(reports, job)
        assert settings.setdefault(material, process) == process
    # Registration matters here. Changing the infill phase can align
    # local omissions in two courses through the same narrow roof.
    for axis in ("rotor_x_mm", "rotor_y_mm"):
        assert abs(beds["trial"]["commands"][axis]-beds["full"]["commands"][axis]) < .001
    files = ("arc.py", "prints.py")
    sources = {f: sha256((HERE/f).read_bytes()).hexdigest() for f in files}
    data = dict(scope="Commanded widths and source mesh only. No GUI STEP slice or physical fit.",
                source_sha256=sources, settings=settings, beds=beds)
    (reports/"arc_beds.json").write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    record(Path(sys.argv[1]))
