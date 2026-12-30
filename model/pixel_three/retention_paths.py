"""Glide R3. Inspect the actual Orca paths against their STEP and fitted neighbours."""
import json
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

from cad_inspection.exchange import compare
from cad_inspection.sliced import slice_section
from cad_inspection.render import png
from model.pixel_grip.paths import collect
from model.pixel_three import retention as r, steel_paths as steel
from physical_analysis.manufacturing import orca_linear_paths, section_coverage

HERE = Path("model/pixel_three")


def nodes(lines, gap=1.):
    """Cover every point of each segment within gap/2 of one node."""
    steps = np.maximum(1,np.ceil(np.linalg.norm(lines[:,:2]-lines[:,2:4],axis=1)/gap)).astype(int)
    ix = np.repeat(np.arange(len(lines)),steps)
    t = (np.arange(len(ix))-(np.cumsum(steps)-steps)[ix]+.5)/steps[ix]
    return lines[ix,:2]+(lines[ix,2:4]-lines[ix,:2])*t[:,None], ix


def starts(layers):
    """Intersect the first bead footprint of each new chain with the preceding layer."""
    least = []
    for n,rows in layers.items():
        if n==1:
            continue
        def lines(layer):
            return np.array([[a,b,c,d,w/2] for a,b,c,d,z,w,t in layer])
        prev,now = lines(layers[n-1]),lines(rows)
        first = np.where(np.r_[True,np.linalg.norm(now[1:,:2]-now[:-1,2:4],axis=1)>.001])[0]
        pts = now[first][:,[0,1,0,1,4]]
        sample,index = nodes(prev)
        pairs = cKDTree(pts[:,:2]).sparse_distance_matrix(cKDTree(sample),3.,output_type='coo_matrix')
        delta = steel.distances(pts[pairs.row],prev[index[pairs.col]])
        d = np.full(len(first),np.inf)
        np.minimum.at(d,pairs.row,delta)
        least.extend((-diff,rows[k]) for k,diff in zip(first,d))
    gap,line = min(least)
    print("New starts",len(least),"narrowest overlap",gap,line,flush=True)
    assert gap>0
    return dict(chain_starts=len(least),least_start_overlap_mm=gap)


def plate(layers,job,x0,y0):
    """Split the bed once. Check full-height extents of the commanded beads."""
    rows = np.array([[a,b,c,d,w/2,n] for n,lines in layers.items() for a,b,c,d,z,w,_ in lines])
    x,y = (rows[:,0]+rows[:,2])/2,(rows[:,1]+rows[:,3])/2
    if job=="coupon":
        marks = dict(tray=x<-14,shield=abs(x)<14,rim=x>14)
    else:
        marks = dict(tray=x<-44,shield=(abs(x)<44)&(y<87),rest=y>87,
                     rim=(x>44)&((abs(x-86)>33)|(abs(y)>67)))
        if job=="full":
            marks.update(hub=(abs(x-86)<29)&(abs(y+18)<28),
                         ring=(abs(x-86)<20)&(abs(y-36)<18),
                         keeper=(abs(x-111)<4)&(abs(y-36)<9))
    assert np.all(sum(m.astype(int) for m in marks.values())==1)
    parts = {k:rows[mask] for k,mask in marks.items()}
    limits,gaps,margins = {},[],[]
    for name,p in parts.items():
        assert min(p[:,5])==1
        lo = np.minimum(p[:,:2],p[:,2:4])-p[:,4:5]
        hi = np.maximum(p[:,:2],p[:,2:4])+p[:,4:5]
        # All strokes must miss the reserved corner as well as the plate edges.
        assert np.all((lo[:,0]+x0>11)|(lo[:,1]+y0>16))
        limits[name] = a,b = lo.min(axis=0),hi.max(axis=0)
        margins.extend([*(a+[x0,y0]),*(270-b-[x0,y0])])
        if job=="full" and name=="rim":
            # The hinge parts sit in the empty centre of the frame. Verify
            # this rectangle misses every individual rim stroke, end caps too.
            inner = np.array([53,-60]),np.array([119,60])
            assert np.all(((hi<inner[0])|(lo>inner[1])).any(axis=1))
    for k,j in combinations(parts,2):
        a,b = limits[k]
        c,d = limits[j]
        if k=="rim" and j in ("hub","ring","keeper"):
            gaps.append(min(*(c-inner[0]),*(inner[1]-d)))
        else:
            gaps.append(max(*(a-d),*(c-b)))
    assert min(gaps)>5. and min(margins)>8.
    print("XY bounds, minimum separation and plate edge",job,min(gaps),min(margins))
    return parts,dict(plate_gap_mm=min(gaps),plate_edge_mm=min(margins))


