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
        "USB": (-4.5, 4.5, -80.75, -80.75, 3, 6),
        "speaker": (-22.5, -12.5, -80.75, -80.75, 3.5, 5.5),
        "bottom mic": (12.5, 22.5, -80.75, -80.75, 3.5, 5.5),
        "top mic": (-25.65, -24.35, 80.75, 80.75, 3.85, 5.15),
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

    # Invert the specified bed poses independently. Compare all material in
    # each 20 mm band so mirrored openings or missing camera segments fail.
    for end, sign in (("top", 1), ("bottom", -1)):
        piece = cq.importers.importStep(str(Path(__file__).with_name(f"{end}_coupon.step")))
        assert piece.size() == 1 and piece.val().isValid() and len(piece.val().Solids()) == 1
        assert_allclose(bounds(piece.val()), (-38.25, 38.25, -8.25 if sign == 1 else -4.25,
                                              4.25, 0, 20), atol=0.001, rtol=0)
        placed = (piece.rotate((0, 0, 0), (1, 0, 0), -90 * sign)
                  .translate((0, sign * 61.35, 4.25)))
        crop = part.intersect(cq.Workplane("XY", origin=(0, sign * 71.35, 0))
                              .box(100, 20, 40))
        for a, b in ((placed, crop), (crop, placed)):
            extra = sum(s.Volume() for s in a.cut(b).solids().vals())
            assert_allclose(extra, 0, atol=0.001, rtol=0, err_msg=end)
            print(end, "unmatched mm^3", extra)


if __name__ == "__main__":
    check()
