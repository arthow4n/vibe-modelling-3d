"""Cove lid stop heights. Scratch sections only. The original case remains denied."""
import cadquery as cq

from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from cad_inspection.features import feature_inspections
from model.dental_duo import checks, contents, design as d


def blank():
    return d.cove_lid(stops=False).val()


def finish(lid, height):
    pads = [d.rounded(x-7., x+7., d.BRUSH_Y-6., d.BRUSH_Y+6., height,
                      50.-d.FLOOR+.4, [4.5]*4).edges('<Z').fillet(.8) for x in d.CLIPS]
    if lid is None:
        return cq.Compound.makeCompound([pad.val() for pad in pads])
    covered = d.joined(cq.Workplane(obj=lid), *pads).clean().val()
    if len(covered.Solids()) != 1:
        raise ValueError('Disconnected stop')
    return covered


def inspect(part, height, *, local=False):
    gauge = contents.brush_gauge(30.)[0]
    room = height - gauge.BoundingBox().zmax
    hit = part.intersect(gauge)
    if not hit.isValid():
        raise ValueError('Invalid gauge intersection')
    volume = abs(hit.Volume())
    status = 'Blocked' if room <= 0 or volume > checks.EPS else 'Check full travel'
    centre = (d.CLIPS[0], d.BRUSH_Y, 43.)
    normal = (1., 0., 0.)
    scene = cq.Assembly(name='stop').add(part, name='stops').add(gauge, name='handle')
    view = View(Camera(normal), Frame(Region.around(centre, (1., 18., 10.)), margin_mm=.4),
                Section(centre, normal, 'planar'), colors=(('stops', '#106459'), ('handle', '#d05a23')))
    title = 'Pads only' if local else 'Complete lid'
    return Inspection(scene, view, f'{status}. Gap {room:+.3f} mm. Overlap {volume:.3f} mm³.',
                      f'{title} · stop at {height:g} mm')


result, inspections = feature_inspections(
    blank, finish, inspect, choices={'low': 41.6, 'middle': 42.2, 'current': d.STOP_Z},
    selected='current')
