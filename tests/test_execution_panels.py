"""Sealed sandwich panels through the native CAD and evaluator paths."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import cadquery as cq
import pytest

from cad_inspection.exchange import compare
from cad_inspection.panels import TiePanel, enclose_panels


GRID = TiePanel(plane='XY', centre=(0, 0, 0), width=10, height=8, thickness=.4,
                tie=.8, columns=(-3., 0., 3.), rows=(-2., 2.))


@pytest.mark.parametrize('plane', ['XY', 'XZ', 'YZ'])
def test_all_ties_match_box_cuts_on_offset_stock(plane):
    p = replace(GRID, plane=plane, centre=(17, -8, 41), columns=(2.7, -3.1), rows=(-1.8, .2, 2.5))
    frame = cq.Plane.named(plane, p.centre)

    def box(w, h, t, u=0, v=0):
        return cq.Workplane(frame).center(u, v).box(w, h, t).val()

    stock = box(12, 10, 2)
    ties = [box(p.tie, p.tie, 1, x, y) for x in p.columns for y in p.rows]
    control = stock.cut(box(10, 8, .4).cut(*ties))
    part = enclose_panels(stock, p)
    assert part.isValid() and len(part.Shells()) == 2
    assert len(stock.Shells()) == 1
    assert not control.cut(part).Solids() and not part.cut(control).Solids()
    for x in p.columns:
        for y in p.rows:
            assert part.isInside(frame.toWorldCoords((x, y, 0)))
    for z, material in ((-.8, True), (0, False), (.8, True)):
        assert part.isInside(frame.toWorldCoords((0, 0, z))) == material


@pytest.mark.parametrize('change', [
    dict(plane='bad'), dict(centre=(1, 2)), dict(centre=(0, 0, float('inf'))),
    dict(width=0), dict(height=float('nan')), dict(tie=-.1), dict(thickness=0),
    dict(columns=()), dict(rows=(float('nan'),)), dict(columns=(-4.6,)),
    dict(rows=(3.7,)), dict(rows=(.8, 0)), dict(columns=(0, .7)), dict(columns=(1, 1)),
])
def test_bad_sketch_is_rejected_before_extrusion(change):
    with pytest.raises(ValueError):
        replace(GRID, **change)


def test_separated_boxes_must_also_be_inside_and_clear_of_the_whole_boundary():
    stock = cq.Workplane().box(12, 10, 2).val()
    for shift in (1, 1.1, 12):
        with pytest.raises(ValueError, match='strictly inside'):
            enclose_panels(stock.translate((shift, 0, 0)), GRID)
    # Neither a sub-tolerance gap nor an oversized box around the stock is safe.
    for p in (replace(GRID, centre=(0, 0, .8-1e-7)),
              replace(GRID, width=14, height=12, thickness=4)):
        with pytest.raises(ValueError, match='strictly inside'):
            enclose_panels(stock, p)
    # Centre and all eight corners stay inside. A port cuts into one face.
    pierced, = stock.cut(cq.Solid.makeCylinder(.3, 5, (2, 1, -2))).Solids()
    with pytest.raises(ValueError, match='strictly inside'):
        enclose_panels(pierced, GRID)
    with pytest.raises(ValueError, match='finite'):
        enclose_panels(stock.reverse(), GRID)
    with pytest.raises(ValueError, match='exterior'):
        enclose_panels(enclose_panels(stock, GRID), GRID)
    with pytest.raises(ValueError, match='TiePanels'):
        enclose_panels(stock)
    for dz in (0, .39, .4):
        with pytest.raises(ValueError, match='separated'):
            enclose_panels(stock, GRID, replace(GRID, centre=(0, 0, dz)))
    nested = replace(GRID, width=9, height=7, thickness=.2)
    with pytest.raises(ValueError, match='separated'):
        enclose_panels(stock, GRID, nested)


def test_open_channel_uses_a_regular_cut():
    stock = cq.Workplane().box(12, 10, 2).val()
    panel = replace(GRID, centre=(0, 0, .9))
    with pytest.raises(ValueError, match='strictly inside'):
        enclose_panels(stock, panel)
    opened, = stock.cut(panel.cutter()).Solids()
    assert opened.isValid() and len(opened.Shells()) == 1
    assert opened.Volume() == pytest.approx(240 - .3*(80 - 6*.8**2))
    assert opened.isInside((0, 2, .9)) and not opened.isInside((1, 0, .9))


def test_edit_and_failed_panel_do_not_publish_stale_step_or_mesh(tmp_path):
    source = tmp_path / 'plate.py'
    source.write_text("""\
import cadquery as cq
from cad_inspection.panels import TiePanel, enclose_panels
from edit import offset

def panel(z):
    return TiePanel(plane='XY', centre=(0, 0, z), width=10, height=8, thickness=.4,
                    tie=.8, columns=(-3., 0., 3.), rows=(-2., 2.))

result = enclose_panels(cq.Workplane().box(12, 10, 2).val(), panel(-.4), panel(offset))
""")

    def run(offset, code):
        (tmp_path / 'edit.py').write_text(f'offset = {offset}\n')
        cli = Path(__file__).resolve().parents[1] / 'evaluate_model.py'
        proc = subprocess.run([sys.executable, str(cli), str(source), '--threads', '1',
                               '--reuse', '--mesh'], text=True, capture_output=True)
        assert proc.returncode == code, proc.stderr + proc.stdout
        return json.loads(proc.stdout)

    previous = None
    for z in (.3, .6):
        report = run(z, 0)
        assert report['ok'] and not report['reuse']['geometry']
        step, mesh = report['exports']
        assert mesh['sha256'] != previous
        previous = mesh['sha256']
        checked = compare(step['path'], mesh_path=mesh['path'], mm=.001, fraction=.0001)
        assert checked['solids'] == 1 and checked['enclosed_voids'] == 2
        part, = cq.importers.importStep(step['path']).solids().vals()
        assert part.isInside((1, 0, .3)) == (z == .6)
        assert part.isInside((0, 2, z)) and not part.isInside((1, 0, z))

    failed = run(0, 1)
    assert not failed['ok'] and failed['exports'] == []
    assert 'separated' in failed['errors'][0]['message']
    for item in (step, mesh):
        assert sha256(Path(item['path']).read_bytes()).hexdigest() == item['sha256']
