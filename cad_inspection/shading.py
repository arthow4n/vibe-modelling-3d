"""Common-scale silhouettes and surfaces. Run in isolation for optional EGL support."""
from base64 import b64decode
import gzip
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkCommonMath import vtkMatrix4x4
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkLightKit, vtkPolyDataMapper, vtkRenderer, vtkWindowToImageFilter,
)
from vtkmodules.vtkRenderingOpenGL2 import vtkEGLRenderWindow


def mesh(record):
    raw = gzip.decompress(b64decode(record['data']))
    xyz = np.frombuffer(raw, '<f4', count=record['vertices']*3).reshape(-1, 3)
    ids = np.frombuffer(raw, '<u4', offset=xyz.nbytes).astype(np.int64)
    points = vtkPoints()
    points.SetData(numpy_to_vtk(xyz, deep=True))
    cells = vtkCellArray()
    cells.SetData(3, numpy_to_vtkIdTypeArray(ids, deep=True))
    grid = vtkPolyData()
    grid.SetPoints(points)
    grid.SetPolys(cells)
    normals = vtkPolyDataNormals()
    normals.SetInputData(grid)
    normals.Update()
    return xyz, ids.reshape(-1, 3), normals.GetOutput()


def surface(mesh, color, plane):
    xyz, faces, grid = mesh
    mapper = vtkPolyDataMapper()
    actor = vtkActor()
    actor.SetMapper(mapper)
    if plane is None:
        mapper.SetInputData(grid)
        actor.GetProperty().SetColor(*(v/255 for v in color))
    else:
        # A section through a hollow object can look solid when the cut
        # face and the wall behind it have the same finish and normal.
        part = vtkPolyData()
        part.ShallowCopy(grid)
        exposed = (np.abs(xyz @ plane[:3] - plane[3]) < .0001)[faces].all(axis=1)
        colors = np.tile(np.frombuffer(color, np.uint8), (len(faces), 1))
        colors[exposed] = colors[exposed]*.64 + 255*.36
        part.GetCellData().SetScalars(numpy_to_vtk(colors, deep=True))
        mapper.SetInputData(part)
        mapper.SetScalarModeToUseCellData()
    return actor


def frames(scenes, meshes):
    """Keep the same origin and scale across an action, even if a part moves far away."""
    def points(part):
        xyz = meshes[part['mesh']][0]
        if 'placement' in part:
            p = np.asarray(part['placement'])
            return xyz @ p[:, :3].T + p[:, 3]
        return xyz

    bounds = {}
    keys = []
    for i, scene in enumerate(scenes):
        key = scene['series']['name'] if scene.get('series') else scene.get('installation', i)
        axes = np.array(scene['axes'])
        coords = np.vstack([points(p) for p in scene['parts']]) @ axes.T
        low, high = coords.min(0), coords.max(0)
        if scene.get('frame'):
            corners = np.asarray(scene['frame']) @ axes.T
            low[:2], high[:2] = corners.min(0)[:2], corners.max(0)[:2]
        if key in bounds:
            a, b = bounds[key]
            low, high = np.minimum(a, low), np.maximum(b, high)
        keys.append(key)
        bounds[key] = low, high
    for scene, key in zip(scenes, keys):
        low, high = bounds[key]
        yield (high+low) @ np.array(scene['axes'])/2, high-low


def panel_scales(scenes, framing, width, height):
    """Whole objects share a scale. A framed close-up can use the whole panel."""
    fit = [min((width-48)/max(x, 1e-6), (height-28)/max(y, 1e-6))
           for _, (x, y, _) in framing]
    common = min(fit)
    if all(s.get('neutral') for s in scenes):
        return [common]*len(fit)
    # A single uncropped pose makes the entire series a whole-object view.
    full = {s['series']['name'] for s in scenes if s.get('series') and not s.get('frame')}
    return [f if s.get('installation') or s.get('frame') and not (s.get('series') and s['series']['name'] in full)
            else common for s, f in zip(scenes, fit)]


