"""Insertion from loose parts, mm. Protect against valid ends and impossible paths."""
from dataclasses import replace
import json

import cadquery as cq
import pytest

from assembly_geometry import Configuration, Join, Move, PairRequirement, assembly_steps
from assembly_geometry import installation


FREE = PairRequirement('Contact permitted, forbid material overlap', max_overlap_mm3=1e-8)


def fixture(*parts):
    assembly = cq.Assembly(name='kit')
    for name, part in parts:
        assembly.add(part, name=name)
    return Configuration.explicit(assembly, name='ready')


def boxes(x=4, thickness=1):
    part = cq.Workplane().box(thickness, 1, 1)
    return fixture(('base', part), ('slide', part.translate((x, 0, 0))))


def straight(config, length=8, *, requirement=FREE):
    return assembly_steps(config, {'slide': Join('slide', 'base', [Move((length, 0, 0), 2)])},
                          requirement=requirement)['slide']


def test_midway_overlap_and_exact_payload():
    step = straight(boxes())
    result = step.check()
    assert result.status == 'failed' and result.calculation_completed
    assert result.poses[0].status == result.poses[-1].status == 'passed'
    assert result.summary()['maximum_sampled_overlap']['at'] == .5
    with pytest.raises(AssertionError):
        result.require_passed()
    peak = next(p for p in result.poses if p.at == .5)
    (first, second, common), = peak.overlaps
    assert (first, second) == ('slide', 'base')
    assert common.Volume() == pytest.approx(1)
    assert common.Center().toTuple() == pytest.approx((0, 0, 0))
    assert json.loads(json.dumps(result.to_dict()))['poses'][-1]['delta'][0] == [1, 0, 0, 0]


def test_thin_stop_between_clear_samples_located_by_approach_probe():
    answer = straight(boxes(x=2.3, thickness=.1)).check()
    assert [p.status for p in answer.poses if p.at in (0, .5, 1)] == ['passed']*3
    assert answer.status == 'failed'
    probe, = answer.probes
    assert probe['estimated_short_mm'] == pytest.approx(2.4)
    assert answer.summary()['first_failed']['overlap_mm3'] == pytest.approx(.05)


def test_separated_start_and_contact_are_distinct():
    # A short stroke already inside a socket cannot establish how the part got there.
    wall = cq.Workplane().box(10, 10, 10).cut(cq.Workplane().box(8, 8, 8))
    answer = straight(fixture(('base', wall), ('slide', cq.Workplane().box(1, 1, 1))), length=1).check()
    assert answer.calculation_completed and not answer.separated_start
    assert answer.status == 'inconclusive'
    assert all(p.status == 'passed' for p in answer.poses)
    # Face contact succeeds under overlap intent and fails under positive separation.
    contact = boxes(x=-1)
    straight(contact).check().require_passed()
    r = straight(contact, requirement=PairRequirement('Running fit', min_gap_mm=.05)).check()
    assert r.summary()['minimum_sampled_gap']['gap_mm'] == 0
    assert r.status == 'failed'


def test_unrelated_units_then_whole_moving_group_against_every_installed_part():
    # With the lip in place, the trailing collar hits it even though the bolt clears.
    block = cq.Workplane().box(1, 1, 1)
    cfg = fixture(('wall', block.translate((0, 5, 0))), ('lip', block),
                  ('bolt', block.translate((4, 2, 0))), ('collar', block.translate((4, 0, 0))))
    down = (Move((0, 0, -4), 2),)
    sequence = assembly_steps(cfg, {
        'bracket': Join('lip', 'wall', down),
        'fastener': Join('collar', 'bolt', down),
        'insertion': Join('bolt', 'wall', [Move((8, 0, 0), 4)])}, requirement=FREE)
    assert sequence['fastener'].fixed == ('bolt',)
    step = sequence['insertion']
    assert step.moving == ('bolt', 'collar') and step.fixed == ('wall', 'lip')
    answer = step.check()
    assert len(answer.poses[0].pairs) == 4
    peak = answer.summary()['maximum_sampled_overlap']
    assert (peak['first'], peak['second']) == ('collar', 'lip')
    assert cfg.shape('collar').Center().toTuple() == pytest.approx((4, 0, 0))


