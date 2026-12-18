"""Print as grouped, including all running gaps."""
import cadquery as cq
from model.pixel_11_pro_xl_case import keyway

result = (cq.Assembly(name="key_ring").add(keyway.selector(),name="selector")
          .add(keyway.rotor(),name="rotor"))
