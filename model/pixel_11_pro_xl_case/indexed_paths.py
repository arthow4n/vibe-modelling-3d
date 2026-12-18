"""V7 local witnesses for the three centred plates, matched to retained inputs."""
from math import sin, cos, radians
import sys
from model.pixel_11_pro_xl_case import captive_paths, slide_paths
from model.pixel_11_pro_xl_case.key_paths import sections


def tpu(report,stem,x,y):
    section = sections(report,stem,x,y)
    for sign in (-1,1):
        slide = [section(i,-6,sign)[0][0] for i in range(36,117,16)]
        # Intersect both buried lobe seats in the bed frame near their high spots.
        turn = [section(i,sign*28.95*sin(radians(16)),sign)[0][0]
                for i in range(148,325,16)]
        print(stem,sign,"side and angular nib X",min(slide),max(slide),min(turn),max(turn))
        assert min(slide)>13.95 and max(slide)<14.35
        assert all(abs(a-28.95*cos(radians(16))) < .2 for a in turn)


def petg(report):
    def webs_at(layer):
        x = 12.55 + (layer-23.5)*.145
        return (-x,0,x)

    captive_paths.review(report,"indexed_ring",shift=0,crown=203,webs_at=webs_at)
    section = sections(report,"indexed_ring",135,135)
    gaps, ear_voids = [], []
    for sign in (-1,1):
        for i in range(20,461,20):
            for y in (-3,0,3):
                row = section(i,y,sign)
                gaps.append(max(b[0]-a[1] for a,b in zip(row,row[1:]) if 10.4<a[1]<13.4))
        for i in range(20,121,20):
            # Inspect the whole ear from neck to tip, including narrow
            # spaces between individual perimeter and fill strokes.
            strips = [(a,b) for a,b in section(i,0,sign) if b>14 and a<29]
            assert strips[0][0]<14 and strips[-1][1]>29, (i,sign,strips)
            ear_voids.extend(b[0]-a[1] for a,b in zip(strips,strips[1:]))
    print("Largest sampled inter-line ear void",max(ear_voids,default=0))
    assert max(ear_voids,default=0) < .10
    print("Race horizontal section gaps",min(gaps),max(gaps))
    assert min(gaps) > .38


if __name__ == "__main__":
    case,trial,ring = sys.argv[1:]
    slide_paths.soft(case,"indexed_case")
    tpu(case,"indexed_case",134.8,115.375)
    tpu(trial,"indexed_trial",135,151)
    petg(ring)
