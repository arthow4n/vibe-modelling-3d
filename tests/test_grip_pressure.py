"""A close finger and a point load alone cannot establish hand pressure."""
import json
from pathlib import Path
import subprocess

import numpy as np

from model.sunglasses_slide.effort import peak, pushes, spread, support
from physical_analysis.statics import PointLoad


def test_keep_the_area_centroid_and_the_whole_case_moment():
    # 6 N shared between pads 4 mm apart. If each has 2 mm², each
    # takes 3 N at the centre. Shift the load and the peak doubles.
    def patch(x, area, pad, gap=.1):
        return ([x, 0, 0], [0, 0, 1], gap, area, pad)

    rows = [patch(-2.3, .5, 'thumb'), patch(-1.9, 1.5, 'thumb'),
            patch(2., 2, 'index'), patch(2., 10, 'middle', .8)]
    sites = spread(rows, .26, 2.)
    assert len(sites) == 2
    assert np.allclose([row[0][0] for row in sites], [-2, 2])

    def needed(x):
        return peak(sites, [PointLoad('body', (x, 0, 0), (0, 0, -6))], .4, 12)

    assert needed(0) == 1500
    assert needed(2) == 3000
    assert needed(3) == 'impossible'
    assert len(spread(rows, .9, 2.)) == 3


def test_a_sloping_hook_can_take_a_pull_that_the_bottom_alone_cannot():
    floor = ([0, 0, 0], [0, 0, 1], .1, 2., 'thumb')
    slope = ([0, 0, 0], [0, -.8, .6], .4, 2., 'thumb')
    load = PointLoad('body', (0, 0, 0), (0, 4, -3))
    for gap, expected in [(.05, 'no area'), (.2, 'impossible'), (.6, 2500)]:
        cells = spread([floor, slope], gap, None)
        assert peak(cells, [load], 0, 12) == expected


def test_actual_grips_keep_force_pressure_and_slip_separate():
    path = Path(__file__).resolve().parents[1]/'model'/'sunglasses_slide'/'sites.mjs'
    data = json.loads(subprocess.check_output(['node', path, '--compare']))
    areas = json.loads(subprocess.check_output(['node', path, '--areas', '1.2']))
    # Same wrap bar and thumb. Changing friction can lose the pull,
    # even if the thumb can bear the vertical component alone.
    bar = spread(areas['hook'], .9, None)
    load = [PointLoad('body', (0, 0, 0), (0, 5, -2.5))]
    assert peak(bar, load, .25, 12) == 'impossible'
    assert peak(bar, load, .40, 12) > 0
    up = [PointLoad('body', (0, 0, 0), (0, 0, -2.5))]
    assert peak(bar, up, .25, 12) > 0

    # On closing, choosing the lower force alone would pick the smaller
    # contact. Check the ranking, without a pressure limit for a person.
    sample = next(row for row in data['bearings'] if row['spacing'] == 3)
    for phase, loads, mu in pushes(data['slide']):
        if phase == 'start':
            continue
        assert mu < .4
        high, low = (support(sample[grip], loads, .4, .9) for grip in ('high', 'low'))
        assert (high > low) if phase == 'edge' else (high < low)
        high, low = (peak(spread(areas[grip], .9, 1.5), loads, .4, 12)
                     for grip in ('high', 'low'))
        assert high > low > 0
