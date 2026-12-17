"""Reconstruct the seated assembly from both exported beds for V3 acceptance."""
from pathlib import Path
from functools import cache

import cadquery as cq
from model.pixel_11_pro_xl_case import grip, shell

ROOT = Path(__file__).parent


@cache
def delivered():
    def plate(name, key):
        parts = cq.importers.importStep(str(ROOT/(name+".step"))).solids().vals()
        assert len(parts) == 2 and all(s.isValid() for s in parts), name
        return sorted(parts, key=key)

    case, guard = plate("pixel_11_pro_xl_case", lambda s: s.Center().y)
    disc, loop = plate("ring", lambda s: s.Center().x)
    return {
        "case": case.rotate((0, 0, 0), (0, 1, 0), 180),
        "guard": guard.translate((0, shell.BAR_Y-106, -shell.GUARD_SEAT-shell.FOOT)),
        "carrier": disc.translate((24, 0, grip.Z0)),
        "hoop": loop.translate((-37, 15.8, grip.AXIS-grip.BOTTOM)),
    }
