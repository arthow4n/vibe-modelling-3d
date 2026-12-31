"""Keep the four captive parts together on this one bed."""
import cadquery as cq

from model.squirrel_lookout_flex.brush import tail

result = cq.Compound.makeCompound(tail())
