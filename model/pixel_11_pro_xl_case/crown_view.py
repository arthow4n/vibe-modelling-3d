"""Compare Orca's first closing strokes at the two crowns in plan view."""
from pathlib import Path
import sys
from model.pixel_11_pro_xl_case import views
from model.pixel_11_pro_xl_case.inspect_paths import read


def compare(previous,current):
    fig = views.page(7.6,"Crown    /    First closing layer",
                     "Q2C   •   0.20 mm PETG    /    Teal shows the previous layer. Red shows overhang walls above it.")
    for index,(report,stem,ox,level,label) in enumerate((
            (previous,"captive_ring",135,38.2,"V4C"),(current,"slide_ring",174.948,40.8,"V5"))):
        paths = read(report,stem)
        ax = fig.add_axes((.085,.517-index*.411,.83,.285))
        ax.set(xlim=(-8,8),ylim=(-2.9,2.9),aspect="equal",facecolor="white")
        spans = []
        for x,y,u,v,z,w,role in paths:
            if abs(z-level+.2)<.001:
                ax.plot([x-ox,u-ox],[y-135,v-135],color=views.TEAL,lw=2.9,alpha=.65)
            if z == level and role == "Overhang wall":
                spans.append(abs(u-x))
                ax.plot([x-ox,u-ox],[y-135,v-135],color="#be3650",lw=2.3)
        ax.set_title(f"{label}      Z {level:.1f} mm       /       Longest X stroke   {max(spans):.2f} mm",
                     fontsize=14,color=views.INK,weight="bold")
        ax.set_yticks([])
        ax.set_xticks(range(-8,9,2))
    fig.text(.5,.027,"Distance from axle midpoint along X, mm    •    Line weights for visibility",
             ha="center",color=views.INK)
    fig.savefig(Path(__file__).parent/"renders/v5/crown.png",dpi=150)


if __name__ == "__main__":
    compare(*sys.argv[1:])
