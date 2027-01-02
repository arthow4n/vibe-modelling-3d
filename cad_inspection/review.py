"""Portable, offline review of the evaluator's current result or inspected poses."""
from base64 import b64encode
import gzip
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import cadquery as cq
import numpy as np
from OCP.BRepClass3d import BRepClass3d

from assembly_geometry import MotionResult
from assembly_geometry.installation import matrix as _matrix
from .render import paths, shape_digest, subject_parts, world_point
from .spec import Arrow, Camera

TEMPLATE = Path(__file__).with_name('review.html')
SKETCH = TEMPLATE.with_name('sketch')
if not SKETCH.is_dir():  # In a checkout the same source also serves Pages.
    SKETCH = TEMPLATE.parents[1] / 'docs/sketch'
DEFAULT = '#73958f'


def review_template():
    """Inline the shared editor so a saved review still works on file://."""
    selection = (SKETCH / 'selection.js').read_text()
    names = (SKETCH / 'portable.txt').read_text().splitlines()
    scripts = '\n'.join((SKETCH / name).read_text() for name in names)
    # The manifest orders the dependencies of this single ES module.
    scripts = re.sub(r"^import \{[^}]+\} from '\./[\w-]+\.mjs'$", '', scripts, flags=re.M)
    if '</script' in (scripts + selection).lower() or re.search(r'^import\b', scripts, re.M):
        raise ValueError('Cannot inline the sketch editor')
    return TEMPLATE.read_text().replace('REVIEW_SELECTION', selection).replace('REVIEW_SKETCH', scripts)


def compact_surface(part, *, tolerance=.044, angular=.155):
    """Exterior of one solid in hundredths of a mm for Pages' orbit views.

    Weld duplicate vertices. Drop enclosed air pockets, including those
    with more area than the outside. This is a display mesh only.
    """
    solid, = part.Solids()
    shell = cq.Shell(BRepClass3d.OuterShell_s(solid.wrapped)).copy(mesh=False)
    points, faces = shell.tessellate(tolerance, angular)
    ids, order, indices = {}, [], []
    for p in points:
        key = tuple(round(v * 100) for v in p.toTuple())
        order.append(ids.setdefault(key, len(ids)))
    for face in faces:
        tri = tuple(order[i] for i in face)
        if len(set(tri)) == 3:
            indices.extend(tri)
    if not indices:
        raise ValueError('No surface at this display resolution')
    return [[v for xyz in ids for v in xyz], indices]


def _mesh(shape):
    # Display meshing must never change a native part or inherit coarser
    # triangles from an export. Keep the per-face seams for sharp edges.
    copy = shape.copy(mesh=False)
    vertices, triangles = copy.tessellate(.08, .16)
    if not triangles:
        raise ValueError('Interactive review needs surfaces. Use --inspect for line work.')
    xyz = np.array([v.toTuple() for v in vertices], dtype='<f4')
    faces = np.array(triangles, dtype='<u4')
    if not np.isfinite(xyz).all() or faces.max() >= len(xyz):
        raise ValueError('Invalid display mesh')
    raw = xyz.tobytes() + faces.tobytes()
    return dict(vertices=len(xyz), data=b64encode(gzip.compress(raw, 4, mtime=0)).decode())


def _result_parts(subject, shown):
    """Preserve names in ordinary assemblies and legacy show_object scripts."""
    if shown:
        from evaluate_model import selected_shape
        for index, (obj, name, color) in enumerate(shown, 1):
            yield name or f'Part {index}', selected_shape(obj), color
    elif isinstance(subject, cq.Assembly):
        for shape, path, location, color in subject:
            rgb = None
            if color:
                rgb = '#' + ''.join(f'{round(x*255):02x}' for x in color.toTuple()[:3])
            yield path.removeprefix(subject.name + '/'), shape.moved(location), rgb
    else:
        part = subject_parts(subject)[0]['subject']
        solids = part.Solids()
        if len(solids) > 1 and sum(len(s.Faces()) for s in solids) == len(part.Faces()):
            for index, solid in enumerate(solids, 1):
                yield f'Part {index}', solid, None
        else:
            yield 'Model', part, None


