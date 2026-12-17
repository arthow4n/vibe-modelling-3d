"""Shaded assembly and exploded guide. Display offsets never enter the print plates."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
import vtk
from vtk.util.numpy_support import vtk_to_numpy

from model.pixel_11_pro_xl_case.assembly import installed

OUT = Path(__file__).parent/"renders/v2"
INK, TEAL, LIGHT = '#112e43', '#007a79', '#f2f6f8'
COLORS = dict(case="#2a6d76", guard="#38b7ad", phone="#394451", carrier="#e38a40", hoop="#ffe3a5")


def scene(fig, rect, parts, direction, center, height):
    ren = vtk.vtkRenderer()
    ren.SetBackground(to_rgb(LIGHT))
    for name,part in parts.items():
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputData(part.val().toVtkPolyData(tolerance=.025, angularTolerance=.09))
        normals.SetFeatureAngle(34)
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(normals.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        prop = actor.GetProperty()
        prop.SetColor(to_rgb(COLORS.get(name,'#ea6535')))
        prop.SetAmbient(.32)
        prop.SetDiffuse(.78)
        prop.SetSpecular(.13)
        prop.SetSpecularPower(22)
        prop.SetInterpolationToPhong()
        ren.AddActor(actor)
    for xyz,power in [((-100,-170,240),.92),((190,-40,100),.54),((30,60,-140),.86)]:
        light = vtk.vtkLight()
        light.SetPosition(xyz)
        light.SetFocalPoint(center)
        light.SetIntensity(power)
        ren.AddLight(light)
    cam = ren.GetActiveCamera()
    cam.SetPosition(*(v*300+c for v,c in zip(direction,center)))
    cam.SetFocalPoint(center)
    cam.SetViewUp(0,1,0)
    cam.ParallelProjectionOn()
    cam.SetParallelScale(height/2)
    w,h = [round(a*b*150) for a,b in zip(fig.get_size_inches(),rect[2:])]
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(8)
    window.AddRenderer(ren)
    window.SetSize(w,h)
    window.Render()
    shot = vtk.vtkWindowToImageFilter()
    shot.SetInput(window)
    shot.Update()
    pixels = vtk_to_numpy(shot.GetOutput().GetPointData().GetScalars()).reshape(h,w,3)
    ax = fig.add_axes(rect)
    ax.imshow(pixels[::-1])
    ax.axis('off')
    def project(point):
        ren.SetWorldPoint(*point,1)
        ren.WorldToDisplay()
        x,y,_ = ren.GetDisplayPoint()
        return x,h-y
    return ax,project,window


def page(height, title, subtitle):
    fig = plt.figure(figsize=(14,height), facecolor=LIGHT)
    fig.text(.04,1-.49/height,title,fontsize=25,weight='bold',color=INK)
    fig.text(.04,1-.84/height,subtitle,fontsize=13,color=TEAL)
    return fig


def panel(fig,rect,p,direction,center,height,title):
    _,_,window = scene(fig,rect,p,direction,center,height)
    window.Finalize()
    fig.text(rect[0]+rect[2]/2,rect[1]-.033,title,ha='center',color=INK,weight='bold',fontsize=12)


def posed(fold, spin, *, bare=False):
    scene = installed(fold, spin, bare=bare)
    return {n: entry.obj for n, entry in scene.objects.items() if entry.obj is not None}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fig = page(9, 'Pixel 11 Pro XL    /    V2 fit trial',
               'Teal TPU shell and camera guard     •     Orange PETG swivel and cream PETG hoop     •     Grey phone reference')
    for i, (objects, direction, caption) in enumerate((
        (posed(0,0,bare=True), (-.56,-.56,-1), '01    Closed controls and screen lip'),
        (posed(0,0,bare=True), (.2,-.25,1), '02    Guard fitted, module out'),
        (posed(0,0), (.22,-.25,1), '03    Folded'),
        (posed(90,32), (.85,-.6,1), '04    Open and turned'))):
        panel(fig,(.25*i,.12,.25,.74),objects,direction,(0,0,-3),184,caption)
    fig.savefig(OUT/'assembled.png',dpi=140)
    fig = page(8, 'Mount from inside    /    Fit the phone last',
               'Spread the two arms once to seat the pins. Keep the hoop on the disc during case removal.')
    items = posed(90,0)
    items.pop('phone')
    items['guard'] = items['guard'].translate((0,0,-24))
    for name in ('carrier','hoop'):
        items[name] = items[name].translate((0,0,-57))
    panel(fig,(.01,.16,.49,.68),items,(1,-.45,-.55),(0,0,-24),188,
          'Inside view   /   align with the two seats')
    for name in ('case','guard'):
        items.pop(name)
    items['hoop'] = items['hoop'].translate((0,0,11))
    panel(fig,(.50,.16,.49,.68),items,(.67,-1,.47),(0,0,-40),80,
          'Hinge detail   /   align pins with blind sockets')
    fig.savefig(OUT/'installation.png',dpi=140)


if __name__ == "__main__":
    main()
