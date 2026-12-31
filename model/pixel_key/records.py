"""Keep measurements with the precise inputs that produced them."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from model.pixel_bridge import receipts as prior

NOTES = Path(__file__).resolve().parent / 'notes'
ASSEMBLY = 'pixel-key-db54868253d0.html'
K = 'model/pixel_key/'
O = 'docs/objects/'
A = 'docs/reviews/'+ASSEMBLY
SHAPE = [*prior.SHAPE, K+'key.py']
JOBS = [K+'key_'+job+ext for job in ('full','rim') for ext in ('.step','.py')]
MESH = [K+'review.py', 'model/pixel_roll/review.py', 'model/pixel_bridge/seating.py',
        O+'pixel-key.json', O+'pixel-arc.json', O+'pixel-arc.mjs', O+'solids.mjs']
HAND = [*MESH,K+'pickup.mjs','model/pixel_roll/pickup.mjs',O+'pixel-roll.json',
        'model/pixel_three/sweep.mjs','examples/fit/hand-clearance.mjs',
        *[O+f+'.mjs' for f in ('myohand','palm','webxr-hand')]]
SOURCES = {
    'assembly': [K+'key_guide.py',A,*prior.SOURCES['assembly'][2:]],
    'beds': [*JOBS,K+'prints.py',K+'paths.py',
             *[p for p in prior.SOURCES['beds'] if not p.startswith(prior.B)]],
    'handling': [*HAND,K+'handling.py',K+'arms.mjs',O+'myoarm.mjs',O+'sections.mjs',
                 O+'orbit.mjs','model/pixel_roll/handling.py','model/pixel_arc/handling.py',
                 'model/pixel_three/support.py','examples/fit/arm.py','examples/fit/scene.mjs',
                 'physical_analysis/statics.py'],
    'alternatives': [*HAND,K+'alternatives.mjs'],
    'movies': [*MESH,K+'movie.mjs',A,'docs/reviews/pixel-key.html','cad_inspection/walkthrough.js',
               'cad_inspection/assembly_movie.js',*[O+f+'.mjs' for f in (
                   'pixel-key','pixel-bridge','pixel-roll','pixel-bridge-ui','sections','mp4',
                   'use-player','use-guides','use-model','use-movie','use-video','use-sequence',
                   'view-link','orbit')]]
}


def stamp(name, data):
    tested = prior.fingerprint([*SHAPE,*SOURCES[name]])
    payload = json.dumps(data,sort_keys=True,allow_nan=False).encode()
    return dict(inputs=tested, sha256=sha256(payload).hexdigest(), data=data)


def read(name):
    value = json.loads((NOTES/(name+'.json')).read_text())
    if value != stamp(name,value['data']):
        raise prior.StaleReceipt('Stale or edited '+name)
    return value['data']


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = Path(sys.argv[1])
    for key in sys.argv[2:]:
        file = {'assembly':'guide','beds':'q2c/beds'}.get(key,key)
        raw = json.loads((root/(file+'.json')).read_text())
        data = prior.assembly(raw,script=K+'key_guide.py',published=ASSEMBLY) if key=='assembly' else raw
        (NOTES/(key+'.json')).write_text(json.dumps(stamp(key,data),indent=2)+'\n')
