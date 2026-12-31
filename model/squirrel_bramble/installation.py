"""Condense the successful assembly report, keeping every measured pose."""
import json
from pathlib import Path

import numpy as np

from execution.identity import digest
from model.squirrel_lookout_flex.motion import FIT, PIVOT_LINE, UNLOCK

DIR = Path('model/squirrel_bramble')


def record():
    report = json.loads(Path('.execution/bramble-assembly.json').read_text())
    review = report['review']
    step, = report['inspections']
    result = step['evidence']
    if (not report['ok'] or not report['geometry']['valid'] or not review['ok']
            or not report['review_image']['ok'] or review['scenes'] != ['seat']
            or step['name'] != 'seat' or not step['ok'] or not result['separated_start']
            or result['moving'] != ['tail'] or result['fixed'] != ['body']
            or result['samples'] != 23 or not result['calculation_completed']
            or report['source_sha256'] != digest(DIR/'assembly_guide.py')):
        raise ValueError('Check the entire first assembly')
    poses = []
    for pose in result['poses']:
        pair, = pose['pairs']
        if not pair['calculation_completed'] or pair['status'] != 'passed' or pair['overlap_mm3'] != 0:
            raise ValueError('Interference or incomplete pose')
        t = pose['at']
        draw = np.interp(t, [0., 1., 2., 3., 4.], [46., 10., 4., 0., 0.])
        angle = UNLOCK*min(4.-t, 1.)
        s, c = np.sin(np.radians(angle)), np.cos(np.radians(angle))
        rot = np.array([[c, 0., -s], [0., 1., 0.], [s, 0., c]])
        shift = PIVOT_LINE-rot@PIVOT_LINE+FIT.pull(draw)
        if not np.allclose(pose['delta'], np.column_stack((rot, shift)), rtol=0., atol=1e-8):
            raise ValueError('Installation differs from the intended motion')
        poses.append([round(float(draw), 4), round(angle, 5), pair['overlap_mm3']])
    if len(poses) != result['samples'] or poses[15][:2] != [0., UNLOCK]:
        raise ValueError('Check the linked inspection pose')
    return dict(revision=review['revision'], review_sha256=digest(Path(review['path'])),
                guide_sha256=report['source_sha256'], versions=report['versions'],
                separated_start=result['separated_start'], draw_mm_turn_deg_overlap_mm3=poses)


if __name__ == '__main__':
    print(json.dumps(record(), indent=2))
