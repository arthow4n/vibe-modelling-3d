"""Can the archived first-contact calculation represent a known working action?"""
import json
from pathlib import Path

from execution.experiment import Control, Experiment, Limit
from product_verification import Status

root = Path(__file__).resolve().parents[2]
record = json.loads((root/'model/pixel_harbour/notes/contact.json').read_text())
any_start = dict(curl='any', friction='any')


def best_arm(_, *, curl, friction):
    # Optimistic friction-cone bound on opening moment per unit normal force.
    # A rigid stop or visible air gap supplies no skin-contact measurement.
    arms = [arm for start in record['starts'] for trial in start['trials']
            if 'contact' in trial and curl in ('any', trial['ratio'])
            for mu, arm in zip(record['coefficients'], trial['contact']['upper'], strict=True)
            if friction in ('any', mu)]
    return {'opening_arm': max(arms, default=None)}


experiment = Experiment(
    question='Can even the most favourable sampled first pad contact drive the ring open?',
    mode='simulation', measure=best_arm, action='Curl from the recorded clear resting starts.',
    assumptions='Fixed ring at first contact. One moving finger. Unmeasured commercial geometry.',
    vary={'curl': ('any', *record['ratios']), 'friction': ('any', *record['coefficients'])},
    feasible=lambda curl, friction: (curl == 'any') == (friction == 'any'),
    limits={'opening_arm': Limit('mm', minimum=0, parts=('middle pad', 'ring'))},
    controls=(Control('Commercial draw works (model/pixel_harbour/notes/contact.md). '
                      'The proxy needs at least one plausible drive, actual route unknown.',
                      Status.PASS, {}, any_start),))
