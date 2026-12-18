"""Installed V4C, plus the centre plane before and after clipping."""
from pathlib import Path
from model.pixel_11_pro_xl_case import captive, check_captive as test, views
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL, ORANGE

OUT = Path(__file__).parent/"renders/v4c"


def main():
    OUT.mkdir(exist_ok=True)
    base, loop = test.released("captive_ring")
    fig = views.page(10, "Pixel 11 Pro XL    /    Captive swivel",
                     "V4C    •    One PETG print on the existing V4S shell    •    Colours distinguish moving parts")
    items = {k: wp(test.body(k)) for k in ("phone","case","guard")}
    for i,(angle,spin,eye,title) in enumerate((
            (0,180,(.24,-.28,1),"Folded"),
            (90,35,(.89,-.66,1),"Open"))):
        for k,p in (("carrier",base), ("hoop",test.pose(loop,angle))):
            items[k] = wp(p.rotate((0,0,0),(0,0,1),spin))
        views.panel(fig,(.005+i*.26,.125,.26,.736),items,eye,(0,0,-3),185,title)
    fig.text(.55,.825,"01   Clip only the three red webs",fontsize=16,weight="bold",color=INK)
    fig.text(.55,.79,"Front section through the printed axle",fontsize=12,color=TEAL)
    pieces = [(base,ORANGE),(loop,views.COLORS["hoop"])]
    webs = [(captive.web(x).val(),"#d22948") for x in captive.WEBS]
    ax = cut(fig,(.53,.50,.45,.27),pieces[::-1]+webs,"XZ",(0,0,0),(-18,18),(-.5,13))
    for x in captive.WEBS:
        ax.annotate("",xy=(x,1.75),xytext=(x,-.3),
                    arrowprops=dict(arrowstyle="-|>",color=INK,lw=1.6))
    fig.text(.55,.465,"02   Continuous axle inside both eyes",fontsize=15,weight="bold",color=INK)
    fig.text(.55,.43,"End section through one closed bearing",fontsize=12,color=TEAL)
    cut(fig,(.53,.095,.205,.31),pieces+[(test.body("case"),TEAL)],
        "YZ",(8.8,0,0),(-6,6),(-3,11))
    for y,txt in ((.33,"Ø4.8 axle with flat"),
                  (.285,"0.33 radial gap"),
                  (.24,"0.32 end gap per side"),
                  (.165,"No removable pin"),
                  (.12,"Test play before use")):
        fig.text(.752,y,txt,fontsize=12,color=INK)
    fig.savefig(OUT/"hinge.png",dpi=155)


if __name__ == "__main__":
    main()
