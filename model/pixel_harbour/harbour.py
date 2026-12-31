"""Harbour. Back glass z=0. USB is -Y. Dimensions in millimetres.

One moving PETG component. The two shoulders slide on the inside of a
fixed annulus. The floor is trapped between the annulus and handset.
"""
from functools import cache
import cadquery as cq

Y = -35.
AXIS = (0., Y+10.4, 3.0)
TOP = 7.
WELL = 19.25
SHOULDER = 21.65
OUTER = 26.4
CAMERA = (0.,55.45)
CAM_W = 72.6
CAM_H = 29.4
COLOURS = dict(back="#597987", loop="#d88a55", floor="#304854",
               phone="#262e33", rim="#334e60")
NAMES = ("back","loop","floor","phone","rim")


def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane("XY",origin=(x0,y0,z0)).box(
        x1-x0,y1-y0,z1-z0,centered=(False,False,False))


def rounded(width,height,r,z0,z1,x=0.,y=0.):
    return (cq.Workplane("XY",origin=(x,y,z0))
            .box(width,height,z1-z0,centered=(True,True,False)).edges("|Z").fillet(r))


def outline(z,w,h,r):
    a,b=w/2,h/2
    return (cq.Workplane("XY",origin=(0,0,z)).moveTo(-a+r,-b)
            .lineTo(a-r,-b).radiusArc((a,-b+r),-r)
            .lineTo(a,b-r).radiusArc((a-r,b),-r)
            .lineTo(-a+r,b).radiusArc((-a,b-r),-r)
            .lineTo(-a,-b+r).radiusArc((-a+r,-b),-r).close().val())


def shell(rows):
    return cq.Workplane(obj=cq.Solid.makeLoft([outline(*r) for r in rows],ruled=True))


def disk(r,z0,z1):
    return cq.Workplane("XY",origin=(0,Y,z0)).circle(r).extrude(z1-z0)


def slot(width,height,z0,z1):
    return cq.Workplane("XY",origin=(*CAMERA,z0)).slot2D(width,height).extrude(z1-z0)


def one(work):
    if len(work.solids().vals())!=1:
        raise ValueError("A loose component must remain one solid")
    shape=work.solids().val()
    if not shape.isValid():
        raise ValueError("Invalid B-rep")
    return shape


@cache
def back():
    # The outer bed surface is one datum, including the camera surround.
    face=shell([(0.,77.,163.2,12.7),(4.8,77.,163.2,12.7),
                (6.2,74.2,160.4,11.3),(TOP,74.2,160.4,11.3)])
    # Relieve the interior, preserving the outer skirt, camera and race.
    # Each web grows from the face. Nothing bridges the empty bays.
    bays=rounded(73.6,159.8,11.,-1.,5.2)
    bays=bays.cut(slot(CAM_W+3.4,CAM_H+3.4,-2,6)).cut(disk(28.2,-2,6))
    for x in (-17.,17.):
        bays=bays.cut(box(x-.8,x+.8,-85,85,-2,6))
    for y in (-66.,-36.,-4.,17.,36.,74.):
        bays=bays.cut(box(-40,40,y-.8,y+.8,-2,6))
    # A shallow seating lip and a deeper outside groove, both open on
    # the assembly side. The whole outer wall carries radial loading.
    face=face.cut(bays).cut(slot(CAM_W,CAM_H,-1,9))
    face=face.cut(disk(OUTER,-1,4.8))
    face=face.cut(disk(OUTER,4.7,5.8).cut(disk(SHOULDER,4.6,6.)))
    face=face.cut(disk(WELL,-1,9))
    relief=cq.Solid.makeCone(WELL,WELL+.45,.45,(0,Y,TOP-.4))
    return one(face.cut(relief))


@cache
def floor():
    # The raised ridge is inside. Its broad flat underside rests on glass.
    cap=disk(26.22,0,.60)
    ridge=disk(SHOULDER,.55,1.2).cut(disk(WELL,.45,1.5))
    return one(cap.union(ridge))


def along(x0,x1,r,flat,rise=0.):
    a,b,c=AXIS
    bar=cq.Workplane("YZ",origin=(x0,b,c+rise)).circle(r).extrude(x1-x0)
    return bar.intersect(box(x0-1,x1+1,b-5,b+5,c-flat,c+r+rise+1))