def first_layer(job,parts):
    """Exact XY orientation, translated for display. Colours identify loose pieces."""
    if job=="case":
        return ""
    origin,scale = (194,10) if job=="coupon" else (808,3.4)
    colors = dict(tray="#385669",rim="#546c80",shield="#73afa5",rest="#bb7140",
                  ring="#8db249",hub="#1f7673",keeper="#bd355f")
    drawing = [f'<g transform="translate(500 {origin}) scale({scale} -{scale})" '
               'fill="none" stroke-linecap="round">']
    for name,p in parts.items():
        grouped = {}
        for a,b,c,d,radius,n in p[p[:,5]==1]:
            grouped.setdefault(round(2*radius,5),[]).append(f"M{a:.3f} {b:.3f}L{c:.3f} {d:.3f}")
        for w,lines in grouped.items():
            drawing.append(f'<path stroke="{colors[name]}" stroke-width="{w}" d="{"".join(lines)}"/>')
    return "".join(drawing)+"</g>"


def bed_map(reports,drawings):
    """Both maps come from the same retained Q2C jobs as the fit checks."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1808" viewBox="0 0 1000 1130">
    <rect width="1000" height="1130" fill="#f3f6f3" rx="20"/>
    <g fill="#172e35" font-family="DejaVu Sans, sans-serif" font-size="24">
    <text x="44" y="52" font-weight="bold" font-size="30">Glide R3 · First layer</text>
    <text x="957" y="52" text-anchor="end">Q2C · PETG · 0.20 mm</text>
    <path d="M43 74H957M43 321H957" stroke="#bbc9c6" stroke-width="2"/>
    <text x="45" y="109" font-weight="bold">Corner sample · 3 pieces</text>
    <text x="882" y="109" text-anchor="end">5 mm</text>
    <path d="M903 101H953" stroke="#172e35" stroke-width="5"/>
    {drawings[0]}
    <g text-anchor="middle">
    <text x="220" y="299">Tray</text><text x="500" y="299">Shield</text><text x="780" y="299">Rim</text>
    </g>
    <text x="45" y="365" font-weight="bold">Full plate · 7 pieces</text>
    <text x="868" y="365" text-anchor="end">20 mm</text>
    <path d="M885 357H953" stroke="#172e35" stroke-width="5"/>
    <text x="45" y="405">The four-piece case leaves the middle of the rim empty.</text>
    {drawings[2]}
    <g text-anchor="middle">
    <text x="381" y="461">Rest</text>
    <text x="208" y="510">Tray</text><text x="500" y="510">Shield</text><text x="792" y="510">Rim</text>
    <text x="759" y="622">Hoop</text><text x="870" y="622">Key</text>
    <path d="M870 630L877 652" stroke="#bd355f" stroke-width="3"/>
    <text x="792" y="1015">Carrier</text>
    </g></g></svg>"""
    (reports/"r3_bed.png").write_bytes(png(svg.encode()))


