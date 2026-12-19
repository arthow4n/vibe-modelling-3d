"""Inspect V10 sections from centred Q2C jobs, with nominal line widths."""
import sys
from math import atan2, ceil, degrees, hypot
from model.pixel_11_pro_xl_case.inspect_paths import read
from model.pixel_11_pro_xl_case import slide_paths, captive_paths, quarter_paths


def bridge_review(paths,level,ox,oy,over_gap):
    """Longest part of an individual bridge stroke projected over a void.

    Sample at 0.05 mm or closer. This is a geometric screen. It does
    not join strokes or assume a strand can bear on a lower layer.
    """
    longest, exposed = 0., 0.
    for x,y,u,v,z,w,role in paths:
        if z!=level or role!="Bridge":
            continue
        length = hypot(u-x,v-y)
        count = max(1,ceil(length/.05))
        run = 0
        for i in range(count):
            t = (i+.5)/count
            dx,dy = x-ox+t*(u-x), y-oy+t*(v-y)
            if over_gap(hypot(dx,dy),degrees(atan2(dy,dx))):
                run += 1
                exposed = max(exposed,run*length/count)
                longest = max(longest,length)
            else:
                run = 0
    print(level,"longest crossing stroke and projected gap",longest,exposed)
    assert exposed>0


def socket(report,stem,x,y):
    spans = quarter_paths.sections(report,stem,x,y)
    # Four bearing sectors through the roof, then open for the lugs.
    for side in (-1,1):
        for y0,lo,hi in ((9,-20,-16),(18,7,11)):
            for i in range(36,325,16):
                row = spans(i,side*y0,*sorted((side*lo,side*hi)))
                coverage = sum(b-a for a,b in row)
                assert coverage>3.8 if i<=116 else coverage<.1,(stem,i,row)
    # At 45 degrees between the seat and window, the shoulder must
    # continue two more 0.16 mm layers to stop a loaded turn.
    for sx in (-1,1):
        for sy in (-1,1):
            for i in (132,148,164):
                row = spans(i,sy*14,*sorted((sx*13.5,sx*14.5)))
                coverage = sum(b-a for a,b in row)
                assert coverage>.95 if i<=148 else coverage<.1,(stem,i,row)
    # The lip must start on the bed and remain separate from both lands.
    for z in (20,36,52):
        for side in (-1,1):
            row = spans(z,0,*sorted((side*28,side*29.8)))
            assert len(row)==1 and .45<row[0][1]-row[0][0]<.72,(stem,z,row)
    bridge_review(read(report,stem),1.80,x,y,lambda r,a: 29.08<r<30.78)
    print(stem,"four roofs, two-layer steps and clear passages")


def hard(report,stem):
    oy = 135
    spans = quarter_paths.sections(report,stem,135,oy)
    for side in (-1,1):
        for sign in (-1,1):
            for i in range(20,121,20):
                row = spans(i,side*14,*sorted((sign*13,sign*16)))
                assert sum(b-a for a,b in row)>2.9,(i,row)
    for key,lo,hi in (("collar",10,14.5),("rotor",7,10.5)):
        if key=="rotor" and stem=="covered_pair":
            continue
        gaps = []
        for i in range(20,461,20):
            for side in (-1,1):
                row = spans(i,0,*sorted((side*lo,side*hi)))
                assert len(row)>=2,(key,i,row)
                gaps.append(max(b[0]-a[1] for a,b in zip(row,row[1:])))
        print(stem,key,min(gaps),max(gaps))
        assert min(gaps)>.25 and max(gaps)<1
    # At each side the narrow neck connects the skirt to the shoe.
    # Away from the neck a single missing layer separates them.
    for side in (-1,1):
        for z in (140,160,180):
            row = spans(z,0,*sorted((side*29.45,side*30.25)))
            assert row,(stem,z,row)
            off = spans(z,2,*sorted((side*29.45,side*30.0)))
            assert bool(off)==(z!=160),(stem,z,off)
        for z in (280,300,320):
            row = spans(z,0,*sorted((side*20,side*24)))
            assert bool(row)==(z!=300),(stem,z,row)
    paths = read(report,stem)
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        # Require actual extrusion at every break point, including
        # the pair on Y. This layer is otherwise clear under the skirt.
        assert any(z==1.6 and hypot((x+u)/2-135-dx*29.85,
                                    (y+v)/2-135-dy*29.85)<.44
                   for x,y,u,v,z,w,r in paths)
    # Above a lug there is no close pad between adjacent 56 degree fans.
    bridge_review(paths,3.2,135,oy,lambda r,a: 16.6<r<28.5 and 28<a%90<62)
    for level in (3.2,4.2):
        bridges = [hypot(x-u,y-v) for x,y,u,v,z,w,r in paths if z==level and r=="Bridge"]
        print(stem,"longest bridge stroke",level,max(bridges,default=0))
    if stem=="covered_ring":
        captive_paths.review(report,stem,oy=oy,shift=2,crown=208,
                             webs_at=lambda i:(-9.45,0,9.45),eyes=(3,4.9,6.8),end=7.82)


if __name__ == "__main__":
    trial,pair,case,ring = sys.argv[1:]
    socket(trial,"covered_trial",135,135)
    socket(case,"covered_case",134.8,115.375)
    slide_paths.soft(case,"covered_case")
    hard(pair,"covered_pair")
    hard(ring,"covered_ring")