def test_turn_about_world_pivot_and_nested_placements():
    plate = cq.Workplane().box(30, 30, 3).cut(cq.Workplane().box(18, 6, 8))
    key = cq.Workplane().box(5, 17, 2)
    root = cq.Assembly(name='jig', loc=cq.Location((9, 0, 0)))
    root.add(cq.Assembly(name='socket').add(plate, name='face'), loc=cq.Location((0, 4, 0)))
    root.add(key, name='key', loc=cq.Location((0, 4, -4)))
    cfg = Configuration.explicit(root, name='locked')
    drop = Move((0, 0, -12), 4)
    turn = Move((0, 0, 0), 4, turn_deg=90, pivot_mm=(9, 4, 0), axis=(0, 0, 1))
    def attempt(*moves):
        return assembly_steps(cfg, {'key': Join('key', 'socket/face', moves)}, requirement=FREE)['key']
    assert attempt(drop).check().status == 'failed'
    step = attempt(drop, turn)
    assert step.check().status == 'passed'
    tip = cq.Vertex.makeVertex(9, 12, -4)
    for t, pos in [(0, (17, 4, 8)), (1, (17, 4, -4)), (2, (9, 12, -4))]:
        assert tip.moved(step.pose(t)).Center().toTuple() == pytest.approx(pos)
    helix = attempt(replace(turn, shift_mm=(0, 0, -8), turn_deg=720, intervals=8))
    assert tip.moved(helix.pose(.125)).Center().toTuple() == pytest.approx((1, 4, 3))


def test_failure_does_not_hide_unfinished_calculation(monkeypatch):
    measure = installation._measure_pair
    def uncertain(*args, **kwargs):
        r, s = measure(*args, **kwargs)
        if r.overlap_mm3 == 0:
            return replace(r, status='inconclusive', calculation_completed=False,
                           overlap_mm3=None, error='kernel failed'), None
        return r, s
    monkeypatch.setattr(installation, '_measure_pair', uncertain)
    blocked = straight(boxes()).check()
    assert blocked.status == 'failed' and not blocked.calculation_completed
    assert blocked.summary()['first_inconclusive']['error'] == 'kernel failed'
    assert straight(boxes(-2)).check().status == 'inconclusive'


def test_reject_omitted_duplicate_and_unchecked_joins():
    cfg = boxes()
    join = Join('slide', 'base', [Move((1, 0, 0), 2)])
    with pytest.raises(ValueError, match='already joined'):
        assembly_steps(cfg, {'a': join, 'b': join}, requirement=FREE)
    with pytest.raises(KeyError):
        assembly_steps(cfg, {'a': replace(join, moving='unknown')}, requirement=FREE)
    with pytest.raises(ValueError, match='separate units'):
        more = fixture(*[(name, cfg.shape('slide')) for name in ('base', 'slide', 'loose')])
        assembly_steps(more, {'a': join}, requirement=FREE)
    with pytest.raises(ValueError, match='insertion'):
        straight(cfg, requirement=PairRequirement('Contact', max_gap_mm=0))
    with pytest.raises(ValueError, match='insertion'):
        straight(cfg, requirement=PairRequirement('Meaningless', min_gap_mm=0))
    with pytest.raises(ValueError, match='Configuration'):
        straight(Configuration.explicit(cfg.assembly(), name='bed', kind='print'))


@pytest.mark.parametrize('args', [
    ((0, 0, 0), 3), ((0, 1, float('nan')), 3), ((0, 0), 3), ((0, 1, 0), 1),
    ((1, 0, 0), 2, 90), ((0, 0, 0), 2, 360, (1, 0, 0), (0, 0, 0)),
    ((0, 0, 0), 3, 90, (0, 0, 0), (0, 0, 0))])
def test_bad_moves(args):
    with pytest.raises(ValueError):
        Move(*args)
