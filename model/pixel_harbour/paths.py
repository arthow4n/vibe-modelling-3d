"""Audit the two retained jobs for the rejected case. Widths are commands."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np

from cad_inspection.exchange import compare
from model.pixel_arc.paths import covers, margin, strips
from model.pixel_grip.paths import collect
from scipy.spatial import cKDTree
from model.pixel_three.retention_paths import nodes
from model.pixel_three.steel_paths import distances

ROOT = Path("model/pixel_harbour")


def start_evidence(layers):
    """Same footprint test as retention_paths.starts. Keep failures visible."""
    observations=[]
    previous=None
    for level in sorted(layers):
        rows=layers[level]
        now=np.array([[a,b,c,d,w/2] for a,b,c,d,z,w,t in rows])
        if previous is not None:
            indices=np.flatnonzero(np.r_[True,np.linalg.norm(now[1:,:2]-now[:-1,2:4],axis=1)>.001])
            first=now[indices][:,[0,1,0,1,4]]
            samples,parent=nodes(previous)
            nearby=cKDTree(first[:,:2]).sparse_distance_matrix(cKDTree(samples),3.,output_type="coo_matrix")
            delta=distances(first[nearby.row],previous[parent[nearby.col]])
            best=np.full(len(first),-np.inf)
            np.maximum.at(best,nearby.row,-delta)
            assert np.isfinite(best).all()
            observations.extend((float(value),rows[i]) for value,i in zip(best,indices,strict=True))
        previous=now
    worst,line=min(observations)
    return dict(chain_starts=len(observations),least_start_overlap_mm=round(worst,7),
                misses=sum(v<=0 for v,_ in observations),weakest_line=line)


def necks(layers):
    # Ring's own origin on the PETG bed is (43,-34). The chord lies
    # another 10.4 towards +Y. The bottom of each neck rests on the bed.
    sections=[]
    for dx in (12.,14.,16.,18.,19.5,21.4):
        for sign in (-1,1):
            x=43+sign*dx
            rows=[(n,b-a) for n,a,b in strips(layers,x,-23.6,-4,4) if a<=0<=b]
            middle=[w for n,w in rows if 4<=n<=10]
            sections.append(dict(x_mm=x,centre_layers=[n for n,_ in rows],
                                 central_width_mm=round(min(middle),4) if len(middle)==7 else 0))
    roofs=[]
    for x in (-19.,19.):
        # Flip the back into its bed pose about X. Keep a section just
        # inside the step with radius 21.65 and one outside it.
        for y in (8.,12.):
            roofs.append(dict(x_mm=x,y_mm=y,layers=sorted(covers(layers,-34+x,35-y))))
    face=[len(covers(layers,-34+x,-y)) for x in (-27.,0.,27.) for y in (0.,12.,27.)]
    return dict(necks=sections,roofs=roofs,land_counts=face)


def keys(layers):
    data=[]
    for y in (6.,15.95,28.):
        widths=[(n,b-a) for n,a,b in strips(layers,-y,-39.74,-2.,2.,across=True)
                if a<0<b and 38<=n<=64]
        data.append(dict(y_mm=y,layers=len(widths),
                         min_width_mm=round(min([w for n,w in widths],default=0),4)))
    return dict(key_web=data)


def audit(job,reports):
    d=json.loads((reports/(job+".json")).read_text())
    run=d["slice"]
    kept=Path(run["kept_run_directory"])
    assert d["ok"] and run["ok"] and run["placement"]=="center"
    match=compare(ROOT/(job+".step"),mm=.005,fraction=.001,
                  sliced_sha256=run["input_sha256"],slice_run=kept)
    assert match["orca"]["cad"]["source_sha256"]==sha256((ROOT/(job+".py")).read_bytes()).hexdigest()
    layers,x,y=collect(kept)
    assert set(layers)==set(range(1,max(layers)+1))
    commands=dict(layers=max(layers),edge_mm=float(margin(layers,x,y)),**start_evidence(layers))
    commands.update(necks(layers) if job=="rigid" else keys(layers))
    print(job,json.dumps(commands),flush=True)
    effective=run["effective_settings"]
    match.update(commands=commands,settings={k:effective[k] for k in (
        "printer_model","nozzle_diameter","layer_height","filament_type","filament_settings_id",
        "wall_loops","sparse_infill_density")})
    return match


if __name__=="__main__":
    reports=Path(sys.argv[1])
    record={job:audit(job,reports) for job in ("rigid","soft")}
    (reports/"jobs.json").write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")
