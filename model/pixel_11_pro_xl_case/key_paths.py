"""V6 local witnesses for the three centred plates, matched to retained inputs."""
from collections import defaultdict
from math import sin, cos, radians
import sys
from physical_analysis.manufacturing import section_coverage
from model.pixel_11_pro_xl_case import captive_paths, slide_paths
from model.pixel_11_pro_xl_case.inspect_paths import read


def sections(report,stem,x0,y0):
    rows = defaultdict(list)
    for x,y,u,v,z,w,r in read(report,stem):
        if z <= 5.8:
            rows[round(z*100)].append((y-y0,x-x0,v-y0,u-x0,z,w,r))

    def spans(i,y,sign):
        span = sorted((sign*10,sign*33))
        row = section_coverage(rows[i],x_mm=y,z_mm=i/100,span_mm=span)["intervals_mm"]
        return sorted((min(sign*a,sign*b),max(sign*a,sign*b)) for a,b in row)
    return spans


def tpu(report,stem,x,y):
    section = sections(report,stem,x,y)
    for sign in (-1,1):
        slide = [section(i,-6,sign)[0][0] for i in range(36,117,16)]
        # Intersect both buried lobe seats in the bed frame near their high spots.
        turn = [section(i,sign*29.76*sin(radians(16)),sign)[0][0]
                for i in range(148,325,16)]
        print(stem,sign,"side and angular nib X",min(slide),max(slide),min(turn),max(turn))
        assert min(slide)>16.8 and max(slide)<17.2
        assert all(abs(a-29.76*cos(radians(16))) < .2 for a in turn)


def petg(report):
    captive_paths.review(report,"key_ring",shift=6,crown=209)
    section = sections(report,"key_ring",135,135)
    gaps = []
    for sign in (-1,1):
        for i in range(20,581,20):
            for y in (-3,0,3):
                row = section(i,y,sign)
                gaps.append(max(b[0]-a[1] for a,b in zip(row,row[1:]) if 12<a[1]<15.4))
        for i in range(20,121,20):
            assert any(a<20 and b>28 for a,b in section(i,0,sign)),i
    print("Race horizontal section gaps",min(gaps),max(gaps))
    assert min(gaps) > .38


if __name__ == "__main__":
    case,trial,ring = sys.argv[1:]
    slide_paths.soft(case,"key_case")
    tpu(case,"key_case",134.8,115.375)
    tpu(trial,"key_trial",135,151)
    petg(ring)
