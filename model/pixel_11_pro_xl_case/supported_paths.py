"""Local section witnesses on V4S Q2C plates. All dimensions are mm."""
from collections import defaultdict
import sys

from model.pixel_11_pro_xl_case.inspect_paths import read, separation, section, roofs


def keys(paths, ox, oy, skin):
    for offset in (.4, 10.4, 28.95):
        y = oy+offset
        section(paths, y, ox+38.6, ox+41, range(564,901,16))
        for level in (5.64, 8.84, 7.24):
            traces = [(x+(u-x)*(y-a)/(b-a)-ox,w) for x,a,u,b,z,w,r in paths
                      if min(a,b)<=y<max(a,b) and z==level and abs(x-ox-40)<2]
            low = min(x-w/2 for x,w in traces)
            high = max(x+w/2 for x,w in traces)
            if level == 7.24:
                assert abs(low-38.97)<.04 and abs(high-40.7)<.04, (low,high)
            else:
                assert abs(high-low-skin)<.04, (low,high)
    # Check the material at the rocker fulcrum between the two pads.
    y = oy+5.4
    low = min(x+(u-x)*(y-a)/(b-a)-w/2-ox for x,a,u,b,z,w,r in paths
              if min(a,b)<=y<max(a,b) and z==7.24 and abs(x-ox-40)<2)
    assert abs(low-(39.07 if skin==.76 else 39.46)) < .04, low


def ports(paths, ox, oy, trial):
    by_z = defaultdict(list)
    for x,y,u,v,z,w,r in paths:
        by_z[round(100*z)].append((x,y,u,v,w,r))
    base = ox-6 if trial else ox
    mid = oy-82.4+(69 if trial else 0)
    roofs(paths, base, mid)
    for dx in (-17.5,0,17.5):
        floor, cap, roof = (388,1172,1220) if dx==0 else (516,1140,1188)
        cx = base+dx
        def across(level, offset):
            return [(y+(v-y)*(cx+offset-x)/(u-x)-mid,w)
                    for x,y,u,v,w,r in by_z[level] if min(x,u)<=cx+offset<max(x,u)
                    and abs(y-mid)<2]
        # Check connection to the floor and distinct narrow clip points.
        for foot in (-4,0,4):
            for layer in range(floor, floor+81, 16):
                assert across(layer,foot), (dx,foot,layer)
            for layer in range(floor+16,floor+81,16):
                assert not across(layer,foot+.8), (dx,foot,layer)
        for layer in range(floor+96,cap+1,16):
            assert across(layer,.05), (dx,layer)
        # Height and separation at the middle of each cap and roof.
        assert across(cap,0) and across(roof,0)
        assert all(not across(z,0) for z in range(cap+16,roof,16))
        print("Port", dx, "cap, empty layers, first roof",cap/100,2,roof/100)
    # Top mic, sliced clear throat width across the centre of the rail.
    centre = ox+25
    widths = []
    for z in range(852,1125,16):
        y = oy+82.4
        hits = [(x+(u-x)*(y-a)/(b-a)-centre,w) for x,a,u,b,w,r in by_z[z]
                if min(a,b)<=y<max(a,b) and abs(x-centre)<6]
        if hits:
            widths.append((z/100, round(min(x-w/2 for x,w in hits if x>0)
                                     - max(x+w/2 for x,w in hits if x<0),3)))
    print("Top mic widths",widths)
    assert widths[0][1]>5 and widths[-1][1]<1
    assert all(0 < a[1]-b[1] < .5 for a,b in zip(widths,widths[1:]))
    assert not any('Overhang' in r for x,y,u,v,z,w,r in paths if z>9
                   and abs(x-centre)<4 and abs(y-oy-82.4)<1.4)


def review(full, trial, buttons, ring):
    for job, stem, y in ((full,"supported_case",116.375),(trial,"supported_trial",81.875)):
        paths = read(job, stem)
        keys(paths,134.8,y,.76)
        ports(paths,134.8,y,job==trial)
    rails = read(buttons,"buttons")
    keys(rails,88.65,120,.84)
    keys(rails,110.65,120,.76)
    rigid = read(ring,"compact_ring")
    separation(rigid,0,154)
    for left in (157,186):
        section(rigid,127,left,left+6,range(20,401,20))

    # Limit the step to about half a line along the +X retaining ramp.
    # Earlier stepped lead jumped .506 mm in one .2 layer at this section.
    edge = []
    for i in range(13, 20):
        edge.append(max(a+(b-a)*(135-y)/(v-y) for a,y,b,v,z,w,r in rigid
                        if z == i/5 and min(y,v) <= 135 < max(y,v) and 128 < a < 134))
    step = max(b-a for a,b in zip(edge, edge[1:]))
    assert step < .25, step
    print("Largest outward step at rim witness", step)
    # Both pin tips need bed strokes and material up the barrel. At the
    # opposite sockets check the central void at axis height, including widths.
    for x in (165, 185.6, 103.6, 125.):
        sections = defaultdict(list)
        for a,y,b,v,z,w,_ in rigid:
            if min(a,b) <= x < max(a,b):
                point = y+(v-y)*(x-a)/(b-a)
                sections[z].append((point-w/2, point+w/2))
        if x > 150:
            for i in range(1,21):
                assert sum(116.5 < a < 122 for a,b in sections[i/5]) >= 2
        else:
            for z in (7.8, 8.0):
                span = sections[z]
                gap = min(a for a,b in span if a > 135) - max(b for a,b in span if a < 135)
                assert gap > 4.7, (x,z,gap)
                print("Socket X, Z, nominal open span", x,z,gap)


if __name__ == "__main__":
    review(*sys.argv[1:])
