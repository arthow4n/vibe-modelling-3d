"""Small, source-bound records for expensive measurements.

Use only fresh raw runs. Re-read all covered inputs and the retained
payload at release. A report produced against another shape is stale.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

from model.pixel_bridge.contract import HERE, ROOT

NOTES = HERE / 'notes'
ASSEMBLY = 'pixel-bridge-afffe833cb97.html'
B = 'model/pixel_bridge/'
A = 'model/pixel_arc/'
O = 'docs/objects/'
BASE = [A+'arc.py', 'model/pixel_pocket/pivot.py',
        'model/pixel_11_pro_xl/pixel_11_pro_xl.py',
        *['model/pixel_11_pro_xl_case/'+f+'.py' for f in ('shell','interface','port_support')]]
SHAPE = [*BASE, B+'bridge.py']
DISPLAY = [O+'pixel-bridge.json', O+'pixel-arc.json', O+'pixel-arc.mjs',
           O+'solids.mjs', O+'sections.mjs', B+'review.py']
PROFILES = ['.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/'+f+'.json'
            for f in ('qidi-q2c-0.4-nozzle','generic-petg-qidi-q2c-0.4')]
PROFILES += ['model/pixel_grip/profiles/petg.json', 'model/tpu_damping_box/profiles/tpu95a.json',
             'model/tpu_damping_box/profiles/tpu-selected-process.json']
SOURCES = {
    'assembly': [B+'bridge_guide.py', 'docs/reviews/'+ASSEMBLY, 'model/pixel_grip/openings.py',
                 'assembly_geometry/approach.py', 'assembly_geometry/installation.py',
                 'assembly_geometry/queries.py', 'cad_inspection/review.py'],
    'beds': [B+'bridge_'+job+ext for job in ('full','rim') for ext in ('.step','.py')] +
            [*PROFILES, B+'prints.py', B+'paths.py', A+'prints.py', A+'paths.py',
             'model/pixel_grip/paths.py','model/pixel_three/retention_paths.py',
             'cad_inspection/exchange.py','physical_analysis/manufacturing.py'],
    'handling': [*DISPLAY, B+'handling.py', B+'pickup.mjs', B+'engage.mjs', B+'arms.mjs',
                 A+'handling.py', A+'arms.mjs', A+'touch.mjs', A+'engage.mjs',
                 'model/pixel_three/sweep.mjs', 'model/pixel_three/support.py',
                 'model/pixel_three/audit.mjs', 'examples/fit/arm.py',
                 'examples/fit/hand-clearance.mjs','examples/fit/scene.mjs',
                 'physical_analysis/statics.py',
                 *[O+f+'.mjs' for f in ('myohand','myoarm','three-hand','palm','webxr-hand')]],
    'movies': [*DISPLAY, B+'movie.mjs', 'docs/reviews/'+ASSEMBLY,
               'docs/reviews/pixel-bridge.html', 'cad_inspection/assembly_movie.js',
               *[O+f+'.mjs' for f in ('pixel-bridge','pixel-roll','pixel-bridge-ui','use-model','use-guides',
                 'use-movie','use-sequence','use-player','use-video','mp4','orbit')]]
}


SOURCES['contact'] = [*SOURCES['handling'], B+'contact.mjs']
SOURCES['entry'] = [*SOURCES['handling'], B+'entry.mjs', B+'entry.py',
                    'examples/fit/trace.mjs', 'examples/fit/refine.mjs',
                    *[B+'notes/bent-'+name+'.webp' for name in ('edge','hook','palm','reach')]]


class StaleReceipt(ValueError):
    """The result and the current source are different."""


def digest(path):
    return sha256((ROOT/path).read_bytes()).hexdigest()


def fingerprint(paths):
    return sha256(json.dumps({p:digest(p) for p in paths}, sort_keys=True).encode()).hexdigest()


def stamp(name, data):
    inputs = fingerprint([*SHAPE, *SOURCES[name]])
    encoded = json.dumps(data, sort_keys=True, allow_nan=False)
    return dict(inputs=inputs, sha256=sha256(encoded.encode()).hexdigest(), data=data)


def read(name):
    item = json.loads((NOTES/(name+'.json')).read_text())
    if item != stamp(name, item['data']):
        raise StaleReceipt(f'Stale {name} evidence')
    return item['data']


def assembly(run, *, script=B+'bridge_guide.py', published=ASSEMBLY):
    """Keep the peak at each pose, the obstructing pair and the setup."""
    assert run['ok'] and run['source_sha256'] == digest(script)
    page = run['review']
    assert page['ok'] and page['revision'] in published
    assert sha256(Path(page['path']).read_bytes()).hexdigest() == digest('docs/reviews/'+published)
    rows = {}
    for step in run['inspections']:
        e = step['evidence']
        assert step['ok'] and e['calculation_completed'] and e['separated_start']
        assert e['samples'] == len(e['poses'])
        values = []
        last = -1
        for pose in e['poses']:
            assert pose['at'] > last
            last = pose['at']
            pairs = pose['pairs']
            assert [(p['first'],p['second']) for p in pairs] == [
                (a,b) for a in e['moving'] for b in e['fixed']]
            for pair in pairs:
                assert pair['calculation_completed'] and not pair['error']
                assert pair['configuration'] == e['configuration']
                assert pair['requirement']['max_overlap_mm3'] == 1.e-5
                assert pair['status'] == ('passed' if pair['overlap_mm3'] <= 1.e-5 else 'failed')
            values.append(max(p['overlap_mm3'] for p in pairs))
        assert e['poses'][0]['at'] == 0 and last == len(e['moves'])
        assert max(values) == e['maximum_sampled_overlap']['overlap_mm3']
        rows[step['name']] = dict(moving=e['moving'], prior=e['fixed'], status=e['status'],
                                  configuration=e['configuration'], peak=e['maximum_sampled_overlap'],
                                  moves=e['moves'], overlap_mm3=values)
    return dict(link=page['walkthrough'], revision=page['revision'], steps=rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = Path(sys.argv[1])
    for key in sys.argv[2:]:
        file = {'assembly':'guide','beds':'q2c/beds'}.get(key,key)
        raw = json.loads((root/(file+'.json')).read_text())
        data = assembly(raw) if key == 'assembly' else raw
        (NOTES/(key+'.json')).write_text(json.dumps(stamp(key,data), indent=2)+'\n')
