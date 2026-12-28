"""PETG plate, solid. Keep both components flat on their broad faces."""
import cadquery as cq
from model.pixel_pocket import pivot as p

result = (cq.Assembly(name="swivel")
          .add(p.rotor(), name="carrier", loc=cq.Location((-22,0,0)))
          .add(p.ring_on_bed(), name="ring", loc=cq.Location((37,-5,0))))
