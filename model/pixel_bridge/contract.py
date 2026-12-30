"""Reviewed Pixel requirements and engineering screens, independent of geometry."""
from hashlib import sha256
import json
from pathlib import Path

from product_verification import Question, UserRequirement, UserSource
from product_verification.contract import Contract

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INVENTORY = HERE / 'notes/verification_sources.json'
# Change deliberately with an explained contract revision. Editing the
# candidate or dropping a fixture cannot redefine the acceptance suite.
EDITION = 'f302506b0a1ac6cd20d6bab72b4589e00a673fefa76307191552a3a351c2b049'


def inventory():
    data = INVENTORY.read_bytes()
    if sha256(data).hexdigest() != EDITION:
        raise ValueError('Unreviewed Pixel contract change')
    return json.loads(data)


def reviewed():
    source = inventory()
    requirements = tuple(UserRequirement(r['id'], r['text'], UserSource(**r['source']),
                                         tuple(r['acceptance_criteria']))
                         for r in source['user_requirements'])
    digital = tuple(Question(key, parent, criterion, mode)
                    for parent, key, mode, criterion in source['digital'])
    physical = tuple(Question(key, parent, criterion, 'physical')
                     for parent, key, criterion in source['physical'])
    if {r.id for r in requirements} != {q.requirement_id for q in digital}:
        raise ValueError('Every Pixel invariant needs a digital obligation')
    return Contract(requirements, digital + physical)
