"""Physical envelope, oblique projection and material above the reference back."""
from math import hypot, radians, tan
import json
from pathlib import Path
import sys
import cadquery as cq
from model.pixel_harbour import harbour as h


def study():
    parts=h.fitted()
    region=h.box(-46.,46.,-86.,86.,3.4,36.).val()
    volume={n:p.intersect(region).Volume() for n,p in parts.items()
            if n not in ("rim","phone")}
    # Hoop blank between the chord and far edge. The two outboard
    # shoulders live in a separate, shallower bounding box. Take the
    # farther corner of either box. A sphere around the fold axis
    # midpoint remains valid through any fold.
    radius=max(hypot(16.30,28.55,3.10),hypot(22.70,2.15,2.60))
    lenses={}
    for name,x,r,field in (("wide",-23.,3.9,82.),("ultra",-7.4,6.3,123.)):
        slope=tan(radians(field/2))
        separation=hypot(x,55.5-h.Y)
        hoop=abs(h.AXIS[1]-h.Y)+radius*hypot(1.,slope)+(h.AXIS[2]-3.4)*slope
        rays=cq.Solid.makeCone(r+1.2,r+1.2+55*slope,55,(x,55.5,3.4))
        lenses[name]=dict(swept_mm=(separation-r-1.2-hoop)/hypot(1.,slope),
            fixed_mm={k:parts[k].distance(rays) for k in ("back","floor","rim")})
    # Hold the reference gauge normal to the folded loop. Transform both
    # objects to upright before testing all the surrounding parts.
    gaps={}
    for diameter in (22.,23.,24.):
        rod=cq.Solid.makeCylinder(diameter/2,36.,(0.,h.Y-3.85,-11.))
        upright=h.move(rod,90.,0.)
        gaps[str(int(diameter))]={k:upright.intersect(h.move(p,90.,0.) if k=="loop" else p).Volume()
                                  for k,p in parts.items()}
    keys=[]
    for y in (35.05,21.35,10.75):
        v=cq.Vertex.makeVertex(-38.75,y,-3.80)
        keys.append(dict(y_mm=y,nominal_gap_mm=parts["rim"].distance(v)))
    return dict(added_mm3=volume,thickness_mm=h.TOP-parts["rim"].BoundingBox().zmin,
                tall_camera_lip_mm=h.TOP-4.6,screen_mm=-8.5-parts["rim"].BoundingBox().zmin,
                lenses=lenses,pivot_bound_mm=radius,keys=keys,upright_overlap_mm3=gaps)


if __name__=="__main__":
    Path(sys.argv[1]).write_text(json.dumps(study(),indent=2,allow_nan=False)+"\n")
