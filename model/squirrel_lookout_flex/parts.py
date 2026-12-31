"""Reopen the delivered beds, ordered from the root to the tip."""
import cadquery as cq

from model.squirrel_lookout_flex.motion import DIR


def components(name):
    parts = cq.importers.importStep(str(DIR/f'{name}.step')).solids().vals()
    if len(parts) != {'body': 1, 'flick_body': 1, 'tail': 4}[name] or any(
            not p.isValid() or len(p.Shells()) != 1 for p in parts):
        raise ValueError(f'Check {name} shells')
    return sorted(parts, key=lambda p: p.BoundingBox().ymin)
