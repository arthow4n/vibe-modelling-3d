"""V7 TPU plate, unchanged bed direction."""
import cadquery as cq
from model.pixel_11_pro_xl_case import indexed, shell

result = (cq.Assembly(name="indexed_case")
          .add(indexed.body(), name="case")
          .add(shell.guard(margin=.85,flare=1.50), name="guard",
               loc=cq.Location((0,106-shell.BAR_Y,0))))
