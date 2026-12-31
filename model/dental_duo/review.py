"""Generate the orbit meshes from the same shapes used in the assembly and beds."""
import json
from pathlib import Path

from model.dental_duo import contents, design, fit

DESTINATION = Path(__file__).resolve().parents[2]/'docs/objects/dental-duo.json'


def mesh(shape):
    points, faces = shape.tessellate(.06, .16)
    return [[round(x*100) for p in points for x in p.toTuple()],
            [i for triangle in faces for i in triangle]]


def data():
    library = {name: mesh(shape) for name, shape in contents.display_parts().items()}
    for variant, components in design.PARTS.items():
        for name in components:
            library[variant+'_'+name] = mesh(design.body(variant, name))
    handle, head = contents.brush_gauge(30)
    library.update(shaft=mesh(handle), block=mesh(head),
                   short=mesh(contents.tube_gauge(160)), large=mesh(contents.tube_gauge(200)))
    # Geometry is integer hundredths. Keep the sampled displacement on a
    # separate curve so it cannot be confused with a part to print.
    return dict(meshes=library, spread=[round(fit.opening(27., i/4.), 5) for i in range(65)])


if __name__ == '__main__':
    DESTINATION.write_text(json.dumps(data(), separators=(',', ':'))+'\n')
