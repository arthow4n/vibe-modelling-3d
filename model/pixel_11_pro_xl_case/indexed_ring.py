"""Print as grouped, including all running gaps."""
import cadquery as cq
from model.pixel_11_pro_xl_case import indexed

result = (cq.Assembly(name="indexed_ring").add(indexed.selector(),name="selector")
          .add(indexed.rotor(),name="rotor"))
