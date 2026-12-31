"""Check the shared Flex stem against its predecessor on the same sculpted body."""
import json
from pathlib import Path
import sys

import cadquery as cq

from assembly_geometry import PairRequirement
from execution.identity import digest
from model.squirrel_bramble.mechanics import DIR, open_body, reactions
from model.squirrel_flick.operate import SEATED, meet
from model.squirrel_lookout_flex.motion import DIR as FLEX, UNLOCK, installed
from model.squirrel_lookout_flex.parts import components


def section(shape, y):
    # Same station as the two-body Flex study, just outside the cheek
    # gap and tongue. This is the visible span, not a mating clearance.
    line = cq.Edge.makeLine((25., y, 17.9), (50., y, 17.9))
    return sorted(v.X for v in line.intersect(shape).Vertices())


def compare(original):
    b = json.loads((DIR/'notes/beds.json').read_text())['body']
    t = json.loads((FLEX/'notes/beds.json').read_text())['tail']
    step = FLEX/'tail.step'
    if digest(step) != t['step_sha256'] or digest(DIR/'body.step') != b['step_sha256']:
        raise ValueError('Check the STEP to slice links on both plates')
    body = open_body()
    parts = cq.importers.importStep(str(original)).solids().vals()
    if len(parts) != 4 or any(not p.isValid() or len(p.Shells()) != 1 for p in parts):
        raise ValueError('Check all four brush solids')
    previous = installed(min(parts, key=lambda p: p.BoundingBox().ymin))
    key = components('tail')[0]
    stem = installed(key)
    cheek = max(section(body, -2.2))
    before = min(section(previous, -1.9001))-cheek
    after = min(section(stem, -1.9001))-cheek
    if not 0 < after < before:
        raise ValueError('Check that the exposed stem is shorter')
    print('Visible spans', before, after, file=sys.stderr, flush=True)
    clip = cq.Solid.makeBox(30., 30., 70., (0., -15., 0.))
    old = previous.intersect(clip)
    new = stem.intersect(clip)
    if not old.Solids() or not new.Solids():
        raise ValueError('Cannot compare empty clips')
    differences = [sum(s.Volume() for s in a.cut(h).Solids()) for a, h in ((old, new), (new, old))]
    print('Key differences', differences, file=sys.stderr, flush=True)
    load = reactions(body, stem, b, t)
    seat = meet(body, stem, SEATED, 'New stem seated on Bramble')
    tilted = meet(body, installed(key, UNLOCK), PairRequirement('Rocked', min_gap_mm=.15,
                  max_overlap_mm3=0), 'New stem before withdrawal')
    return dict(body_sha256=digest(DIR/'body.step'), original_sha256=digest(original),
                shared_sha256=digest(step), cheek_x_mm=round(cheek, 5),
                original_span_mm=round(before, 5), shared_span_mm=round(after, 5),
                differences_below_x30_mm3=differences, seated_overlap_mm3=seat.overlap_mm3,
                seated_gap_mm=seat.gap_mm, tilted_overlap_mm3=tilted.overlap_mm3, tilted_gap_mm=tilted.gap_mm,
                full_tail_g=load['tail_g'], upright=load['cases']['upright_stress'],
                least_paw_margin_mm=min(case['paw_margin_mm'] for case in load['continuous_bounds']))


if __name__ == '__main__':
    print(json.dumps(compare(Path(sys.argv[1])), indent=2))
