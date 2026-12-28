"""A matched section of one retained STL and its primary Orca toolpath."""
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

from .render import NS, node, text


def _outline(stl, start, end):
    from vtkmodules.vtkCommonDataModel import vtkPlane
    from vtkmodules.vtkFiltersCore import vtkPolyDataPlaneCutter
    from vtkmodules.vtkIOGeometry import vtkSTLReader

    reader = vtkSTLReader()
    reader.MergingOff()
    reader.SetFileName(str(stl))
    reader.Update()
    shape = reader.GetOutput()
    if not shape.GetNumberOfPolys():
        raise ValueError('No STL triangles')
    direction = (np.array(end)-start)/math.dist(start, end)
    plane = vtkPlane()
    plane.SetOrigin(*start, 0)
    plane.SetNormal(direction[1], -direction[0], 0)
    cut = vtkPolyDataPlaneCutter()
    cut.SetPlane(plane)
    cut.SetInputData(shape)
    cut.Update()
    result = cut.GetOutput()
    if not result.GetNumberOfLines():
        raise ValueError('Cut misses the STL')
    xyz = np.asarray(result.GetPoints().GetData())
    lines = np.asarray(result.GetLines().GetConnectivityArray())
    coords = np.column_stack(((xyz[:, :2]-start) @ direction, xyz[:, 2]))
    return coords[lines].reshape(-1, 2, 2), np.reshape(shape.GetBounds(), (3, 2))


def _placement(gcode, bounds):
    # The evaluator disables rotations and orientation changes for a centred STL.
    # Check the emitted footprint, including its position on this particular bed.
    settings = json.loads((gcode.parent/'effective-settings.json').read_text())
    if (int(settings['raft_layers']) or float(settings['z_offset']) or
            any(settings[k] != ['100%'] for k in ('filament_shrink', 'filament_shrinkage_compensation_z'))):
        raise ValueError('Use one unscaled material with no raft or Z offset')
    footprints = []
    with gcode.open() as stream:
        for line in stream:
            if line.startswith(';LAYER_CHANGE'):
                break
            if line.startswith('EXCLUDE_OBJECT_DEFINE ') and ' POLYGON=' in line:
                footprints.append(np.array(json.loads(line.split(' POLYGON=')[1])))
    if len(footprints) != 1:
        raise ValueError('Need a single object polygon in the Orca header')
    points = footprints[0]
    xy = np.column_stack((points.min(0), points.max(0)))
    delta = xy-bounds[:2]
    # The Q2C polygon is rounded to .001 mm. This is a registration check only.
    if not np.isfinite(delta).all() or np.max(np.ptp(delta, axis=1)) > .002:
        raise ValueError('Plate footprint and STL disagree')
    return (*map(float, delta.mean(1)), float(-bounds[2, 0]))


def retained_plate(run):
    """Match the snapshot, summary and primary toolpath before using any of them."""
    from execution.identity import digest

    folder = Path(run)
    report = json.loads((folder/'summary.json').read_text())
    suffix = Path(report['model']).suffix
    if suffix.lower() != '.stl' or report['placement'] != 'center' or report['sliced_plates'] != [1]:
        raise ValueError('Expected one centred STL plate from the evaluator')
    stl, gcode = folder/('input'+suffix), folder/'plate_1.gcode'
    hashes = (report['input_sha256'], report.get('primary_gcode_sha256', {}).get(gcode.name))
    if (digest(stl), digest(gcode)) != hashes:
        raise ValueError('Unmatched snapshot or G-code. Repeat the slice with --slice-keep-run')
    return report, stl, gcode


def slice_section(run, *, start_mm, end_mm, z_mm):
    """Return SVG bytes and section data in STL coordinates. Use --slice-keep-run."""
    from physical_analysis.manufacturing import path_section

    report, stl, gcode = retained_plate(run)
    start, end, (lo, hi) = (tuple(map(float, s)) for s in (start_mm, end_mm, z_mm))
    if (len(start) != 2 or len(end) != 2 or start == end or lo >= hi or
            not all(map(math.isfinite, (*start, *end, lo, hi)))):
        raise ValueError('Use a finite nonzero XY cut and increasing Z limits')
    edges, bounds = _outline(stl, start, end)
    dx, dy, dz = _placement(gcode, bounds)
    rows = path_section(gcode, start_mm=(start[0]+dx, start[1]+dy),
                        end_mm=(end[0]+dx, end[1]+dy), z_mm=(lo+dz, hi+dz))
    for row in rows:
        row['z_mm'] = tuple(z-dz for z in row['z_mm'])
    data = {
        'start_mm': start, 'end_mm': end, 'z_mm': (lo, hi), 'bed_translation_mm': (dx, dy, dz),
        'stl_sha256': report['input_sha256'], 'gcode_sha256': report['primary_gcode_sha256'][gcode.name],
        'bands': rows,
    }
    return _draw(edges, data, Path(report['model']).name), data


