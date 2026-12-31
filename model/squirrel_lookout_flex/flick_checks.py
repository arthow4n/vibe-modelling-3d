"""Reproduce the second body's checks with the same tail and thresholds."""
import json
import sys

from model.squirrel_lookout_flex import bands, bed, envelope, installation, load, operate, seat, settling
from model.squirrel_lookout_flex.motion import DIR


def check(name):
    body = 'flick_body'
    notes = DIR/'notes/flick'
    jobs = {
        'beds': lambda: dict(body=bed.plate(body), tail=json.loads((DIR/'notes/beds.json').read_text())['tail']),
        'root': lambda: operate.root(body),
        'load': lambda: load.load(json.loads((notes/'beds.json').read_text())),
        'bands': lambda: bands.key(body),
        'seat': lambda: seat.compare(body, notes),
        'settling': lambda: settling.compare(body, notes),
        'installation': lambda: installation.record('flick_guide', '.execution/flick-assembly.json'),
        'envelope': lambda: envelope.check(body),
    }
    return jobs[name]()


if __name__ == '__main__':
    print(json.dumps(check(sys.argv[1]), indent=2))
