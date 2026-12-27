"""Cross-section registration, missing walls and stale or unsupported inputs."""
import json
import xml.etree.ElementTree as ET

import cadquery as cq
import pytest

from cad_inspection import slice_section
from cad_inspection.render import png
from execution.identity import digest


@pytest.fixture
def plate(tmp_path):
    model = tmp_path/'input.stl'
    shape = cq.Workplane().box(10, 2, 2, centered=False).translate((4, 7, 3))
    cq.exporters.export(shape, str(model))
    gcode = tmp_path/'plate_1.gcode'
    gcode.write_text('EXCLUDE_OBJECT_DEFINE NAME=fixture POLYGON=[[102,19],[112,19],[112,21],[102,21]]\n'
                     'G90\nM83\n;LAYER_CHANGE\n;HEIGHT:.2\n;TYPE:Outer wall\n;WIDTH:.4\n'
                     'G1 X102.2 Y19 Z.2\nG1 Y21 E.01\nG1 X111.8 Y21\nG1 Y19 E.01\n')
    report = dict(placement='center', model='Cup&Lid.stl', sliced_plates=[1], input_sha256=digest(model),
                  primary_gcode_sha256={'plate_1.gcode': digest(gcode)})
    (tmp_path/'summary.json').write_text(json.dumps(report))
    settings = dict(filament_shrink=['100%'], filament_shrinkage_compensation_z=['100%'],
                    raft_layers='0', z_offset='0')
    (tmp_path/'effective-settings.json').write_text(json.dumps(settings))
    return tmp_path


def test_section_matches_the_slice_and_preserves_a_missing_layer(plate):
    svg, data = slice_section(plate, start_mm=(15, 8), end_mm=(3, 8), z_mm=(3, 4))
    assert png(svg).startswith(b'\x89PNG')
    assert json.loads(ET.fromstring(svg).find('{*}metadata').text)['gcode_sha256'] == data['gcode_sha256']
    assert data['bed_translation_mm'] == (98, 12, -3)
    band, = data['bands']
    assert band['z_mm'] == pytest.approx((3, 3.2))
    left, right = band['intervals_mm']
    assert left == pytest.approx((1, 1.4))
    assert right == pytest.approx((10.6, 11))
    svg, data = slice_section(plate, start_mm=(3, 8), end_mm=(15, 8), z_mm=(3.3, 4))
    assert b'No part paths' in svg and not data['bands']


@pytest.mark.parametrize('bad', ['input.stl', 'plate_1.gcode', 'shape', 'shrink', 'assembly'])
def test_unmatched_inputs_do_not_produce_a_comparison(plate, bad):
    report = json.loads((plate/'summary.json').read_text())
    if bad == 'shape':
        gcode = plate/'plate_1.gcode'
        gcode.write_text(gcode.read_text().replace('112,19', '113,19'))
        report['primary_gcode_sha256'][gcode.name] = digest(gcode)
    elif bad == 'shrink':
        path = plate/'effective-settings.json'
        path.write_text(path.read_text().replace('100%', '99%'))
    elif bad == 'assembly':
        report['placement'] = 'assembly'
    else:
        (plate/bad).write_text('different')
    (plate/'summary.json').write_text(json.dumps(report))
    with pytest.raises(ValueError):
        slice_section(plate, start_mm=(3, 8), end_mm=(15, 8), z_mm=(3, 4))
