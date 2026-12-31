"""Conservative projected separation over the three whole ranges and the open exit."""
import json
from pathlib import Path

import numpy as np

from model.squirrel_flick.envelope import AXES, MARGIN, certify, outline, rotate
from model.squirrel_flick.meshes import triangles
from model.squirrel_flick.operate import NAMES
from model.squirrel_lookout_flex.motion import DIR, FIRST, FIT, OFFSET, PIVOT_LINE, UNLOCK, motion


def clearance(body, link):
    border = (body @ AXES).max(axis=0)
    centre = np.array(PIVOT_LINE)[[0, 2]]-OFFSET
    def gap(points):
        return float(((points @ AXES).min(axis=0)-border).max())
    r = np.linalg.norm(link-centre, axis=1).max()
    # Subtract the arc from the nearest 1/2 degree sample. The slide
    # stays inside the convex hull of its endpoint silhouettes.
    margin = min(gap(centre+rotate(link-centre, a)) for a in np.linspace(0, UNLOCK, 43))
    margin -= r*np.radians(.25)
    start = centre+rotate(link-centre, UNLOCK)
    slide = gap(np.vstack([start, start+np.array(FIT.pull(46.))[[0, 2]]]))
    if min(margin, slide) <= MARGIN:
        raise ValueError(f'Check open clearance {margin}, {slide}')
    return dict(rock_mm=round(float(margin), 4), slide_mm=round(slide, 4))


def check(body='body'):
    data = json.loads(Path('docs/objects/lookout-flex.json').read_text())
    source = {'body': 'lookout', 'flick_body': 'flick-flex'}[body]
    data['parts']['body'] = json.loads(Path(f'docs/objects/{source}.json').read_text())['parts']['body']
    if body == 'body':
        index, xyz = data['elbow']
        data['parts']['body'][0][3*index:3*index+3] = xyz
    for key, values in [('first', FIRST), ('print', motion.PRINT), ('pitch', motion.PITCH),
                        ('rest', motion.REST), ('travel', motion.TRAVEL), ('pivot', PIVOT_LINE)]:
        if data[key] != list(values):
            raise ValueError(f'Check {key} in the viewer')
    shapes = {}
    for job, keys in [(body, ['body']), ('tail', NAMES)]:
        raw = triangles(DIR/'.execution'/f'{job}.stl', job)
        for key, (xyz, _) in zip(keys, raw, strict=True):
            view = np.reshape(data['parts'][key][0], (-1, 3))/100.
            points = np.vstack([xyz, view])
            # Use Flick's angle-box solver in its own coordinate frame.
            shapes[key] = outline(points[:, [0, 2] if key == 'body' else [0, 1]]-OFFSET)
    labels = ['body', *NAMES]
    result = dict(margin_mm=MARGIN, seated={}, removal={})
    fixed = shapes.copy()
    for j, ((xy, angle), (origin, rest)) in enumerate(zip(
            motion.chain(motion.PRINT), motion.chain(motion.FOLD), strict=True)):
        name = labels[j+2]
        local = shapes[name]-xy
        for k, other in enumerate(labels[:j+1]):
            result['seated'][other+' / '+name] = certify(fixed[other], local, j, max(0, k-1))
        fixed[name] = rotate(local, rest-angle)+origin
        result['removal'][name] = clearance(shapes['body'], shapes[name])
    xy, _ = next(motion.chain(motion.PRINT))
    try:
        certify(fixed['lower'], shapes['lower']-xy, 0, 0)
    except ValueError as exc:
        if not str(exc).startswith('Unresolved '):
            raise
        result['rejected_obstructed_pivot'] = True
    else:
        raise ValueError('Missing obstruction at first pivot')
    return result


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
