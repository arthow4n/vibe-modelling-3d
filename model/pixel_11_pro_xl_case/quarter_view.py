"""Rear views and true sections of the reimported V8 print files."""
from pathlib import Path
import cadquery as cq
from model.pixel_11_pro_xl_case import views, check_quarter as s
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL, LIGHT
from model.pixel_11_pro_xl_case.slide_view import arrow

OUT = Path(__file__).parent/"renders/v8"
BLUE, AMBER = "#59b4fa", "#ff9841"


def installed(angle=0, travel=0, *, bare=False, fold=90, spin=0):
    items = {name:wp(s.body(name)) for name in ("case","phone","guard")}
    if not bare:
        items.update(frame=wp(s.slide(s.body("frame"),travel)),
                     dial=wp(s.slide(s.turn(angle),travel)),
                     carrier=wp(s.slide(s.spin(s.body("carrier"),spin),travel)),
                     hoop=wp(s.slide(s.spin(s.pose(s.body("upright"),fold),spin),travel)))
    return items


def assembled():
    fig = views.page(9.2, "V8    /    A straight slide and one rotary lock",
                     "The orange dial controls release. The pale swivel and hoop move independently. The blue base stays square.")
    views.panel(fig,(.03,.109,.375,.75),installed(fold=180),(.28,-.3,1),(0,0,-4),181,
                "Folded toward USB    /    locked")
    views.panel(fig,(.438,.442,.534,.42),installed(spin=32),(-.54,-.72,1),(0,8,12),62,
                "Open hoop    /    turn the recessed dial by hand")
    keys = ("upright","carrier","frame","case","phone")
    cut(fig,(.435,.114,.54,.244),[(s.body(k),views.COLORS[k]) for k in keys],
        "XZ",(0,0,0),(-38,38),(-5.5,15))
    fig.text(.705,.074,"Both blue wings run under fixed TPU rails",ha="center",color=INK,weight="bold",fontsize=12)
    fig.savefig(OUT/"assembled.png",dpi=155)


def section(fig,x,angle,travel):
    ax = fig.add_axes((x,.126,.45,.327))
    ax.set(xlim=(-4,28),ylim=(6,37),aspect="equal")
    ax.axis("off")
    for shape,color in ((s.body("trial"),TEAL),(s.slide(s.body("frame"),travel),BLUE),
                        (s.slide(s.turn(angle),travel),AMBER)):
        for face in cq.Workplane("XY",origin=(0,0,-1.85)).add(shape).section().faces().vals():
            for wire,paint in [(face.outerWire(),color)]+[(w,LIGHT) for w in face.innerWires()]:
                pts,_ = wire.sample(.005)
                ax.fill([p.x for p in pts],[p.y for p in pts],color=paint,ec=INK,lw=.75)
    if angle==0:
        ax.annotate("Ledge",xy=(19.5,16.2),xytext=(24,13),color="white",weight="bold",fontsize=11,
                    ha="center",arrowprops=dict(arrowstyle="-|>",color="white",lw=1.8))
    else:
        ax.annotate("",xy=(14,8),xytext=(14,18),arrowprops=dict(arrowstyle="-|>",lw=3,color="#c22447"))


def detail():
    fig = views.page(10.3,"V8    /    Turn only the orange dial",
                     "Rear view with camera up    •    Lower sections cut through the hidden lug, 1.85 mm below the flat TPU surface.")
    for x,angle,label,note,d in (
            (.033,0,"LOCKED    /    Horizontal groove","Lug meets the ledge after 0.70 mm of slide",.7),
            (.517,90,"OPEN    /    Vertical groove","Lug clears the ledge for straight withdrawal",0)):
        ax,project,window = views.scene(fig,(x,.534,.45,.335),installed(angle),(0,0,1),(7,20,0),38)
        if angle:
            ax.annotate("",xy=project((8,32,0)),xytext=project((17,23,0)),
                        arrowprops=dict(arrowstyle="-|>",color="#f34463",lw=3.2,
                                        connectionstyle="arc3,rad=.41",mutation_scale=22))
        window.Finalize()
        section(fig,x,angle,d)
        fig.text(x+.225,.493,label,ha="center",color=INK,weight="bold",fontsize=14)
        fig.text(x+.225,.085,note,ha="center",color=INK,weight="bold",fontsize=12)
    fig.text(.5,.033,"Push the base toward the camera to unload it, then turn 90° counterclockwise. No spring or detent.",
             ha="center",color=TEAL,fontsize=12)
    fig.savefig(OUT/"lock.png",dpi=155)


def release():
    fig = views.page(9.1,"V8    /    Remove the entire grip",
                     "Raise the hoop and hold the blue frame. Keep the phone supported throughout the trial.")
    for i,(items,label,note) in enumerate((
            (installed(),"01    Locked","Groove horizontal"),
            (installed(90),"02    Unlock","90° counterclockwise"),
            (installed(90,22.5),"03    Slide 22.5 mm","Toward USB, then lift"),
            (installed(bare=True),"04    Flush back","Both rails stay recessed"))):
        x = i*.244+.012
        ax,project,window = views.scene(fig,(x,.16,.244,.70),items,(0,0,1),(0,0,-3),182)
        if i==2:
            arrow(ax,project,(0,-28,0),(0,-54,0))
        window.Finalize()
        fig.text(x+.122,.12,label,ha="center",weight="bold",color=INK,fontsize=13)
        fig.text(x+.122,.079,note,ha="center",color=TEAL,fontsize=11)
    fig.savefig(OUT/"release.png",dpi=155)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(frame=BLUE,dial=AMBER,carrier="#ccdfef",upright=views.COLORS["hoop"])
    assembled()
    detail()
    release()
