"""Three PETG parts. Flange down, hoop face down, key on its base."""
import cadquery as cq
from model.pixel_pocket import pivot as p

result = (cq.Assembly(name="swivel")
          .add(p.rotor(), name="carrier", loc=cq.Location((-22,0,0)))
          .add(p.ring_on_bed(), name="ring", loc=cq.Location((37,18,0)))
          .add(p.shoe(), name="shoe", loc=cq.Location((37,-23,0))))
