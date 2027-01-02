"""Static freeboard of a flat, guided circular foam level indicator."""
from math import pi

from execution.experiment import Control, Experiment, Limit, Span
from product_verification import Status


def level(blank, *, marker_g, bath_g_cm3, foam_kg_m3, thickness_mm, cut_mm):
    area = pi*((blank['diameter_mm'] + cut_mm)/2)**2
    mass_g = marker_g + foam_kg_m3 * area * thickness_mm / 1e6
    draft_mm = 1000*mass_g / (bath_g_cm3 * area)
    return {'freeboard': thickness_mm - draft_mm}


nominal = dict(marker_g=10.5, bath_g_cm3=1.025, foam_kg_m3=72.5, thickness_mm=12, cut_mm=0)
initial = {'diameter_mm': 44}
experiment = Experiment(
    question='Will the top of the marker stay 3 mm above the bath?',
    action='Lower a loaded disc along a free guide and let it settle.',
    assumptions='Level cylinder. No guide reaction, wetting, absorption or waves.',
    mode='calculation', design={'diameter_mm': (44,)},
    vary=dict(marker_g=Span(9, 12), bath_g_cm3=Span(.99, 1.06), foam_kg_m3=Span(55, 90),
              thickness_mm=Span(11.5, 12.5), cut_mm=Span(-.5, .5)),
    measure=level, nominal=nominal, limits={'freeboard': Limit('mm', minimum=3, parts=('disc', 'bath'))},
    controls=(Control('Unloaded, half-density disc floats half out', Status.PASS, initial,
                      dict(nominal, marker_g=0, bath_g_cm3=1, foam_kg_m3=500)),
              Control('Unloaded, neutral density gives no freeboard', Status.FAIL, initial,
                      dict(nominal, marker_g=0, bath_g_cm3=1, foam_kg_m3=1000))))
