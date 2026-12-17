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
COLORS = dict(frame='#aebfce', cap='#ae5087', bezel='#234764', swivel='#417b9a',
              ring='#00a586', yoke='#e98836')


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


def panel(fig,rect,p,direction,center,height,title):
    _,_,window = scene(fig,rect,p,direction,center,height)
    window.Finalize()
    fig.text(rect[0]+rect[2]/2,rect[1]-.033,title,ha='center',color=INK,weight='bold',fontsize=12)


def assembled(p):
    fig = page(9,'P5    /    Enclosed swivel and captive hinge',
               'Flat 163 × 77 × 3 mm TPU test plate     •     PETG loop and carrier     •     Unprinted bench prototype')
    panel(fig,(.01,.13,.62,.72),m.pose(p,80,46),(1,-.68,.78),(0,0,12),137,'Open    /    Ø25 mm finger opening')
    panel(fig,(.65,.54,.33,.32),m.pose(p,180,25),(.7,-1,.87),(0,-2,10),76,'Folded    /    4 mm band')
    panel(fig,(.65,.13,.33,.32),p,(.25,-.45,-1),(0,0,-4),89,'Inside    /    flush TPU cap')
    fig.savefig(OUT/'assembled.png',dpi=145)


def exploded(p):
    fig = page(10,'P5    /    Assemble once, from the back',
               'Keep the green loop and orange carrier together. The plate goes on last.')
    offsets = dict(yoke=3,ring=3,swivel=75,bezel=108,cap=-20)
    display = {k:p[k].translate((0,0,v)) for k,v in offsets.items()}
    # Display ordering is separated for part recognition.
    ax,project,window = scene(fig,(.015,.075,.62,.82),display,(.43,-1,.37),(0,0,51),180)
    for y,point,title,detail in [
        (.53,(0,-3,57),'01   Free the printed hinge','Flex gently. Keep the loop upright.'),
        (.285,(15,0,16),'02   Orange carrier','Feed the loop up through the blue rotor.'),
        (.675,(19,0,78),'03   Ø38 rotor','Slide both up into the navy housing.'),
        (.865,(28,0,110),'04   Rigid flange','The wide face stays inside the plate.'),
        (.10,(17,0,-24),'05   TPU back cap','Seat its bead all around the groove.')]:
        pt = project(point)
        ax.annotate('',xy=pt,xytext=(.99,y),textcoords='axes fraction',
                    arrowprops=dict(arrowstyle='-',color='#547184',lw=1.2))
        ax.plot(*pt,'o',ms=5,color='#ffad3b',mec='white')
        fig.text(.65,.075+y*.82,title,fontsize=15,color=INK,weight='bold')
        fig.text(.65,.04+y*.82,detail,fontsize=12,color=TEAL)
    window.Finalize()
    fig.savefig(OUT/'exploded.png',dpi=145)


def removal(p):
    fig = page(9,'P5    /    Peel the plate, keep the module whole',
               'Expose the inside first. Support the rigid flange and work over padding. Reverse the sequence to install.')
    released = m.removal(p,25)
    for i,(parts,direction,center,height,title,detail) in enumerate([
        (p,(.4,-1,.7),(0,0,13),114,'1    Stand the loop up','Start at one narrow side of the oval.'),
        (released,(.35,-1,.25),(0,0,-5),108,'2    Peel over the ridge','Guide the housing toward the inside.'),
        ({'frame':p['frame']},(0,-.3,1),(0,0,0),111,'3    Let the rim relax','Only the open 60 × 68 mm plate stays.')]):
        left = .015+.33*i
        panel(fig,(left,.46,.31,.39),parts,direction,center,height,title)
        fig.text(left+.155,.392,detail,ha='center',fontsize=11,color=TEAL)
    folded = m.pose(p,180,0)
    del folded['frame']
    for left,d in [(.02,(.55,-1,.9)),(.31,(.5,-1,-1.45))]:
        panel(fig,(left,.075,.29,.265),folded,d,(0,-3,6),63,
              'Pocket together' if left<.1 else 'No keeper to remove')
    fig.text(.63,.29,'Press the navy housing only',fontsize=16,color=INK,weight='bold')
    fig.text(.63,.212,'Leave the cap seated. The rotor, carrier\nand loop stay inside the same assembly.',fontsize=12,color=TEAL)
    fig.text(.63,.104,'Middle view shows clearance with the rim\nexpanded evenly. Actual peeling is local.',fontsize=12,color=TEAL)
    fig.savefig(OUT/'removal.png',dpi=145)


