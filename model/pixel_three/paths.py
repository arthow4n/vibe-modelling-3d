"""Look inside the specific Q2C paths that control pin fit and clean pickup.

Run on the retained combined plate. A centre outside the preceding layer's
nominal footprints can still have partial bead overlap. These are command
intervals. A physical strand may cross several of them or sag over a gap.
"""
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
from execution.print_mesh import artifact_bytes
import sys

from model.pixel_grip.paths import clear_span, start_margin
from model.pixel_pocket.paths import sections
from physical_analysis.manufacturing import orca_linear_paths

HERE = Path(__file__).parent


def read(report):
    data = json.loads(Path(report).read_text())["slice"]
    assert data["ok"] and data["placement"]=="preserve"
    root = Path(data["kept_run_directory"])
    assert sha256(artifact_bytes(HERE/"compare.stl")).hexdigest()==data["input_sha256"]
    path = root/"plate_1.gcode"
    assert sha256(path.read_bytes()).hexdigest()==data["primary_gcode_sha256"][path.name]
    layers = defaultdict(list)
    for a,b,c,d,z,w,t in orca_linear_paths(path):
        assert not t.startswith("Support")
        layers[round(z,3)].append((a-135,b-135,c-135,d-135,z,w,t))
    assert data["support_probe"]["ok"]
    if data["support_probe"]["generated"]:
        supports = defaultdict(list)
        for a,b,c,d,z,w,t in orca_linear_paths(root/"support_probe"/"plate_1.gcode"):
            if t=="Support interface":
                key = "Glide carrier" if b>205 and 105<a<164 else "Span roller" if b<192 and 159<a<186 else "other"
                supports[key].append(z)
        for k,r in supports.items():
            print("Probe only",k,"interface strokes",len(r),"at Z",round(min(r),2),"to",round(max(r),2))
    return layers


def window(layers,label,x,y,width,length,lo,hi):
    """Report unbacked centreline intervals regardless of slicer role."""
    def nearby(s,pad=0):
        a,b,c,d = s[:4]
        return (min(a,c)<=x+width/2+pad and max(a,c)>=x-width/2-pad and
                min(b,d)<=y+length/2+pad and max(b,d)>=y-length/2-pad)
    longest,least = (0,None), (100,None)
    for z,rows in layers.items():
        if not lo<=z<=hi:
            continue
        prev = [s for s in layers[round(z-.2,2)] if nearby(s,1)]
        last = None
        for line in rows:
            a,b,c,d,_,_,role = line
            start = last is None or hypot(last[2]-a,last[3]-b)>.001
            last = line
            if not nearby(line):
                continue
            if start and abs(a-x)<width/2 and abs(b-y)<length/2:
                m = start_margin(a,b,prev)
                if m<least[0]:
                    least = m,line
            # Keep full commands inside this station, including their end caps.
            if (max(abs(y-d),abs(b-y))>length/2 or max(abs(c-x),abs(a-x))>width/2
                or hypot(c-a,d-b)<=max(.001,longest[0])):
                continue
            span = clear_span(line,prev)
            if span>longest[0]:
                longest = span,line
    def fmt(record):
        d,s = record
        if not s:
            return "none"
        return f"{d:.3f} at Z {s[4]:g} ({s[-1]})"
    print(label,"longest gap",fmt(longest),"least chain start margin",fmt(least))
    if label=="Glide slot":
        # The next infill can sit beside a bridge without the infill
        # centreline itself being on top of the preceding bead.
        line = longest[1]
        a,b,c,d,z,w,_ = line
        lower = [s for s in layers[round(z-.2,2)] if nearby(s,1)]
        wider = [(x,y,u,v,h,t+w,k) for x,y,u,v,h,t,k in lower]
        print("Slot witness", (a,b,c,d), "width", w,
              "longest interval missing even partial overlap",
              round(clear_span(line,wider),3),
              "start margin",round(start_margin(a,b,lower),3))


def pin(layers,name,x,y,h):
    radial = []
    for z,lines in layers.items():
        if abs(z-.1-h)>1.45:
            continue
        for a,b in sections(lines,x,(y-2,y+2)):
            air = max(y-b,a-y,0)
            end = max(z-.2-h,h-z,0)
            radial.append(hypot(air,end)-.875)
    print(f"{name} · X {x:g} · pin margin {min(radial):.3f}")
    assert min(radial)>0


def check(layers):
    # Centred fixtures in beds.py plus axis positions from each oriented part.
    for name,x,y,z,width in (("Bow",-98,62.23,4.66,39),
                             ("Glide",-48.5,114.23,3.06,39),
                             ("Span",38,52.4,2.06,28)):
        for f in (-.36,0,.36):
            pin(layers,name,x+width*f,y,z)
        window(layers,name+" roof",x,y,width,8,z+.3,z+1.85)
    for sign in (-1,1):
        cx = -96.5+19*sign
        window(layers,"Bow cheek",cx,94.7,11,11,3,4.6)
        pin(layers,"Bow cheek",cx,94.7,2.64)
        cx = -.5+19*sign
        window(layers,"Glide slot",cx,94.4,12,16,3,4.6)
        for y in (92.6,94.4,96.2):
            pin(layers,"Glide slot",cx,y,2.64)
        window(layers,"Span rail",87.5+16.75*sign,85,9,52,2.5,6)
        window(layers,"Foot hood",87.5+20.05*sign,63,12,10,5.2,7.4)
    for x in (33,43):
        for y in (72,104):
            window(layers,"Link",x,y,8,30,.4,5.8)


if __name__=="__main__":
    check(read(sys.argv[1]))