def fitted(parts,job):
    """a,b,c,d,r,n in rear-glass coordinates. n is the upper surface in 0.20 layers."""
    def placed(name,x,y,z,reverse=False):
        pos = parts[name].copy()
        if reverse:
            pos[:,[0,2,5]] *= -1
        pos[:,:] += [x,y,x,y,0,z]
        return pos
    if job=="coupon":
        return dict(tray=placed("tray",28.65-28,75.55,18,True),
                    shield=placed("shield",27.625,74.525,0),
                    rim=placed("rim",28.65-28,75.55,-50))
    units = dict(tray=placed("tray",-86,0,18,True),
                 shield=placed("shield",0,0,0),
                 rest=placed("rest",0,21.25-105,6),
                 rim=placed("rim",-86,0,-50))
    if job=="full":
        units["hub"] = placed("hub",-86,18+r.SEAT.y,2)
    return units


def projected(moving, fixed):
    """Check all layers passed in a straight +Z entry up to seating."""
    best = np.inf
    # Lines are planar capsules. Nominal contact between course faces is allowed.
    # A true gap below 0.50 must be covered by at least one pair of nodes.
    assert max(np.max(moving[:,4]),np.max(fixed[:,4]))<=.5
    for n in np.unique(moving[:,5]):
        a,b = moving[moving[:,5]==n],fixed[fixed[:,5]<=n]
        if not len(b):
            continue
        u,i = nodes(a)
        v,j = nodes(b)
        pairs = cKDTree(u).sparse_distance_matrix(cKDTree(v),2.51,output_type='coo_matrix')
        if not len(pairs.data):
            continue
        delta = steel.distances(a[i[pairs.row]],b[j[pairs.col]])
        k = np.argmin(delta)
        if delta[k]<best:
            best = delta[k]
            where = (a[i[pairs.row[k]]], b[j[pairs.col[k]]])
    assert best<.50
    print(round(best,5), *[row.round(3) for row in where], flush=True)
    return best


def box(lines,lo,hi,h):
    """A filled rectangle including the centre of a square nut in translation."""
    a,b,c,d = lines[:,:4].T
    if np.any((lo<a)&(a<hi)&(abs(b)<h)|(lo<c)&(c<hi)&(abs(d)<h)):
        return -1
    edges = np.array([[lo,-h,lo,h,0],[hi,-h,hi,h,0],[lo,h,hi,h,0],[lo,-h,hi,-h,0]])
    return np.min(steel.distances(lines[:,None,:],edges[None,:,:]))


def hardware(units,job):
    def region(key,x,y,f=(1,0)):
        rows = units[key]
        a,b,u,v = rows[:,:4].T
        p = rows[(np.minimum(a,u)<x+10)&(np.maximum(a,u)>x-10)&
                 (np.minimum(b,v)<y+10)&(np.maximum(b,v)>y-10)]
        d,s = f
        for offset in (0,2):
            dx,dy = p[:,offset]-x,p[:,offset+1]-y
            p[:,offset] = d*dx+s*dy
            p[:,offset+1] = -s*dx+d*dy
        return p
    def seat(lines,n):
        # Three small sections through both bearing strips beside each
        # pilot. No assumption of continuous fill in between the sections.
        layer = [(b,a,v,u,0,2*w,"Part") for a,b,u,v,w,z in lines if z==n]
        return min(section_coverage(layer,x_mm=y,z_mm=0,span_mm=band)["filled_width_mm"]
                   for y in (-.4,0,.4) for band in ((1.32,1.82),(-1.82,-1.32)))
    def hole(lines,radius=1):
        return np.min(steel.distances(lines,np.array([0,0,0,0,radius])))
    results = {}
    def score(key,value):
        results[key]=min(value,results.get(key,np.inf))
    for k,(x,y) in r.FASTENERS.items():
        if job=="coupon" and k!="tr":
            continue
        panel,tray = region("shield",x,y),region("tray",x,y)
        socket = panel[panel[:,5]<=8]
        score("rear_nut",box(socket,-2,2,2))
        score("rear_seat",min(seat(panel,9),seat(tray,17)))
        score("rear_pilot",min(hole(panel),hole(tray)))
        assert box(socket,-2.30,2.30,2.30)<0
    for k in r.CORNERS:
        if job=="coupon" and k!="tr":
            continue
        a,b = r.corner_axis(k)
        x,y = np.sign(a)*r.X+a*r.CORNER_R,np.sign(b)*r.Y+b*r.CORNER_R
        tray,rim = [region(part,x,y,(a,b)) for part in ("tray","rim")]
        # Place the nut at the ledge. Then allow it to settle at the far wall.
        drop = tray[tray[:,5]<=11]
        slot = drop[drop[:,5]>=4]
        run = r.CORNER_R-9.5
        score("nut_drop",box(drop,-run-2,-run+2,2))
        score("nut_slide",box(slot,-run-2,2,2))
        score("front_head",hole(rim[rim[:,5]<=-40],2))
        score("front_seat",min(seat(tray,3),seat(rim,-39)))
        gate = region("shield",x,y,(a,b))
        for n in (4,8,10):
            band = gate[gate[:,5]==n]
            assert box(band,-2,2,2)>0
            assert box(band,-2.5,1.5,2)<0
        score("front_pilot",min(hole(rim),hole(tray[tray[:,5]<=10])))
        assert box(drop,-2,2,2)<0 and hole(rim,2)<0
    return {k+"_mm":v for k,v in results.items()}


