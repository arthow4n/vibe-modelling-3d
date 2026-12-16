"""Two independent prints. Plain Ø16 bore and unchanged three-strip grip."""

import cadquery as cq

import biltema_lock_ring as plain
import grip

EDGE_GAP = 12.0  # Allow for two 5 mm brims.
pitch = plain.outer + grip.outer + EDGE_GAP
result = cq.Assembly(name="comparison")
result.add(plain.result, name="plain", loc=cq.Location((-pitch / 2, 0, 0)))
result.add(grip.result, name="grip", loc=cq.Location((pitch / 2, 0, 0)))
