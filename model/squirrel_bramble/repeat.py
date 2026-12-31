"""Cross-check a fresh Q2C run against the exact earlier Bramble mesh and moves."""
from collections import Counter
from itertools import zip_longest
import json
from pathlib import Path

from cad_inspection.sliced import retained_plate
from execution.identity import digest
from model.squirrel_lookout_flex.bed import feeds
from physical_analysis.manufacturing import orca_linear_paths


def plate(name):
    job = json.loads(Path('.execution/'+name+'.json').read_text())
    report = job['slice']
    if not job['ok'] or not report['ok']:
        raise ValueError(f'Check {name}')
    _, mesh, code = retained_plate(report['kept_run_directory'])
    if digest(mesh) != report['input_sha256'] or digest(code) != report['primary_gcode_sha256'][code.name]:
        raise ValueError(f'Check saved plate {name}')
    return report, code


def repeat():
    original, old = plate('bramble-body')
    fresh, new = plate('body-repeat')
    for key in ('input_sha256', 'slicer_version', 'placement', 'effective_settings', 'plate_estimates',
                'temperatures', 'log_notices', 'review_required'):
        if original[key] != fresh[key]:
            raise ValueError(f'Different {key}')
    if fresh.get('reused') or not fresh['support_probe']['generated']:
        raise ValueError('Check that the additional slice and support probe ran')
    def moves(code):
        for row, (position, role, mass) in zip(orca_linear_paths(code), feeds(code), strict=True):
            if row[:4] != position or row[-1] != role:
                raise ValueError('Check feed and extrusion positions')
            yield (*row, mass)

    # Count the common prefix in execution order. Count unmatched
    # records in the remaining multisets separately, since one extra
    # segment shifts the index of every subsequent move.
    prefix = 0
    before, after = Counter(), Counter()
    for a, b in zip_longest(moves(old), moves(new)):
        if a == b and not before and not after:
            prefix += 1
            continue
        if a is not None:
            before[a] += 1
        if b is not None:
            after[b] += 1

    def summary(changed):
        if not changed:
            return dict(count=0)
        return dict(count=changed.total(), roles=sorted({m[6] for m in changed}),
                    bed_x_mm=[min(min(m[0], m[2]) for m in changed), max(max(m[0], m[2]) for m in changed)],
                    bed_y_mm=[min(min(m[1], m[3]) for m in changed), max(max(m[1], m[3]) for m in changed)],
                    z_mm=[min(m[4] for m in changed), max(m[4] for m in changed)],
                    feed_g=round(sum(m[-1]*n for m, n in changed.items()), 9))

    return dict(stl_sha256=fresh['input_sha256'], original_gcode_sha256=digest(old),
                fresh_gcode_sha256=digest(new), fresh=True, same_placements_and_feeds=not before and not after,
                paths=prefix+before.total(), fresh_paths=prefix+after.total(), common_prefix=prefix,
                original_only=summary(before-after), fresh_only=summary(after-before),
                version=fresh['slicer_version'], estimates=fresh['plate_estimates'])


if __name__ == '__main__':
    print(json.dumps(repeat(), indent=2))
