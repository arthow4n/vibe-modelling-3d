"""Narrow Orca path reader for local mechanical-feature slice review.

Not a printability, bed-fit or deposited-volume validator. Widths are slicer
metadata, not measured polymer or material-property evidence. The reviewed
profiles use linear moves, absolute XYZ and relative E; other modes fail.
"""
from pathlib import Path
import math


def section_coverage(paths, *, x_mm, z_mm, span_mm):
    """Width approximation on a local Y section of one layer, in global XYZ.

    Extrusion segments are planar capsules of the recorded width. Clip and
    union their intersections with X=x_mm; omit supports and brims. This is
    local sliced fill evidence, not actual deposited polymer or solid material
    calibration. It does not determine printability, bed fit or layer bonding.
    """
    lo,hi=span_mm
    if hi<=lo: raise ValueError('Section span must have positive length')
    # Translation/rotation can put a nominally tangent stroke ~1e-14 mm
    # outside the section. Use the existing interval-merging tolerance here
    # too; this is numerical roundoff, not a printable-gap allowance.
    coordinate_tol=1e-10
    spans=[]
    def add(a,b):
        a,b=max(lo,a),min(hi,b)
        if b>=a: spans.append((a,b))
    for x,y,nx,ny,z,width,role in paths:
        if abs(z-z_mm)>1e-5 or role.startswith(('Support','Brim')): continue
        radius=width/2
        if radius<=0: raise ValueError('Deposited path width must be positive')
        dx,dy=nx-x,ny-y
        length=math.hypot(dx,dy)
        if not length: continue
        if x_mm<min(x,nx)-radius-coordinate_tol or x_mm>max(x,nx)+radius+coordinate_tol: continue
        ox,oy=-dy*radius/length,dx*radius/length
        corners=((x+ox,y+oy),(nx+ox,ny+oy),(nx-ox,ny-oy),(x-ox,y-oy))
        crossings=[]
        for (ax,ay),(bx,by) in zip(corners,(*corners[1:],corners[0])):
            if abs(bx-ax)<1e-12:
                if abs(x_mm-ax)<1e-10: crossings.extend((ay,by))
            elif min(ax,bx)-coordinate_tol<=x_mm<=max(ax,bx)+coordinate_tol:
                fraction=max(0,min(1,(x_mm-ax)/(bx-ax)))
                crossings.append(ay+(by-ay)*fraction)
        if crossings: add(min(crossings),max(crossings))
        for cx,cy in ((x,y),(nx,ny)):
            if abs(x_mm-cx)<=radius+coordinate_tol:
                half=math.sqrt(max(0,radius**2-(x_mm-cx)**2))
                add(cy-half,cy+half)
    merged=[]
    for a,b in sorted(spans):
        if merged and a<=merged[-1][1]+1e-10: merged[-1][1]=max(b,merged[-1][1])
        else: merged.append([a,b])
    filled=sum(b-a for a,b in merged)
    return dict(filled_width_mm=filled,uncovered_width_mm=max(0,hi-lo-filled),
        internal_gap_mm=sum(b[0]-a[1] for a,b in zip(merged,merged[1:])),intervals_mm=merged)


def orca_linear_paths(path, *, spatial=False):
    """Yield deposited linear layer moves, rejecting unsupported G-code modes.

    Default records: (x0,y0,x1,y1,z1,width,role). With spatial=True:
    (x0,y0,z0,x1,y1,z1,width,role), including non-deposited Z travel before
    each stroke. Spatial records are for rising paths, not section_coverage.
    """
    with Path(path).open() as stream:
        for x,y,z,nx,ny,nz,width,role,_ in _deposits(stream):
            yield (x,y,z,nx,ny,nz,width,role) if spatial else (x,y,nx,ny,nz,width,role)


