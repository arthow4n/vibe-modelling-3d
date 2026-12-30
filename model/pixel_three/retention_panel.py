"""R3 shield and screen rim. Two separate support questions.

A reversible small-motion calculation for the weight of the parts alone.
The broad face of the swivel is free to press on the printed film. Treat
the nut seats as supported by a much stiffer tray. No dummy, swipe, hand,
initial warp or screw preload. The half plate is mirrored about X=0.

Separately test the complete screen rim at the four screw heads with
3 N distributed across the lip or shared by just the two side rails.
"""
import json
from pathlib import Path
import sys
from model.pixel_three import retention as r
from model.pixel_three.retention_load import A, B
from physical_analysis import (StructuralQuestion, Support, SurfaceForce, Region, PETG_SCREEN,
                               ManufacturingAssumption)


def question(size,trial):
    fine = size < 3
    seat=r.SEAT
    def patch(x,y,z,dx,dy):
        return Region((x-dx,y-dy,z),(x+dx,y+dy,z))
    supports = [Support(Region.plane("x",0),(0,None,None),"symmetry")]
    for k in ("tr","mr","br"):
        if k=="br" and trial=="missing":
            continue
        x,y=r.FASTENERS[k]
        supports.append(Support(patch(x,y,r.BACK_SEAT,2,2),(0,0,0),k))
    # Approximate masses, round up to 0.15 N panel, 0.12 N swivel and
    # 0.024 N rest. Apply half of each to the right half of the part.
    forces = [SurfaceForce(Region.plane("z",0),(0,0,-.075)),
              SurfaceForce(patch(8,21.25,1.2,8,4.5),(0,0,-.012)),
              SurfaceForce(patch(9,seat.y,.4,9,18),(0,0,-.060))]
    plate = r.shield().intersect(r.c.block(0,42,-84,84,-1,6))
    return StructuralQuestion(name="shield_"+trial, part_name="shield", part=plate,
        material=PETG_SCREEN, supports=tuple(supports),forces=tuple(forces),
        observations={"disc":patch(9,seat.y,.4,9,18),
                      "edge":patch(24,seat.y,.4,2,4),
                      "rest":patch(8,21.25,1.2,8,4.5),
                      "corner":patch(33,-76,2,3,3),
                      "mouth":patch(10,-61,.4,10,5)},
        mesh_size_mm=size,mesh_min_size_mm=.16 if fine else .27,
        mesh_curvature_points=16 if fine else 10,
        nonlinear=False,
        manufacturing=ManufacturingAssumption("Solid PETG equivalent. No warping, bead gaps, contact redistribution or interlayer failure."))


def rim(size, trial):
    def patch(x,y,z,dx,dy):
        return Region((x-dx,y-dy,z),(x+dx,y+dy,z))
    supports = []
    for key in r.CORNERS:
        x = A if key[1]=="r" else -A
        y = B if key[0]=="t" else -B
        supports.append(Support(patch(x,y,r.RIM_SEAT,1.7,1.7),(0,0,0),key))
    lip = -r.S.D-r.GLASS_ROOM
    all_sides = Region.plane("z",lip)
    left = patch(-37.45,0,lip,1.07,67.)
    right = patch(37.45,0,lip,1.07,67.)
    if trial=="distributed":
        loads = (SurfaceForce(all_sides,(0,0,-3)),)
    else:
        loads = (SurfaceForce(left,(0,0,-1.5)), SurfaceForce(right,(0,0,-1.5)))
    return StructuralQuestion(name="rim_"+trial, part_name="rim", part=r.rim(),
        material=PETG_SCREEN, supports=tuple(supports),forces=loads,
        observations={"left":left,"right":right,"lip":all_sides,
                      "usb":patch(0,-81,lip,25,2),"top":patch(0,81,lip,25,2)},
        mesh_size_mm=size,mesh_min_size_mm=.16,mesh_curvature_points=16,
        nonlinear=False,
        manufacturing=ManufacturingAssumption("Solid PETG equivalent. No warping, bead gaps, contact redistribution or interlayer failure."))


def screen(root, size, trial, model):
    output = root/(trial+str(size))
    result = model(size,trial).run(output)
    if not result.completed:
        raise RuntimeError(f"Check {output}, {result.status}")
    metrics = result.metrics["question"]
    assert metrics["numerical_evidence_adequate"] and metrics["force_balance_ok"]
    z = {name:-values["min_mm"][2] for name,values in metrics["deformation_mm"].items()}
    limits = {}
    if model is rim:
        obs = metrics["deformation_mm"]
        limits = dict(left_out_mm=-obs["left"]["min_mm"][0],
                      right_out_mm=obs["right"]["max_mm"][0])
    else:
        assert min(z.values())>0
    return dict(trial=trial, size_mm=size, max_down_mm=z, **limits,
                force_balance_relative=metrics["max_force_balance_relative"],
                solver={k:result.provenance[k] for k in ("backend","version","gmsh","cadquery","mesh")})


if __name__=="__main__":
    root = Path(sys.argv[1])
    results = [screen(root,size,trial,question) for trial in ("nominal","missing") for size in (3.2,2.)]
    for row in results:
        # A dropped pair should expose the flexible overhang. Only compare
        # scale to the nominal 1 mm tab overlap. No contact or impact model.
        assert (row["max_down_mm"]["corner"]>1) == (row["trial"]=="missing")
    for trial in ("distributed","rails"):
        for size in (2.,1.8):
            results.append(screen(root,size,trial,rim))
    print(json.dumps(results,indent=2))
