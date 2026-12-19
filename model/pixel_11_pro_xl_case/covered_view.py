"""V10 service poses, contact sections and temporary print shoes from STEP."""
from pathlib import Path
from model.pixel_11_pro_xl_case import views, check_covered as s, covered as c
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL

OUT = Path(__file__).parent/"renders/v10"
BLUE, ORANGE = "#66bcff", "#ff9638"


def installed(angle=0, *, bare=False, fold=90, spin=0, lift=0):
    items = {name:wp(s.body(name)) for name in ("case","phone","guard")}
    if not bare:
        items.update(frame=wp(s.spin(s.body("frame"),lift=lift)),
                     dial=wp(s.turn(angle,lift+(.45 if not angle else .05))),
                     carrier=wp(s.spin(s.body("carrier"),spin,lift=lift+.05)),
                     hoop=wp(s.spin(s.pose(s.body("upright"),fold),spin,lift=lift+.05)))
    return items


def assembled():
    fig = views.page(9.6,"V10    /    A removable cover over four lugs",
                     "Blue stays still. Turn only the recessed orange collar. The silver swivel and the hoop move independently.")
    for x,items,title in ((.005,installed(fold=180),"Folded   /   Ø61.2 cover"),(.701,installed(bare=True),"Bare back   /   flush lip")):
        views.panel(fig,(x,.126,.294,.725),items,(0,0,1),(0,0,-4),178,title)
    views.panel(fig,(.301,.505,.398,.36),installed(spin=28),(-.5,-.85,1),(0,2,11),64,"Locked   /   raised hoop")
    views.panel(fig,(.301,.105,.398,.32),installed(38,lift=20),(.4,-1,.55),(0,5,13),78,"Release   /   lift as one")
    fig.savefig(OUT/"assembled.png",dpi=155)


def section():
    fig = views.page(10,"V10    /    Cover contact and lug capture",
                     "Same scale through the right lug and its window. Outside is up. The section follows the 38° collar turn.")
    for y,a,bare,title in ((.608,0,False,"01   Locked   /   the orange lug bears under the teal shelf"),
                            (.355,38,False,"02   Release   /   ease the collar inward and turn counterclockwise"),
                            (.102,38,True,"03   Removed   /   the lip stays level with the case surface")):
        items = installed(a,bare=bare)
        objects = [(s.spin(obj.val(),-26-a),views.COLORS[k]) for k,obj in items.items()]
        ax = cut(fig,(.049,y,.90,.207),objects,"XZ",(0,0,0),(8,34),(-3.8,2.8))
        fig.text(.50,y+.207,title,ha="center",weight="bold",color=INK,fontsize=12)
        if bare:
            ax.annotate("0.64 mm lip",xy=(28.9,0),xytext=(24,1.2),color=INK,
                        arrowprops=dict(arrowstyle="-|>",color=INK,lw=1.5),weight="bold")
        else:
            ax.plot(29.18,-.15,"o",mec="#e32c57",mfc="none",ms=18,mew=2)
    fig.text(.5,.054,"Red circle   /   radial lip contact. The flexible crest is shown before deflection.",ha="center",fontsize=12,color=TEAL)
    fig.savefig(OUT/"section.png",dpi=155)


def guide():
    fig = views.page(9.7,"V10    /    Clear the supports, then try the collar",
                     "Look at the underside first. Remove all four pink shoes before attempting to rotate anything.")
    items = dict(frame=wp(s.body("frame")),dial=wp(s.body("dial").translate((0,0,.05))))
    for i,shoe in enumerate(s.body("shoes")):
        items[str(i)] = wp(shoe.translate((0,0,-2.8)))
        views.COLORS[str(i)] = "#ec6a88"
    ax,project,window = views.scene(fig,(.016,.43,.455,.44),items,(0,0,-1),(0,0,0),89)
    for angle in range(0,360,90):
        ax.plot(*project((*c.quarter.polar(29.85,angle),0)),"o",mec="white",mfc="none",ms=14,mew=2)
    window.Finalize()
    fig.text(.239,.40,"Peel each pad toward you",ha="center",color=INK,fontsize=13,weight="bold")
    for x,a,label in ((.484,0,"Locked"),(.739,38,"Open")):
        views.panel(fig,(x,.48,.245,.30),installed(a),(0,0,1),(0,0,0),69,label)
    fig.text(.73,.393,"Top side   /   watch the two orange recesses",ha="center",color=TEAL,fontsize=11)
    pieces = [(obj.val(),views.COLORS[k]) for k,obj in items.items()]
    cut(fig,(.04,.17,.92,.18),pieces,"XZ",(0,0,0),(-36,36),(-4,4))
    fig.text(.5,.106,"Print section   /   break the four tiny outer joints. The sample has no hoop.",ha="center",color=INK,fontsize=12)
    fig.savefig(OUT/"guide.png",dpi=155)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(frame=BLUE,dial=ORANGE,carrier="#ccdfef")
    assembled()
    section()
    guide()
