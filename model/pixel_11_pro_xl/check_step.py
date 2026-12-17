"""Regression targets for the delivered XL revision, independent of builder inputs."""
from pathlib import Path

import cadquery as cq
from numpy.testing import assert_allclose


def bounds(shape):
    b = shape.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def check():
    part = cq.importers.importStep(str(Path(__file__).with_name("pixel_11_pro_xl.step")))
    assert part.size() == 1 and part.val().isValid() and len(part.val().Solids()) == 1
    # Match the full extent of individual planar faces, including the recess floors.
    planes = [bounds(face) for face in part.faces("%PLANE").vals()]
    targets = {
        "island": (-34.75, 34.75, 43.15, 67.75, 12.5, 12.5),
        "power": (-38.75, -38.75, 22.85, 35.05, 2.95, 6.45),
        "volume": (-38.75, -38.75, -5.25, 16.05, 2.95, 6.45),
        "USB": (-6.95, 1.95, -81.05, -81.05, 2.85, 5.65),
        "speaker": (-25.4, -15.6, -81.05, -81.05, 3.25, 5.25),
        "bottom mic": (10.6, 20.4, -81.05, -81.05, 3.25, 5.25),
        "top mic": (-18.35, -17.05, 81.05, 81.05, 3.6, 4.9),
        "back": (-36.75, 36.75, -79.85, 79.85, 8.5, 8.5),
        "right rail": (38.25, 38.25, -68.85, 68.85, 1.5, 7),
    }
    # 1 micron checks exchange precision only.
    assert_allclose(bounds(part.val()), (-38.75, 38.25, -81.35, 81.35, 0, 12.5),
                    atol=0.001, rtol=0)
    for name, target in targets.items():
        nearest = min(planes, key=lambda p: sum(abs(a-b) for a, b in zip(p, target)))
        assert_allclose(nearest, target, atol=0.001, rtol=0, err_msg=name)
        print(name, nearest)


if __name__ == "__main__":
    check()
