"""TPU plate. Both parts rest on broad flat faces."""
import cadquery as cq
from model.pixel_11_pro_xl_case import shell

result = (cq.Assembly(name="flex").add(shell.build(), name="case")
          .add(shell.guard(), name="guard", loc=cq.Location((0, 106-shell.BAR_Y, 0))))