def _evidence(checked):
    if checked is None or checked.guide:
        return None
    answer = checked.answer
    if not isinstance(answer, MotionResult):
        return dict(pair=answer.to_dict())
    # The displayed assembly is already AT selected_sample. Recover world
    # deltas from recorded absolute poses. Never call a motion function twice
    # or move a subtree when only the named geometry was checked.
    selected = answer.samples.index(checked.selected_sample)
    inverse = cq.Location(*answer.poses[selected]).inverse
    matrices = [_matrix(cq.Location(*pose) * inverse) for pose in answer.poses]
    return dict(moving=answer.moving, selected=selected, matrices=matrices,
                parameter=answer.parameter, units=answer.units, samples=answer.samples,
                status=answer.status, results=[r.to_dict() for r in answer.results])


def _assembly(checked, components):
    """Keep the exact checkpoints. Extra display frames have no pair verdict."""
    answer = checked.answer
    data = dict(checked.guide, **answer.summary(), limits=answer.limits, poses=[], frames=[])
    frames = data['frames']
    for i, pose in enumerate(answer.poses):
        # A pair may touch at several far-apart pads. Keep each area
        # independently visible and addressable in the close-up.
        hits = [dict(components([('overlap', solid, '#e73425')])[0], first=a, second=b)
                for a, b, common in pose.overlaps for solid in common.Solids()]
        pairs = [{k: v for k, v in r.to_dict().items() if v is not None
                  and k not in ('limits', 'requirement', 'configuration')} for r in pose.pairs]
        data['poses'].append(dict(at=pose.at, frame=len(frames), status=pose.status, pairs=pairs, hits=hits))
        frames.append(pose.delta)
        if i+1 < len(answer.poses):
            span = answer.poses[i+1].at-pose.at
            move = answer.step.moves[int(pose.at)]
            count = math.ceil(span*max(72, abs(move.turn_deg)/4))
            for j in range(1, count):
                frames.append(_matrix(answer.step.pose(pose.at+span*j/count)))
    return data


def _assembly_panels(panel, guide, name):
    """Start, a revealing sample, and the target. Fit one row per operation."""
    poses = guide['poses']
    middle = len(poses)//2
    peak = guide.get('maximum_sampled_overlap')
    if peak and peak['overlap_mm3']:
        middle = peak['sample']
    elif guide.get('first_failed') or guide.get('first_inconclusive'):
        middle = (guide.get('first_failed') or guide['first_inconclusive'])['sample']
    middle = max(1, min(middle, len(poses)-2))
    prefix = 'Trial' if guide['trial_of'] else str(guide['steps'].index(name)+1)
    for index, title in [(0, prefix+' · '+panel['title']), (middle, 'On the way'), (len(poses)-1, 'Target')]:
        pose = poses[index]
        pose['still'] = True
        parts = [dict(p, placement=guide['frames'][pose['frame']]) if p['name'] in guide['moving'] else p
                 for p in panel['parts']]
        if pose['status'] != 'passed':
            title += ' · '+('overlap' if pose['hits'] else pose['status'])
        elif index == len(poses)-1 and guide['status'] != 'passed':
            title += ' · path '+guide['status']
        yield dict(panel, title=title, parts=parts, installation=name, hits=pose['hits'])


def _assembly_stills(image, scenes):
    """Give small screens a single legible still with its matching measurements."""
    from PIL import Image
    board = Image.open(BytesIO(image))
    width, height = board.width//3, board.height//len(scenes)
    for row, scene in enumerate(scenes):
        poses = scene['assembly']['poses']
        for col, pose in enumerate(p for p in poses if p.get('still')):
            pic = board.crop((col*width+1, row*height+54, (col+1)*width-1, (row+1)*height-8))
            buf = BytesIO()
            pic.save(buf, 'PNG')
            pose['still'] = b64encode(buf.getvalue()).decode()


def _fixed_section(section, evidence):
    """A cap can move with the part only if every pose preserves the same half-space."""
    if not section or section.mode != 'cutaway':
        return False
    normal = np.asarray(section.normal)
    normal /= np.linalg.norm(normal)
    for matrix in (evidence or {}).get('matrices', ()):
        if not np.allclose(normal @ matrix, [*normal, 0], rtol=0, atol=1e-10):
            return False
    return True


