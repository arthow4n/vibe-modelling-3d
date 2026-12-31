"""Follow the two real Q2C jobs from STEP exchange to commanded widths.

Run ./execute.py model/pixel_roll/paths.py .execution/cq1/q2c
after slicing. The folder must contain full.json and rim.json.
"""
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys

import numpy as np

from cad_inspection.exchange import compare
from model.pixel_roll import roll as a, prints
from model.pixel_arc.paths import strips, covers, bumper, margin, roofs
from model.pixel_grip.paths import collect
from model.pixel_three.retention_paths import bridge, starts

HERE = Path("model/pixel_roll")
DZ = .20



def housing(layers):
    px, py = prints.CENTRES["plate"]
    sx, sy = prints.CENTRES["shield"]
    rx, ry = prints.CENTRES["rotor"]
    foot = covers(layers, rx+26., ry)
    lip = covers(layers, px, py+a.Y+26.)
    floor = covers(layers, sx, sy+a.Y)
    assert foot == set(range(1,7)) and lip == set(range(1,8)) and floor == {1,2,3}
    limits = dict(axial_room_mm=(17-len(floor)-len(lip)-len(foot))*DZ)
    # Follow the full constant-width top on each side including the
    # curved portions around the swivel. Check each end separately.
    stations = [(x, 29.) for x in (18.,21.,24.)]
    stations += [(13.,y) for y in range(-10,25,3)]
    stations += [(28.60*np.cos(t), a.Y+28.60*np.sin(t))
                 for t in np.linspace(-.79, 1.09, 24)]
    lands = [covers(layers, px+side*x, py+y) for side in (-1,1) for x,y in stations]
    limits['fixed_lands_layers'] = min(max(l) for l in lands)
    limits['land_stations'] = len(lands)
    assert all(min(l) == 1 and max(l) == 28 for l in lands)
    for side in (-1, 1):
        stop = covers(layers,rx+side*13.5,ry+a.OFFSET+a.PARK+1)
        assert stop == set(range(1,11))
    limits['rest_layers'] = len(stop)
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
    widths = []
    for sign in (-1, 1):
        for dx in sign*np.linspace(17.30, 21.40, 22):
            uppers = set()
            for n, u, v in strips(layers, hx-dx, hy, -3, 3):
                z = a.CAP-n*DZ
                r = max(r, hypot(max(abs(u), abs(v)), max(abs(z), abs(z+DZ))))
                uppers.add(n)
            assert uppers == set(range(1, 18))
            for n, u, v in strips(layers, rx+dx, ry, -4.5, 4.5):
                z = on_plate-a.HEIGHT+n*DZ
                hole = min(hole, hypot(max(u, -v, 0), max(z-DZ, -z, 0)))
    # Both arms and their connecting cam move through a single window.
    # Bound the inner edges and outermost toolpath at each station.
    # At |y| <= 1.8 the integral axle intentionally *enters* its sockets.
    # Count that end in the radial clearance above. Its X projection onto
    # the roof would be an overlap even for a bearing with unlimited play.
    for station in (2.0,2.2,2.4,2.6,2.8,5.,10.,14.):
        opening = [(lo,hi) for _,lo,hi in strips(
            layers,ry+station,rx,-20,20,across=True) if lo < 18 and hi > -18]
        arm = [(lo,hi) for _,lo,hi in strips(
            layers,hy+station,hx,-18,18,across=True)]
        left = max(hi for lo,hi in opening if hi < 0.)
        right = min(lo for lo,hi in opening if lo > 0.)
        widths += [min(lo for lo,hi in arm)-left, right-max(hi for lo,hi in arm)]
    # The eccentric bar crosses the centre of the window, close to the
    # bearing floor. Follow its full extent through its commanded layers.
    cam = [list(strips(layers,hx+dx,hy,-2.5,2.5)) for dx in np.linspace(-12.,12.,25)]
    height = min(len({n for n,_,_ in rows}) for rows in cam)
    radius = max(hypot(max(abs(u),abs(v)), max(abs(a.CAP-n*DZ),abs(a.CAP-(n-1)*DZ)))
                 for rows in cam for n,u,v in rows)
    assert height >= 9
    # A radial excess at the back of the cam could prop the journals off
    # the floor. Compare the two *at the same angle* through the full fold.
    def support(rows):
        yz = np.array([(y,z) for n,u,v in rows for y in (u,v)
                       for z in (a.CAP-n*DZ, a.CAP-(n-1)*DZ)])
        ang = np.deg2rad(a.PITCH+np.linspace(0,130,521))
        return -(yz @ np.array([np.sin(ang),np.cos(ang)])).min(axis=0)

    bottom = np.max([support(rows) for rows in cam],axis=0)
    bearing = np.min([support(strips(layers,hx+dx,hy,-3,3)) for dx in (-19.5,19.5)],axis=0)
    # Either support function changes by at most radius times angle.
    reserve = min(bearing-bottom) - .125*np.pi/180*(r+radius)
    print('Cam and journals', radius, r, min(widths), reserve, flush=True)
    assert reserve > 0
    aperture = min(hole, a.HEIGHT-a.COVER)
    # Minimum projected edge allowance for both arms. The measured
    # track and the journal screen do not certify every 3D arm surface.
    early = max(bridge(layers, (hx+dx, hy), 2, 6) for dx in (-19.5, 19.5))
    arches = max(bridge(layers, (rx+dx, ry), 19, 24) for dx in (-19.5, 19.5))
    assert radius < aperture
    assert aperture > r and min(widths) > 0 and early < .35 and arches < 2.5
    return dict(journal_radius_mm=r, seat_radius_mm=hole,
                journal_room_mm=aperture-r, arm_side_mm=min(widths), cam_layers=height,
                loaded_cam_clearance_mm=reserve, cam_radius_mm=radius, cam_floor_mm=a.HEIGHT-a.COVER-radius,
                pivot_start_span_mm=early, arch_span_mm=arches, **roofs(layers, rx, ry))



def check(reports, job):
    report = json.loads((reports/(job+".json")).read_text())
    run = report["slice"]
    root = Path(run["kept_run_directory"])
    name = "roll_"+job
    assert report["ok"] and run["ok"] and not run["review_required"]
    assert run["support_probe"]["ok"] and not run["support_probe"]["generated"]
    assert run["placement"] == "center" and not run["log_notices"]
    out = compare(HERE/(name+".step"), mm=.005, fraction=.001,
                  sliced_sha256=run["input_sha256"], slice_run=root)
    assert out["solids"] == (4 if job == "full" else 1)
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