def stack(units):
    # Witness both edges of the unloaded rest and the bearing lands.
    # A witness accepts a near hit within 0.06 mm of a commanded road.
    def layers(part,x,y):
        lines = units[part]
        hit = steel.distances(lines,np.array([x,y,x,y,.06])) < 0
        present = sorted(set(map(int,lines[hit,5])))
        assert present and len(present)==present[-1]-present[0]+1, (part,x,y,present)
        return present[0]-1,present[-1]
    for side in (-1,1):
        assert layers("shield",side*25,r.SEAT.y) == (0,2)
        assert layers("tray",side*25,r.SEAT.y) == (10,17)
        if "hub" in units:
            assert layers("hub",side*25,r.SEAT.y) == (2,9)
        assert layers("rest",side*18,21.25)==(6,10)
        assert layers("shield",side*18,21.25)==(0,6)
        assert layers("tray",side*18,21.25)==(10,17)
        assert layers("rim",side*39.2,-28)==(-50,-11)
        assert layers("tray",side*39.2,-28)==(-11,17)
    return dict(axial_swivel_space_mm=.2,rest_axial_space_mm=0)


def rotation(units):
    tray,hub = units["tray"],units["hub"]
    axis = np.array([0,r.SEAT.y,0,r.SEAT.y,0])
    def gaps(rise):
        for n in range(3,18):
            # One extra overlapped course for an arbitrarily small
            # positive rise along Z. Include the outward radius of every
            # hub bead and the innermost point of each tray segment.
            fixed = tray[tray[:,5]==n+rise]
            layer = hub[hub[:,5]==n]
            if not len(fixed):
                continue
            outer = np.max(np.maximum(np.linalg.norm(layer[:,:2]-axis[:2],axis=1),
                                      np.linalg.norm(layer[:,2:4]-axis[:2],axis=1))+layer[:,4])
            inside = np.min(steel.distances(fixed,axis))
            yield inside-outer
    return dict(centred_radial_mm=min(gaps(0)),raised_radial_mm=min(gaps(1)))