def _shading(meshes, scenes):
    """Keep missing or crashing GL drivers out of the CAD worker and exports."""
    data = json.dumps(dict(meshes=meshes, scenes=scenes)).encode()
    env = os.environ.copy()
    env['VTK_SMP_MAX_THREADS'] = env['LP_NUM_THREADS'] = env.get('ENGINEERING_LEASE_THREADS', '1')
    env['MESA_SHADER_CACHE_DISABLE'] = 'true'
    result = subprocess.run([sys.executable, '-I', str(TEMPLATE.with_name('shading.py'))],
                            input=data, capture_output=True, env=env)
    if result.returncode or not result.stdout.startswith(b'\x89PNG\r\n\x1a\n'):
        reason = result.stderr.decode(errors='replace')[-600:] or f'exit {result.returncode}'
        return None, 'Shaded PNG unavailable. Check VTK/EGL. '+reason
    return result.stdout, None


def _walkthroughs(scenes):
    """Only advertise complete plans. A trial or a partial selection stays inspectable."""
    steps = {s['name']: s for s in scenes if s.get('assembly') and not s['assembly']['trial_of']}
    routes = []
    for name, scene in steps.items():
        names = scene['assembly']['steps']
        if name != names[0] or not all(k in steps and steps[k]['assembly']['steps'] == names for k in names):
            continue
        # A formed part must match its declared, separately checked envelope
        # at every subsequent pickup. Other parts cannot change at all.
        final = {p['name']: p['mesh'] for p in steps[names[-1]]['parts']}
        def matches(s):
            a = s['assembly']
            if any(r['status'] != 'passed' for r in a.get('formed_fit', ())):
                return False
            for p in s['parts']:
                mesh = p['mesh']
                if 'formed_mesh' in a and p['name'] in a['moving']:
                    mesh = a['formed_mesh']
                if mesh is None or final.get(p['name']) != mesh:
                    return False
            return True
        if all(matches(steps[k]) for k in names):
            routes.append(names)
    return routes


