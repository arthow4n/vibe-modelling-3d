"""Known stops on straight approaches, with an independent check on the solids."""
import math

import cadquery as cq
import pytest
from OCP.BRepTools import BRepTools

from assembly_geometry import first_touch_offset, check_pair, PairRequirement


def test_card_can_start_twisted_and_then_hit_the_divider():
    card = (cq.Workplane('XZ')
            .polyline([(-25, 80), (-25, 4), (-21, 0), (21, 0), (25, 4), (25, 80)])
            .close().extrude(1, both=True))
    tray = (cq.Workplane().box(60, 12, 16, centered=(True, True, False)).translate((0, 0, -2))
            .cut(cq.Workplane().box(55, 2.8, 15, centered=(True, True, False))))
    assert first_touch_offset(card, tray, from_side=(0, 0, 1)) == pytest.approx(0, abs=1e-8)
    twist = card.rotate((0, 0, 0), (0, 0, 1), 1)
    angle = math.radians(1)
    # At insertion d the half-span of the clipped corner is 21+d.
    inserted = (1.4-math.cos(angle))/math.sin(angle)-21
    stop = first_touch_offset(twist, tray, from_side=(0, 0, 1))
    assert stop == pytest.approx(14-inserted)
    requirement = PairRequirement('Straight return', max_overlap_mm3=1e-8)
    for dz, expected in ((.05, 'passed'), (-.05, 'failed')):
        assert check_pair(twist.translate((0, 0, stop+dz)), tray, requirement).status == expected


def test_a_clear_destination_behind_two_thin_obstacles_and_a_missed_one():
    tip = cq.Workplane().box(1, 1, .02)
    sheet = cq.Workplane().box(3, 3, .02).val()
    parts = [sheet.moved(cq.Location((x, 0, z))) for x, z in ((0, 4), (0, 7.53), (2.1, 9))]
    target = cq.Workplane().newObject(parts)
    assert first_touch_offset(tip, target, from_side=(0, 0, 2)) == pytest.approx(7.55)
    assert first_touch_offset(tip, target, from_side=(0, 0, -1)) == pytest.approx(-3.98)
    assert first_touch_offset(tip, target, from_side=(0, 1, 0)) is None
    assert first_touch_offset(tip.translate((0, 0, 10)), target,
                              from_side=(0, 0, 1)) == pytest.approx(-2.45)


def test_disjoint_projections_with_overlapping_boxes_and_a_graze():
    tri = cq.Workplane().polyline([(0, 0), (5, 0), (0, 5)]).close().extrude(1)
    other = tri.rotate((0, 0, 0), (0, 0, 1), 180)
    assert first_touch_offset(other.translate((5.1, 5.1, 0)), tri, from_side=(0, 0, 1)) is None
    assert first_touch_offset(other.translate((5, 5, 0)), tri, from_side=(0, 0, 1)) == pytest.approx(1)
    # In-plane approach to a vertical face. Contact at an edge doesn't block sliding.
    face = tri.faces('>Z')
    other = face.translate((0, 0, 0))
    assert first_touch_offset(other, face, from_side=(-1, 0, 0)) == pytest.approx(5)


def test_crossing_edges_and_oblique_travel():
    beam = cq.Workplane().box(18, 1, 2).val()
    cross = beam.rotate((0, 0, 0), (0, 0, 1), 90).translate((0, 0, -4))
    # No projected vertex of either footprint lies in the other.
    assert first_touch_offset(cross, beam, from_side=(0, 0, 1)) == pytest.approx(6)
    pose = cq.Location((60, -12, 4), (1, 3, 2), 47)
    up = cq.Vertex.makeVertex(0, 0, 1).moved(pose).Center()-cq.Vector(60, -12, 4)
    assert first_touch_offset(cross.moved(pose), beam.moved(pose), from_side=up) == pytest.approx(6)
    assert first_touch_offset(beam, cross, from_side=(1, 0, -1)) == pytest.approx(6*math.sqrt(2))


def test_does_not_mesh_source_and_rejects_lost_features():
    ball = cq.Workplane().sphere(3).val()
    floor = cq.Workplane().box(10, 10, 2)
    assert not BRepTools.Triangulation_s(ball.wrapped, .1)
    assert first_touch_offset(ball, floor, from_side=(0, 0, 1)) == pytest.approx(4, abs=.02)
    assert not BRepTools.Triangulation_s(ball.wrapped, .1)
    mixed = floor.newObject([floor.val(), cq.Edge.makeLine((0, 0, 0), (0, 0, 8))])
    with pytest.raises(ValueError, match='surfaces'):
        first_touch_offset(ball, mixed, from_side=(0, 0, 1))
    for bad in ((0, 0), (0, 0, 0), (1, math.inf, 0)):
        with pytest.raises(ValueError, match='direction'):
            first_touch_offset(ball, floor, from_side=bad)
    for bad in (0, -.01, math.nan):
        with pytest.raises(ValueError, match='deflection'):
            first_touch_offset(ball, floor, from_side=(0, 0, 1), deflection_mm=bad)
