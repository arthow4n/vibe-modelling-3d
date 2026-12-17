"""Shaded assembly and exploded guide. Display offsets never enter the print plates."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
import vtk
from vtk.util.numpy_support import vtk_to_numpy

import mechanism as m

OUT = Path(__file__).parent/'renders'
INK, TEAL, LIGHT = '#112e43', '#007a79', '#f2f6f8'
COLORS = dict(frame='#b3c6d2', flange='#506e87', bezel='#234764', swivel='#3898a6',
              ring='#0aa392', axle='#ffb544', left='#b1558b', right='#b1558b', pad='#b1558b')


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
    cam.SetViewUp(0,0,1)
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


def assembled(parts):
    fig = page(9,'P4    /    Detachable finger ring','163 × 77 × 3 mm test plate     •     Ø60 mm clear window plus key slots     •     Bench prototype')
    views = [
        ((.015,.115,.62,.75),m.pose(parts,83,51),(1,-.68,.78),(0,0,12),137,'Open    /    Ø25 mm finger opening'),
        ((.65,.54,.33,.32),m.pose(parts,0,20),(.7,-1,.87),(0,3,10),69,'Folded    /    4.8 mm band'),
        ((.65,.115,.33,.32),parts,(.25,-.45,-1),(0,0,-4),82,'Inside    /    leave both clips installed')]
    for rect,pose,direction,center,height,title in views:
        _,_,window = scene(fig,rect,pose,direction,center,height)
        window.Finalize()
        fig.text(rect[0]+rect[2]/2,rect[1]-.045,title,ha='center',color=INK,weight='bold',fontsize=13)
    fig.savefig(OUT/'assembled.png',dpi=145)


def exploded(parts):
    fig = page(13,'P4    /    Module assembly    /    service only','Plate omitted    •    Dimensions in mm     •     PETG structure and clips     •     Optional TPU washers in purple')
    shifts = dict(frame=(0,0,0),flange=(0,0,-36),south=(0,0,-63),north=(0,0,-63),
                  pad=(0,0,31),swivel=(0,0,45),bezel=(0,0,86),ring=(0,0,108),
                  axle=(-58,0,108),latch=(26,0,108),left=(-14,0,108),right=(14,0,108))
    display = {key:part.translate(shifts[key]) for key,part in m.pose(parts,78,0).items() if key != 'frame'}
    ax,project,window = scene(fig,(0,.03,1,.89),display,(.22,-1,.33),(0,0,46),259)
    for side,y,point,label,detail in [
        (1,.933,(0,5,162),'Finger ring','Ø25 inside  /  4.8 section'),
        (0,.878,(-58,0,123.8),'Hinge pin','Ø6  /  head on left'),
        (1,.816,(43,0,123.8),'Short clip','Slide across the pin'),
        (0,.762,(-22,0,123.8),'Two thrust washers','1.0  /  1.2  /  1.4 each'),
        (1,.669,(23,-15,92),'Front bezel','Ø59.4 pilot  /  two ears'),
        (0,.566,(-17,-7,56),'Swivel','Ø38 journal  /  Ø45 foot'),
        (1,.459,(15,-4,35),'Friction washer','1.4  /  1.6  /  2.0'),
        (1,.226,(22,-17,-35),'Inside flange','70 wide  /  2.8 thick'),
        (0,.09,(-7,-26,-67),'Two long clips','Keep both fitted for removal')]:
        text_x,lead = (.735,.718) if side else (.039,.277)
        anchor = project(point)
        ax.annotate('',xy=anchor,xytext=(lead,y),textcoords='axes fraction',
                    arrowprops=dict(arrowstyle='-',color='#547184',lw=1.1))
        ax.plot(*anchor,'o',ms=5,color='#ffad3b',mec='white')
        ax.text(text_x,y+.004,label,transform=ax.transAxes,color=INK,fontsize=14,weight='bold')
        ax.text(text_x,y-.021,detail,transform=ax.transAxes,color=TEAL,fontsize=11)
    window.Finalize()
    fig.savefig(OUT/'exploded.png',dpi=145)


def removal(parts):
    fig = page(8.7,'P4    /    Remove the ring as one unit',
               'Work over a padded surface with the inside accessible.    Leave all three orange clips locked.')
    upright = m.pose(parts,90,0)
    panels = [
        ((.025,.42,.3,.43),upright,(0,-.08,1),(0,0,0),101,
         '1   Stand the loop upright','Push the two plate tabs apart.'),
        ((.35,.42,.3,.43),m.removal(parts,29),(.34,-1,.29),(0,0,-6),103,
         '2   Slide toward the inside','Hold the tabs clear until the ears pass.'),
        ((.675,.42,.3,.43),{'frame':parts['frame']},(.1,-.42,1),(0,0,0),107,
         '3   Release the tabs','Only the plate remains.   Ø60 clear.')]
    for index,(rect,pose,direction,center,height,title,detail) in enumerate(panels):
        ax,project,window = scene(fig,rect,pose,direction,center,height)
        if index < 2:
            arrows = [((sign*m.PUSH_X,sign*27,3),(sign*m.PUSH_X,sign*43,3))
                      for sign in (-1,1)] if index == 0 else [((41,0,11),(41,0,-27))]
            for start,end in arrows:
                ax.annotate('',xy=project(end),xytext=project(start),
                            arrowprops=dict(arrowstyle='-|>',lw=3,color='#bd294f',mutation_scale=21))
        window.Finalize()
        x = rect[0]+rect[2]/2
        fig.text(x,.385,title,ha='center',color=INK,weight='bold',fontsize=14)
        fig.text(x,.352,detail,ha='center',color=TEAL,fontsize=11)
    folded = m.pose(parts,0,0)
    del folded['frame']
    for left,view in [(.02,(.55,-1,.82)),(.31,(.4,-1,-1.2))]:
        _,_,window = scene(fig,(left,.015,.29,.30),folded,view,(0,3,6),67)
        window.Finalize()
    fig.text(.62,.24,'Pocket together',fontsize=17,color=INK,weight='bold')
    fig.text(.62,.17,'Flange, bezel, swivel, loop and axle',fontsize=13,color=TEAL)
    fig.text(.62,.12,'Both long clips and the short pin clip',fontsize=13,color=TEAL)
    fig.text(.62,.07,'All installed TPU washers inside the joints',fontsize=13,color=TEAL)
    fig.savefig(OUT/'removal.png',dpi=145)


if __name__ == '__main__':
    geometry = m.parts()
    assembled(geometry)
    exploded(geometry)
    removal(geometry)
