"""V5 rear sequence and joint sections from registered STEP parts."""
from pathlib import Path
from model.pixel_11_pro_xl_case import views, check_slide as s, dock
from model.pixel_11_pro_xl_case.supported_views import cut, wp, TEAL, ORANGE, INK

OUT = Path(__file__).parent/"renders/v5"
RED, BLUE, GREY = "#d13958","#4277ba","#51627b"


def posed(fold,travel=0,lift=0,press=0):
    items = {k:wp(s.body(k)) for k in ("phone","case","guard","receiver")}
    frame,pads = s.split()
    moving = {"frame":frame,"carrier":s.body("carrier"),
              "hoop":s.pose(s.body("upright"),fold)}
    for sign,key,pad in zip((1,-1),("right","left"),pads):
        moving[key] = s.press(sign,pad,press)
    items.update({k:wp(p.translate((0,-travel,lift))) for k,p in moving.items()})
    return items


def arrow(ax,project,a,b):
    ax.annotate("",xy=project(b),xytext=project(a),
                arrowprops=dict(arrowstyle="simple",color=RED,ec="white",lw=1.3,mutation_scale=24))


def sequence():
    fig = views.page(10,"V5   /   Remove the grip from outside",
                     "Grey rails stay with the case. Blue frame, orange swivel and cream hoop come away together.")
    views.panel(fig,(.008,.125,.30,.74),posed(0),(.32,-.26,1),(0,0,-3),182,"01    Raise the hoop")
    ax,project,window = views.scene(fig,(.32,.515,.36,.30),posed(90),(0,0,1),(0,-3,0),60)
    for side in (-1,1):
        arrow(ax,project,(side*42,-10,6),(side*28,-10,6))
    window.Finalize()
    fig.text(.5,.485,"02    Pinch both red pads inward",ha="center",color=INK,weight="bold",fontsize=12)
    ax,project,window = views.scene(fig,(.32,.133,.36,.30),posed(90,12,press=dock.PRESS),
                                  (0,0,1),(0,-12,0),65)
    arrow(ax,project,(0,-17,6),(0,-39,6))
    window.Finalize()
    fig.text(.5,.097,"03    Slide 42 mm toward USB",ha="center",color=INK,weight="bold",fontsize=12)
    views.panel(fig,(.692,.125,.30,.74),posed(90,dock.TRAVEL,18),(.68,-.28,1),
                (0,0,0),185,"04    Lift the complete grip")
    fig.text(.5,.035,"Keep pinching until the catches enter the guides. Never pull up to unlock.",
             ha="center",color=TEAL,fontsize=12)
    fig.savefig(OUT/"release.png",dpi=155)


def details():
    fig = views.page(9,"V5   /   What holds the grip",
                     "Through the axle and both rails    •    Installed position    •    Dimensions in mm")
    shapes = [(s.body(k),views.COLORS[k]) for k in ("upright","carrier","frame","receiver","case","phone")]
    cut(fig,(.03,.485,.94,.39),shapes,"XZ",(0,0,0),(-39,39),(-5,15))
    for x,label,color in ((.19,"Fixed rail and flange",GREY),(.50,"Double taper traps the rotor",INK),
                          (.81,"Sliding dovetail",BLUE)):
        fig.text(x,.46,label,color=color,ha="center",weight="bold",fontsize=13)
    items = posed(90)
    fixed = {k:items[k] for k in ("phone","case","guard","receiver")}
    views.panel(fig,(.025,.115,.46,.30),fixed,(.48,-.64,1),(0,0,1),53,"Receiver left on the phone")
    # Rotate for a straight-on view of the real lower edge.
    edge = {k:wp(s.body(k).rotate((0,0,0),(1,0,0),-90)) for k in ("case","phone")}
    views.panel(fig,(.52,.115,.46,.30),edge,(0,-.06,1),(0,-7,82),37,"Open lower ports    /    No inserts")
    fig.savefig(OUT/"section.png",dpi=155)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(upright=views.COLORS["hoop"],receiver=GREY,frame=BLUE,left=RED,right=RED)
    sequence()
    details()
