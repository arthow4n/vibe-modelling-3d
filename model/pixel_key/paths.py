"""Follow the two real Q2C jobs from STEP exchange to commanded widths.

Run ./execute.py model/pixel_key/paths.py .execution/cq2/q2c
after slicing. The folder must contain full.json and rim.json.
"""
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys

import numpy as np

from cad_inspection.exchange import compare
from model.pixel_key import key as a, prints
from model.pixel_arc.paths import strips, covers, bumper, margin
from model.pixel_grip.paths import collect
from model.pixel_three.retention_paths import starts, bridge

HERE = Path("model/pixel_key")
DZ = .20



def housing(layers):
    px, py = prints.CENTRES["plate"]
    sx, sy = prints.CENTRES["shield"]
    rx, ry = prints.CENTRES["rotor"]
    foot = covers(layers, rx+31., ry)
    lip = covers(layers, px, py+a.Y+31.)
    floor = covers(layers, sx, sy+a.Y)
    assert foot == set(range(1,7)) and lip == set(range(1,8)) and floor == {1,2,3}
    limits = dict(axial_room_mm=(17-len(floor)-len(lip)-len(foot))*DZ)
    # Both longitudinal strips, crowns and both feet of the support.
    stations = [(18.,y) for y in range(-21,34,3)]
    stations += [(x,y) for x in (10.,13.,16.) for y in (-10.,10.)]
    stations += [(31.05*np.cos(t), a.Y+31.05*np.sin(t))
                 for t in np.linspace(-.63,1.19,22)]
    lands = [covers(layers, px+sign*x, py+y) for sign in (-1,1) for x,y in stations]
    limits['fixed_lands_layers'] = min(max(l) for l in lands)
    limits['land_stations'] = len(lands)
    assert all(min(l) == 1 and max(l) == 28 for l in lands)
    raw = np.array([(u, v, r, s, w/2, n) for n, rows in layers.items()
                    for u, v, r, s, _, w, _ in rows])
    x, y = (raw[:, 0]+raw[:, 2])/2, (raw[:, 1]+raw[:, 3])/2
    plate = raw[x < -35].copy()
    plate -= [px, py, px, py, 0, 0]
    sheet = raw[(x > -35) & (x < 50)].copy()
    sheet -= [sx, sy, sx, sy, 0, 0]
    rotor = raw[(x > 50) & (y > -11)].copy()
    rotor -= [rx, ry-a.Y, rx, ry-a.Y, 0, 0]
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
            ("boss", plate, rotor[rotor[:, 5] > 6]),
            ("flange", sheet[sheet[:, 5] > 3], rotor[rotor[:, 5] <= 6])):
        limits[name+"_running_mm"] = radial(fixed, True) - radial(moving, False)
        assert limits[name+'_running_mm'] > 0
    return limits


