"""Both ends of the TPU shell, in the coordinates used to print the case."""

import cadquery as cq

from model.pixel_grip import jacket as j


def gauge(x, z, width, height, radius, *, top=False):
    # Sweep normal to the short edge, starting at the end of the phone.
    y = (j.shell.H / 2 + 10) if top else -j.shell.H / 2
    shape = cq.Workplane("XZ", origin=(x, y, z)).rect(width, height).extrude(10)
    if radius:
        shape = shape.edges("|Y").fillet(radius)
    return shape.val()


def openings(case):
    # The audio and mic gauges include the width, height and position
    # uncertainties on the phone record. X is reversed on the print bed.
    for x in (-17.5, 17.5):
        d = case.distance(gauge(x, 8, 12.7, 3.60, 0))
        print(f"Lower audio at {x:+g} mm, margin {d:.3f}")
        assert d > 0.60
    d = case.distance(gauge(25, 8, 4.10, 2.90, 0.85, top=True))
    print(f"Top mic margin {d:.3f}")
    assert d > 0.60
    for w, h, r in [(12.35, 6.50, 2.60), (14.0, 8.0, 1.4)]:
        for x, z in [(0, 8), (-0.9, 7.4), (0.9, 7.4)]:
            space = case.distance(gauge(x, z, w, h, r))
            print(f"Plug {w:g} × {h:g}, X {x:+g} Z {z:g}, margin {space:.3f}")
            assert space > 0.39


if __name__ == "__main__":
    openings(j.body().val())
