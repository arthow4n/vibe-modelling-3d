"""Full-scale top locator with key rail, separate bottom strip and camera insert."""
import cadquery as cq
from model.pixel_11_pro_xl_case import shell

case = shell.build()
top = cq.Workplane("XY", origin=(0, 66, 7)).box(90, 60, 18)
rail = cq.Workplane("XY", origin=(39, 15, 7)).box(13, 52, 18)
bottom = cq.Workplane("XY", origin=(0, -81, 7)).box(58, 16, 18)
result = (cq.Assembly(name="trial")
          .add(case.intersect(top.union(rail)), name="key_and_camera")
          .add(case.intersect(bottom), name="ports", loc=cq.Location((-6, 69, 0)))
          .add(shell.guard(), name="guard", loc=cq.Location((0, 106-shell.BAR_Y, 0))))
