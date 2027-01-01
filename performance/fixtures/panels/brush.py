"""One necessary length condition and a full solid counterexample in mm."""
import json
from pathlib import Path

import cadquery as cq
import rotary_l20_uniform_design as d


length = d.CAP_TOP - d.FLOOR_TOTAL - d.BODY_BOTTOM - d.FLOOR_TOTAL
if __name__ == '__main__':
    print(json.dumps(dict(clear_mm=length, reject=length < 255.)))
elif __name__ == '__cqgi__':
    result = d.layout()
    brush = cq.Solid.makeCylinder(15, 255, (0, 0, d.BODY_BOTTOM+d.FLOOR_TOTAL))
    hits = {}
    for part in ('body', 'cap'):
        hit = d.installed(part).val().intersect(brush)
        assert hit.isValid()
        hits[part] = hit.Volume()
    Path('contact.json').write_text(json.dumps(dict(clear_mm=length, overlap_mm3=hits)))
