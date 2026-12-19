"""V10 TPU plate, unchanged bed direction."""
import cadquery as cq
from model.pixel_11_pro_xl_case import covered, shell

result = (cq.Assembly(name="covered_case")
          .add(covered.case(), name="case")
          .add(shell.guard(margin=.85,flare=1.50), name="guard",
               loc=cq.Location((0,106-shell.BAR_Y,0))))
