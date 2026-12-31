"""Static clearances, interference witnesses and accessory openings on the study."""
from itertools import combinations
import json
from pathlib import Path
import sys

import cadquery as cq
from model.pixel_harbour import harbour as h


def compare(first,second):
    separation=first.distance(second)
    overlap=first.intersect(second).Volume() if separation<1e-5 else 0.
    return dict(gap_mm=round(separation,6),overlap_mm3=round(overlap,6))


def gauge(x,z,width,height,radius,top=False):
    a=cq.Workplane("XZ",origin=(x,91.35 if top else -81.35,z))
    block=a.rect(width,height).extrude(10)
    if radius:
        block=block.edges("|Y").fillet(radius)
    return block.val()


def measure():
    parts=h.fitted()
    result=dict(pairs={},paths=[],openings=[],aperture=[])
    for a,b in combinations(parts,2):
        result["pairs"][a+" / "+b]=compare(parts[a],parts[b])
    print("Pairs",result["pairs"],flush=True)
    for name,args in [
        ("lower left",(-17.5,-4.,12.7,3.6,0.)),
        ("lower right",(17.5,-4.,12.7,3.6,0.)),
        ("mic",(-25.,-4.,4.1,2.9,.85,True)),
        *(("plug",(x,z,w,d,r)) for w,d,r in [(12.35,6.50,2.6),(14.,8.,1.4)]
          for x,z in [(0.,-4.),(-.9,-4.6),(.9,-4.6),(-.9,-3.4),(.9,-3.4)])]:
        test=gauge(*args)
        result["openings"].append(dict(name=name,args=args,
            rim=compare(parts["rim"],test),back=compare(parts["back"],test)))
    print("End gauges",result["openings"],flush=True)
    for diameter in (18.,20.,22.,24.,25.):
        test=cq.Solid.makeCylinder(diameter/2,20.,(0.,h.Y-3.85,-5.))
        result["aperture"].append(dict(diameter_mm=diameter,**compare(test,h.loop())))
    # Distinct azimuths cross ribs, camera, edge and keys. These are
    # individual rigid poses, never a proof for the in-between sweep.
    for yaw in (0.,45.,90.,180.,270.):
        for fold in (0.,15.,30.,55.,80.,90.,100.,110.,135.):
            moving=h.move(parts["loop"],fold,yaw)
            record=dict(fold=fold,yaw=yaw,zmax_mm=moving.BoundingBox().zmax)
            for name in ("back","floor","rim","phone"):
                record[name]=dict(overlap_mm3=round(moving.intersect(parts[name]).Volume(),6))
            print(record,flush=True)
            result["paths"].append(record)
    return result


if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(measure(),allow_nan=False,indent=2)+"\n")