def build(source, subject, shown, inspections, retained, *, first_look=False):
    """Make a self-contained HTML file. Drawings stay at the exact inspected pose."""
    meshes, indices, scenes = [], {}, []

    def components(parts, *, instances=False):
        items = []
        for name, shape, color in parts:
            # Share the local mesh only when the actual BRep matches. A
            # flexible part can have the same name and change between poses.
            item = dict(name=str(name))
            if instances and not shape.wrapped.Location().IsIdentity():
                item['placement'] = _matrix(shape.location())
                shape = shape.located(cq.Location())
            key = shape_digest(shape)
            if key not in indices:
                indices[key] = len(meshes)
                meshes.append(_mesh(shape))
            if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
                color = DEFAULT
            items.append(dict(item, mesh=indices[key], color=color))
        if not items or len(set(p['name'] for p in items)) != len(items):
            raise ValueError('Review needs distinct part names')
        return items

    def axes(camera):
        return [v.toTuple() for v in camera.axes]

    views = []
    for row in inspections:
        name = row['name']
        inspection, prepared, checked = retained[name]
        # A series can move the same assembly again at the next sample.
        # Use the uncut snapshot and anchors captured for this drawing.
        displayed, parts = prepared.displayed, prepared.parts
        locations = prepared.settings['component_locations']
        view = inspection.view
        colors = dict(view.colors)
        visible = components(((key, part, colors.get(key)) for key, part in parts.items()),
                             instances='series' in row)
        evidence = _evidence(checked)
        cut = frame = plane = None
        if view.section and view.section.mode == 'cutaway':
            # Reuse the actual CAD cut from the drawing, back in world coordinates.
            inverse = view.camera.matrix().inverse()
            cut = components((key, shape.transformShape(inverse), colors.get(key))
                             for key, shape in displayed.items())
            n = cq.Vector(*view.section.normal).normalized()
            plane = (*n.toTuple(), n.dot(cq.Vector(*view.section.origin)))
        if view.frame.region:
            frame = [world_point(p, locations) for p in view.frame.region.corners()]
        # Reuse the drawing's anchors. During rigid playback these annotations
        # belong only to the pose for which the drawing was prepared.
        arrows = [dict(start=world_point(a.start, locations), end=world_point(a.end, locations),
                       text=a.text, color=a.color) for a in view.annotations if isinstance(a, Arrow)]
        title = inspection.title or name.replace('_', ' ')
        # The board always shows the inspected pose. Only send a moving
        # cut to the browser if it stays correct at every linked position.
        panel = dict(title=title, axes=axes(view.camera), parts=cut or visible, plane=plane,
                     frame=frame, series=row.get('series'), arrows=arrows)
        if view.section and view.section.mode == 'planar':
            curves = paths(displayed, planar=True, show_hidden=False)
            panel['contours'] = [(colors.get(key, '#263c40'), lines)
                                 for key, (_, lines) in curves.items()]
        guide = _assembly(checked, components) if checked and checked.guide else None
        if guide:
            views.extend(_assembly_panels(panel, guide, name))
        elif row.get('series', {}).get('still', True):
            views.append(panel)
        if cut and not _fixed_section(view.section, evidence):
            cut = plane = None
        scenes.append(dict(name=name, title=title,
                           series=row.get('series'), arrows=arrows,
                           purpose=checked.caption if checked and checked.caption else inspection.purpose,
                           axes=axes(view.camera), parts=visible, frame=frame, cut=cut, plane=plane,
                           evidence=evidence, section=view.section.mode if view.section else None,
                           drawing=b64encode(Path(row['path']).read_bytes()).decode() if 'path' in row else None))
        if guide:
            scenes[-1]['assembly'] = guide
    if not scenes:
        scenes.append(dict(name='result', title='Model', purpose='', axes=axes(Camera.named('isometric')),
                           parts=components(_result_parts(subject, shown))))
        views = [dict(title=view.title(), axes=axes(Camera.named(view)), parts=scenes[0]['parts'])
                 for view in ('isometric', 'top', 'front', 'right')]
    if first_look:
        # Preserve sequence framing, strip the explanation and result overlays.
        neutral = [dict(v, title=f'{i:02}', arrows=[], hits=[], neutral=True)
                   for i, v in enumerate(views, 1)]
        image, warning = _shading(meshes, neutral)
        if not image:
            raise RuntimeError(warning)
        return None, image, {}
    image, warning = _shading(meshes, views)
    data = dict(source=source.name, scenes=scenes, meshes=meshes)
    for scene in scenes:
        guide = scene.get('assembly')
        if guide and 'formed_digest' in guide:
            guide['formed_mesh'] = indices.get(guide.pop('formed_digest'))
    routes = _walkthroughs(scenes)
    if routes:
        data['walkthroughs'] = routes
    if image and all(s.get('assembly') for s in scenes):
        _assembly_stills(image, scenes)
    elif image and not all(s.get('drawing') for s in scenes):
        data['fallback'] = b64encode(image).decode()
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(',', ':'))
    # Never parse model names, part labels, or commentary as markup or code.
    # A revision identifies both the recorded poses and how they are shown.
    template = review_template()
    if routes:
        # Only complete walkthroughs need local video playback and a worker.
        # Keep network sources disabled, including inside the worker.
        template = template.replace('img-src data:', 'img-src data:; worker-src blob:; media-src blob:')
        for marker, filename in (('PLAYER', 'walkthrough.js'), ('MOVIE', 'assembly_movie.js'),
                                 ('EXPORT', 'export_video.js')):
            script = TEMPLATE.with_name(filename).read_text()
            if marker == 'MOVIE':
                # The same encoder serves the online product reviews. Portable
                # guides embed a classic worker, including when built from a wheel.
                encoder = TEMPLATE.with_name('mp4.mjs')
                if not encoder.is_file():
                    encoder = TEMPLATE.parents[1] / 'docs/objects/mp4.mjs'
                script = re.sub(r'^export ', '', encoder.read_text(), flags=re.M) + script
            template = template.replace(f'/* ASSEMBLY_{marker} */', script)
    revision = hashlib.sha256((template+'\0'+payload).encode()).hexdigest()[:12]
    contents = template.replace('REVIEW_ID', revision).replace(
        'REVIEW_DATA', payload.replace('<', r'\u003c'))
    details = dict(revision=revision, scenes=[s['name'] for s in scenes], unique_meshes=len(meshes))
    if routes:
        details['walkthrough'] = dict(link='#play=all', steps=routes[0])
        if len(routes) > 1:
            details['walkthroughs'] = [dict(link='#play=all&start='+route[0], steps=route) for route in routes]
    if any(not row.get('series', {}).get('still', True) for row in inspections):
        details['stills'] = [row['name'] for row in inspections if row.get('series', {}).get('still', True)]
    if warning:
        details['warning'] = warning
    return contents.encode(), image, details
