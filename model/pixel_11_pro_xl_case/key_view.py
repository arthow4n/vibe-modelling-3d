"""V6 assembly views and section from the reimported printable layouts."""
from pathlib import Path
from math import cos, sin, radians
from matplotlib.patches import Circle
from model.pixel_11_pro_xl_case import views, check_key as s
from model.pixel_11_pro_xl_case.supported_views import cut, wp, INK, TEAL
from model.pixel_11_pro_xl_case.slide_view import arrow

OUT = Path(__file__).parent/"renders/v6"
BLUE = "#55bbef"


def installed(s,angle=0,travel=0,*,bare=False,fold=90):
    items = {k:wp(s.body(k)) for k in ("phone","case","guard")}
    if not bare:
        items.update(frame=wp(s.move(s.body("frame"),angle,travel)),
                     carrier=wp(s.move(s.body("carrier"),0,travel)),
                     hoop=wp(s.move(s.pose(s.body("upright"),fold),0,travel)))
    return items


def sequence(s, variant, output):
    fig = views.page(9.1,f"{variant}    /    Turn the base, then slide",
                     "Rear view    •    Blue selector and hidden ears move together. The orange swivel turns independently.")
    steps = [
        (installed(s), "01    Locked", "Raise the hoop"),
        (installed(s,s.ALIGN), "02    Turn blue flats", "40° clockwise to the stop"),
        (installed(s,s.ALIGN,23), "03    Pull toward USB", "31 mm total, then lift"),
        (installed(s,bare=True), "04    Bare back", "No fixed part above TPU")]
    for i,(items,label,note) in enumerate(steps):
        x = i*.244+.012
        ax,project,window = views.scene(fig,(x,.16,.244,.70),items,(0,0,1),(0,0,-3),182)
        if i in (0,1,2):
            angle,travel = (0 if not i else s.ALIGN),(23 if i==2 else 0)
            # Dotted outlines through the shelf show the two concealed ears.
            for sign in (-1,1):
                a = radians(angle)
                x0,y0 = sign*24*cos(a),sign*24*sin(a)-travel
                p,q = project((x0,y0,0))
                ax.add_patch(Circle((p,q),project((x0+6,y0,0))[0]-p,
                             fc="none",ec=BLUE,lw=1.7,ls="--"))
        if i==1:
            ax.annotate("",xy=project((26,-21,0)),xytext=project((29,14,0)),
                        arrowprops=dict(arrowstyle="-|>",lw=3.8,color="#fb5266",
                                        connectionstyle="arc3,rad=-.44",mutation_scale=25))
        if i==2:
            arrow(ax,project,(0,-30,0),(0,-59,0))
        window.Finalize()
        fig.text(x+.122,.12,label,ha="center",weight="bold",color=INK,fontsize=13)
        fig.text(x+.122,.079,note,ha="center",color=TEAL,fontsize=11)
    fig.savefig(output/"release.png",dpi=155)


def section():
    fig = views.page(9.7,"V6    /    Two independent rotations",
                     "Section across the locked grip    •    Both parts turn about the phone centre. Only the blue ears engage the case.")
    keys = ("upright","carrier","frame","case","phone")
    cut(fig,(.025,.53,.95,.33),[(s.body(k),views.COLORS[k]) for k in keys],
        "XZ",(0,0,0),(-39,39),(-5.5,14))
    for x,t,color in ((.19,"Ear under TPU",TEAL),(.50,"Through-axle and round swivel",INK),
                      (.81,"Ear under TPU",TEAL)):
        fig.text(x,.50,t,ha="center",fontsize=13,color=color,weight="bold")
    views.panel(fig,(.035,.115,.43,.33),installed(s,fold=180),(.58,-.6,1),(0,-6,3),62,
                "Folded    /    11.25 mm above the back")
    ax,project,window = views.scene(fig,(.524,.115,.44,.33),installed(s,bare=True),
                                    (0,0,1),(0,-12,0),91)
    x,y = project((0,0,0))
    ax.add_patch(Circle((x,y),project((28,0,0))[0]-x,fc="none",ec="#ffbb57",lw=2))
    window.Finalize()
    fig.text(.744,.082,"Bare    /    Ø56 mm contact example",ha="center",weight="bold",fontsize=12,color=INK)
    fig.savefig(OUT/"section.png",dpi=155)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    views.COLORS.update(frame=BLUE,upright=views.COLORS["hoop"])
    sequence(s, "V6", OUT)
    section()
