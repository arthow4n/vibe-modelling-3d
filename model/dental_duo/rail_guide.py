"""Assemble rail, its closure check and grip section. Inspection only."""
import cadquery as cq
from model.dental_duo.guides import group, inspections_for

result = cq.Assembly(name='rail')
for key, part in group('rail', trial=False).items():
    result.add(part, name=key)
inspections = inspections_for('rail')
