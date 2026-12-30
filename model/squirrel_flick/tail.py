"""Keep the four captive solids in place as one PETG print."""
import cadquery as cq

from model.squirrel_flick.brush import brush

result = cq.Compound.makeCompound(brush())
