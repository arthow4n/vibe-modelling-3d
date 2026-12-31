"""One display body, derived from the exact mesh used in the Q2C job."""
import json
from pathlib import Path

from execution.identity import digest
from model.squirrel_flick.meshes import surface, triangles
from model.squirrel_lookout.meshes import decimate

DIR = Path('model/squirrel_bramble')


def generate():
    job = json.loads(Path('.execution/bramble-body.json').read_text())
    source = DIR/'.execution/body.stl'
    if (not job['ok'] or not job['slice']['ok'] or digest(source) != job['slice']['input_sha256']
            or digest(DIR/'body.step') != job['exports'][0]['sha256']):
        raise ValueError('Recheck the body export and slice')
    (xyz, faces), = triangles(source, 'body')
    # The common viewer decodes hundredths of a millimetre. Keep a
    # further digit around the toe webs and narrow lip return.
    points, indices = decimate(surface(xyz*10, faces), 39000, 0.)
    return dict(parts=dict(body=[[v/10 for v in points], indices]))


if __name__ == '__main__':
    data = generate()
    Path('docs/objects/bramble.json').write_text(json.dumps(data, separators=(',', ':'))+'\n')
