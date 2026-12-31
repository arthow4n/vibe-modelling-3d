"""Look for hard stops under small asymmetric displacements of the study."""
from pathlib import Path
import json
import sys
from model.pixel_harbour import harbour as h


def study():
    # The shoulders are 4.30 round with 0.30 removed from the bottom.
    # This leaves a 4.00 inscribed circle in a transverse section.
    # The roof and the raised floor set the nominal 3.60 throat.
    # Check every sampled position against actual volumes, because this
    # local section alone cannot rule out a tilted escape or deformation.
    tolerances=[]
    for error in (0.,.05,.10,.15,.20):
        tolerances.append(dict(error_per_surface_mm=error,
            shoulder_minus_large_throat_mm=4.-3.6-4*error,
            small_throat_minus_neck_mm=3.6-3.2-4*error))
    a,b,c=h.AXIS
    positions=[]
    for fold in (0.,55.,90.):
        for dx,dy,dz,tilt in [(0,0,.2,0),(0,0,.3,0),(0,0,-.4,0),(0,0,-.5,0),
                (.3,0,0,0),(.8,0,0,0),(0,.3,0,0),(0,-.3,0,0),
                (0,0,0,.4),(0,0,0,.8),(.2,0,.1,.4),(.2,.2,.1,.8)]:
            loop=(h.move(h.loop(),fold,0.).rotate((a,b,c),(a,b+1,c),tilt)
                  .translate((dx,dy,dz)))
            rec=dict(fold_deg=fold,offset_mm=[dx,dy,dz],cock_deg=tilt,
                     back_mm3=loop.intersect(h.back()).Volume(),
                     floor_mm3=loop.intersect(h.floor()).Volume())
            print(rec,flush=True)
            positions.append(rec)
    return dict(local=tolerances,witnesses=positions)


if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(study(),indent=2,allow_nan=False)+"\n")
