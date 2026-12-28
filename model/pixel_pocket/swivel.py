"""PETG carrier, ring and rocker. Cut both pins from 1.75 mm PETG filament."""
import cadquery as cq
from model.pixel_pocket import pivot as p

result = (cq.Assembly(name="swivel")
          .add(p.rotor(), name="carrier", loc=cq.Location((-20, 0, 0)))
          .add(p.ring_on_bed(), name="ring", loc=cq.Location((38, 0, 0)))
          .add(p.rocker_on_bed(), name="rocker", loc=cq.Location((38, -44, 0))))
