"""Alternative builder for disposable copies of the rotary liner, in mm."""
from functools import cache

import cadquery as cq
import rotary_l20_uniform_design as d

from cad_inspection.panels import TiePanel, enclose_panels


def floor(part):
    grid = d.floor_spec(part)
    return TiePanel(plane='XY', centre=(0, 0, d.SKIN+d.CORE/2),
                    width=grid['width']-2*d.LAND, height=grid['depth']-2*d.LAND,
                    thickness=d.CORE, tie=d.TIE, columns=grid['x'], rows=grid['y'])


def wall(part, zone, axis, sign):
    spec = d.wall_spec(part, zone, axis, sign)
    z = (spec['bottom']+spec['top'])/2
    r = spec['radial']
    return TiePanel(plane='YZ' if axis == 'x' else 'XZ',
                    centre=(r, 0, z) if axis == 'x' else (0, r, z),
                    width=spec['span']-2*d.LAND, height=spec['top']-spec['bottom'],
                    thickness=d.CORE, tie=d.TIE, columns=spec['along'],
                    rows=tuple(v-z for v in spec['vertical']))


@cache
def cup(part):
    blank = d.loft(d.outer_rows(part)).cut(d.loft(d.inner_rows(part)))
    if part == 'cap':
        blank = blank.union(d.cap_pads())
    solid, = blank.clean().val().Solids()
    walls = [wall(part, zone, axis, sign)
             for zone in d.wall_zones(part) for axis in ('x', 'y') for sign in (-1, 1)]
    return cq.Workplane(obj=enclose_panels(solid, floor(part), *walls))