def _deposits(stream):
    x=y=z=width=height=None
    role=''
    started=False
    absolute=relative_e=None
    for line in stream:
        line=line.strip()
        if line.startswith(';LAYER_CHANGE'):
            started=True
            height=None
        if line.startswith(';TYPE:'): role=line[6:].strip()
        if line.startswith(';WIDTH:'): width=float(line[7:])
        if line.startswith(';HEIGHT:'): height=float(line[8:])
        words=line.split(';',1)[0].split()
        if not words: continue
        opcode=words[0].upper()
        if opcode=='G90': absolute=True
        if opcode=='G91': absolute=False
        if opcode=='M83': relative_e=True
        if opcode=='M82': relative_e=False
        if opcode=='G20' or (started and (not absolute or not relative_e or
                (opcode.startswith('G') and opcode not in ('G0','G1','G4','G21','G90','G92')))):
            raise ValueError('Local path review requires mm, linear moves, absolute XYZ and relative E')
        if opcode=='G92' and any(t[0].upper() in 'XYZ' for t in words[1:]):
            raise ValueError('Local path review cannot follow XYZ resets')
        if opcode not in ('G0','G1'): continue
        args={}
        for word in words[1:]:
            axis=word[0]
            if axis not in 'XYZEF' or axis in args:
                raise ValueError('Expected distinct uppercase XYZE arguments and optional feed rate')
            args[axis]=float(word[1:])
            if not math.isfinite(args[axis]):
                raise ValueError('Non-finite move')
        if not absolute:
            # Startup can jog in relative mode. Wait for the next absolute placement.
            if 'X' in args: x=None
            if 'Y' in args: y=None
            if 'Z' in args: z=None
            continue
        nx,ny,nz=args.get('X',x),args.get('Y',y),args.get('Z',z)
        if started and args.get('E',0)>0 and (nx!=x or ny!=y) and role!='Custom':
            if None in (x,y,z,nx,ny,nz,width) or width<=0 or not math.isfinite(width) or not role:
                raise ValueError('Missing absolute position, role or positive Orca path width')
            yield x,y,z,nx,ny,nz,width,role,height
        x,y,z=nx,ny,nz


def path_section(path, *, start_mm, end_mm, z_mm):
    """Cut through nominal Orca paths along a line in bed XY, clipped to a Z range.

    Horizontal intervals are distances from start_mm. The heights are the
    extrusion comments at the moves, not the spacing of nonempty layers.
    The returned bands approximate extrusion envelopes, not deposited shapes.
    """
    x0,y0=start_mm
    x1,y1=end_mm
    lo,hi=z_mm
    length=math.hypot(x1-x0,y1-y0)
    if not all(map(math.isfinite,(x0,y0,x1,y1,lo,hi,length))) or not length or hi<=lo:
        raise ValueError('Use a finite nonzero XY cut and increasing Z limits')
    u,v=(x1-x0)/length,(y1-y0)/length
    layers={}
    seen=False
    with Path(path).open() as stream:
        for x,y,z,a,b,w,width,role,height in _deposits(stream):
            seen=True
            if z!=w or height is None or height<=0 or not math.isfinite(height):
                raise ValueError('Section needs planar strokes with positive reported heights')
            if w<=lo or w-height>=hi: continue
            # Rotate into the same local section as section_coverage.
            i,j=v*(x-x0)-u*(y-y0),v*(a-x0)-u*(b-y0)
            if min(i,j)>width/2+1e-10 or max(i,j)<-width/2-1e-10: continue
            s,t=u*(x-x0)+v*(y-y0),u*(a-x0)+v*(b-y0)
            kind=('auxiliary' if role.startswith(('Support','Brim','Skirt','Wipe','Ironing'))
                  else 'bridge' if 'bridge' in role.lower() else 'part')
            layers.setdefault((w,height,kind),[]).append((i,s,j,t,w,width,kind))
    if not seen:
        raise ValueError('No Orca layer strokes found')
    bands=[]
    for (z,h,kind),paths in sorted(layers.items()):
        spans=section_coverage(paths,x_mm=0,z_mm=z,span_mm=(0,length))['intervals_mm']
        if spans:
            bands.append(dict(kind=kind,z_mm=(max(z-h,lo),min(z,hi)),intervals_mm=spans))
    return bands
