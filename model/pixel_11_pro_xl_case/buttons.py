"""Matched full-height button rails. Left V4, right split rocker with ID notch."""
import cadquery as cq
from model.pixel_11_pro_xl_case import port_support, shell

window = cq.Workplane("XY", origin=(36, 15, 7)).box(12, 56, 18)
mark = cq.Workplane("XY", origin=(30, -9, 0)).circle(1.6).extrude(5)
result = (cq.Assembly(name="keys")
          .add(shell.build().intersect(window), name="original", loc=cq.Location((-46, -15, 0)))
          .add(port_support.candidate().intersect(window).cut(mark),
               name="split", loc=cq.Location((-24, -15, 0))))
