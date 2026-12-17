"""Nominal seated fit only. The installed STEP and the export share a bed frame."""
import cadquery as cq
from model.pixel_11_pro_xl_case import pixel_11_pro_xl_case as case


def check():
    scene = case.installed()
    shell, phone = (scene.objects[name].obj.val() for name in ("TPU", "Pixel"))
    assert shell.intersect(phone).Volume() < 1e-6
    assert shell.intersect(phone.translate((0, 0, -.1))).Volume() > 500  # back stop
    assert shell.intersect(phone.translate((0, 0, 1))).Volume() > 1  # lip catches
    for side in (-1, 1):
        for x, y in ((38.1 * side, -30), (10, 81.2 * side)):
            assert shell.isInside((x, y, case.GLASS + 1))
        assert not shell.isInside((37.2 * side, 0, case.GLASS + .6))
    assert phone.isInside((0, 0, case.GLASS - .01))
    assert not phone.isInside((0, 0, case.GLASS + .01))
    # A full 1.5 mm parallel offset of the island clears at the back skin.
    island = (cq.Workplane("XY", origin=(0, 55.45, -3))
              .slot2D(72.5, 27.6).extrude(4.5).val())
    assert shell.intersect(island).Volume() < 1e-6
    assert phone.isInside((34.7, 55.45, -2.5))
    for x, sign, w, h in ((0, -1, 12, 6), (-17.5, -1, 11, 3),
                           (17.5, -1, 11, 3), (25, 1, 3, 2)):
        # Empty mouth, then material behind the 0.6 deep STEP mark.
        assert not phone.isInside((x, sign * 81, 5.4))
        assert phone.isInside((x, sign * 80.6, 5.4))
        probe = cq.Workplane("XY", origin=(x, sign * 82, 5.4)).box(w, 5, h)
        assert shell.intersect(probe.val()).Volume() < 1e-6, x
    for y in (28.95, 10.4, .4):
        assert phone.isInside((38.74, y, 5.2))
        assert not shell.isInside((38.94, y, 5.2))
        assert all(shell.isInside((x, y, 5.2)) for x in (39, 39.5, 40, 40.5))
    land = cq.Workplane("XY").circle(case.LAND/2).extrude(case.BACK).val()
    assert land.cut(shell).Volume() < 1e-6
    assert case.SHOE_HIGH < -5.25 - .9
    for side in (-1, 1):
        for y in (case.SHOE_LOW, -15, case.SHOE_HIGH):
            assert shell.isInside((side * 38.6, y, 10.95))
    print("Seated fit, stops, screen rim, camera, ports, covered keys and rear land passed.")


if __name__ == "__main__":
    check()
