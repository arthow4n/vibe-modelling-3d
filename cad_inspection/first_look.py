"""Use the ordinary review meshes and renderer without diagnostic scene selection."""
import re

import cadquery as cq

from assembly_geometry.installation import matrix
from . import review
from .render import paths, shape_digest, world_point
from .spec import Camera, vector


def board(subject, shown, inspections, retained):
    meshes, indices, panels = [], {}, []

    def part(shape, color, *, instance=False):
        placement = {}
        if instance and not shape.wrapped.Location().IsIdentity():
            placement['placement'] = matrix(shape.location())
            shape = shape.located(cq.Location())
        key = shape_digest(shape)
        if key not in indices:
            indices[key] = len(meshes)
            meshes.append(review._mesh(shape))
        if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
            color = review.DEFAULT
        return dict(mesh=indices[key], color=color, **placement)

    def panel(camera, parts, **settings):
        panels.append(dict(title=f'{len(panels)+1:02}', neutral=True, parts=parts,
                           axes=[v.toTuple() for v in camera.axes], **settings))

    if not inspections:
        parts = [part(s, c) for _, s, c in review._result_parts(subject, shown)]
        for name in ('isometric', 'top', 'front', 'right'):
            panel(Camera.named(name), parts)
    for row in inspections:
        series = row.get('series', {})
        if not series.get('still', True):
            continue
        item, prepared, checked = retained[row['name']]
        view, shapes = item.view, prepared.parts
        colors = dict(view.colors)
        settings = {}
        if view.frame.region:
            locations = prepared.settings['component_locations']
            settings['frame'] = [world_point(p, locations) for p in view.frame.region.corners()]
        if view.section and view.section.mode == 'planar':
            curves = paths(prepared.displayed, planar=True, show_hidden=False)
            settings['contours'] = [(colors.get(k, '#263c40'), lines) for k, (_, lines) in curves.items()]
        elif view.section:
            inverse = view.camera.matrix().inverse()
            shapes = {k: s.transformShape(inverse) for k, s in prepared.displayed.items()}
            n = vector(view.section.normal).normalized()
            settings['plane'] = (*n.toTuple(), n.dot(vector(view.section.origin)))
        parts = {k: part(s, colors.get(k), instance=series and not view.section) for k, s in shapes.items()}
        if checked and checked.guide:
            # The annotated guide selects peak overlap. Sample the motion itself here.
            poses = checked.answer.poses
            for pose in (poses[0], poses[len(poses)//2], poses[-1]):
                moved = [dict(p, placement=pose.delta) if k in checked.answer.step.moving else p
                         for k, p in parts.items()]
                panel(view.camera, moved, installation=row['name'], **settings)
        else:
            panel(view.camera, list(parts.values()), series=series, **settings)
    image, warning = review._shading(meshes, panels)
    if not image:
        raise RuntimeError(warning)
    return image
