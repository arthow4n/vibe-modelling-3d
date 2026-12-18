"""Inspect V9 sections from centred Q2C jobs, with nominal line widths."""
import sys
from model.pixel_11_pro_xl_case import slide_paths, captive_paths, quarter_paths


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
    print(stem,"four roofs, two-layer steps and clear passages")


def hard(report,stem):
    oy = 133.975
    spans = quarter_paths.sections(report,stem,135,oy)
    for side in (-1,1):
        for sign in (-1,1):
            for i in range(20,121,20):
                row = spans(i,side*14,*sorted((sign*13,sign*16)))
                assert sum(b-a for a,b in row)>2.9,(i,row)
    for key,lo,hi in (("collar",10,14.5),("rotor",7,10.5)):
        if key=="rotor" and stem=="bayonet_pair":
            continue
        gaps = []
        for i in range(20,461,20):
            for side in (-1,1):
                row = spans(i,0,*sorted((side*lo,side*hi)))
                assert len(row)>=2,(key,i,row)
                gaps.append(max(b[0]-a[1] for a,b in zip(row,row[1:])))
        print(stem,key,min(gaps),max(gaps))
        assert min(gaps)>.25 and max(gaps)<1
    if stem=="bayonet_ring":
        captive_paths.review(report,stem,oy=oy,shift=2,crown=208,
                             webs_at=lambda i:(-9.45,0,9.45),eyes=(3,4.9,6.8),end=7.82)


if __name__ == "__main__":
    trial,pair,case,ring = sys.argv[1:]
    socket(trial,"bayonet_trial",135,135)
    socket(case,"bayonet_case",134.8,115.375)
    slide_paths.soft(case,"bayonet_case")
    hard(pair,"bayonet_pair")
    hard(ring,"bayonet_ring")
