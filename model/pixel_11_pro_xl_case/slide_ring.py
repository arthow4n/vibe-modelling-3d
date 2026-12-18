"""V5 PETG. The moving frame and rotor must stay concentric on the bed."""
import cadquery as cq
from model.pixel_11_pro_xl_case import dock

result = (cq.Assembly(name="slide_ring")
          .add(dock.receiver(),name="receiver",loc=cq.Location((-34,0,2.8)))
          .add(dock.frame(),name="frame",loc=cq.Location((40,0,0)))
          .add(dock.rotor(),name="rotor",loc=cq.Location((40,0,0))))