def section(fig,rect,p,xlim,zlim):
    import cadquery as cq
    ax = fig.add_axes(rect)
    ax.set_aspect('equal')
    ax.set(xlim=xlim,ylim=zlim)
    ax.axis('off')
    for name,part in p.items():
        cut = cq.Workplane('XZ').newObject([part.val()]).section()
        for face in cut.faces().vals():
            for wire,colour in [(face.outerWire(),COLORS[name])]+[(w,LIGHT) for w in face.innerWires()]:
                pts = wire.sample(.006)[0]
                ax.fill([v.x for v in pts],[v.z for v in pts],color=colour,lw=0)
    return ax


def details(p,paths):
    from matplotlib.collections import LineCollection
    fig = page(9,'P5    /    Print the hinge in place',
               'No inserted pin     •     Two opposed PETG cones     •     Pale gaps are clearance, not support material')
    section(fig,(.025,.51,.58,.36),p,(-18,18),(6,24))
    fig.text(.65,.78,'Through the pivot axis',fontsize=16,weight='bold',color=INK)
    fig.text(.65,.60,'Orange carrier   /   green barrel\n\nØ6 at each socket mouth\n0.60 mm end gap\n0.70 mm radial cone clearance\n0.49 mm normal to the slope',fontsize=13,color=TEAL)
    for idx,layer in enumerate((12,27,43)):
        ax = fig.add_axes((.03+idx*.325,.11,.29,.33))
        ax.set(xlim=(3,14),ylim=(-4.9,4.9))
        ax.set_aspect('equal')
        ax.axis('off')
        fig.canvas.draw()
        scale = ax.get_window_extent().width*72/fig.dpi/11
        for fixed,name in [(True,'yoke'),(False,'ring')]:
            rows = paths[layer,fixed]
            ax.add_collection(LineCollection([[(x,y),(u,v)] for x,y,u,v,w in rows],
                              linewidths=[w*scale for *_,w in rows],colors=COLORS[name],capstyle='round'))
        fig.text(.175+idx*.325,.075,f'Orca layer {layer}   /   Z {layer*.2:.1f} mm',ha='center',weight='bold',color=INK,fontsize=12)
    fig.text(.5,.02,'Right pivot in bed plan. Stroke widths use Orca metadata. Stringing and actual separation require a print.',
             fontsize=11,ha='center',color=TEAL)
    fig.savefig(OUT/'hinge.png',dpi=145)

    fig = page(8,'P5    /    Where lint can still enter',
               'Axial CAD section    •    The paths turn behind the faces. Moving seams remain open to fine dust.')
    ax = section(fig,(.015,.40,.97,.45),p,(-39,39),(-8,12))
    for label,pt,loc in [('Rotor',(-19.15,7.4),(-23,11)),('Carrier',(16.6,7.8),(19,11)),
                         ('Plate',(30,3),(34,10)),('Cap',(-22.65,-5.4),(-29,-7.6))]:
        ax.annotate(label,xy=pt,xytext=loc,ha='center',color='#bf2951',fontsize=12,weight='bold',
                    arrowprops=dict(arrowstyle='->',color='#bf2951',lw=1.6))
    for left,title,detail in [
        (.04,'Rotor and carrier','0.30 mm radial journal gap\n3.2 mm shoulder overlap\n0.45 mm at the carrier ends'),
        (.37,'Plate and flange','0.25 mm pilot gap on axes\n1.25 mm ridge interference\nOpen window when detached'),
        (.69,'Inside face','0.30 mm cap skirt gap\n1.0 mm radial bead capture\nNo rear pin or through hole')]:
        fig.text(left,.30,title,fontsize=15,weight='bold',color=INK)
        fig.text(left,.15,detail,fontsize=12,color=TEAL,linespacing=1.4)
    fig.text(.04,.046,'Navy housing   /   blue rotor   /   orange carrier   /   green loop   /   purple cap   /   grey plate',
             fontsize=12,color=INK)
    fig.savefig(OUT/'dust.png',dpi=145)
    with matplotlib.rc_context({'svg.fonttype':'none','svg.hashsalt':'P5'}):
        svg = OUT/'release.svg'
        fig.savefig(svg,metadata={'Date':None})
        svg.write_text(''.join(line.rstrip()+'\n' for line in svg.read_text().splitlines()))


if __name__ == '__main__':
    import sys
    from model.phone_ring.hinge_paths import from_report
    paths = from_report(sys.argv[1])
    geometry = m.parts()
    assembled(geometry)
    exploded(geometry)
    removal(geometry)
    details(geometry,paths)
