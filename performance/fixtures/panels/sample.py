"""Alternative construction order for the 34 mm qualification pair."""
import cadquery as cq
import uniform_l20_design as d
from cad_inspection.panels import TiePanel, enclose_panels


def floor(width):
    offsets = d.centres(width, end_margin=d.LAND)
    return TiePanel(plane='XY', centre=(0, 0, d.SKIN+d.CORE/2),
                    width=width-2*d.LAND, height=width-2*d.LAND,
                    thickness=d.CORE, tie=d.TIE, columns=offsets, rows=offsets)


def finish(blank, size, *walls):
    solid, = blank.val().Solids()
    p = cq.Workplane(obj=enclose_panels(solid, floor(size), *walls))
    return p.union(d.label_backing(size, d.TOTAL)).cut(d.label_cut('L20', size, .2)).clean()


def cup():
    p = d.block(d.SIZE, d.SIZE, d.SIZE).cut(d.block(d.CLEAR, d.CLEAR, d.SIZE, z=d.TOTAL))
    p = p.cut(d.block(d.POCKET, d.POCKET, d.TOTAL+1, z=d.SIZE-d.TOTAL))
    lo, hi = d.SKIN, d.SIZE-d.TOTAL-d.RIM_CAP
    z = (lo+hi)/2
    r = d.SIZE/2-d.SKIN-d.CORE/2
    walls = [TiePanel(plane=plane, centre=centre, width=d.SIZE-2*d.LAND, height=hi-lo,
                      thickness=d.CORE, tie=d.TIE, columns=d.centres(d.SIZE, end_margin=d.LAND),
                      rows=d.centres(hi-lo, end_margin=1.))
             for side in (-r, r)
             for plane, centre in [('YZ', (side, 0, z)), ('XZ', (0, side, z))]]
    return finish(p, d.SIZE, *walls)


def pad_print():
    return finish(d.block(d.PAD_SIZE, d.PAD_SIZE, d.TOTAL), d.PAD_SIZE)