def _draw(edges, data, name):
    (x, y), (a, b), (lo, hi) = data['start_mm'], data['end_mm'], data['z_mm']
    length = math.hypot(a-x, b-y)
    scale = min(824/length, 490/(hi-lo))
    w, h = length*scale, (hi-lo)*scale
    x0, y0 = (904-w)/2, 100
    colors = {'part': '#3b887e', 'bridge': '#5675ae', 'auxiliary': '#b1a3b7'}
    height = math.ceil(157+h)
    root = ET.Element('{'+NS+'}svg', width='904', height=str(height), viewBox=f'0 0 904 {height}')
    node(root, 'rect', width='100%', height='100%', fill='#f8faf9')
    text(root, 26, 29, name[:42], font_size=19, font_weight='bold')
    text(root, 878, 27, f'STL {data["stl_sha256"][:12]}   ·   G-code {data["gcode_sha256"][:12]}',
         text_anchor='end', fill='#456263')
    text(root, 26, 53, f'STL mm    ({x:g}, {y:g}) → ({a:g}, {b:g})      Z {lo:g} to {hi:g}')
    if not any(row['kind'] != 'auxiliary' for row in data['bands']):
        text(root, 878, 53, 'No part paths in this window', fill='#91341c', text_anchor='end', font_weight='bold')
    text(root, 26, 78, 'STL outline', fill='#b53f24', font_weight='bold')
    for i, label in enumerate(('Part', 'Bridge', 'Auxiliary')):
        node(root, 'rect', x=135+100*i, y=67, width=14, height=12, fill=colors[label.lower()])
        text(root, 156+100*i, 78, label)
    power = 10**math.floor(math.log10(95/scale))
    mm = max(n*power for n in (1, 2, 5) if n*power*scale <= 95.01)
    text(root, 862-mm*scale, 76, f'{mm:g} mm', text_anchor='end')
    node(root, 'rect', x=871-mm*scale, y=70, width=mm*scale, height=3, fill='#1d3638')
    node(root, 'rect', x=x0, y=y0, width=w, height=h, fill='white', stroke='#becfce')
    clip = node(node(root, 'defs'), 'clipPath', id='cut')
    node(clip, 'rect', x=x0, y=y0, width=w, height=h)
    group = node(root, 'g', clip_path='url(#cut)')
    for row in data['bands']:
        low, high = row['z_mm']
        for left, right in row['intervals_mm']:
            node(group, 'rect', x=x0+left*scale, y=y0+(hi-high)*scale, width=(right-left)*scale,
                 height=(high-low)*scale, fill=colors[row['kind']], stroke='#f8faf9',
                 stroke_width=min(.45, .15*scale*min(high-low, right-left)))
    keep = ((edges[:, :, 0].max(1) >= 0) & (edges[:, :, 0].min(1) <= length) &
            (edges[:, :, 1].max(1) >= lo) & (edges[:, :, 1].min(1) <= hi))
    lines = edges[keep]*[scale, -scale]+[x0, y0+hi*scale]
    d = ''.join(f'M{i:.2f} {j:.2f}L{p:.2f} {q:.2f}' for (i, j), (p, q) in lines)
    if not d:
        raise ValueError('No STL outline in this window. Widen it to include a reference edge')
    node(group, 'path', d=d, fill='none', stroke='#b53f24', stroke_width=1.6)
    text(root, 26, y0+h+34, 'Nominal stroke widths and heights. Layer lines are guides. No allowance for spreading or sag.')
    node(root, 'metadata').text = json.dumps(data)
    return ET.tostring(root, encoding='utf-8')
