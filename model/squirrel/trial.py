"""The complete post and track at their print heights. Print the two pieces together."""
import cadquery as cq

from model.squirrel.lock import trial_parts


def plate():
    base, tail = trial_parts()
    return cq.Compound.makeCompound([base, tail.translate((33, 0, 0))])


result = plate()
