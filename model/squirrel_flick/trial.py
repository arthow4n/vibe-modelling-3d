"""Keep the loose receiver separate and the two pieces of the brush captive."""
import cadquery as cq

from model.squirrel_flick.sample import sample

result = cq.Compound.makeCompound(sample())
