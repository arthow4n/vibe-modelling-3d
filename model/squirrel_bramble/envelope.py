"""Conservative separation over the whole three-angle and withdrawal ranges."""
import json
from pathlib import Path

import numpy as np

from execution.identity import digest
from model.squirrel_flick.envelope import MARGIN, certify, outline
from model.squirrel_flick.operate import NAMES
from model.squirrel_lookout_flex.envelope import clearance
from model.squirrel_lookout_flex.motion import FIRST, OFFSET, PIVOT_LINE, motion
from model.squirrel_flick.meshes import triangles

DIR = Path('model/squirrel_bramble')


def envelope():
    beds = json.loads((DIR/'notes/beds.json').read_text())
    review = Path('docs/objects')
    data = json.loads((review/'lookout-flex.json').read_text())
    data['parts']['body'] = json.loads((review/'bramble.json').read_text())['parts']['body']
    for key, values in [('first', FIRST), ('print', motion.PRINT), ('pitch', motion.PITCH),
                        ('rest', motion.REST), ('travel', motion.TRAVEL), ('pivot', PIVOT_LINE)]:
        if data[key] != list(values):
            raise ValueError(f'Check {key} in the viewer')
    shapes = {}
    for job, folder, keys in [('body', DIR, ['body']), ('tail', Path('.execution/reference'), NAMES)]:
        stl = folder/'.execution'/f'{job}.stl'
        if digest(stl) != beds[job]['stl_sha256']:
            raise ValueError(f'Check the {job} slice')
        for key, (xyz, _) in zip(keys, triangles(stl, job), strict=True):
            view = np.reshape(data['parts'][key][0], (-1, 3))/100.
            points = np.vstack([xyz, view])
            shapes[key] = outline(points[:, [0, 2] if key == 'body' else [0, 1]]-OFFSET)
    result = dict(margin_mm=MARGIN, seated={}, removal={})
    for j, (xy, _) in enumerate(motion.chain(motion.PRINT)):
        name = NAMES[j+1]
        result['seated'][name] = certify(shapes['body'], shapes[name]-xy, j, 0)
        result['removal'][name] = clearance(shapes['body'], shapes[name])
    # Deliberately put the lower link across its own pivot.
    xy, _ = next(motion.chain(motion.PRINT))
    try:
        certify(shapes['lower'], shapes['lower']-xy, 0, 0)
    except ValueError as exc:
        if not str(exc).startswith('Unresolved '):
            raise
        result['obstruction_detected'] = True
    else:
        raise ValueError('Missing obstruction at first pivot')
    return result


if __name__ == '__main__':
    print(json.dumps(envelope(), indent=2))
