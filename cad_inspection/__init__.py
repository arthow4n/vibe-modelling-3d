"""Composable CAD inspection recipes; rendering is never product acceptance."""
from .spec import Camera, Anchor, Region, Frame, Section, Label, Arrow, Highlight, View, Inspection, PoseSeries
from .render import render, sheet
from .checks import AssemblyStep, assembly_inspections, pair_inspection, motion_inspection
from .sliced import slice_section

__all__ = ['Camera', 'Anchor', 'Region', 'Frame', 'Section', 'Label', 'Arrow', 'Highlight',
           'View', 'Inspection', 'PoseSeries', 'render', 'sheet', 'pair_inspection', 'motion_inspection',
           'AssemblyStep', 'assembly_inspections', 'slice_section']