def probe(root,x,y,job):
    # Attribute every suggested contact stroke to its actual slot.
    path = root/"support_probe"/"plate_1.gcode"
    targets = {"corner_tr":(-28+28.65-r.X-r.CORNER_R/np.sqrt(2),
                          r.Y+r.CORNER_R/np.sqrt(2)-75.55)}
    if job!="coupon":
        targets={}
        for k in r.CORNERS:
            dx,dy = r.corner_axis(k)
            targets["corner_"+k]=(-86-np.sign(dx)*r.X-dx*r.CORNER_R,np.sign(dy)*r.Y+dy*r.CORNER_R)
        if job=="full":
            targets.update(left_slot=(67.5,-18.6),right_slot=(104.5,-18.6))
    counts = dict.fromkeys(targets,0)
    for a,b,u,v,z,w,t in orca_linear_paths(path):
        if t!="Support interface":
            continue
        def distance(k):
            cx,cy=targets[k]
            return max(np.hypot(i-x-cx,j-y-cy) for i,j in ((a,b),(u,v)))
        nearest = min(targets,key=distance)
        assert distance(nearest)<5.0,(nearest,a-x,b-y,u-x,v-y)
        counts[nearest]+=1
    assert min(counts.values())>0
    return dict(commands=counts,sha256=sha256(path.read_bytes()).hexdigest())


def bridge(lines,centre,lo,hi):
    """Longest unsupported run along successive extrusion commands, mm.

    Follow a continuous chain, even if it turns. Widen the lower stroke
    by the width of the current one for partial-overlap detection.
    """
    x,y=centre
    longest = 0.
    for n in range(lo,hi+1):
        def near(row,pad):
            a,b,u,v = row[:4]
            return min(a,u)<=x+pad and max(a,u)>=x-pad and min(b,v)<=y+pad and max(b,v)>=y-pad
        prev = np.array([row[:6] for row in lines[n-1] if near(row,6)])
        last = None
        span = 0.
        for a,b,u,v,z,w,_ in lines[n]:
            if max(abs(x-a),abs(x-u),abs(y-b),abs(y-v))>5:
                last=None
                continue
            if not last or np.hypot(a-last[0],b-last[1])>.001:
                span=0
            last = u,v
            length = np.hypot(u-a,v-b)
            if length<.00001:
                continue
            tx,ty = (u-a)/length,(v-b)/length
            def section():
                i,j,h,k,_,width = prev.T
                i,j,h,k=i-a,j-b,h-a,k-b
                q,t,end,far = i*ty-j*tx,i*tx+j*ty,h*ty-k*tx,h*tx+k*ty
                rad=(width+w)/2
                hit=(np.minimum(q,end)<=rad)&(np.maximum(q,end)>=-rad)&(np.minimum(t,far)<=length+rad)&(np.maximum(t,far)>=-rad)
                for line in zip(q[hit],t[hit],end[hit],far[hit],width[hit]):
                    p,r,s,t,d=line
                    yield p,r,s,t,0,d+w,"Part"
            intervals=section_coverage(section(),x_mm=0,z_mm=0,span_mm=(0,length))["intervals_mm"]
            where = 0.
            for start,end in intervals:
                longest=max(longest,span+start-where)
                where,span=end,0.
            span+=length-where
            longest=max(longest,span)
    return longest


def bridges(layers,job):
    margin={}
    def add(key,xy,lo,hi):
        margin[key]=max(margin.get(key,0),bridge(layers,xy,lo,hi))
    for k in r.CORNERS:
        if job=="coupon" and k!="tr":
            continue
        a,b = r.corner_axis(k)
        x,y = np.sign(a)*r.X+a*r.CORNER_R,np.sign(b)*r.Y+b*r.CORNER_R
        if job=="coupon":
            x,y=x-28.65+28,y-75.55
        else:
            x+=86
        add("front_bore", (x,y),11,14)
        add("corner_trap",(-x,y),14,18)
    for k,(x,y) in r.FASTENERS.items():
        if job=="coupon":
            if k!="tr":
                continue
            x,y=x-27.625,y-74.525
        add("rear_trap",(x,y),9,12)
    return {k+"_span_mm":v for k,v in margin.items()}


