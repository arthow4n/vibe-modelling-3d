"""Compare late edits to one CadQuery shape inside an ordinary evaluation."""
from collections.abc import Mapping
from functools import partial

import cadquery as cq

from .spec import safe_name


def feature_inspections(blank, finish, inspect, *, choices, selected):
    """Return the selected result and lazy inspection factories.

    blank() builds the exact common shape. finish(shape, value) applies one
    choice and owns the part-specific checks. inspect(shape, value) receives
    the complete edited shape and returns an Inspection or CheckedInspection.
    Use immutable choice values and keep other inputs fixed for the study.
    """
    if not isinstance(choices, Mapping) or not choices:
        raise ValueError('Supply named feature choices')
    values = {safe_name(name): value for name, value in choices.items()}
    if safe_name(selected) not in values:
        raise ValueError(f'Unknown selected feature: {selected}')
    if not all(callable(f) for f in (blank, finish, inspect)):
        raise TypeError('Expected blank, finish and inspect functions')

    def checked(shape):
        if not isinstance(shape, cq.Shape) or shape.isNull() or not shape.isValid():
            raise ValueError('Expected a valid CadQuery shape')
        return shape

    stock = checked(blank())
    # Preserve an untouched branch before even the selected boolean can
    # change tolerances or triangulation. Export the original construction.
    template = stock.copy(mesh=False) if len(values) > 1 else None
    result = checked(finish(stock, values[selected]))

    def look(name):
        value = values[name]
        if name == selected:
            part = result.copy(mesh=False)
        else:
            part = checked(finish(template.copy(mesh=False), value))
        return inspect(part, value)

    return result, {name: partial(look, name) for name in values}
