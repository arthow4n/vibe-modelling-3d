"""Audit the exact retained centre slices including their brims."""
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import sys

import numpy as np

from model.pixel_grip.paths import clear_span
from model.pixel_harbour.paths import start_evidence
from physical_analysis.manufacturing import orca_linear_paths, section_coverage


def sections(name, layers, origin):
    """Check selected straight walls at their measured centred bed coordinates.

    Intersect the actual line capsules at one X station in every layer of
    the straight stem. The rolled mouth, barb and fillets need other checks.
    """
    if name == 'spacer':
        stations = [('ring', 0., 27.6, 1.8)]
    else:
        trial, cove = name.endswith('_trial'), name.startswith('cove')
        if trial:
            # Outer bounds of each sample are centred in layouts.plate.
            catch = (-39., -57.5) if cove else (-40., -15.85)
            seats = [(54., 5.225 if cove else .225)]
        elif cove:
            catch = (12., -7.25)
            seats = [(103., -91.9), (46., -91.9)]
        else:
            catch = (47., -116.55)
            seats = [(-103., -31.4), (-46., -31.4)]
        stations = [('catch', *catch, 1.6)]
        for i, (x, y) in enumerate(seats):
            for sign in (-1, 1):
                stations.append((f'jaw {i+1} {sign:+d}', x, y+sign*16.05, 1.5))
    rows = []
    for label, x, y, width in stations:
        x = round(x+origin[0], 4)
        y = round(y+origin[1], 4)
        span = (y-width/2, y+width/2)
        readings = [section_coverage(layers[i], x_mm=x, z_mm=i*.2, span_mm=span)
                    for i in range(18, 106)]
        low = min(r['filled_width_mm'] for r in readings)
        gap = max(r['internal_gap_mm'] for r in readings)
        rows.append(dict(feature=label, station_mm=[x, y], layers=[18, 105], width_mm=width,
                         minimum_filled_mm=round(low, 4), maximum_gap_mm=round(gap, 4)))
    return rows


def inspect(name, job):
    path = Path(job['kept_run_directory'])/'plate_1.gcode'
    if (sha256(path.read_bytes()).hexdigest() != job['primary_gcode_sha256'][path.name]
            or job['placement'] != 'center' or not job['ok']):
        raise ValueError(f'Check retained plate and placement {path}')
    layers = defaultdict(list)
    for stroke in orca_linear_paths(path):
        z, width, role = stroke[4:]
        if abs(z*5-round(z*5)) > .00001 or width <= 0. or role.startswith('Support'):
            raise ValueError(f'Inspect line at {z} mm in {path}')
        layers[round(z*5)].append(stroke)
    if set(layers) != set(range(1, max(layers)+1)):
        raise ValueError('Missing layer')
    # Include each programmed line's half-width. A positive lower bound
    # separates even the rectangular bounds from the Q2C front-left zone.
    data = np.array([s[:6] for layer in layers.values() for s in layer])
    lo = np.minimum(data[:, :2], data[:, 2:4])-data[:, 5:6]*.5
    hi = np.maximum(data[:, :2], data[:, 2:4])+data[:, 5:6]*.5
    separated = np.maximum(lo[:, 0]-11., lo[:, 1]-16.)
    result = dict(xy_min=lo.min(axis=0).round(4).tolist(), xy_max=hi.max(axis=0).round(4).tolist(),
                  plate_margin_mm=round(float(min(lo.min(), 270.-hi.max())), 4),
                  excluded_corner_margin_mm=round(float(separated.min()), 4),
                  layers=max(layers), strokes=len(data))
    result.update(start_evidence(layers))
    # In centre mode Orca can still offset the whole job to avoid the
    # excluded corner. Read the actual bounding polygon. Do not silently
    # probe the unclipped coordinate or rotate individual components.
    with path.open() as stream:
        header = next(line for line in stream if line.startswith('EXCLUDE_OBJECT_DEFINE '))
    polygon = json.loads(header.split(' POLYGON=')[1])
    origin = [round((min(c)+max(c))/2., 4) for c in zip(*polygon)]
    result['bbox_centre_mm'] = origin
    result['walls'] = sections(name, layers, origin)
    bridges = []
    for n, layer in layers.items():
        for stroke in layer:
            if stroke[-1] != 'Bridge':
                continue
            x, y, a, b = stroke[:4]
            length = hypot(x-a, y-b)
            if length:
                bridges.append((clear_span(stroke, layers[n-1]), length, stroke))
    result['bridge_commands'] = len(bridges)
    if bridges:
        span, _, example = max(bridges)
        result.update(maximum_open_span_mm=round(span, 4), bridge_example=example,
                      longest_bridge_command_mm=round(max(b[1] for b in bridges), 4))
    return result


if __name__ == '__main__':
    reports = Path(sys.argv[1])
    output = Path(sys.argv[2])
    jobs = []
    for name in ('cove_trial', 'rail_trial', 'cove_case', 'rail_case', 'spacer'):
        run = json.loads((reports/(name+'.json')).read_text())
        bed, = json.loads((reports/(name+'_exchange.json')).read_text())
        plate = run['slice']
        if (not run['ok'] or bed['name'] != name or bed['stl_sha256'] != plate['input_sha256']
                or bed['orca']['primary_gcode_sha256'] != plate['primary_gcode_sha256']):
            raise ValueError(f'Unmatched exchange and Orca inputs for {name}')
        bed['commands'] = inspect(name, plate)
        bed['settings'] = {k:plate['effective_settings'][k] for k in (
            'printer_model','nozzle_diameter','layer_height','filament_type',
            'filament_settings_id','wall_loops','sparse_infill_density','brim_width')}
        print(name, bed['commands'], flush=True)
        jobs.append(bed)
    output.write_text(json.dumps(jobs, indent=2)+'\n')
