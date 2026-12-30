"""Small mutations of the real release path independent of candidate checks."""
from dataclasses import replace
from itertools import product

import numpy as np
import pytest

from model.pixel_bridge.contract import reviewed
from model.pixel_bridge.release import decide
from model.pixel_bridge.seating import Face, TURN, contact, coverage, fixtures, upper, warp
from model.pixel_bridge.verification import current_scope
from product_verification import Evidence, Plan, Status


def complete():
    baseline = reviewed()
    scope = current_scope('arc')
    retained = tuple(Evidence('fixture.'+str(i), ((q.requirement_id, q.id),), Status.PASS,
                              'Synthetic coverage fixture', __file__, scope)
                     for i, q in enumerate(baseline.questions) if q.mode != 'physical')
    return Plan('arc', baseline.requirements, scope, retained=retained, questions=baseline.questions)


def verdict(plan):
    return decide(plan, variant='arc', stage='digital')


def test_missing_digital_obligation_cannot_hide_behind_green_or_physical():
    p = complete()
    good = verdict(p)
    assert good['digital_denials'] == {'owner': 'Declined in design review'}
    assert good['decision'] == good['product'] == 'DENY'
    assert len(good['physical_denials']) == 7
    omitted = replace(p, retained=p.retained[1:])
    assert verdict(omitted)['digital_denials']['pixel.seat/bank'] == 'UNKNOWN'
    with pytest.raises(ValueError, match='omitted'):
        verdict(replace(omitted, questions=p.questions[1:]))
    with pytest.raises(ValueError, match='exclusion'):
        verdict(replace(p, non_applicable={'pixel.seat': 'new mechanism'}))
    with pytest.raises(ValueError, match='inventory'):
        verdict(replace(p, requirements=p.requirements[1:]))
    with pytest.raises(ValueError, match='Changed'):
        verdict(replace(p, questions=(replace(p.questions[0], criterion='One little disc'),
                                      *p.questions[1:])))


@pytest.mark.parametrize('bad', [
    {'status': Status.FAIL}, {'status': Status.INCONCLUSIVE}, {'status': Status.UNKNOWN},
    {'scope': {'variant': 'arc'}}, {'scope': {'design': 'yesterday'}}])
def test_one_bad_or_stale_answer_denies_even_alongside_pass(bad):
    p = complete()
    extra = replace(p.retained[0], id='also', **bad)
    assert 'pixel.seat/bank' in verdict(replace(p, retained=(*p.retained, extra)))['digital_denials']
    with pytest.raises(ValueError, match='scope'):
        verdict(replace(p, scope={'variant': 'arc'}))


def test_small_disc_cannot_substitute_for_bank_even_at_same_count():
    cases = list(product(fixtures(), TURN))
    assert len(cases) == 12960 and len(TURN) == 72
    coverage(cases)
    assert all((f, 355) in cases for f in (Face(65, 100, 0, -15, 0), Face(65, 100, 0, 0, 0),
                                         Face(40, 0, 0, 0, 0), Face(56, 0, 0, -5, 0)))
    with pytest.raises(ValueError, match='Incomplete'):
        coverage([(Face(56, 0, 0, 0, 0) if f.width == 65 else f, a) for f, a in cases])
    with pytest.raises(ValueError, match='Incomplete'):
        coverage(cases[:-1])


def test_rocking_even_when_a_flat_face_has_no_collision():
    f = Face(65, 100, 0, 0, 0)
    narrow = np.array([[-25., -1], [25., -1], [25., 1], [-25., 1]])
    _, c = contact(narrow, f)
    assert c['centre_mm'] == 1 and c['residual_mm'] == -7
    broad = narrow * [1, 25]
    assert contact(broad, f)[1]['residual_mm'] > 2
    # High diagonal pair. At the centre both slopes can balance. Either
    # off-centre load tips onto a different third corner.
    planes = upper(broad, [.6, 0, .6, 0], f)
    assert len(planes) == 2 and f.span(planes[:, :2]).min() > .65
    # Artificially rescaling one layer to each footprint can reject even
    # a continuous plate. Keep this explicit sensitivity separate.
    x, y = np.mgrid[-34.:34.5:1., -50.:34.5:1.]
    plate = np.column_stack((x.ravel(), y.ravel()))
    small = Face(40, 0, 0, 0, 0)
    sites, _ = contact(plate, small)
    assert max(r['tilt_deg'] for r in warp(sites, small, whole=sites)) > .5
    assert max(r['tilt_deg'] for r in warp(sites, small, whole=plate)) < .5
