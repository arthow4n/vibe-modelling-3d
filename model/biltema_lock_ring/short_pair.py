"""Two separate height trials, 8.6 on the left and 8.5 on the right."""

import cadquery as cq

import grip
import grip_85
import grip_86

EDGE_GAP = 12.0
offset = grip.outer + EDGE_GAP / 2
result = cq.Assembly(name="short_trials")
result.add(grip_86.result, name="grip_86", loc=cq.Location((-offset, 0, 0)))
result.add(grip_85.result, name="grip_85", loc=cq.Location((offset, 0, 0)))
