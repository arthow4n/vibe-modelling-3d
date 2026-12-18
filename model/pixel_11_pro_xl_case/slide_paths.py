"""V5 Q2C witnesses on actual centred slices. Widths are nominal."""
from collections import defaultdict
import sys
from model.pixel_11_pro_xl_case import supported_paths, captive_paths
from model.pixel_11_pro_xl_case.inspect_paths import read
from physical_analysis.manufacturing import section_coverage


def soft(report, stem="slide_case"):
    paths = read(report,stem)
    ox,oy = 134.8,115.375
    supported_paths.keys(paths,ox,oy,.76)
    for dx in (-17.5,0,17.5):
        # No line crossing the 8 mm centre of any scallop above its sill.
        region = [(x,y,u,v,z,r) for x,y,u,v,z,w,r in paths
                  if abs((y+v)/2-oy+82.4)<2.5 and z>(4 if dx==0 else 5.4)
                  and max(x,u)>ox+dx-4 and min(x,u)<ox+dx+4]
        assert not region,region[:3]
    assert not any("Overhang" in r for x,y,u,v,z,w,r in paths
                   if z>9 and abs(x-ox-25)<4 and abs(y-oy-82.4)<1.4)
    print("Open ports, pointed microphone and pad sections passed")


def rigid(report):
    ox = 174.948
    captive_paths.review(report,"slide_ring",ox=ox,shift=1,crown=204)
    layers = defaultdict(list)
    for x,y,u,v,z,w,r in read(report,"slide_ring"):
        if z <= 4.8:
            layers[round(5*z)].append((y-135,x-ox,v-135,u-ox,z,w,r))
    gaps, widths = [], []
    for i in range(1,25):
        for y in (-4,0,4):
            for sign in (-1,1):
                span = sorted((sign*12,sign*28))
                row = section_coverage(layers[i],x_mm=y,z_mm=i/5,span_mm=span)["intervals_mm"]
                row = sorted((min(sign*a,sign*b),max(sign*a,sign*b)) for a,b in row)
                gap = max(b[0]-a[1] for a,b in zip(row,row[1:]) if 13<a[1]<18)
                gaps.append(gap)
                widths.append(max(b-a for a,b in row if 21<a<24))
    print("Minimum sample race gap and continuous spring width",min(gaps),min(widths))
    assert min(gaps)>.4 and min(widths)>1.1


if __name__ == "__main__":
    soft(sys.argv[1])
    rigid(sys.argv[2])
