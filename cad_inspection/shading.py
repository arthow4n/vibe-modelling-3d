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


def frame(scene, meshes):
    axes = np.array(scene['axes'])
    coords = np.vstack([meshes[p['mesh']][0] for p in scene['parts']]) @ axes.T
    low, high = coords.min(0), coords.max(0)
    return (high+low) @ axes/2, high-low


def font(size):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def sheet(data):
    meshes = [mesh(m) for m in data['meshes']]
    scenes = data['scenes']
    frames = [frame(s, meshes) for s in scenes]
    columns = len(scenes) if len(scenes) <= 3 else 2 if len(scenes) == 4 else 3
    width, height = (900, 650) if columns == 1 else (650, 458)
    x, y, _ = np.max([span for _, span in frames], axis=0)
    scale = min((width-48)/max(x, 1e-6), (height-28)/max(y, 1e-6))
    row_heights = [max(84, math.ceil(max(span[1] for _, span in frames[i:i+columns])*scale)+28)
                   for i in range(0, len(frames), columns)]
    bg = (247, 248, 246)
    image = Image.new('RGB', (width*columns, sum(h+62 for h in row_heights)), bg)
    draw = ImageDraw.Draw(image)
    heading, small = font(20), font(15)
    power = 10**math.floor(math.log10(95/scale))
    mm = max(n*power for n in (1, 2, 5) if n*power*scale <= 95.01)

    renderer = vtkRenderer()
    window = vtkEGLRenderWindow()
    window.SetOffScreenRendering(True)
    window.AddRenderer(renderer)
    window.SetSize(width*2, height*2)
    window.SetMultiSamples(0)
    renderer.SetBackground(*(v/255 for v in bg))
    renderer.UseSSAOOn()
    renderer.SetSSAORadius(16/scale)
    renderer.SetSSAOBias(1.8/scale)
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
    camera.SetParallelScale(height/(scale*2))
    for i, (scene, (center, span)) in enumerate(zip(scenes, frames)):
        renderer.RemoveAllViewProps()
        for part in scene['parts']:
            actor = surface(meshes[part['mesh']], bytes.fromhex(part['color'][1:]), scene.get('plane'))
            style = actor.GetProperty()
            style.SetInterpolationToPhong()
            style.SetAmbient(.32)
            style.SetDiffuse(.74)
            style.SetSpecular(.09)
            style.SetSpecularPower(25.)
            renderer.AddActor(actor)
        _, up, direction = np.array(scene['axes'])
        camera.SetPosition(*(center+2*sum(span)*direction))
        camera.SetFocalPoint(*center)
        camera.SetViewUp(*up)
        renderer.ResetCameraClippingRange()
        window.Render()
        view = vtkWindowToImageFilter()
        view.SetInput(window)
        view.ShouldRerenderOff()
        view.Update()
        pixels = vtk_to_numpy(view.GetOutput().GetPointData().GetScalars()).reshape(height*2, width*2, 3)
        row, col = divmod(i, columns)
        h = row_heights[row]
        pic = Image.fromarray(pixels[::-1][height-h:height+h]).resize((width, h), Image.Resampling.LANCZOS)
        count = min(columns, len(scenes)-row*columns)
        x, y = col*width+(columns-count)*width//2, sum(r+62 for r in row_heights[:row])
        image.paste(pic, (x, y+54))
        draw.rectangle((x, y, x+width-1, y+h+61), outline='#dce2e0')
        title = ' '.join(scene['title'].split())
        if draw.textlength(title, font=heading) > width-250:
            title = title[:24]+'…'
        draw.text((x+22, y+17), title, font=heading, fill='#1d3638')
        left, right = x+width-22-mm*scale, x+width-22
        draw.line((left, y+29, right, y+29), width=2, fill='#435b5b')
        for u in (left, right):
            draw.line((u, y+25, u, y+34), width=2, fill='#435b5b')
        draw.text((left-12, y+29), f'{mm:g} mm', anchor='rm', font=small, fill='#435b5b')
    window.Finalize()
    return image


if __name__ == '__main__':
    sheet(json.load(sys.stdin.buffer)).save(sys.stdout.buffer, 'PNG')
