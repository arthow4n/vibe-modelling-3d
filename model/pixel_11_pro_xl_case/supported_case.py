"""V4S TPU plate with three clip-out lower inserts and pointed upper mic."""
import cadquery as cq
from model.pixel_11_pro_xl_case import port_support, shell

result = (cq.Assembly(name="supported")
          .add(port_support.supported(), name="case")
          .add(shell.guard(), name="guard", loc=cq.Location((0, 106-shell.BAR_Y, 0))))
