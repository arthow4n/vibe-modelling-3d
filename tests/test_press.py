"""Check the design calculation, contact geometry and unprescribed response separately."""
from math import degrees, sin

import cadquery as cq
import mujoco as mj
import numpy as np
import pytest

from assembly_geometry import ContactSurface
from examples import press as design


def test_raised_end_and_travel_come_from_the_actual_shape():
    a, r = design.A, design.R
    rest = design.result.moved(cq.Location((r*a, 0, r), (0,1,0), degrees(a)))
    flat = design.result.moved(cq.Location((0, 0, r)))
    assert rest.BoundingBox().zlen - 2*r >= design.RISE
    assert 0 < design.result.Center().z * sin(a) < design.L
    heights = []
    for shape in (rest, flat):
        hit, = ContactSurface(shape).touch(
            (-design.REACH,0,0), radius_mm=design.PAD, from_side=(0,0,1))
        heights.append(hit.offset_mm)
    assert heights[0]-heights[1] == pytest.approx(design.STROKE, abs=1e-5)


@pytest.mark.parametrize('depth,duration,side', [(3,140,-1), (3,340,1), (8,340,-1)])
def test_contact_distances_and_result_of_press(depth, duration, side):
    frames = design.press(depth, duration)
    m = design.system(.0001)
    d = mj.MjData(m)
    assert m.nv == 7 and m.body_mass[1:] == pytest.approx([design.MASS, design.SLIDER])

    def gap(a, b):
        return mj.mj_geomDistance(m, d, m.geom(a).id, m.geom(b).id, .1, None)*1000

    # Compare signed distances at actual poses, also after the strip pitches
    # past the initial support. Neither a static fit nor a mesh volume would
    # catch a collision hull spanning the concavity.
    for ms in (0, 100, 140, 240, 340, 1000):
        strip, tip = frames[ms]
        xyz = np.array(strip.toTuple()[0])
        rot = strip.wrapped.Transformation().GetRotation()
        d.qpos[:7] = [*(xyz/1000), rot.W(), rot.X(), rot.Y(), rot.Z()]
        centre = tip.toTuple()[0]
        d.qpos[-1] = centre[2]/1000 - m.body('guide').pos[2]
        mj.mj_forward(m, d)
        shape = design.result.moved(strip)
        desk = min(gap(name, 'desk') for name in ('heel','left','right'))
        assert desk == pytest.approx(shape.BoundingBox().zmin, abs=1e-5)
        distance = shape.distance(cq.Vertex.makeVertex(*centre))-design.TIP
        assert gap('flat', 'ball') == pytest.approx(distance, abs=1e-5)

    for trajectory in (frames, design.press(depth, duration, steps_per_ms=20)):
        initial, final = trajectory[0], trajectory[1000]
        assert initial[0].toTuple()[1][1] == pytest.approx(degrees(design.A))
        assert final[0].toTuple()[1][1] == pytest.approx(side*degrees(design.A), abs=.1)
        assert final[1].toTuple()[0] == pytest.approx(initial[1].toTuple()[0], abs=.01)
