"""Local linear stroke sections, clipped to V4C on the centred Q2C plate."""
from collections import defaultdict
from pathlib import Path
import json
import sys

from physical_analysis.manufacturing import section_coverage, orca_linear_paths
from model.pixel_11_pro_xl_case.inspect_paths import read


def review(report, stem, *, ox=135, oy=135, shift=0, crown=191, webs_at=lambda layer: (-14,0,14),
           eyes=(6.5,8.8,11), end=12):
    layers = defaultdict(list)
    for x,y,u,v,z,w,role in read(report, stem):
        layers[round(5*z)-shift].append((x-ox,y-oy,u-ox,v-oy,z-shift/5,w,role))

    def spans(i,x,*,along=False):
        rows = layers[i]
        if along:
            rows = [(y,a,v,b,z,w,r) for a,y,b,v,z,w,r in rows]
        return section_coverage(rows,x_mm=x,z_mm=i/5,span_mm=(-18,18))["intervals_mm"]

    print(stem)
    for i in range(24,34):
        for x in webs_at(i):
            assert any(a < -1 and b > 1 for a,b in spans(i,x)), (i,x,spans(i,x))
    for i in (34,crown-shift):
        print("bridge layer",(i+shift)/5, max(abs(u-x) for x,y,u,v,z,w,r in layers[i] if r == "Overhang wall"))
    gaps = []
    for i in range(34,55):
        for x in (*eyes,*(-p for p in eyes)):
            row = spans(i,x)
            a = max(b for a,b in row if a < -3)
            b = min(a for a,b in row if b > 3)
            pin = [(p,q) for p,q in row if a < p and q < b]
            assert pin, (i,x,row)
            gaps.extend((pin[0][0]-a,b-pin[-1][1]))
    print("Minimum sampled radial section gap",min(gaps))
    ends = []
    # Between each arm and eye the through-shaft is intentional. Above
    # its crown only the two axial end gaps should remain.
    for i in range(57,62):
        for y in (-1,0,1):
            row = spans(i,y,along=True)
            for sign in (-1,1):
                intervals = sorted((min(sign*a,sign*b),max(sign*a,sign*b)) for a,b in row)
                left = max(b for a,b in intervals if eyes[0]-1.5 < a < end-.2)
                right = min(a for a,b in intervals if b > end)
                ends.append(right-left)
    print("Minimum axial section gap",min(ends))
    assert min(gaps+ends) > .12
    run = Path(json.loads(Path(report).read_text())["slice"]["kept_run_directory"])
    probe = [(x-ox,y-oy,z) for x,y,u,v,z,w,r in orca_linear_paths(run/"support_probe/plate_1.gcode")
             if r == "Support interface"]
    if probe:
        print("Probe interface bounds",[(min(t),max(t)) for t in zip(*probe)])


if __name__ == "__main__":
    for report, stem in zip(sys.argv[1:], ("hinge_trial","captive_ring"), strict=True):
        review(report,stem)
