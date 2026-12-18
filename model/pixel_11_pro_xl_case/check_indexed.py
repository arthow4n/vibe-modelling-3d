"""V7 witnesses on both opposing detents and the reduced swivel."""
from math import cos, sin
from model.pixel_11_pro_xl_case import indexed as k, check_key

test = check_key.checks_for(k, "indexed", k.WEBS, k.web)


def contacts():
    frame = test.body("frame")
    assert frame.BoundingBox().zmax < 2.001
    assert test.body("carrier").BoundingBox().zmax < 10.06
    # In the rear view the case is flipped about Y. Isolate the real printed
    # bumps and shift each mating surface away independently for clearance loss.
    for i, bump in enumerate(k.detents()):
        sign = 1 if i % 2 else -1
        direction = (-sign, 0) if i < 2 else (-sign*cos(k.ANGLE),sign*sin(k.ANGLE))
        pose = test.move(frame, test.ALIGN, 6) if i < 2 else test.move(frame, -16)
        for name in ("trial", "case"):
            actual = test.body(name).intersect(check_key.back(bump.val()))
            # Each pair must unload on BOTH sides of its peak.
            endpoints = ((test.ALIGN,0),(test.ALIGN,12)) if i < 2 else ((0,0),(-32,0))
            for angle,travel in endpoints:
                check_key.clear(test.move(frame,angle,travel),actual)
            for loss in (0, .4):
                for z in (-.2, 0, .15):
                    shifted = pose.translate((-loss*direction[0],-loss*direction[1],z))
                    volume = shifted.intersect(actual).Volume()
                    assert volume > .05, (name,i,loss,z,volume)
