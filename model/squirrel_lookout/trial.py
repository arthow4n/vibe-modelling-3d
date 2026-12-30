"""Two independent cuts of the actual mating parts, separated on one bed."""
import cadquery as cq

from model.squirrel_lookout.haunch import trial_parts


saddle, tab = trial_parts()
result = cq.Compound.makeCompound([saddle.translate((-39, 0, 0)), tab])
