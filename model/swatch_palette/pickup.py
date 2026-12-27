"""Run ./evaluate_model.py model/swatch_palette/pickup.py --compare all --summary."""

from dataclasses import replace

import cadquery as cq

from cad_inspection import Camera, Frame, Inspection, PoseSeries, Region, View
from swatch_palette import FRAME, STARTS, result
from pickup_trial import CARD, FINGERS, NAMES, RADII, SHAFTS, TIMES, drive

COLORS = (('rack', '#f1ead8'), ('clay', '#d96345'), ('lake', '#237e81'), ('moss', '#b6be68'))


def capsule(radius, axis):
    # Revolving one stadium avoids seams where the shaft meets the ends.
    length = cq.Vector(*axis).Length
    c = radius*2**-.5
    solid = (cq.Workplane('XZ').moveTo(0, -radius)
             .threePointArc((c, -c), (radius, 0)).lineTo(radius, length)
             .threePointArc((c, length+c), (0, length+radius)).close()
             .revolve(360, (0, 0), (0, 1)).val())
    return solid.moved(cq.Location(cq.Plane((0, 0, 0), normal=axis)))


TIPS = tuple(capsule(r, a) for r, a in zip(RADII, SHAFTS))
DETAIL = View(Camera((-.72, -1, .62)),
              frame=Frame(Region.around((124, 22, 30), (116, 87, 77))),
              colors=COLORS + tuple((name, '#dfab79') for name in FINGERS) + (('desk', '#d2dadb'),))
DESK = cq.Workplane('XY').box(290, 122, 1).translate((124, 20, -.5)).val()


def laid_out():
    kit = cq.Assembly(name='palette').add(result, name='rack')
    for name, x in zip(NAMES, STARTS):
        kit.add(CARD, name=name, loc=cq.Location((x, 0, FRAME.seat)))
    return Inspection(kit, View(Camera((.33, -1, 1.14)), colors=COLORS),
                      'The front openings leave all five steps of each sample clear. '
                      'Press the back of the middle card. Its front comes up to meet the thumb. '
                      'Card references omit engraved labels. Colours illustrate placement only.',
                      title='Swatch palette')


def bare():
    return Inspection(result, View(Camera((-.35, -1, .85))),
                      'The centre of each front opening is deeper to admit a thumb. '
                      'The flat land ends in a straight edge that supports the sample as it turns.',
                      title='One printed part')


def trial(label, *, aim=7., lift=True, friction=.55, rolling=.9):
    view = DETAIL if lift else replace(
        DETAIL, colors=tuple(c for c in DETAIL.colors if c[0] not in ('thumb', 'index')))

    def at(ms):
        row = drive(aim=aim, lift=lift, friction=friction, rolling=rolling)[ms]
        kit = cq.Assembly(name='palette').add(result, name='rack').add(DESK, name='desk')
        for name in NAMES:
            kit.add(CARD, name=name, loc=row['poses'][name])
        for name, tip in zip(FINGERS, TIPS):
            if not lift and name != 'press':
                continue
            kit.add(tip, name=name, loc=row['poses'][name])
        force = row['normal']
        text = (f"Rear press {force['press']:.2f} N. Thumb and index finger "
                f"{force['thumb']:.2f} and {force['index']:.2f} N. "
                f"Lowest corner {row['bottom']:.1f} mm above the desk. "
                "These are simulated normal loads. Only the fingertip guides are driven. "
                f"All cards are loose. Tip friction {friction:g}, rolling resistance length {rolling:g} mm.")
        return Inspection(kit, view, text, title=f"Front edge {row['edge']:+.1f} mm")
    return PoseSeries(at, label, 'ms', tuple(t for t in TIMES if lift or t <= 700), stills=(300,))


inspections = {
    'palette': laid_out,
    'lift': trial('Pick up the middle card'),
    'miss': trial('Press near the centre', aim=24, lift=False),
    'return': trial('Let go', lift=False),
    'slip': trial('Smooth hard tips', friction=.12, rolling=0.),
    'frame': bare,
}
