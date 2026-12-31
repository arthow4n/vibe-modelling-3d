"""Assemble cove, its closure check and grip section. Inspection only."""
import cadquery as cq
from model.dental_duo.guides import group, inspections_for

result = cq.Assembly(name='cove')
for key, part in group('cove', trial=False).items():
    result.add(part, name=key)
inspections = inspections_for('cove')
