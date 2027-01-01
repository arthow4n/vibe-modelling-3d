"""Sprig socket allowances. Scratch sections only. The original study remains denied."""
import sys

import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from cad_inspection.features import feature_inspections

# Sprig's builders import siblings relative to the body entry point.
from model import squirrel_sprig
sys.path.insert(0, next(iter(squirrel_sprig.__path__)))
try:
    import brush
    import face
    import retention as r
    import skin
finally:
    sys.path.pop(0)


def blank():
    floor = cq.Solid.makeBox(160, 160, 20, (-80, -80, -20))
    trimmed = skin.blank().cut(floor)
    base, = [f for f in trimmed.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z) < 1e-5]
    pad = cq.Solid.extrudeLinear(base.outerWire(), base.innerWires(), (0, 0, -brush.SOLE))
    return face.details(trimmed.fuse(pad))


def finish(body, room):
    plane = cq.Plane(tuple(brush.BASE), (0, 1, 0), tuple(brush.DIRECTION))
    outline = [(brush.BED-h, t) for t, h in brush.KEY]
    tool = (cq.Workplane(plane).polyline(outline).close()
            .offset2D(room, kind='intersection').extrude(34).val())
    if body is None:
        return tool.translate((0, 0, brush.SOLE))
    cut = body.cut(tool).translate((0, 0, brush.SOLE))
    if not cut.isValid() or len(cut.Solids()) != 1:
        raise ValueError('The seat and face must leave one valid solid')
    return cut.Solids()[0]


def inspect(part, room, *, local=False):
    bounds, _ = r.envelope(room)
    if not local:
        overlap = part.intersect(r.prism(.001, r.DEPTH, room-.001))
        if not overlap.isValid() or overlap.Solids():
            raise ValueError('Blocked guide')
    status = 'Bound holds' if bounds['angle_bounded'] else 'Angle unproven'
    centre = tuple(r.ROOT + r.DIRECTION*10)
    normal = tuple(r.DIRECTION)
    gauge = r.prism(.85, brush.GUIDE, 0.)
    scene = cq.Assembly(name='guide').add(part, name='socket').add(gauge, name='key')
    view = View(Camera(normal, tuple(r.N)), Frame(Region.around(centre, (17., 18., 17.)), margin_mm=.4),
                Section(centre, normal, 'planar'), colors=(('socket', '#106459'), ('key', '#d05a23')))
    title = 'Tool only' if local else 'Complete body'
    note = f"{status}. Norm {bounds['norm_bound']:.6f} vs sin(7°) {bounds['sine_limit']:.6f}."
    return Inspection(scene, view, note, f'{title} · allowance {room:.2f} mm')


result, inspections = feature_inspections(
    blank, finish, inspect, choices={'wide': .35, 'narrow': .20, 'current': brush.ROOM},
    selected='current')
