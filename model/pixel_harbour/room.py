"""Can an upright loop admit a straight finger above the actual fixed back?"""
from pathlib import Path
import json
import sys
import cadquery as cq
from model.pixel_harbour import harbour as h


def study():
    # +/- 18 mm along the finger. The fixed face resumes 9.25 mm past
    # the pivot towards the camera. Positive angle descends that way.
    loop=h.move(h.loop(),90,0)
    cases=[]
    for d,up,angles in [(18,0,(0,)),(20,0,(0,)),(22,0,(0,)),(22,.90,(-12,0,12)),
                        (23,0,(0,)),(23,.45,(-24,-12,-6,0,6,12,24)),(23,1.3,(0,)),
                        (24,0,(0,)),(24,1.8,(0,))]:
        y,z=h.AXIS[1],h.AXIS[2]+h.AXIS[1]-(h.Y-3.85)+up
        axis=cq.Solid.makeCylinder(d/2,36.,(0.,y-18.,z),(0.,1.,0.))
        for angle in angles:
            rod=axis.rotate((0.,y,z),(1.,y,z),-angle)
            rec=dict(diameter_mm=d,raise_mm=up,degrees=angle,
                     loop_mm3=rod.intersect(loop).Volume(),
                     back_mm3=rod.intersect(h.back()).Volume(),
                     floor_mm3=rod.intersect(h.floor()).Volume())
            print(rec,flush=True)
            cases.append(rec)
    return cases


if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(study(),indent=2,allow_nan=False)+"\n")
