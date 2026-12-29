"""Installed parts in the phone frame. The rear glass is Z=0, camera at +Y.

The inspection STEPs show the closed products. The separate bed files are
the printable jobs. Span includes the estimated size of its two upset ends.
"""
from pathlib import Path

import cadquery as cq

from model.pixel_three import arch, beds, casework as c, hoops

HERE = Path(__file__).parent
TINTS = {"shell": "#314e58", "guard": "#496b73", "shield": "#5c8583",
         "rest": "#416671", "hub": "#436975", "axle": "#8f7357",
         "ring": "#d3d9b8", "roller": "#e6d4a9"}


def phone():
    return c.shift(cq.importers.importStep(str(c.s.PHONE)), -c.s.D)


def case(model, blank=None):
    seat = beds.SEATS[model]
    parts = dict(shell=c.installed(c.frame(seat, trial=False, blank=blank)),
                 shield=c.on_phone(seat,c.skin(seat)),
                 guard=c.shift(c.guard(),c.BACK-c.reference.TRIM_FOOT))
    if seat.rest:
        parts["rest"] = c.on_phone(seat,c.bridge(seat))
    return parts


def swivel(model):
    if model in beds.LOOPS:
        band = beds.LOOPS[model]
        return dict(hub=hoops.hub(band), ring=hoops.band(band), axle=hoops.ax(band))
    inner, outer = arch.arm(True), arch.arm(False)
    return dict(hub=arch.base(), inner=inner, outer=outer,
                inner_l=inner.mirror("YZ"), outer_l=outer.mirror("YZ"),
                roller=arch.barrel(), axle=arch.pin())


def pose(model, parts, *, angle=0, fold=0, slide=None, usb=0, camera=0):
    """Free swivel. Fold in degrees on the hoops. Span strokes in mm."""
    turned = {}
    seat = beds.SEATS[model]
    for name,obj in parts.items():
        if name != "hub":
            if model in beds.LOOPS:
                band = beds.LOOPS[model]
                s = min(band.slide, hoops.travel(min(hoops.limit(),fold))) if slide is None else slide
                if name == "ring":
                    obj = hoops.fold(band,obj,fold,s)
                else:
                    obj = c.xy(obj,0,s)
            else:
                obj = arch.move(obj,name.split("_")[0],usb,camera)
        turned[name] = c.on_phone(seat,c.turn(obj,angle))
    return turned


def installed(model, blank=None, **options):
    kit = cq.Assembly(name=model+"_assembled")
    parts = {**case(model,blank), **pose(model,swivel(model),**options)}
    for name,obj in parts.items():
        kit.add(obj, name=name, color=cq.Color(TINTS.get(name,"#bbccb7")))
    return kit


if __name__ == "__main__":
    blank = c.shell_blank()
    for model in beds.SEATS:
        kit = installed(model,blank)
        kit.export(str(HERE/(model+"_assembled.step")))