def font(size):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def arrows(pic, scene, center, scale, face):
    """Same world-space arrows as the CAD drawing. Clip within this panel."""
    draw = ImageDraw.Draw(pic)
    projection = np.array(scene['axes'][:2]).T * [scale, -scale]
    for guide in scene.get('arrows', ()):
        a, b = np.array(pic.size)/2 + (np.array([guide['start'], guide['end']])-center) @ projection
        length = np.linalg.norm(b-a)
        if length < 9:
            continue
        x, y = u = (b-a)/length
        for color, width in [('white', 5), (guide['color'], 2)]:
            draw.line([tuple(a), tuple(b)], fill=color, width=width)
            for side in (-4, 4):
                draw.line([tuple(b), tuple(b-8*u+[y*side, -x*side])], fill=color, width=width)
        if guide['text']:
            draw.text(tuple(a-[0, 5]), guide['text'], anchor='mb', font=face,
                      fill=guide['color'], stroke_width=2, stroke_fill='white')


def outline(scene, center, scale, dx, dy, bg):
    """Draw the actual CAD section curves in the same frame as the solids."""
    from io import BytesIO
    import xml.etree.ElementTree as ET
    import cairosvg

    x, y = np.array(scene['axes'][:2]) @ center
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(dx), height=str(dy))
    lines = ET.SubElement(svg, 'g', fill='none', transform=(
        f'translate({dx/2} {dy/2}) scale({scale} {-scale}) translate({-x} {-y})'))
    for color, paths in scene['contours']:
        ET.SubElement(lines, 'path', d=' '.join(paths), stroke=color,
                      attrib={'stroke-width': str(2/scale)})
    png = cairosvg.svg2png(bytestring=ET.tostring(svg), background_color=f'rgb{bg}')
    return Image.open(BytesIO(png)).convert('RGB')


