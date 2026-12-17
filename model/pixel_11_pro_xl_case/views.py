"""Shaded assembly and exploded guide. Display offsets never enter the print plates."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
import cadquery as cq
import vtk
from vtk.util.numpy_support import vtk_to_numpy

from model.pixel_11_pro_xl_case.assembly import installed

OUT = Path(__file__).parent/"renders/v4"
INK, TEAL, LIGHT = '#112e43', '#007a79', '#f2f6f8'
COLORS = dict(case_strip="#2a6d76", case="#2a6d76", guard="#38b7ad", phone="#394451", carrier="#e38a40", hoop="#ffe3a5")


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


def section():
    """Sample true XZ sections through the rotation axis, right-hand half."""
    fig = page(7.4, 'V4    /    What holds the ring in',
               'Radial cut through the right edge of the swivel     •     Outside up     •     Dimensions in mm')
    ax = fig.add_axes((.035,.13,.93,.70))
    ax.set(xlim=(11,39.5), ylim=(-5.4,3.5), aspect="equal")
    ax.axis('off')
    pieces = posed(90, 0)
    for name in ("phone", "case", "carrier"):
        sectioned = cq.Workplane("XZ").add(pieces[name].val()).section()
        for wire in sectioned.wires().vals():
            pts, _ = wire.sample(.003)
            ax.fill([v.x for v in pts], [v.z for v in pts], color=COLORS[name], ec=INK, lw=.7)
    def label(x, z, text, color=INK):
        ax.text(x, z, text, color=color, ha="center", va="center", weight="bold", fontsize=13)
    label(14.7, .23, 'PETG swivel')
    label(27.0, -.70, 'TPU seat   /   1.4', 'white')
    label(27.0, -2.10, 'Hidden PETG flange   /   1.4')
    label(31, -4.32, 'Phone', 'white')
    label(22, -3.11, '0.6 gap')
    label(14.7, 3.16, 'Pull')
    ax.annotate('', xy=(14.7,2.87), xytext=(14.7,1.03),
                arrowprops=dict(arrowstyle='-|>',lw=2.6,color=INK))
    for x in (18.45,35.35):
        ax.plot([x,x], [-1.4,1.79], '--', color=INK, lw=1.1)
    ax.annotate('', xy=(18.45,1.73), xytext=(35.35,1.73),
                arrowprops=dict(arrowstyle='<->',lw=1.6,color=INK))
    label(27.0, 2.23, '16.9 flat overlap when centred')
    ax.plot([18.45,35.35],[-1.4,-1.4],lw=3.5,color='#fff0aa')
    fig.text(.05,.068,'Yellow line   /   The wide flange bears on the underside of the teal lip. Push inward with the phone removed.',
             fontsize=12,color=INK)
    fig.savefig(OUT/'section.png',dpi=145)
    plt.close(fig)


def trial_view():
    """Show the delivered trial in print orientation with the inside facing up."""
    solids = cq.importers.importStep(str(OUT.parents[1]/"trial.step")).solids().vals()
    strip, frame, guard = sorted(solids, key=lambda item: item.Center().y)
    assert all(part.isValid() for part in solids)
    fig = page(10, "V4    /    TPU fit trial", "Inside up     •     Print together as shown     •     Keep the phone supported")
    parts = {k: cq.Workplane(obj=obj) for k, obj in
             (("case", frame), ("guard", guard), ("case_strip", strip))}
    ax, project, window = scene(fig, (.02,.06,.96,.81), parts, (.4,-.44,1), (0,52,4), 146)
    for point, text, pos in (
            ((0,121,3), "Separate guard", (.75,.90)),
            ((-30,65,2), "Recessed seat", (.21,.68)),
            ((39,11,7), "Covered keys", (.83,.38)),
            ((-6,-14,7), "Lower port strip", (.27,.12))):
        ax.annotate(text, xy=project(point), xytext=pos, textcoords="axes fraction",
                    ha="center", fontsize=14, weight="bold", color=INK,
                    arrowprops=dict(arrowstyle="-|>", lw=1.5, color=INK))
    window.Finalize()
    fig.savefig(OUT/"trial.png", dpi=135)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    section()
    trial_view()
    fig = page(9.6, 'Pixel 11 Pro XL    /    V4 rotating grip',
               'Teal TPU shell and guard     •     Orange PETG swivel and cream PETG hoop     •     Grey phone reference')
    for i, (objects, direction, caption) in enumerate((
        (posed(0,180), (.28,-.35,1), '01    Folded toward the bottom'),
        (posed(90,32), (.89,-.66,1), '02    Open and turned'),
        (posed(0,0,bare=True), (-.32,-.32,1), '03    Removed   /   Ø36.4 opening'))):
        panel(fig,(i/3,.113,.333,.75),objects,direction,(0,0,-3),181,caption)
    fig.savefig(OUT/'assembled.png',dpi=140)
    fig = page(8, 'Mount from inside    /    Fit the phone last',
               'Spread the two arms once to seat the pins. Stand the hoop upright to pass through the Ø36.4 opening.')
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
    panel(fig,(.50,.16,.49,.68),items,(.67,-1,.47),(0,0,-40),88,
          'Hinge detail   /   align pins with blind sockets')
    fig.savefig(OUT/'installation.png',dpi=140)


if __name__ == "__main__":
    main()
