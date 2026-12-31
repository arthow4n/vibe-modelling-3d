"""Install immutable reviews and bind the rigid checks to the exact source."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path("model/dental_duo")
DOCS = Path("docs/reviews")
APP = DOCS/"dental-duo.html"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def record(reports):
    output = {}
    page = APP.read_text()
    for key, step, sample in [('cove', 'left', 12), ('rail', 'slide', 25)]:
        report = json.loads((reports/(key+'_guide.json')).read_text())
        source = ROOT/(key+'_guide.py')
        review = report['review']
        if not (report['ok'] and review['ok'] and digest(source) == report['source_sha256']):
            raise ValueError(f'Check the {key} review against {source}')
        revision = review['revision']
        payload = Path(review['path']).read_bytes()
        destination = DOCS/f'dental-{key}-{revision}.html'
        if revision.encode() not in payload or (destination.exists() and destination.read_bytes() != payload):
            raise ValueError(f'Check revision {revision}')
        destination.write_bytes(payload)
        page = re.sub('dental-'+key+'-[a-f0-9]{12}[.]html', destination.name, page)
        fields = ('status', 'samples', 'separated_start', 'calculation_completed', 'maximum_sampled_overlap',
                  'first_failed', 'moving', 'fixed', 'moves')
        steps = {i['name']:{f:i['evidence'][f] for f in fields if f in i['evidence']} for i in report['inspections']}
        inspection, = (i['evidence'] for i in report['inspections'] if i['name'] == step)
        delta = inspection['poses'][sample]['delta']
        dx = round(delta[0][3], 8)
        if dx >= 0. or abs(delta[1][3])+abs(delta[2][3]) > .00001:
            raise ValueError('Check slide or pin entry sample')
        print(key, revision, sample, dx)
        output[key] = dict(file=str(destination), sha256=digest(destination), guide=digest(source),
                           revision=revision, steps=steps, still=dict(step=step, sample=sample, x=dx))
    APP.write_text(page)
    (ROOT/'notes/assembly.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__ == '__main__':
    record(Path(sys.argv[1]))