def pivots(layers):
    rx, ry = prints.CENTRES["rotor"]
    hx, hy = prints.CENTRES["ring"]
    ry += a.OFFSET
    on_plate = a.COVER+a.FREE/2
    # Project each commanded journal course to its outermost corner, each
    # arch course to its closest point. This bounds arbitrary arm rotation
    # at these stations, even if the facing stair corners happen to coincide.
    r, hole = 0., 100.
    for sign in (-1, 1):
        for dx in sign*np.linspace(17.30, 21.40, 22):
            uppers = set()
            for n, u, v in strips(layers, hx-dx, hy, -3, 3):
                z = a.CAP-n*DZ
                r = max(r, hypot(max(abs(u), abs(v)), max(abs(z), abs(z+DZ))))
                uppers.add(n)
            assert uppers == set(range(1, 20))
            for n, u, v in strips(layers, rx+dx, ry, -4.5, 4.5):
                z = on_plate-a.HEIGHT+n*DZ
                hole = min(hole, hypot(max(u, -v, 0), max(z-DZ, -z, 0)))
    # Follow both crank pins along their free length. Check the
    # four sloped button returns against the actual slicing courses.
    pins = [covers(layers,hx+sign*x,hy+a.pin(0)[0]-a.AXIS)
            for sign in (-1,1) for x in (9.75,10.5,11.5,12.2)]
    kx, ky = prints.CENTRES['key']
    slope, width = [], []
    for sign in (-1,1):
        for dy in (-3.75,3.75):
            for x in (10.6,10.8,11.,11.2,11.4):
                mask = covers(layers,rx+sign*x,ry-a.OFFSET+dy)
                tab = covers(layers,kx+sign*x,ky+dy)
                # Rotor Y above is referred to the wheel again.
                assert mask and tab
                ledge = on_plate+(min(mask)-1)*DZ
                foot = a.ROOF-(min(tab)-1)*DZ
                slope.append(ledge-foot)
                width.append(len(mask))
    print('returns', min(slope), max(slope), min(width), flush=True)
    # Retain the previous 322 roof stations. Return the thin stations
    # to the release gate even when the nine-course screen fails.
    counts, centres = [], []
    for side in (-1,1):
        lo,hi = sorted((side*17.50,side*21.50))
        grid = np.linspace(lo,hi,161)
        filled = np.zeros((max(layers),161),dtype=bool)
        for n,u,v in strips(layers,ry,rx,lo-.1,hi+.1,across=True):
            filled[n-1] |= (u <= grid) & (grid <= v)
        widths = filled.sum(axis=0)
        counts.extend(widths)
        centres.append(widths[80])
    # After the cylindrical ends, the arms pass the straight window
    # across the full 4.9 mm length of each bearing cheek.
    sides = []
    for d in (2.5,2.7,3.,3.5,4.,4.5):
        fixed = [(u,v) for _,u,v in strips(layers,ry+d,rx,-20,20,across=True)]
        arm = [(u,v) for _,u,v in strips(layers,hy+d,hx,-18,18,across=True)]
        # Exclude the centre guide, whose outside edge is inside
        # 12.2 mm. Find both lips opposite actual side arm material.
        left = max(v for u,v in fixed if v < -15)
        right = min(u for u,v in fixed if u > 15)
        sides.extend([min(lo for lo,hi in arm)-left,right-max(hi for lo,hi in arm)])
    ends = [covers(layers,rx+sign*14,ry+14) for sign in (-1,1)]
    assert all(min(t)==1 for t in ends)
    early = max(bridge(layers,(hx+dx,hy),2,6) for dx in (-19.5,19.5))
    arches = max(bridge(layers,(rx+dx,ry),21,27) for dx in (-19.5,19.5))
    # Bound the vertical clearance between the free pin and the inner
    # plate at each fold angle, including the course stair corners.
    cam = [list(strips(layers,hx+dx,hy,-3,1))
           for sign in (-1,1) for dx in sign*np.linspace(9.6,12.3,15)]
    def projection(rows):
        corners = np.array([(y,z) for n,u,v in rows for y in (u,v)
                            for z in (a.CAP-n*DZ,a.CAP-(n-1)*DZ)])
        ang = np.deg2rad(np.linspace(0,120,481))
        return -(corners @ np.array([np.sin(ang),np.cos(ang)])).min(axis=0)
    bottom = np.max([projection(row) for row in cam],axis=0)
    bearing = np.min([projection(strips(layers,hx+dx,hy,-3,3))
                      for dx in (-19.5,19.5)],axis=0)
    radius = max(hypot(max(abs(u),abs(v)), max(abs(a.CAP-n*DZ),abs(a.CAP-(n-1)*DZ)))
                 for rows in cam for n,u,v in rows)
    reserve = min(bearing-bottom)-.125*np.pi/180*(r+radius)
    aperture = min(hole, a.HEIGHT-a.COVER)
    print('rings', r, hole, [sorted(x) for x in pins], flush=True)
    return dict(roof_layers_min=min(counts),roof_centre_layers=min(centres),
                roof_below_nine=sum(n<9 for n in counts),roof_stations=len(counts),
                pivot_start_span_mm=early,arch_span_mm=arches,arm_side_mm=min(sides),
                rest_layers=min(max(t) for t in ends),loaded_cam_clearance_mm=reserve,
                cam_floor_mm=a.HEIGHT-a.COVER-radius,journal_radius_mm=r, seat_radius_mm=hole,
                journal_room_mm=aperture-r, pin_layers=min(map(len,pins)),
                return_minimum_layers=min(width), return_gap_mm=min(slope),
                return_stations=len(slope), return_max_gap_mm=max(slope))


def check(reports, job):
    report = json.loads((reports/(job+".json")).read_text())
    run = report["slice"]
    root = Path(run["kept_run_directory"])
    name = "key_"+job
    assert report["ok"] and run["ok"]
    assert run["support_probe"]["ok"]
    assert run["placement"] == "center" and not run["log_notices"]
    out = compare(HERE/(name+".step"), mm=.005, fraction=.001,
                  sliced_sha256=run["input_sha256"], slice_run=root)
    assert out["solids"] == (5 if job == "full" else 1)
    assert out["orca"]["cad"]["source_sha256"] == sha256((HERE/(name+".py")).read_bytes()).hexdigest()
    layers, x, y = collect(root)
    assert set(layers) == set(range(1, max(layers)+1))
    value = dict(layers=max(layers), edge_mm=margin(layers, x, y), **starts(layers))
    if job == "rim":
        value.update(bumper(layers))
    else:
        rx, ry = prints.CENTRES["rotor"]
        value.update(housing(layers))
        value.update(rotor_x_mm=x+rx, rotor_y_mm=y+ry, **pivots(layers))
    out["commands"] = {k: round(float(v), 5) for k, v in value.items()}
    print(job, out["commands"], flush=True)
    return out, run["effective_settings"]



def record(reports):
    beds,settings = {},{}
    for job in ("full","rim"):
        beds[job], settings[job] = check(reports,job)
        run = json.loads((reports/(job+".json")).read_text())["slice"]
        beds[job]["run"] = {key:run[key] for key in ("plate_estimates","support_probe",
            "primary_gcode_sha256","slicer_version","placement","input_sha256","log_notices")}
    return dict(scope="Commanded widths and source mesh. No GUI STEP slice or physical fit.",
                settings=settings,beds=beds)


if __name__ == "__main__":
    reports = Path(sys.argv[1])
    (reports/"beds.json").write_text(json.dumps(record(reports),indent=2)+"\n")