def witnesses(root,reports,x0,y0,layers):
    """The weakest start and the two nut bridges on the whole seven-piece bed."""
    A = r.X + r.CORNER_R/np.sqrt(2)
    B = r.Y + r.CORNER_R/np.sqrt(2)
    x,y = r.FASTENERS["tr"]
    cuts = [
        ("rear_nut",(x-5,y),(x+5,y),3.),
        # Top right tray reflected in X, front left of the USB end on the rim.
        ("corner_nut",(-86-A+5,B-5),(-86-A-3,B+3),6.),
        ("rim_seat",(86-A+4,-B+4),(86-A-3,-B-3),8.),
    ]
    for name,p,q,top in cuts:
        svg,info = slice_section(root,start_mm=p,end_mm=q,z_mm=(0,top))
        assert np.allclose(info["bed_translation_mm"][:2],(x0,y0),atol=.002)
        (reports/("r3_"+name+".svg")).write_bytes(svg)
    steel.window(layers,"Rear nut",x,y,10,10,1.8,2.4)
    steel.window(layers,"Corner nut",-86-A,B,10,10,2.8,3.6)
    steel.window(layers,"Rim seat",86-A,-B,10,10,2.2,2.8)
    steel.window(layers,"Left slot",67,-18.6,11,14,2.4,4.6)
    steel.window(layers,"Right slot",105,-18.6,11,21,2.4,5.6)
    steel.window(layers,"Bore",86,steel.LOOP_Y,38,10,3.8,5.2)


def check(job,reports):
    name = "glide_r3_"+job
    data = json.loads((reports/(name+".json")).read_text())
    run = data["slice"]
    assert data["ok"] and run["ok"] and run["support_probe"]["ok"]
    root = Path(run["kept_run_directory"])
    out = compare(HERE/(name+".step"),mm=.005,fraction=.001,
                  sliced_sha256=run["input_sha256"],slice_run=root)
    assert out["solids"]==dict(coupon=3,case=4,full=7)[job]
    assert out["orca"]["cad"]["source_sha256"]==sha256((HERE/(name+".py")).read_bytes()).hexdigest()
    layers,x0,y0 = collect(root)
    out["interface_commands"] = probe(root,x0,y0,job)
    print(job,out["max_coordinate_error_mm"],out["max_relative_volume_error"],flush=True)
    parts,measures = plate(layers,job,x0,y0)
    units = fitted(parts,job)
    measures.update(hardware(units,job))
    print("Hardware",measures,flush=True)
    assert min(measures.values())>0
    for part in ("rest","shield","hub"):
        if part in units:
            measures[part+"_entry_mm"]=projected(units[part],units["tray"])
            assert measures[part+"_entry_mm"]>0
    if job!="coupon":
        measures.update(stack(units))
    if job=="full":
        measures.update(rotation(units))
        assert min(measures["centred_radial_mm"],measures["raised_radial_mm"])>0
        by_z = {round(n*.2,2):ls for n,ls in layers.items()}
        witnesses(root,reports,x0,y0,by_z)
        measures.update(steel.keeper(layers,86), **steel.joint(by_z,86))
    measures.update(starts(layers),**bridges(layers,job))
    assert max(v for k,v in measures.items() if k.endswith("_span_mm"))<5.
    out["command_screen"] = {k:round(float(v),5) for k,v in measures.items()}
    print(out["command_screen"],out["interface_commands"],flush=True)
    return out,run["effective_settings"],first_layer(job,parts)


if __name__=="__main__":
    reports = Path(sys.argv[1])
    rows = [check(job,reports) for job in ("coupon","case","full")]
    settings = rows[0][1]
    assert all(v==settings for _,v,_ in rows)
    bed_map(reports,[drawing for _,_,drawing in rows])
    files = ("retention.py","steel.py","hoops.py","beds.py","casework.py")
    sources = {f:sha256((HERE/f).read_bytes()).hexdigest() for f in files}
    record = dict(source_sha256=sources,settings=settings,beds=[r for r,_,_ in rows])
    (reports/"glide_r3_beds.json").write_text(json.dumps(record,indent=2)+"\n")
