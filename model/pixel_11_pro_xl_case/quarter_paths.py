"""V8 Q2C toolpath review on the four individual centred layouts."""
from collections import defaultdict
from math import cos, radians, sin
import sys
from physical_analysis.manufacturing import section_coverage
from model.pixel_11_pro_xl_case import slide_paths, captive_paths
from model.pixel_11_pro_xl_case.inspect_paths import read


def sections(report, stem, ox, oy):
    layers = defaultdict(list)
    for x,y,u,v,z,w,r in read(report,stem):
        if z <= 4.6:
            layers[round(z*100)].append((y-oy,x-ox,v-oy,u-ox,z,w,r))

    def spans(i,y,lo,hi):
        return section_coverage(layers[i],x_mm=y,z_mm=i/100,span_mm=(lo,hi))["intervals_mm"]
    return spans


def soft(report,stem,x,y):
    spans = sections(report,stem,x,y)
    for i in range(36,117,16):
        for side in (-1,1):
            lo,hi = sorted((side*16,side*31))
            row = spans(i,0,lo,hi)
            assert sum(b-a for a,b in row)>12, (i,row)
    # Right ledge in rear view prints left of centre. Sample at the load arc.
    level = 23-.70-13*sin(radians(28))
    edges = [-spans(i,level,-24,-15)[-1][1] for i in range(148,325,16)]
    print(stem,"ledge edges",min(edges),max(edges))
    assert all(abs(x-(8+13*cos(radians(28))))<.15 for x in edges)


def rigid(report,stem):
    oy = 127.175
    spans = sections(report,stem,135,oy)
    # Dial section toward the closed side of its bearing. The thumb recess
    # passes through the middle, so sample only the outer annulus.
    gaps = []
    for i in range(20,461,20):
        row = spans(i,23,-1,5)
        gap = max(b[0]-a[1] for a,b in zip(row,row[1:]))
        gaps.append(gap)
    print(stem,"dial gap",min(gaps),max(gaps))
    assert min(gaps)>.25 and max(gaps)<1
    for i in range(20,121,20):
        row = spans(i,23+11*sin(radians(19)),15,22)
        assert sum(min(20,b)-max(17,a) for a,b in row if a<20 and b>17)>2.85,(i,row)
        for side in (-1,1):
            lo,hi = sorted((side*17,side*29))
            assert sum(b-a for a,b in spans(i,0,lo,hi))>11.5
    if stem == "quarter_ring":
        def webs_at(layer):
            x = 12.55+(layer-23.5)*.145
            return (-x,0,x)

        captive_paths.review(report,stem,oy=oy,crown=203,webs_at=webs_at)
        gaps = []
        for i in range(20,461,20):
            for y in (-3,0,3):
                for side in (-1,1):
                    row = spans(i,y,*sorted((side*10,side*15)))
                    gaps.append(max(b[0]-a[1] for a,b in zip(row,row[1:])))
        print("Swivel gaps",min(gaps),max(gaps))
        assert min(gaps)>.38 and max(gaps)<1


if __name__ == "__main__":
    trial,key,case,ring = sys.argv[1:]
    soft(trial,"quarter_trial",135,136)
    soft(case,"quarter_case",134.8,115.375)
    slide_paths.soft(case,"quarter_case")
    rigid(key,"quarter_key")
    rigid(ring,"quarter_ring")
