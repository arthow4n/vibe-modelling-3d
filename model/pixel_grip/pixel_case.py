"""TPU shell and camera trim. Use the PETG plate for the insert and grip."""

import cadquery as cq

from model.pixel_grip import jacket as j

result = (
    cq.Assembly(name="pixel_case")
    .add(j.body(), name="case")
    .add(j.guard(), name="guard", loc=cq.Location((0, 106 - j.shell.BAR_Y, 0)))
)