@cache
def loop():
    # One uninterrupted hoop. The bearing is part of the closing bar.
    # Offset, truncated ends and both necks share one uninterrupted first layer.
    h=AXIS[1]
    blank=(cq.Workplane("XY",origin=(0,Y-3.,1.6)).ellipse(16.3,15.15)
           .extrude(4.5))
    hole=cq.Workplane("XY",origin=(0,Y-3.85,-1)).ellipse(12.7,12.25).extrude(10)
    oval=blank.cut(hole)
    curved=[e for e in oval.val().Edges() if e.geomType()=="ELLIPSE"]
    if not curved:raise ValueError("Missing grip edges")
    core=oval.newObject(curved).fillet(.78).intersect(box(-20,20,Y-21,h,0,8))
    # A full chord closes the opening across its widest throat. Trim the
    # heel and barrel together, keeping the finger opening continuous.
    bar=along(-10.40,10.40,2.15,1.4,.45)
    core=core.union(bar)
    for sign in (-1,1):
        lo,hi=sorted((sign*20.10,sign*22.70))
        core=core.union(along(*sorted((sign*9.,sign*20.25)),1.60,1.4))
        core=core.union(along(lo,hi,2.15,1.4,.45))
    return one(core)


@cache
def rim():
    # Print from the back lip toward the screen. A wide open bottom
    # grows out of the continuous rear sill, leaving no suspended roof.
    outside=rounded(81.3,167.5,14.85,-9.8,6.4).edges("#Z").fillet(.65)
    inner=shell([(-11.,73.4,159.6,10.9),(-9.3,73.4,159.6,10.9),
                 (-7.35,77.3,163.5,12.85),(4.8,77.3,163.5,12.85),
                 (6.2,74.5,160.7,11.45),(8.,74.5,160.7,11.45)])
    band=outside.cut(inner)
    mouth=box(-26.6,26.6,-86.,-78.,-15.,1.30).edges("|Y").fillet(3.2)
    band=band.cut(mouth)
    # A gabled microphone opening retains a short printable upper edge.
    mic=(cq.Workplane("XZ",origin=(-25.,86.,-4.))
         .polyline([(-2.6,-1.35),(-1.,-2.95),(1.,-2.95),(2.6,-1.35),
                    (2.6,1.85),(-2.6,1.85)]).close().extrude(8.))
    band=band.cut(mic)
    # A supported shallow panel, with separate power and volume islands.
    # x=-40.12 to -39.36 is the flexible 0.76 mm web.
    def keyslot(x0,x1,y,z,length,height):
        return (cq.Workplane("YZ",origin=(x0,y,z))
                .slot2D(length,height).extrude(x1-x0))
    band=band.cut(keyslot(-39.36,-37.,23.45,-3.8,42.85,6.8))
    band=band.cut(keyslot(-42.,-40.12,23.45,-3.8,42.85,6.8))
    for y,length in [(35.05,11.8),(21.35,8.6),(10.75,8.6)]:
        cap=keyslot(-41.20,-40.04,y,-3.8,length,3.8).edges("<X").fillet(.50)
        inside=keyslot(-39.48,-38.99,y,-3.8,length-3.,2.2)
        band=band.union(cap).union(inside)
    return one(band)


@cache
def handset():
    from model.pixel_11_pro_xl.pixel_11_pro_xl import result
    return one(result).translate((0,0,-8.5))


def fitted():
    return dict(back=back(),loop=loop(),floor=floor(),phone=handset(),rim=rim())


def move(shape,fold,yaw):
    """Tilt about the chord, then carry the complete chord around the well."""
    a,b,c=AXIS
    return (shape.rotate(AXIS,(a+1,b,c),-fold).rotate((0,Y,0),(0,Y,1),yaw))


def print_parts():
    return dict(back=back().rotate((0,0,0),(1,0,0),180).translate((-34,0,TOP)),
                loop=loop().translate((43,-Y-34,-1.6)),
                floor=floor().translate((43,-Y+28,0)))


def soft():
    return rim().rotate((0,0,0),(1,0,0),180).translate((0,0,6.4))


if __name__=="__main__":
    for name,get in dict(loop=loop,floor=floor,back=back,rim=rim,phone=handset).items():
        shape=get()
        bounds=shape.BoundingBox()
        print(name,round(shape.Volume()/1000,3),[round(x,3) for x in
              [bounds.xlen,bounds.ylen,bounds.zmin,bounds.zmax]],flush=True)
