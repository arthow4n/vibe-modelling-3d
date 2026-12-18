"""V6 TPU plate, unchanged bed direction."""
import cadquery as cq
from model.pixel_11_pro_xl_case import keyway, shell

result = (cq.Assembly(name="key_case")
          .add(keyway.body(), name="case")
          .add(shell.guard(margin=.85,flare=1.50), name="guard",
               loc=cq.Location((0,106-shell.BAR_Y,0))))
