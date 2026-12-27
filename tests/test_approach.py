"""Known stops on straight approaches, with an independent check on the solids."""
import math

import cadquery as cq
import pytest
from OCP.BRepTools import BRepTools

from assembly_geometry import ContactSurface, first_touch_offset, check_pair, PairRequirement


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


def test_native_ball_contact_in_a_placed_frame_and_a_graze():
    pose = cq.Location((20, -12, 4), (1, 3, 2), 47)
    ball = cq.Workplane().sphere(3).val().moved(pose)
    surface = ContactSurface(ball)
    ball.move(cq.Location((100, 0, 0)))  # does not move the captured surface

    def world(x, z):
        return cq.Vertex.makeVertex(x, 0, z).moved(pose).Center()

    up = world(0, 7)-world(0, 0)
    # 3-4-5 triangle between the centres. Start above a target already
    # clear on the entry side. Touch is 6 mm beyond the target.
    hit, = surface.touch(world(3, 10), radius_mm=2, from_side=up)
    assert hit.offset_mm == pytest.approx(-6)
    assert hit.center_mm == pytest.approx(tuple(world(3, 4)))
    assert hit.point_mm == pytest.approx(tuple(world(1.8, 2.4)))
    assert hit.normal == pytest.approx(tuple(world(-.6, -.8)-world(0, 0)))
    assert surface.touch(world(5.001, 1), radius_mm=2, from_side=up) == ()
    graze, = surface.touch(world(5, 1), radius_mm=2, from_side=up)
    assert graze.offset_mm == pytest.approx(-1, abs=1e-4)
    assert cq.Vector(graze.normal).dot(up.normalized()) == pytest.approx(0, abs=1e-4)
    assert not BRepTools.Triangulation_s(ball.wrapped, .1)


def test_ball_bridges_a_gap_with_opposing_normal_components():
    block = cq.Workplane().box(10, 8, 6).val()
    pair = [block.translate((x, 0, 0)) for x in (-6, 6)]
    surface = ContactSurface(cq.Workplane().newObject(pair))
    assert surface.touch((0, 0, 0), radius_mm=.95, from_side=(0, 0, 1)) == ()
    hits = surface.touch((0, 0, 0), radius_mm=2, from_side=(0, 0, 1))
    assert sorted(p.point_mm[0] for p in hits) == pytest.approx([-1, 1])
    for p in hits:
        assert p.offset_mm == pytest.approx(3+math.sqrt(3))
        assert p.normal == pytest.approx((p.point_mm[0]/2, 0, -math.sqrt(3)/2))
    # Slightly off-centre, only the closer edge supplies a normal.
    one, = surface.touch((.1, 0, 0), radius_mm=2, from_side=(0, 0, 1))
    assert one.point_mm == pytest.approx((1, 0, 3))


def test_ball_catches_a_thin_obstacle_before_a_second_stop():
    sheet = cq.Workplane().box(10, 8, .01).translate((0, 0, 11)).val()
    target = cq.Compound.makeCompound([sheet, cq.Workplane().box(20, 20, 4).val()])
    surface = ContactSurface(target)
    # Almost tangential contact with the first sheet. At x > 7 the
    # same travel reaches a very different surface.
    for x, z in ((6.9999, 11.005+math.sqrt(4-1.9999**2)), (7.0001, 4)):
        hit, = surface.touch((x, 0, 0), radius_mm=2, from_side=(0, 0, 4))
        assert hit.offset_mm == pytest.approx(z)
        assert hit.center_mm == pytest.approx((x, 0, z))
        reach = cq.Edge.makeLine((x, 0, 20), hit.center_mm)
        gap = check_pair(reach, target, PairRequirement('Verify first approach', min_gap_mm=0))
        assert gap.gap_mm == pytest.approx(2)


def test_taper_can_supply_lift_until_jaws_move_up_onto_the_fillet():
    from physical_analysis.statics import PointContact, PointLoad, equilibrium

    slope = math.radians(15)
    cone = cq.Solid.makeCone(13-18*math.tan(slope), 13, 18)
    piece = cq.Workplane(obj=cone).edges().fillet(2).val()
    part = ContactSurface(piece)
    weight = PointLoad('piece', piece.Center().toTuple(), (0, 0, -1))
    for z, angle in ((8, slope), (15, math.asin(1/8)), (16, 0)):
        contacts = []
        for side in (-1, 1):
            hit, = part.touch((0, 0, z), radius_mm=6, from_side=(side, 0, 0))
            assert hit.normal[2] == pytest.approx(math.sin(angle), abs=1e-6)
            contacts.append(PointContact('piece', hit.point_mm, hit.normal,
                                         friction=.1, normal_limit_N=1.5))
        # Compare with vertical components of both limiting friction forces.
        maximum = 2*1.5*(math.sin(angle)+.1*math.cos(angle))
        expected = 'possible' if maximum >= 1 else 'impossible'
        assert equilibrium([weight], contacts).status == expected


def test_invalid_or_unresolved_ball_approach_is_never_a_miss(monkeypatch):
    with pytest.raises(ValueError, match='nonempty'):
        ContactSurface(cq.Compound.makeCompound([]))
    surface = ContactSurface(cq.Workplane().box(10, 10, 4))
    for bad in (True, 0, -1, math.inf, math.nan, 1e-30, '1'):
        with pytest.raises(ValueError, match='radius'):
            surface.touch((0, 0, 0), radius_mm=bad, from_side=(0, 0, 1))
    for bad in ((0, 1), (0, math.nan, 1), (0, 0, 1e40)):
        with pytest.raises(ValueError, match='coordinate'):
            surface.touch(bad, radius_mm=1, from_side=(0, 0, 1))
    with pytest.raises(ValueError, match='direction'):
        surface.touch((0, 0, 0), radius_mm=1, from_side=(0, 0, 0))

    class FailedDistance:
        def LoadS1(self, shape): pass
        def LoadS2(self, shape): pass
        def Perform(self): return False
        def IsDone(self): return False

    monkeypatch.setattr('assembly_geometry.approach.BRepExtrema_DistShapeShape', FailedDistance)
    with pytest.raises(ValueError, match='distance'):
        surface.touch((0, 0, 0), radius_mm=1, from_side=(0, 0, 1))
