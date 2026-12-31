"""Full fixed-face comparison, using the common placement and load contract."""
import json
from pathlib import Path
from math import degrees, atan

from model.pixel_bridge import seating
from model.pixel_key.seat import ridges
from model.pixel_harbour import harbour as h


def measure():
    parts=dict(plate=h.back(),ring=h.loop(),floor=h.floor(),dummy=h.handset(),rim=h.rim())
    survey=seating.survey(parts,bearing=h.Y,play={"ring":.2})
    result={k:v for k,v in survey.items() if k!='rows'}
    result["base"]=seating.judge(survey)
    xy=seating.land(parts["plate"],h.TOP)
    result["ridges"]=ridges(xy)
    result["extra_discs"]=[]
    for d in (40,56):
        for y in (-10,-15,-20):
            for x in (-5,0,5):
                face=seating.Face(d,0,x,y,0)
                _,margin=seating.contact(xy,face)
                result["extra_discs"].append(dict(name=face.label,margin=margin))
    # A continuous 0.20 mm transverse ridge about Y=5. The tilted circular
    # face centred there rests on the rising or falling plane. Credit only
    # actual fixed material under the offset load and on either side in X.
    from cadquery import Vertex
    for x in (-10.,0.,10.):
        for y in (-1.,1.,5.,9.,11.):
            assert h.back().distance(Vertex.makeVertex(x,y,h.TOP))<1e-6
    result["crest"]=dict(radius_mm=20.,centre_y_mm=5.,load_y_mm=[1.,9.],
                         tilt_deg=degrees(atan(.2/20)),height_mm=.2)
    return result


if __name__=="__main__":
    print(json.dumps(measure(),allow_nan=False,indent=2))
