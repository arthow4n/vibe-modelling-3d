"""Tessellate the actual product components once for the browser and checks."""
from pathlib import Path
import json

from cad_inspection.review import compact_surface
from model.pixel_three import assembly as a, beds, casework as c

DEST = Path(__file__).resolve().parents[2] / "docs" / "objects" / "pixel-three.json"


def record():
    blank = c.shell_blank()
    data = {}
    # Reuse the reference phone and trim from the original review.
    for model,seat in beds.SEATS.items():
        parts = {**a.case(model,blank), **a.swivel(model)}
        parts["frame"] = c.on_phone(seat,c.installed(c.frame(seat,trial=True)))
        for key,obj in parts.items():
            if key == "guard" or key.endswith("_l"):
                continue
            if model=="glide" and key=="shield":
                continue
            assert obj.val().isValid() and len(obj.val().Solids())==1
            surf = compact_surface(obj.val(), tolerance=.016, angular=.14)
            name = model+"_"+key
            print(name,len(surf[1])//3, flush=True)
            data[name]=surf
    return data


if __name__ == "__main__":
    DEST.write_text(json.dumps(record(),separators=(",",":"))+"\n")