def sheet(data):
    meshes = [mesh(m) for m in data['meshes']]
    scenes = data['scenes']
    framing = list(frames(scenes, meshes))
    columns = len(scenes) if len(scenes) <= 3 else 2 if len(scenes) == 4 else 3
    width, height = (900, 650) if columns == 1 else (650, 458)
    scales = panel_scales(scenes, framing, width, height)
    common = min(scales)
    # Floating-point roundoff can turn 430 px into 430.00000000000006.
    # An oversized crop starts at -1 and stretches only the last scanline.
    heights = [min(height, math.ceil(span[1]*s)+28) for (_, span), s in zip(framing, scales)]
    row_heights = [max(84, *heights[i:i+columns])
                   for i in range(0, len(framing), columns)]
    if all(s.get('installation') for s in scenes):
        row_heights = [height]*len(row_heights)
    bg = (247, 248, 246)
    image = Image.new('RGB', (width*columns, sum(h+62 for h in row_heights)), bg)
    draw = ImageDraw.Draw(image)
    heading, small = font(20), font(15)

    renderer = vtkRenderer()
    window = vtkEGLRenderWindow()
    window.SetOffScreenRendering(True)
    window.AddRenderer(renderer)
    window.SetSize(width*2, height*2)
    window.SetMultiSamples(0)
    renderer.SetBackground(*(v/255 for v in bg))
    renderer.UseSSAOOn()
    renderer.SetSSAOKernelSize(48)
    renderer.SSAOBlurOn()
    lights = vtkLightKit()
    lights.SetKeyLightIntensity(.84)
    lights.SetKeyLightAzimuth(-38)
    lights.SetKeyLightElevation(46)
    lights.SetKeyToHeadRatio(3.)
    lights.AddLightsToRenderer(renderer)
    camera = renderer.GetActiveCamera()
    camera.ParallelProjectionOn()
    def panel(scene, center, span, scale, dx, dy):
        if 'contours' in scene:
            return outline(scene, center, scale, dx, dy, bg)
        distance = 2*sum(span)
        camera.SetParallelScale(height/(scale*2))
        renderer.SetSSAORadius(16/scale)
        # vtkSSAOPass stores view positions in RGBA16F. At high zoom on a
        # deep part, two nearby pixels on a flat face can appear to shadow
        # each other. Allow for one half-precision step at the far surface.
        depth_error = (distance + span[2]/2)*np.finfo(np.float16).eps
        renderer.SetSSAOBias(max(1.8/scale, depth_error))
        renderer.RemoveAllViewProps()
        for part in scene['parts']:
            actor = surface(meshes[part['mesh']], bytes.fromhex(part['color'][1:]), scene.get('plane'))
            if 'placement' in part:
                matrix = vtkMatrix4x4()
                matrix.DeepCopy(np.vstack((part['placement'], (0, 0, 0, 1))).ravel())
                actor.SetUserMatrix(matrix)
            style = actor.GetProperty()
            style.SetInterpolationToPhong()
            style.SetAmbient(.32)
            style.SetDiffuse(.74)
            style.SetSpecular(.09)
            style.SetSpecularPower(25.)
            renderer.AddActor(actor)
        _, up, direction = np.array(scene['axes'])
        camera.SetPosition(*(center+distance*direction))
        camera.SetFocalPoint(*center)
        camera.SetViewUp(*up)
        renderer.ResetCameraClippingRange()
        window.Render()
        view = vtkWindowToImageFilter()
        view.SetInput(window)
        view.ShouldRerenderOff()
        view.Update()
        pixels = vtk_to_numpy(view.GetOutput().GetPointData().GetScalars()).reshape(height*2, width*2, 3)
        area = pixels[::-1][height-dy:height+dy, width-dx:width+dx]
        return Image.fromarray(area).resize((dx, dy), Image.Resampling.LANCZOS)

    for i, (scene, (center, span), scale) in enumerate(zip(scenes, framing, scales)):
        row, col = divmod(i, columns)
        h = row_heights[row]
        # A long assembly in one panel must not swamp the requested detail
        # just because its neighbour occupies a different fraction of the row.
        dx = min(width, math.ceil(span[0]*scale)+48)
        dy = min(h, heights[i])
        pic = panel(scene, center, span, scale, dx, dy)
        arrows(pic, scene, center, scale, small)
        # Show material shared by the two solids even when buried behind the wall.
        for hit in scene.get('hits', ()):
            xyz, triangles, _ = meshes[hit['mesh']]
            points = np.array(pic.size)/2 + (xyz-center) @ np.array(scene['axes'][:2]).T * [scale, -scale]
            marker = ImageDraw.Draw(pic)
            for triangle in points[triangles]:
                marker.polygon([tuple(p) for p in triangle], fill='#e73425')
            lo, hi = points.min(0), points.max(0)
            if max(hi-lo) < 70:
                x, y = (lo+hi)/2
                r = max(13, np.linalg.norm(hi-lo)/2+6)
                marker.ellipse((x-r-2, y-r-2, x+r+2, y+r+2), outline='white', width=6)
                marker.ellipse((x-r, y-r, x+r, y+r), outline='#b72915', width=3)
        count = min(columns, len(scenes)-row*columns)
        x, y = col*width+(columns-count)*width//2, sum(r+62 for r in row_heights[:row])
        image.paste(pic, (x+(width-dx)//2, y+54+(h-dy)//2))
        draw.rectangle((x, y, x+width-1, y+h+61), outline='#dce2e0')
        title = ' '.join(scene['title'].split())
        if not scene.get('neutral') and (seq := scene.get('series')):
            title = f"{seq['value']:g} {seq['units']}  ·  {title}"
        if scale > common*1.001:
            draw.text((x+width-22, y+43), f'Enlarged ×{scale/common:.3g}', font=small,
                      anchor='rm', fill='#435b5b')
        if draw.textlength(title, font=heading) > width-250:
            title = title[:48]
            while draw.textlength(title+'…', font=heading) > width-250:
                title = title[:-1]
            title += '…'
        draw.text((x+22, y+17), title, font=heading, fill='#1d3638')
        power = 10**math.floor(math.log10(95/scale))
        mm = max(n*power for n in (1, 2, 5) if n*power*scale <= 95.01)
        left, right = x+width-22-mm*scale, x+width-22
        draw.line((left, y+21, right, y+21), width=2, fill='#435b5b')
        for u in (left, right):
            draw.line((u, y+17, u, y+26), width=2, fill='#435b5b')
        draw.text((left-12, y+21), f'{mm:g} mm', anchor='rm', font=small, fill='#435b5b')
    window.Finalize()
    return image


if __name__ == '__main__':
    sheet(json.load(sys.stdin.buffer)).save(sys.stdout.buffer, 'PNG')
