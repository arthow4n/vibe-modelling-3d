"""Late CAD edits through the normal lazy inspection and export paths."""
from hashlib import sha256
import json
from math import pi
from pathlib import Path
import subprocess
import sys

import cadquery as cq
import pytest

from cad_inspection.features import feature_inspections


def test_edits_and_inspections_cannot_change_the_other_branches():
    calls = []
    stock = cq.Workplane().box(8, 6, 4).val()

    def blank():
        calls.append('blank')
        return stock

    def finish(shape, x):
        calls.append(x)
        # Mutate the actual input, including on a failed edit.
        shape.move(cq.Location((x, 0, 0)))
        if x == 3:
            raise ValueError('Outside the fixture')
        return shape

    def look(shape, x):
        assert shape.Center().x == pytest.approx(x)
        shape.move(cq.Location((90, 0, 0)))

    choices = {'other': 2, 'selected': 1, 'bad': 3}
    result, inspections = feature_inspections(blank, finish, look,
                                              choices=choices, selected='selected')
    assert result is stock and calls == ['blank', 1]
    choices['other'] = 100
    inspections['selected']()
    with pytest.raises(ValueError, match='Outside the fixture'):
        inspections['bad']()
    inspections['other']()
    inspections['other']()
    assert calls == ['blank', 1, 3, 2, 2]
    assert result.Center().x == pytest.approx(1)


@pytest.mark.parametrize('choices, selected', [
    ({}, 'a'), ({'b': 1}, 'a'), ({'a': 1, 'all': 2}, 'a'),
    ({'a': 0, '../x': 1}, 'a'), ({'sheet': 0}, 'sheet'),
])
def test_bad_feature_choices_fail_before_construction(choices, selected):
    def unexpected(*args):
        pytest.fail('No builder or inspection should run')

    with pytest.raises(ValueError):
        feature_inspections(unexpected, unexpected, unexpected, choices=choices, selected=selected)


def test_invalid_edit_is_never_inspected():
    def finish(shape, keep):
        return shape if keep else None

    opts = dict(choices={'ok': True, 'bad': False}, selected='ok')
    _, inspections = feature_inspections(lambda: cq.Solid.makeBox(1, 1, 1), finish,
                                         lambda *_: pytest.fail('Invalid part'), **opts)
    with pytest.raises(ValueError, match='valid CadQuery shape'):
        inspections['bad']()


def test_inspection_selection_does_not_choose_the_export(tmp_path):
    program = tmp_path / 'bore.py'
    program.write_text("""\
import cadquery as cq
from cad_inspection import Camera, Inspection, Section, View
from cad_inspection.features import feature_inspections
from settings import radius

def blank():
    return cq.Workplane().box(12, 10, 4).val()

def bore(block, r):
    tool = cq.Solid.makeCylinder(r, 6, (0, 0, -3))
    part = block.cut(tool)
    if len(part.Solids()) != 1:
        raise ValueError('Bore removed the block')
    return part

def look(part, r):
    view = View(Camera.named('top'), section=Section((0, 0, 0), (0, 0, 1), 'planar'))
    return Inspection(part, view, f'Radius {r} mm')

result, inspections = feature_inspections(
    blank, bore, look, choices={'large': 3, 'current': radius, 'broken': 20},
    selected='current')
""")
    dimensions = tmp_path / 'settings.py'

    def run(*args, code=0):
        command = Path(__file__).resolve().parents[1] / 'evaluate_model.py'
        process = subprocess.run([sys.executable, str(command), str(program),
                                  '--threads', '1', '--reuse', *args], text=True, capture_output=True)
        assert process.returncode == code, process.stderr + process.stdout
        return json.loads(process.stdout)

    previous = None
    for radius in (1, 2):
        dimensions.write_text(f'radius = {radius}\n')
        report = run('--mesh', '--inspect', 'large', '--inspect', 'current')
        assert report['ok'] and not report['reuse']['geometry']
        assert report['inspection_sheet']['ok']
        assert [row['settings']['purpose'] for row in report['inspections']] == [
            'Radius 3 mm', f'Radius {radius} mm']
        step, mesh = report['exports']
        for item in (step, mesh):
            assert item['ok'] and sha256(Path(item['path']).read_bytes()).hexdigest() == item['sha256']
        actual = cq.importers.importStep(step['path']).val()
        assert actual.isValid() and len(actual.Solids()) == 1
        assert actual.Volume() == pytest.approx(4 * (12*10 - pi*radius**2))
        assert mesh['sha256'] != previous
        previous = mesh['sha256']

    failed = run('--inspect', 'broken', code=1)
    assert not failed['ok'] and not failed['inspections'][0]['ok']
    assert 'Bore removed the block' in failed['errors'][0]['message']
