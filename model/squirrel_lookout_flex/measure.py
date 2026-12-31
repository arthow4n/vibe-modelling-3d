"""Measure the exposed tongue on the reopened seated solids, in mm."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import cadquery as cq

from model.squirrel_lookout_flex.motion import installed
from model.squirrel_lookout_flex.parts import components


def section(shape, y):
    line = cq.Edge.makeLine((25., y, 17.9), (50., y, 17.9))
    return sorted(v.X for v in line.intersect(shape).Vertices())


def measure():
    source = '576288ca:model/squirrel_lookout_flex/tail.step'
    with TemporaryDirectory() as folder:
        path = Path(folder)/'prior.step'
        path.write_bytes(subprocess.check_output(['git', 'show', source]))
        before = installed(min(cq.importers.importStep(str(path)).solids().vals(),
                               key=lambda s: s.BoundingBox().ymin))
    after = installed(components('tail')[0])
    # Just beyond the 3.8 mm tongue. Sample the neighbouring solid cheek
    # outside the 4.24 mm mouth. This is a projected span, not mating play.
    prev = min(section(before, -1.9001))
    now = min(section(after, -1.9001))
    result = dict(z_mm=17.9, brush_y_mm=-1.9001, cheek_y_mm=-2.2,
                  before_x_mm=round(prev, 4), after_x_mm=round(now, 4))
    for name in ('body', 'flick_body'):
        cheek = max(section(components(name)[0], -2.2))
        if not 0 < now-cheek < .5*(prev-cheek):
            raise ValueError('Check exposed tongue')
        result[name] = dict(cheek_x_mm=round(cheek, 4), before_mm=round(prev-cheek, 4),
                            after_mm=round(now-cheek, 4), reduction_pct=round(100*(prev-now)/(prev-cheek), 2))
    return result


if __name__ == '__main__':
    print(json.dumps(measure(), indent=2))
