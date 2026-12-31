"""Bind the expensive assembly, hand, slicing and browser runs to their inputs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from model.pixel_bridge import receipts as old

HERE = Path(__file__).resolve().parent
NOTES = HERE / 'notes'
ASSEMBLY = 'pixel-roll-d1ab34f1d868.html'
R = 'model/pixel_roll/'
O = 'docs/objects/'
SHAPE = [*old.SHAPE, R+'roll.py']
ASSEMBLED = 'docs/reviews/'+ASSEMBLY
MESH = [R+'review.py', O+'pixel-roll.json', O+'pixel-arc.json', O+'pixel-arc.mjs',
        O+'solids.mjs', O+'sections.mjs']
JOBS = [R+'roll_'+job+ext for job in ('full','rim') for ext in ('.step','.py')]
SOURCES = {
    'assembly': [R+'roll_guide.py',ASSEMBLED,*old.SOURCES['assembly'][2:]],
    'beds': [*JOBS,R+'prints.py',R+'paths.py', *[p for p in old.SOURCES['beds']
                                                  if not p.startswith(old.B)]],
    'movies': [*MESH,R+'movie.mjs',ASSEMBLED,'docs/reviews/pixel-roll.html',
               'cad_inspection/assembly_movie.js', R+'frames.mjs', R+'notes/targets.json',
               R+'trial.mjs',R+'pickup.mjs',O+'palm.mjs',O+'myohand.mjs',O+'webxr-hand.mjs',
               *[p for p in old.SOURCES['movies'] if p.startswith(O) and p.endswith('.mjs')]],
    'handling': [*MESH,R+'arms.mjs',R+'pickup.mjs',R+'handling.py',
                 *[p for p in old.SOURCES['handling'] if not p.startswith((old.B,old.A,O))],
                 old.A+'handling.py', 'examples/fit/trace.mjs','examples/fit/action.mjs',
                 *[O+f+'.mjs' for f in ('myohand','myoarm','palm','webxr-hand','orbit')]]
}

SOURCES['resistance'] = [*SOURCES['handling'],R+'drive.mjs',R+'resistance.py']
SOURCES['drift'] = [*SOURCES['handling'],R+'drift.mjs']


def stamp(name, data):
    inputs = old.fingerprint([*SHAPE,*SOURCES[name]])
    payload = json.dumps(data,sort_keys=True,allow_nan=False).encode()
    return dict(inputs=inputs,sha256=sha256(payload).hexdigest(),data=data)


def read(name):
    item = json.loads((NOTES/(name+'.json')).read_text())
    if item != stamp(name,item['data']):
        raise old.StaleReceipt('Stale or edited '+name)
    return item['data']


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = Path(sys.argv[1])
    for key in sys.argv[2:]:
        file = {'assembly':'guide','beds':'q2c/beds'}.get(key,key)
        raw = json.loads((root/(file+'.json')).read_text())
        data = (old.assembly(raw,script=R+'roll_guide.py',published=ASSEMBLY)
                if key == 'assembly' else raw)
        (NOTES/(key+'.json')).write_text(json.dumps(stamp(key,data),indent=2)+'\n')
