"""Reimported V9 STEP plates in service and through the same opposing lugs."""
from pathlib import Path
from model.pixel_11_pro_xl_case import views, check_bayonet as s
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL

OUT = Path(__file__).parent/"renders/v9"
BLUE, ORANGE = "#59b4fa", "#ff9841"


def installed(angle=0, *, bare=False, fold=90, spin=0, lift=0):
    items = {name:wp(s.body(name)) for name in ("case","phone","guard")}
    if not bare:
        items.update(frame=wp(s.spin(s.body("frame"),lift=lift)),
                     dial=wp(s.turn(angle,lift)),
                     carrier=wp(s.spin(s.body("carrier"),spin,lift=lift)),
                     hoop=wp(s.spin(s.pose(s.body("upright"),fold),spin,lift=lift)))
    return items


def assembled():
    fig = views.page(9.6,"V9    /    Lift the grip straight off",
                     "The hoop swivels on the silver centre. The blue key stays fixed. Only the orange collar controls release.")
    for x,items,title in ((.005,installed(fold=180),"Fold toward USB"),(.701,installed(bare=True),"Flush back   /   Ø49.8 envelope")):
        views.panel(fig,(x,.126,.294,.725),items,(0,0,1),(0,0,-4),178,title)
    views.panel(fig,(.301,.505,.398,.36),installed(spin=28),(-.5,-.85,1),(0,2,11),58,"Locked   /   raised hoop")
    views.panel(fig,(.301,.105,.398,.32),installed(38,lift=15),(.4,-.88,.73),(0,5,15),72,"Released   /   one cartridge")
    fig.savefig(OUT/"assembled.png",dpi=155)


def detail():
    fig = views.page(10,"V9    /    Four opposing seats",
                     "Camera up. The cut below each rear view follows the same pair of orange lugs as the collar turns.")
    for x,a,z,title,note in ((.035,0,.5,"LOCKED    /    gap on right","Outward pull seats the lugs under the teal shelves"),
                             (.515,38,0,"RELEASE    /    gap on left","Line up all four windows, then lift axially")):
        items = installed(a,lift=z)
        ax,project,window = views.scene(fig,(x,.46,.45,.4),items,(0,0,1),(0,0,0),60)
        angle = 26+a
        p = s.b.quarter.polar
        ax.plot(*zip(*(project((*p(r,angle),0)) for r in (-29,29))),ls="--",lw=1.5,color="white")
        window.Finalize()
        fig.text(x+.225,.422,title,ha="center",color=INK,weight="bold",fontsize=14)
        objects = [(s.spin(items[k].val(),-angle),views.COLORS[k])
                   for k in ("case","phone","frame","dial","carrier","hoop")]
        sec = cut(fig,(x,.193,.45,.21),objects,"XZ",(0,0,0),(-29,29),(-5,10))
        for sign in (-1,1):
            sec.annotate("",xy=(sign*20,.12 if not a else 6),xytext=(sign*20,6 if not a else 0),
                         arrowprops=dict(arrowstyle="-|>",color="#c83454",lw=2,mutation_scale=15))
        fig.text(x+.225,.166,note,ha="center",color=INK,weight="bold",fontsize=11)
    fig.text(.5,.086,"To remove, ease inward 0.50 mm, turn the collar 38° counterclockwise to the stop and lift.",
             ha="center",color=TEAL,weight="bold",fontsize=13)
    fig.text(.5,.044,"To lock, lower the cartridge with the blue key up. Turn clockwise to the stop and draw gently outward.",
             ha="center",color=INK,fontsize=12)
    fig.savefig(OUT/"lock.png",dpi=155)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(frame=BLUE,dial=ORANGE,carrier="#ccdfef")
    assembled()
    detail()
