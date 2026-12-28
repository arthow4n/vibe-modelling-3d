"""Two PETG parts. Flange down, outer face of ring down.
Cut the axle from 1.75 mm PETG filament after printing."""
import cadquery as cq
from model.pixel_pocket import pivot as p

result = (cq.Assembly(name="swivel")
          .add(p.rotor(), name="carrier", loc=cq.Location((-20, 0, 0)))
          .add(p.ring_on_bed(), name="ring", loc=cq.Location((38, 0, 0))))
