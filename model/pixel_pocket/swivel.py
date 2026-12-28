"""One PETG plate and one 58 mm length of straight 1.75 mm PETG filament."""
import cadquery as cq
from model.pixel_pocket import pivot as p

result = (cq.Assembly(name="swivel")
          .add(p.rotor(), name="carrier", loc=cq.Location((-20, 0, 0)))
          .add(p.ring_on_bed(), name="ring", loc=cq.Location((38, 0, 0)))
          .add(p.rocker_on_bed(), name="rocker", loc=cq.Location((38, -44, 0)))
          .add(p.foot(), name="fulcrum", loc=cq.Location((38, 32, 0))))
